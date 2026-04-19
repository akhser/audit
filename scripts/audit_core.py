#!/usr/bin/env python3
import json
import re
import subprocess
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from html import unescape
from html.parser import HTMLParser
from pathlib import Path


UA = "Mozilla/5.0 (compatible; CodexAudit/1.0; +https://openai.com)"


def normalize_space(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def text_only(html: str) -> str:
    html = re.sub(r"(?is)<script.*?>.*?</script>", " ", html)
    html = re.sub(r"(?is)<style.*?>.*?</style>", " ", html)
    html = re.sub(r"(?is)<template.*?>.*?</template>", " ", html)
    html = re.sub(r"(?is)<noscript.*?>.*?</noscript>", " ", html)
    html = re.sub(r"(?is)<!--.*?-->", " ", html)
    html = re.sub(r"(?s)<[^>]+>", " ", html)
    html = unescape(html)
    return normalize_space(html)


def domain_from_url(url: str) -> str:
    return urllib.parse.urlparse(url).netloc.lower().removeprefix("www.")


def origin_from_url(url: str) -> str:
    parsed = urllib.parse.urlparse(url)
    return f"{parsed.scheme}://{parsed.netloc}"


def slugify_site(value: str) -> str:
    domain = domain_from_url(value or "")
    if not domain:
        return "site"
    parts = [part for part in domain.split(".") if part and part not in {"www", "com", "org", "net", "pl", "co", "io"}]
    return re.sub(r"[^a-z0-9]+", "-", (parts[0] if parts else domain).lower()).strip("-") or "site"


def default_base_dir() -> Path:
    return Path(__file__).resolve().parents[1]


def ensure_audit_layout(base_dir: Path, site_slug: str, audit_type: str) -> dict[str, Path]:
    site_root = base_dir / "sites" / site_slug
    audit_root = site_root / audit_type
    paths = {
        "base": base_dir,
        "site_root": site_root,
        "audit_root": audit_root,
        "data": audit_root / "audit-data",
        "raw": audit_root / "audit-data" / "raw",
        "findings": audit_root / "audit-findings",
        "strategy": audit_root / "audit-strategy",
        "report": audit_root / "audit-report",
    }
    for path in paths.values():
        if path.suffix:
            continue
        path.mkdir(parents=True, exist_ok=True)
    return paths


def load_config(config_path: Path) -> dict:
    if not config_path.exists():
        return {}
    return json.loads(config_path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: dict | list) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def load_json(path: Path) -> dict | list:
    return json.loads(path.read_text(encoding="utf-8"))


def fetch_url(url: str) -> dict:
    request = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            body = response.read()
            return {
                "url": url,
                "final_url": response.geturl(),
                "status": response.status,
                "headers": dict(response.info()),
                "body": body.decode("utf-8", "ignore"),
                "error": None,
            }
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", "ignore")
        return {
            "url": url,
            "final_url": url,
            "status": exc.code,
            "headers": dict(exc.headers),
            "body": body,
            "error": f"HTTP {exc.code}",
        }
    except Exception as exc:  # noqa: BLE001
        return {
            "url": url,
            "final_url": url,
            "status": None,
            "headers": {},
            "body": "",
            "error": str(exc),
        }


def fetch_head_chain(url: str) -> dict:
    cmd = ["curl", "-sS", "-I", "-L", "-A", UA, url]
    output = subprocess.check_output(cmd, text=True, timeout=30)
    blocks = [block.strip() for block in output.split("\r\n\r\n") if block.strip()]
    parsed = []
    for block in blocks:
        lines = [line for line in block.splitlines() if line.strip()]
        status_line = lines[0] if lines else ""
        headers = {}
        for line in lines[1:]:
            if ":" not in line:
                continue
            key, value = line.split(":", 1)
            headers[key.strip()] = value.strip()
        status_match = re.search(r"\s(\d{3})\s", status_line)
        parsed.append({"status": int(status_match.group(1)) if status_match else None, "headers": headers})
    chain = []
    current = url
    for item in parsed[:-1]:
        location = item["headers"].get("Location")
        if location:
            chain.append({"from": current, "to": location, "status": item["status"]})
            current = location
    final_headers = parsed[-1]["headers"] if parsed else {}
    return {"redirect_chain": chain, "redirect_hops": len(chain), "final_headers": final_headers}


@dataclass
class LinkItem:
    href: str
    text: str


class PageParser(HTMLParser):
    def __init__(self, base_url: str):
        super().__init__(convert_charrefs=True)
        self.base_url = base_url
        self.in_title = False
        self.current_heading = None
        self.current_link = None
        self.current_script_jsonld = False
        self.title_parts = []
        self.title = ""
        self.meta = {}
        self.links: list[LinkItem] = []
        self.headings = {"h1": [], "h2": [], "h3": [], "h4": []}
        self.heading_parts = []
        self.link_parts = []
        self.json_ld_blocks = []
        self.json_ld_parts = []
        self.images_total = 0
        self.images_without_alt = 0
        self.script_srcs = []
        self.resource_hints = {"preconnect": [], "preload": [], "fetchpriority": []}
        self.canonical = None
        self.hreflang = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "title":
            self.in_title = True
            self.title_parts = []
        elif tag in self.headings:
            self.current_heading = tag
            self.heading_parts = []
        elif tag == "a":
            self.current_link = attrs.get("href")
            self.link_parts = []
        elif tag == "meta":
            name = attrs.get("name") or attrs.get("property") or attrs.get("http-equiv")
            content = attrs.get("content")
            if name and content:
                self.meta[name.lower()] = content
        elif tag == "link":
            rel = attrs.get("rel", "")
            rel_tokens = {token.lower() for token in rel.split()}
            href = attrs.get("href")
            if "canonical" in rel_tokens and href:
                self.canonical = href
            if "alternate" in rel_tokens and attrs.get("hreflang") and href:
                self.hreflang.append({"lang": attrs["hreflang"], "href": href})
            if "preconnect" in rel_tokens and href:
                self.resource_hints["preconnect"].append(href)
            if "preload" in rel_tokens and href:
                self.resource_hints["preload"].append(href)
        elif tag == "script":
            script_type = attrs.get("type", "").lower()
            src = attrs.get("src")
            if src:
                self.script_srcs.append(src)
            if script_type == "application/ld+json":
                self.current_script_jsonld = True
                self.json_ld_parts = []
        elif tag == "img":
            self.images_total += 1
            alt = attrs.get("alt")
            if alt is None or not alt.strip():
                self.images_without_alt += 1

    def handle_data(self, data):
        if self.in_title:
            self.title_parts.append(data)
        if self.current_heading:
            self.heading_parts.append(data)
        if self.current_link is not None:
            self.link_parts.append(data)
        if self.current_script_jsonld:
            self.json_ld_parts.append(data)

    def handle_endtag(self, tag):
        if tag == "title" and self.in_title:
            self.title = normalize_space("".join(self.title_parts))
            self.in_title = False
        elif self.current_heading == tag:
            text = normalize_space("".join(self.heading_parts))
            if text:
                self.headings[tag].append(text)
            self.current_heading = None
            self.heading_parts = []
        elif tag == "a" and self.current_link is not None:
            text = normalize_space("".join(self.link_parts))
            href = urllib.parse.urljoin(self.base_url, self.current_link)
            self.links.append(LinkItem(href=href, text=text))
            self.current_link = None
            self.link_parts = []
        elif tag == "script" and self.current_script_jsonld:
            raw = normalize_space("".join(self.json_ld_parts))
            if raw:
                self.json_ld_blocks.append(raw)
            self.current_script_jsonld = False
            self.json_ld_parts = []


def parse_json_ld(raw_blocks: list[str]) -> list[dict]:
    parsed = []
    for raw in raw_blocks:
        type_value = None
        entity_id = None
        props = {}
        try:
            data = json.loads(raw)
            node = data[0] if isinstance(data, list) and data else data
            if isinstance(node, dict):
                if isinstance(node.get("@graph"), list):
                    graph = [item for item in node["@graph"] if isinstance(item, dict)]
                    types = []
                    ids = []
                    for item in graph:
                        item_type = item.get("@type")
                        if isinstance(item_type, list):
                            types.extend(item_type)
                        elif item_type:
                            types.append(item_type)
                        if item.get("@id"):
                            ids.append(item["@id"])
                    type_value = sorted(set(types))
                    entity_id = ids[0] if ids else node.get("@id")
                    first = graph[0] if graph else node
                    props = {
                        key: first[key]
                        for key in ("name", "url", "headline", "author", "publisher", "sameAs")
                        if key in first
                    }
                else:
                    type_value = node.get("@type")
                    entity_id = node.get("@id")
                    props = {
                        key: node[key]
                        for key in ("name", "url", "headline", "author", "publisher", "sameAs")
                        if key in node
                    }
        except Exception:  # noqa: BLE001
            pass
        parsed.append({"raw": raw[:5000], "type": type_value, "id": entity_id, "properties": props})
    return parsed


def heading_skips(headings: dict) -> list[str]:
    present = [level for level in ("h1", "h2", "h3", "h4") if headings[level]]
    order = {"h1": 1, "h2": 2, "h3": 3, "h4": 4}
    skips = []
    for first, second in zip(present, present[1:]):
        if order[second] - order[first] > 1:
            skips.append(f"{first}->{second}")
    return skips


def ad_density_estimate(html: str) -> str:
    markers = len(re.findall(r"(doubleclick|googlesyndication|googleads|adservice|adsbygoogle)", html, flags=re.I))
    if markers == 0:
        return "none"
    if markers <= 2:
        return "low"
    if markers <= 5:
        return "medium"
    return "high"


def classify_stack(html: str, headers: dict) -> str:
    material = " ".join([html, json.dumps(headers)])
    signatures = [
        ("Shoper / DCSaaS", r"Shoper|DCSaaS"),
        ("Shopify", r"Shopify|cdn\.shopify\.com|myshopify"),
        ("WordPress", r"wp-content|wp-includes|WordPress"),
        ("WooCommerce", r"WooCommerce|wc-"),
        ("Magento", r"Magento|mage\/"),
        ("Webflow", r"webflow"),
        ("Next.js", r"_next\/|__NEXT_DATA__"),
    ]
    for label, pattern in signatures:
        if re.search(pattern, material, flags=re.I):
            return label
    return "unknown"


def parse_robots(content: str) -> dict:
    grouped = {}
    current_agents = []
    for raw_line in content.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        key, value = [part.strip() for part in line.split(":", 1)]
        lower = key.lower()
        if lower == "user-agent":
            current_agents = [value]
            continue
        if lower in {"allow", "disallow", "crawl-delay", "request-rate"} and current_agents:
            for agent in current_agents:
                grouped.setdefault(agent, []).append(f"{key}: {value}")
    return {"bots": [{"name": name, "rules": rules} for name, rules in grouped.items()]}


def parse_sitemap(url: str) -> dict:
    fetched = fetch_url(url)
    result = {
        "url": url,
        "status": fetched["status"],
        "format_valid": False,
        "total_urls": 0,
        "has_lastmod": False,
        "children": [],
        "error": fetched["error"],
    }
    if fetched["status"] != 200:
        return result
    try:
        root = ET.fromstring(fetched["body"])
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        if root.tag.endswith("sitemapindex"):
            child_urls = [node.text for node in root.findall(".//sm:sitemap/sm:loc", ns) if node.text]
            result["children"] = child_urls
            count = 0
            has_lastmod = False
            for child in child_urls:
                child_fetch = fetch_url(child)
                if child_fetch["status"] != 200:
                    continue
                child_root = ET.fromstring(child_fetch["body"])
                urls = child_root.findall(".//sm:url", ns)
                count += len(urls)
                has_lastmod = has_lastmod or bool(child_root.findall(".//sm:lastmod", ns))
            result["total_urls"] = count
            result["has_lastmod"] = has_lastmod
            result["format_valid"] = True
        elif root.tag.endswith("urlset"):
            result["total_urls"] = len(root.findall(".//sm:url", ns))
            result["has_lastmod"] = bool(root.findall(".//sm:lastmod", ns))
            result["format_valid"] = True
    except Exception as exc:  # noqa: BLE001
        result["error"] = str(exc)
    return result


def same_host(url: str, target_domain: str) -> bool:
    return domain_from_url(url) == target_domain


def discover_brand_name(homepage_data: dict) -> str:
    for block in homepage_data.get("json_ld", []):
        props = block.get("properties", {})
        name = props.get("name")
        if isinstance(name, str) and name.strip():
            return name.strip()
    title = homepage_data.get("title", {}).get("text", "")
    for separator in ("|", "-", "–", "—"):
        if separator in title:
            title = title.split(separator)[0]
            break
    return normalize_space(title) or slugify_site(homepage_data.get("url", ""))
