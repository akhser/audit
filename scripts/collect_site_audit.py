#!/usr/bin/env python3
import argparse
import json
import re
import sys
import urllib.parse
from pathlib import Path

from audit_core import (
    PageParser,
    ad_density_estimate,
    classify_stack,
    default_base_dir,
    domain_from_url,
    ensure_audit_layout,
    fetch_head_chain,
    fetch_url,
    heading_skips,
    load_config,
    normalize_space,
    origin_from_url,
    parse_json_ld,
    parse_robots,
    parse_sitemap,
    same_host,
    slugify_site,
    text_only,
    write_json,
)


BOT_TRACKING = {
    "Googlebot": "traditional search crawler",
    "GPTBot": "ChatGPT training / discovery",
    "ClaudeBot": "Claude discovery",
    "PerplexityBot": "Perplexity retrieval",
    "Bingbot": "Bing and Copilot",
    "Google-Extended": "Google AI training opt-out bot",
    "CCBot": "Common Crawl",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generic site collector for audit-data.")
    parser.add_argument("--target-url", help="Target homepage URL.")
    parser.add_argument("--site-slug", help="Site folder slug, e.g. botanic.")
    parser.add_argument("--audit-type", default="seo", help="Audit type folder, e.g. seo/performance/security.")
    parser.add_argument("--base-dir", type=Path, default=default_base_dir(), help="Project root containing scripts/ and sites/.")
    parser.add_argument("--config", type=Path, help="Optional config path. Defaults to sites/<slug>/<audit-type>/config.json.")
    return parser.parse_args()


def resolve_runtime(args: argparse.Namespace) -> tuple[dict, dict, str, str, str]:
    seed = args.target_url or (load_config(args.config).get("target_url") if args.config else "")
    site_slug = args.site_slug or slugify_site(seed)
    config_path = args.config or args.base_dir / "sites" / site_slug / args.audit_type / "config.json"
    config = load_config(config_path)
    target_url = args.target_url or config.get("target_url")
    if not target_url:
        raise SystemExit("target URL is required via --target-url or config.json")
    site_slug = args.site_slug or config.get("site_slug") or slugify_site(target_url)
    paths = ensure_audit_layout(args.base_dir, site_slug, args.audit_type)
    return config, paths, target_url, site_slug, args.audit_type


def pick_link(links, target_domain: str, used: set[str], patterns: list[str], allow_deep: bool = True) -> str | None:
    scored = []
    for item in links:
        href = item.href
        if href in used or not same_host(href, target_domain):
            continue
        parsed = urllib.parse.urlparse(href)
        if parsed.query or parsed.fragment:
            continue
        path = parsed.path.lower().strip("/")
        if not path:
            continue
        haystack = f"{path} {item.text.lower()}"
        score = 0
        for pattern in patterns:
            if pattern in haystack:
                score += 10
        depth = len([segment for segment in path.split("/") if segment])
        if not allow_deep and depth > 1:
            continue
        score -= depth
        scored.append((score, len(href), href))
    scored.sort(key=lambda row: (-row[0], row[1], row[2]))
    return scored[0][2] if scored and scored[0][0] > 0 else None


def pick_category_link(links, target_domain: str, used: set[str]) -> str | None:
    category = pick_link(
        links,
        target_domain,
        used,
        ["shop", "products", "category", "categories", "services", "solutions", "pricing", "oferta", "produkty", "sklep", "szklarn", "wiaty", "grzadki"],
        allow_deep=False,
    )
    if category:
        return category
    fallbacks = []
    for item in links:
        href = item.href
        if href in used or not same_host(href, target_domain):
            continue
        parsed = urllib.parse.urlparse(href)
        path = parsed.path.strip("/")
        if not path or parsed.query or parsed.fragment:
            continue
        depth = len([segment for segment in path.split("/") if segment])
        if depth == 1:
            fallbacks.append(href)
    return sorted(set(fallbacks), key=len)[0] if fallbacks else None


def pick_detail_link(links, target_domain: str, used: set[str]) -> str | None:
    detail = pick_link(
        links,
        target_domain,
        used,
        ["product", "/p/", "item", "offer", "detail", "case-study", "blog/", "poradnik", "guide"],
        allow_deep=True,
    )
    if detail:
        return detail
    fallbacks = []
    for item in links:
        href = item.href
        if href in used or not same_host(href, target_domain):
            continue
        parsed = urllib.parse.urlparse(href)
        path = parsed.path.strip("/")
        if not path or parsed.query or parsed.fragment:
            continue
        depth = len([segment for segment in path.split("/") if segment])
        if depth >= 2:
            fallbacks.append(href)
    return sorted(set(fallbacks), key=lambda href: (-len(urllib.parse.urlparse(href).path.strip("/").split("/")), len(href)))[0] if fallbacks else None


def discover_pages(config_pages: dict, homepage_url: str, target_domain: str) -> dict[str, str]:
    pages = {"homepage": homepage_url}
    pages.update({key: value for key, value in config_pages.items() if value})
    used = set(pages.values())

    homepage = fetch_url(homepage_url)
    parser = PageParser(homepage["final_url"])
    parser.feed(homepage["body"])

    if "about" not in pages:
        picked = pick_link(parser.links, target_domain, used, ["about", "o-nas", "o-firmie", "company", "about-us"], allow_deep=False)
        if picked:
            pages["about"] = picked
            used.add(picked)
    if "faq" not in pages:
        picked = pick_link(parser.links, target_domain, used, ["faq", "questions", "pytania", "help", "pomoc"], allow_deep=False)
        if picked:
            pages["faq"] = picked
            used.add(picked)
    if "contact" not in pages:
        picked = pick_link(parser.links, target_domain, used, ["contact", "kontakt"], allow_deep=False)
        if picked:
            pages["contact"] = picked
            used.add(picked)
    if "blog_index" not in pages:
        picked = pick_link(parser.links, target_domain, used, ["blog", "articles", "poradnik", "knowledge", "news"], allow_deep=False)
        if picked:
            pages["blog_index"] = picked
            used.add(picked)
    if "category" not in pages:
        picked = pick_category_link(parser.links, target_domain, used)
        if picked:
            pages["category"] = picked
            used.add(picked)

    if "category" in pages and "detail" not in pages:
        category_fetch = fetch_url(pages["category"])
        category_parser = PageParser(category_fetch["final_url"])
        category_parser.feed(category_fetch["body"])
        picked = pick_detail_link(category_parser.links, target_domain, used)
        if picked:
            pages["detail"] = picked
            used.add(picked)

    if "blog_index" in pages and "blog_detail" not in pages:
        blog_fetch = fetch_url(pages["blog_index"])
        blog_parser = PageParser(blog_fetch["final_url"])
        blog_parser.feed(blog_fetch["body"])
        picked = pick_detail_link(blog_parser.links, target_domain, used)
        if picked:
            pages["blog_detail"] = picked

    return pages


def extract_page_data(name: str, url: str, paths: dict, target_domain: str) -> dict:
    fetched = fetch_url(url)
    html = fetched["body"]
    (paths["raw"] / f"{name}.html").write_text(html, encoding="utf-8")
    parser = PageParser(fetched["final_url"])
    parser.feed(html)
    text = text_only(html)
    words = [token for token in re.split(r"\W+", text) if token]
    page_data = {
        "url": fetched["final_url"],
        "fetch_method": "direct" if fetched["status"] == 200 else "error",
        "confidence": "high" if fetched["status"] == 200 else "low",
        "title": {"text": parser.title, "length": len(parser.title)},
        "meta_description": {
            "text": parser.meta.get("description"),
            "length": len(parser.meta.get("description", "")) if parser.meta.get("description") else 0,
        },
        "meta_robots": parser.meta.get("robots"),
        "canonical": {
            "href": parser.canonical,
            "self_referencing": bool(parser.canonical == fetched["final_url"] or parser.canonical == url),
        },
        "html_lang": re.search(r"<html[^>]+lang=[\"']([^\"']+)[\"']", html, flags=re.I).group(1)
        if re.search(r"<html[^>]+lang=[\"']([^\"']+)[\"']", html, flags=re.I)
        else None,
        "viewport": {
            "content": parser.meta.get("viewport"),
            "user_scalable": None
            if parser.meta.get("viewport") is None
            else "user-scalable=no" not in parser.meta["viewport"].lower(),
        },
        "h1": [{"text": value} for value in parser.headings["h1"]],
        "headings": {
            "h2": parser.headings["h2"],
            "h3": parser.headings["h3"],
            "h4": parser.headings["h4"],
            "hierarchy_skips": heading_skips(parser.headings),
        },
        "json_ld": parse_json_ld(parser.json_ld_blocks),
        "hreflang": parser.hreflang or None,
        "images_without_alt": parser.images_without_alt,
        "total_images": parser.images_total,
        "scripts": [{"src": src, "size_estimate": None} for src in parser.script_srcs[:100]],
        "total_js_references": len(parser.script_srcs),
        "critical_css_inline": "<style" in html.lower(),
        "content_in_raw_html": len(words) >= 150,
        "noscript_present": "<noscript" in html.lower(),
        "resource_hints": parser.resource_hints,
        "visible_text_word_count": len(words),
        "ad_density_estimate": ad_density_estimate(html),
        "nav_links": [item.href for item in parser.links if item.text and len(item.text) < 80 and same_host(item.href, target_domain)][:30],
        "internal_links_count": sum(1 for item in parser.links if same_host(item.href, target_domain)),
        "external_links_count": sum(1 for item in parser.links if item.href and not same_host(item.href, target_domain)),
        "raw_html_size_bytes": len(html.encode("utf-8")),
        "status": fetched["status"],
        "error": fetched["error"],
    }
    write_json(paths["data"] / f"d1_{name}.json", page_data)
    return page_data


def collect_service_files(target_url: str, paths: dict) -> dict:
    origin = origin_from_url(target_url)
    robots = fetch_url(f"{origin}/robots.txt")
    llms = fetch_url(f"{origin}/llms.txt")
    ai = fetch_url(f"{origin}/ai.txt")
    sitemap_match = re.search(r"(?im)^Sitemap:\s*(\S+)", robots["body"])
    sitemap_url = sitemap_match.group(1) if sitemap_match else f"{origin}/sitemap.xml"
    sitemap_data = parse_sitemap(sitemap_url)
    bots = parse_robots(robots["body"]).get("bots", [])
    enriched_bots = []
    for name, impact in BOT_TRACKING.items():
        matches = []
        for row in bots:
            if row["name"] in {"*", name}:
                matches.extend(row["rules"])
        enriched_bots.append(
            {
                "name": name,
                "rule": "; ".join(matches[:5]) if matches else "No explicit rule found",
                "traditional_impact": impact if name in {"Googlebot", "Bingbot"} else "indirect",
                "ai_impact": impact if name not in {"Googlebot", "Bingbot"} else "n/a",
            }
        )
    data = {
        "bots": enriched_bots,
        "sitemap": {
            "url": sitemap_data["url"],
            "total_urls": sitemap_data["total_urls"],
            "has_lastmod": sitemap_data["has_lastmod"],
            "format_valid": sitemap_data["format_valid"],
            "children": sitemap_data["children"],
        },
        "robots_status": robots["status"],
        "llms_txt": llms["body"] if llms["status"] == 200 else None,
        "ai_txt": ai["body"] if ai["status"] == 200 else None,
        "llms_status": llms["status"],
        "ai_status": ai["status"],
    }
    write_json(paths["data"] / "d2_service_files.json", data)
    return data


def collect_headers(target_url: str, paths: dict) -> dict:
    chain = fetch_head_chain(target_url)
    headers = chain["final_headers"]
    http_version = "1.1"
    if any("HTTP/2" in json.dumps(item) for item in chain["redirect_chain"]):
        http_version = "2"
    data = {
        "hsts": "Strict-Transport-Security" in headers,
        "hsts_value": headers.get("Strict-Transport-Security"),
        "csp": "Content-Security-Policy" in headers,
        "x_robots_tag": headers.get("X-Robots-Tag"),
        "link_canonical_header": headers.get("Link"),
        "redirect_chain": chain["redirect_chain"],
        "redirect_hops": chain["redirect_hops"],
        "server_header": headers.get("Server"),
        "x_content_type_options": headers.get("X-Content-Type-Options"),
        "x_xss_protection": headers.get("X-XSS-Protection"),
        "speculation_rules": "Speculation-Rules" in headers,
        "http_version": http_version,
        "compression": headers.get("Content-Encoding", "none"),
        "tls_version": "unknown",
    }
    write_json(paths["data"] / "d3_headers.json", data)
    return data


def site_profile(homepage: dict, service_files: dict, headers: dict, config: dict, target_url: str, paths: dict) -> dict:
    homepage_html = (paths["raw"] / "homepage.html").read_text(encoding="utf-8")
    stack = classify_stack(homepage_html, headers)
    site_type = config.get("site_type_hint")
    if not site_type:
        commerce_markers = homepage_html.lower()
        if re.search(r"(basket|cart|koszyk|product|sku|price|cena)", commerce_markers):
            site_type = "e-commerce"
        else:
            site_type = "marketing"
    url_count = service_files["sitemap"]["total_urls"]
    scale = "<1K" if url_count < 1000 else "1K-100K" if url_count <= 100000 else "100K+"
    profile = {
        "url": target_url,
        "site_type": site_type,
        "scale": scale,
        "stack": stack,
        "audience": config.get("audience") or "unknown",
        "business_goal": config.get("business_goal") or "unknown",
        "detected_locale": homepage["html_lang"],
        "sitemap_urls": url_count,
    }
    write_json(paths["data"] / "site-profile.json", profile)
    return profile


def write_collection_log(profile: dict, pages: dict, service_files: dict, target_url: str, paths: dict) -> None:
    origin = origin_from_url(target_url)
    log = {
        "target_url": target_url,
        "auto_detected": {
            "site_type": profile["site_type"],
            "scale": profile["scale"],
            "stack": profile["stack"],
            "competitors": [],
        },
        "collection_log": [
            {
                "id": "D1",
                "status": "complete",
                "method": "direct",
                "urls_fetched": [data["url"] for data in pages.values()],
                "confidence": "high",
                "notes": "Pages fetched directly using configured or discovered URLs.",
            },
            {
                "id": "D2",
                "status": "complete" if service_files["robots_status"] == 200 else "partial",
                "method": "direct",
                "urls_fetched": [f"{origin}/robots.txt", service_files["sitemap"]["url"], f"{origin}/llms.txt", f"{origin}/ai.txt"],
                "confidence": "high",
                "notes": "Service files fetched generically from origin and sitemap discovered via robots.txt when present.",
            },
            {
                "id": "D3",
                "status": "complete",
                "method": "direct",
                "urls_fetched": [target_url],
                "confidence": "high",
                "notes": "Headers collected with curl -I -L.",
            },
        ],
        "waf_blocked": False,
        "total_tool_calls": None,
        "data_gaps": [
            "D4 field CWV not collected by this script.",
            "D5-D12 require SERP/API/manual collection or the external signals script.",
        ],
    }
    write_json(paths["data"] / "collection-log.json", log)


def main() -> int:
    args = parse_args()
    config, paths, target_url, site_slug, audit_type = resolve_runtime(args)
    target_domain = domain_from_url(target_url)
    pages_to_fetch = discover_pages(config.get("pages", {}), target_url, target_domain)
    write_json(
        paths["audit_root"] / "config.resolved.json",
        {
            "site_slug": site_slug,
            "audit_type": audit_type,
            "target_url": target_url,
            "pages": pages_to_fetch,
        },
    )
    pages = {name: extract_page_data(name, url, paths, target_domain) for name, url in pages_to_fetch.items()}
    service_files = collect_service_files(target_url, paths)
    headers = collect_headers(target_url, paths)
    profile = site_profile(pages["homepage"], service_files, headers, config, target_url, paths)
    write_collection_log(profile, pages, service_files, target_url, paths)
    return 0


if __name__ == "__main__":
    sys.exit(main())
