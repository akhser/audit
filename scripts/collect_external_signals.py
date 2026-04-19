#!/usr/bin/env python3
import argparse
import html
import re
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path

from audit_core import (
    PageParser,
    default_base_dir,
    discover_brand_name,
    domain_from_url,
    ensure_audit_layout,
    fetch_url,
    load_config,
    load_json,
    normalize_space,
    parse_json_ld,
    same_host,
    slugify_site,
    text_only,
    write_json,
    UA,
)


STOPWORDS = {
    "this", "that", "with", "from", "have", "your", "more", "they", "their", "about", "into", "also",
    "jest", "oraz", "które", "który", "przez", "bardzo", "więcej", "także", "tylko", "strona", "produkt",
    "botanic", "shop", "page", "home",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generic external SEO signal collector.")
    parser.add_argument("--target-url", help="Target homepage URL.")
    parser.add_argument("--site-slug", help="Site folder slug, e.g. botanic.")
    parser.add_argument("--audit-type", default="seo", help="Audit type folder.")
    parser.add_argument("--base-dir", type=Path, default=default_base_dir(), help="Project root containing scripts/ and sites/.")
    parser.add_argument("--config", type=Path, help="Optional config path.")
    return parser.parse_args()


def resolve_runtime(args: argparse.Namespace) -> tuple[dict, dict, str, str]:
    seed = args.target_url or (load_config(args.config).get("target_url") if args.config else "")
    site_slug = args.site_slug or slugify_site(seed)
    config_path = args.config or args.base_dir / "sites" / site_slug / args.audit_type / "config.json"
    config = load_config(config_path)
    target_url = args.target_url or config.get("target_url")
    if not target_url:
        raise SystemExit("target URL is required via --target-url or config.json")
    site_slug = args.site_slug or config.get("site_slug") or slugify_site(target_url)
    paths = ensure_audit_layout(args.base_dir, site_slug, args.audit_type)
    return config, paths, target_url, site_slug


def ddg_search(query: str, limit: int = 10) -> list[dict]:
    url = "https://html.duckduckgo.com/html/?q=" + urllib.parse.quote(query)
    request = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(request, timeout=30) as response:
        body = response.read().decode("utf-8", "ignore")
    link_matches = list(re.finditer(r'<a[^>]*class="result__a"[^>]*href="([^"]+)"[^>]*>(.*?)</a>', body, re.S))
    snippet_matches = list(re.finditer(r'<a[^>]*class="result__snippet"[^>]*>(.*?)</a>', body, re.S))
    results = []
    for idx, match in enumerate(link_matches[:limit]):
        href = html.unescape(match.group(1))
        if "uddg=" in href:
            href = urllib.parse.parse_qs(urllib.parse.urlparse(href).query).get("uddg", [href])[0]
        title = normalize_space(re.sub(r"<[^>]+>", " ", match.group(2)))
        snippet = ""
        if idx < len(snippet_matches):
            snippet = normalize_space(re.sub(r"<[^>]+>", " ", snippet_matches[idx].group(1)))
        results.append({"title": title, "url": href, "snippet": snippet})
    return results


def classify_result_type(url: str) -> str:
    lowered = url.lower()
    if any(token in lowered for token in ("/blog/", "/article", "/guid", "/porad", "/news", "/case-study")):
        return "article"
    if any(token in lowered for token in ("/product", "/p/", "/item/", "/offer", "/produkt")):
        return "product"
    if any(token in lowered for token in ("/category", "/c/", "/shop", "/services", "/pricing", "/products")):
        return "category"
    return "homepage"


def infer_intent(query: str) -> str:
    lowered = query.lower()
    if any(token in lowered for token in ("price", "cost", "cena", "kup", "buy", "3x6", "near me", "stalowa", "metalowe")):
        return "transactional"
    if any(token in lowered for token in ("best", "review", "vs", "compare", "najleps", "opinie")):
        return "commercial"
    if any(token in lowered for token in ("what is", "co to", "how", "jak", "guide", "poradnik", "problem")):
        return "informational"
    return "commercial"


def load_page_data(paths: dict, name: str) -> dict | None:
    path = paths["data"] / f"d1_{name}.json"
    return load_json(path) if path.exists() else None


def derive_target_queries(config: dict, paths: dict) -> list[str]:
    if config.get("target_queries"):
        return config["target_queries"][:7]
    candidates = []
    for page_name in ("category", "detail", "homepage", "blog_detail"):
        page = load_page_data(paths, page_name)
        if not page:
            continue
        title = page.get("title", {}).get("text")
        if title:
            title = re.split(r"\s[\-|–—]\s", title)[0]
            candidates.append(normalize_space(title))
        for h1 in page.get("h1", []):
            text = h1.get("text", "")
            if text:
                candidates.append(normalize_space(text))
    unique = []
    seen = set()
    for item in candidates:
        key = item.lower()
        if key and key not in seen:
            seen.add(key)
            unique.append(item)
    return unique[:5]


def infer_competitors(serp_queries: list[dict], target_domain: str, configured: list[str]) -> list[str]:
    if configured:
        return configured[:3]
    seen = []
    blocked = {"allegro.pl", "amazon.com", "google.com", "youtube.com", "facebook.com"}
    for row in serp_queries:
        for result in row["results"]:
            domain = domain_from_url(result["url"])
            if not domain or domain == target_domain or domain in blocked:
                continue
            if domain not in seen:
                seen.append(domain)
    return [f"https://{domain}/" for domain in seen[:3]]


def page_snapshot(url: str, target_domain: str) -> dict:
    fetched = fetch_url(url)
    parser = PageParser(fetched["final_url"])
    parser.feed(fetched["body"])
    visible = text_only(fetched["body"])
    words = len([token for token in re.split(r"\W+", visible) if token])
    return {
        "url": fetched["final_url"],
        "status": fetched["status"],
        "title": parser.title,
        "meta_description": parser.meta.get("description"),
        "h1": parser.headings["h1"][:3],
        "json_ld_types": [item["type"] for item in parse_json_ld(parser.json_ld_blocks)],
        "visible_text_word_count": words,
        "internal_links_count": sum(1 for item in parser.links if same_host(item.href, target_domain)),
        "total_images": parser.images_total,
        "images_without_alt": parser.images_without_alt,
        "total_js_references": len(parser.script_srcs),
    }


def collect_serp_data(target_domain: str, brand_name: str, target_queries: list[str], paths: dict) -> dict:
    serp = {
        "site_query": ddg_search(f"site:{target_domain}", limit=20),
        "brand_query": ddg_search(f"{brand_name} {target_domain}", limit=10),
        "queries": [],
        "query_source": "config" if target_queries else "derived",
    }
    for query in target_queries:
        results = ddg_search(query, limit=10)
        site_matches = ddg_search(f"{query} site:{target_domain}", limit=10)
        top3 = []
        our_position = None
        for idx, result in enumerate(results, start=1):
            if same_host(result["url"], target_domain) and our_position is None:
                our_position = idx
            if idx <= 3:
                top3.append({"url": result["url"], "type": classify_result_type(result["url"]), "why_ranks": result["title"]})
        serp["queries"].append(
            {
                "query": query,
                "intent": infer_intent(query),
                "serp_features": [],
                "zero_click": None,
                "ai_overview_present": None,
                "ai_overview_cites_us": None,
                "our_position": our_position,
                "top_3": top3,
                "site_matches": site_matches,
                "results": results,
                "paa_questions": [],
                "related_searches": [],
                "confidence": "medium",
                "source": "DuckDuckGo HTML SERP proxy, not Google SERP",
            }
        )
    write_json(paths["data"] / "d5_serp_analysis.json", serp)
    return serp


def collect_entities(brand_results: list[dict], brand_name: str, target_domain: str, paths: dict) -> dict:
    brand_urls = [item["url"] for item in brand_results]
    composition = []
    for url in brand_urls[:10]:
        domain = domain_from_url(url)
        if domain == target_domain:
            composition.append("official_site")
        elif any(social in domain for social in ("facebook.com", "youtube.com", "linkedin.com", "instagram.com", "tiktok.com")):
            composition.append("social_profiles")
        elif any(review in domain for review in ("trustpilot", "g2.com", "ceneo", "opineo")):
            composition.append("reviews")
        elif any(knowledge in domain for knowledge in ("wikidata.org", "wikipedia.org", "crunchbase.com")):
            composition.append("knowledge_source")
        else:
            composition.append(domain)
    data = {
        "brand": {
            "name": brand_name,
            "knowledge_panel": False,
            "wikidata_entry": None,
            "wikipedia_page": any("wikipedia.org" in url for url in brand_urls),
            "brand_serp_composition": composition,
            "brand_serp_negative_results": [url for url in brand_urls[:10] if not same_host(url, target_domain)],
            "entity_disambiguation_needed": any(not same_host(url, target_domain) for url in brand_urls[:5]),
            "entity_confidence_level": "low" if any(not same_host(url, target_domain) for url in brand_urls[:5]) else "medium",
            "confidence_note": "Entity confidence is based on accessible brand SERP composition, not on proprietary Knowledge Graph data.",
        },
        "authors": [],
    }
    write_json(paths["data"] / "d6_entity_knowledge_graph.json", data)
    return data


def extract_top_entities(paths: dict) -> list[dict]:
    counter = Counter()
    positions = {}
    for page_name in ("homepage", "category", "detail", "blog_detail"):
        page = load_page_data(paths, page_name)
        if not page:
            continue
        candidates = []
        title = page.get("title", {}).get("text", "")
        if title:
            candidates.extend([(token.lower(), "title") for token in re.findall(r"[A-Za-zÀ-ÿ0-9żźćńółęąśŻŹĆĄŚĘŁÓŃ-]{4,}", title)])
        for section_name in ("h1",):
            for entry in page.get(section_name, []):
                text = entry.get("text", "") if isinstance(entry, dict) else entry
                candidates.extend([(token.lower(), section_name) for token in re.findall(r"[A-Za-zÀ-ÿ0-9żźćńółęąśŻŹĆĄŚĘŁÓŃ-]{4,}", text)])
        for level in ("h2", "h3"):
            for text in page.get("headings", {}).get(level, []):
                candidates.extend([(token.lower(), level) for token in re.findall(r"[A-Za-zÀ-ÿ0-9żźćńółęąśŻŹĆĄŚĘŁÓŃ-]{4,}", text)])
        for token, position in candidates:
            if token in STOPWORDS:
                continue
            counter[token] += 1
            positions.setdefault(token, set()).add(position)
    top = []
    for token, frequency in counter.most_common(20):
        top.append({"text": token, "frequency": frequency, "positions": sorted(positions[token])})
    return top


def collect_nlp_proxy(paths: dict) -> dict:
    top_entities = extract_top_entities(paths)
    data = {
        "our_page": {
            "url": (load_page_data(paths, "homepage") or {}).get("url"),
            "top_entities": top_entities,
            "salience_proxy": "manual_extraction",
            "confidence_note": "Salience is a directional proxy from visible on-page language, not a Google-internal score.",
        },
        "competitor_entities": [],
        "entity_gaps": [],
        "paa_coverage": {"covered": 0, "total": 0, "percent": None},
    }
    write_json(paths["data"] / "d7_nlp_entity_salience.json", data)
    return data


def collect_ai_citation_check(target_queries: list[str], paths: dict) -> dict:
    homepage = load_page_data(paths, "homepage") or {}
    data = {
        "queries_checked": target_queries,
        "ai_overview_presence": "unknown_without_google_serp",
        "perplexity_presence": "not_verified",
        "directional_assessment": {
            "answer_first_structure": bool(homepage.get("headings", {}).get("h2")),
            "unique_data": False,
            "self_contained_paragraphs": True,
            "citation_readiness": "medium-low",
        },
        "confidence": "low",
        "notes": "Direct AI overview verification requires Google or answer-engine surfaces; this file stores directional readiness only.",
    }
    write_json(paths["data"] / "d8_ai_citation_check.json", data)
    return data


def collect_competitors(target_domain: str, competitors: list[str], paths: dict) -> dict:
    data = {"competitors": [page_snapshot(url, domain_from_url(url)) for url in competitors]}
    write_json(paths["data"] / "d9_competitors.json", data)
    return data


def collect_backlinks(target_domain: str, paths: dict) -> dict:
    mentions = ddg_search(f'"{target_domain}" -site:{target_domain}', limit=20)
    reviews = ddg_search(f'"{target_domain}" opinie OR recenzja OR review -site:{target_domain}', limit=20)
    quality_mentions = [
        result
        for result in (mentions + reviews)
        if any(domain in result["url"] for domain in ("ceneo.pl", "facebook.com", "youtube.com", "aleo.com", "pkt.pl", "trustpilot.com"))
    ]
    data = {
        "method": "indirect — no paid tool access",
        "confidence": "low",
        "brand_mentions_found": len(mentions),
        "quality_mentions": quality_mentions[:15],
        "competitor_link_data": [],
        "anchor_text_visible": [target_domain, target_domain.split(".")[0]],
        "recommendation": "Full backlink audit requires Ahrefs/Semrush/Majestic.",
    }
    write_json(paths["data"] / "d11_backlink_profile.json", data)
    return data


def collect_channel_mix(paths: dict) -> dict:
    homepage_html_path = paths["raw"] / "homepage.html"
    homepage_html = homepage_html_path.read_text(encoding="utf-8") if homepage_html_path.exists() else ""
    paid_indicators = []
    signatures = {
        "ga4_or_gtm": r"googletagmanager|google-analytics|gtag\(",
        "meta_pixel": r"facebook\.net|fbq\(",
        "google_ads_tag": r"googlesyndication|doubleclick|gtm.load",
        "google_remarketing_config": r"remarketing",
        "tiktok_pixel": r"tiktok",
        "yandex_metrica": r"mc\.yandex",
    }
    for label, pattern in signatures.items():
        if re.search(pattern, homepage_html, flags=re.I):
            paid_indicators.append(label)
    data = {
        "paid_indicators_detected": paid_indicators,
        "estimated_traffic_mix": {
            "organic": "medium" if paid_indicators else "unknown",
            "paid": "medium" if paid_indicators else "unknown",
            "direct": "unknown",
        },
        "channel_mix_note": "Directional only without analytics access.",
        "similarweb_data": ddg_search(f'"{domain_from_url((load_page_data(paths, "homepage") or {}).get("url", ""))}" similarweb', limit=3),
    }
    write_json(paths["data"] / "d12_channel_mix.json", data)
    return data


def main() -> int:
    args = parse_args()
    config, paths, target_url, _site_slug = resolve_runtime(args)
    target_domain = domain_from_url(target_url)
    homepage = load_page_data(paths, "homepage")
    if not homepage:
        raise SystemExit("Run collect_site_audit.py first so D1 data exists.")
    brand_name = config.get("brand_name") or discover_brand_name(homepage)
    target_queries = derive_target_queries(config, paths)
    serp = collect_serp_data(target_domain, brand_name, target_queries, paths)
    collect_entities(serp["brand_query"], brand_name, target_domain, paths)
    collect_nlp_proxy(paths)
    collect_ai_citation_check(target_queries, paths)
    competitors = infer_competitors(serp["queries"], target_domain, config.get("competitors", []))
    collect_competitors(target_domain, competitors, paths)
    collect_backlinks(target_domain, paths)
    collect_channel_mix(paths)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
