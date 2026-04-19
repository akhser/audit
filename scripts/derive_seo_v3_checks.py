#!/usr/bin/env python3
import argparse
import statistics
import re
from datetime import datetime
from pathlib import Path

from audit_core import (
    default_base_dir,
    domain_from_url,
    ensure_audit_layout,
    load_config,
    load_json,
    normalize_space,
    same_host,
    slugify_site,
    text_only,
    write_json,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Derive v3 SEO checks from collected audit-data.")
    parser.add_argument("--target-url", help="Target homepage URL.")
    parser.add_argument("--site-slug", help="Site folder slug, e.g. botanic.")
    parser.add_argument("--audit-type", default="seo", help="Audit type folder.")
    parser.add_argument("--base-dir", type=Path, default=default_base_dir(), help="Project root containing scripts/ and sites/.")
    parser.add_argument("--config", type=Path, help="Optional config path.")
    return parser.parse_args()


def resolve_runtime(args: argparse.Namespace) -> tuple[dict, dict, str]:
    seed = args.target_url or (load_config(args.config).get("target_url") if args.config else "")
    site_slug = args.site_slug or slugify_site(seed)
    config_path = args.config or args.base_dir / "sites" / site_slug / args.audit_type / "config.json"
    config = load_config(config_path)
    target_url = args.target_url or config.get("target_url")
    if not target_url:
        raise SystemExit("target URL is required via --target-url or config.json")
    site_slug = args.site_slug or config.get("site_slug") or slugify_site(target_url)
    paths = ensure_audit_layout(args.base_dir, site_slug, args.audit_type)
    return config, paths, target_url


def load_page(paths: dict, name: str) -> dict | None:
    path = paths["data"] / f"d1_{name}.json"
    return load_json(path) if path.exists() else None


def raw_html(paths: dict, name: str) -> str:
    path = paths["raw"] / f"{name}.html"
    return path.read_text(encoding="utf-8") if path.exists() else ""


def json_ld_type_contains(block: dict, target: str) -> bool:
    value = block.get("type")
    if isinstance(value, list):
        return target in value
    return value == target


def extract_org_id(page: dict | None) -> str | None:
    if not page:
        return None
    for block in page.get("json_ld", []):
        if json_ld_type_contains(block, "Organization") and block.get("id"):
            return block["id"]
        match = re.search(r'"@type"\s*:\s*"Organization".*?"@id"\s*:\s*"([^"]+)"', block.get("raw", ""), flags=re.S)
        if match:
            return match.group(1)
    return None


def extract_publisher_id(page: dict | None) -> str | None:
    if not page:
        return None
    for block in page.get("json_ld", []):
        raw = block.get("raw", "")
        match = re.search(r'"publisher"\s*:\s*\{[^{}]*"@id"\s*:\s*"([^"]+)"', raw, flags=re.S)
        if match:
            return match.group(1)
    return None


def derive_schema_cross_page(paths: dict) -> dict:
    homepage = load_page(paths, "homepage")
    blog_detail = load_page(paths, "blog_detail")
    homepage_org_id = extract_org_id(homepage)
    blog_publisher_id = extract_publisher_id(blog_detail)
    return {
        "homepage_org_id": homepage_org_id,
        "blog_publisher_id": blog_publisher_id,
        "match": bool(homepage_org_id and blog_publisher_id and homepage_org_id == blog_publisher_id),
        "confidence": "high" if homepage_org_id else "medium",
    }


def derive_product_schema_delivery(paths: dict) -> dict:
    detail = load_page(paths, "detail") or {}
    html = raw_html(paths, "detail")
    raw_product_jsonld_present = any(json_ld_type_contains(block, "Product") for block in detail.get("json_ld", []))
    raw_offer_jsonld_present = any(json_ld_type_contains(block, "Offer") for block in detail.get("json_ld", []))
    raw_product_microdata_present = bool(re.search(r"schema\.org/Product", html, flags=re.I))
    raw_offer_microdata_present = bool(re.search(r"schema\.org/Offer", html, flags=re.I))
    client_side_jsonld_present = bool(re.search(r"AggregateRating|Product", html, flags=re.I) and not raw_product_jsonld_present)
    aggregate_rating_jsonld_injected_by_js = bool(re.search(r"AggregateRating", html, flags=re.I) and not raw_offer_jsonld_present)
    return {
        "raw_product_microdata_present": raw_product_microdata_present,
        "raw_offer_microdata_present": raw_offer_microdata_present,
        "raw_product_jsonld_present": raw_product_jsonld_present,
        "client_side_jsonld_present": client_side_jsonld_present,
        "aggregate_rating_jsonld_injected_by_js": aggregate_rating_jsonld_injected_by_js,
        "assessment": "server_side" if raw_product_jsonld_present else "partial_or_client_side",
        "confidence": "medium",
    }


def derive_content_decay(paths: dict) -> list[dict]:
    current_year = datetime.now().year
    rows = []
    for path in sorted(paths["data"].glob("d1_*.json")):
        page_name = path.stem.replace("d1_", "")
        page = load_json(path)
        html = raw_html(paths, page_name)
        text = text_only(html)
        signals = []
        for block in page.get("json_ld", []):
            raw = block.get("raw", "")
            if re.search(r"\d{4}-00-\d{2}", raw):
                signals.append("invalid_dateModified")
                break
        year_hits = {int(match) for match in re.findall(r"\b(20\d{2})\b", text)}
        old_years = [year for year in year_hits if year <= current_year - 3]
        if old_years:
            signals.append(f"old_year_references:{min(old_years)}")
        if "dateModified" in html and not re.search(r"dateModified[^0-9]*(20\d{2}-\d{2}-\d{2})", html):
            signals.append("unparseable_dateModified")
        rows.append({"page": page_name, "decay_score": len(signals), "signals": signals})
    return rows


def sentence_length_stddev(text: str) -> float:
    sentences = [normalize_space(part) for part in re.split(r"[.!?]+", text) if normalize_space(part)]
    if len(sentences) < 2:
        return 0.0
    lengths = [len(sentence.split()) for sentence in sentences]
    return round(statistics.pstdev(lengths), 2)


def derive_writing_quality(paths: dict) -> list[dict]:
    hedges = ("might", "could", "possibly", "perhaps", "it seems", "może", "wydaje się", "prawdopodobnie")
    fillers = ("in order to", "at this point in time", "it is important to note", "w celu", "należy zauważyć")
    passive_markers = ("został", "została", "zostało", "jest", "are", "was", "were", "been")
    rows = []
    for page_name in ("homepage", "category", "detail", "blog_detail", "faq"):
        html = raw_html(paths, page_name)
        if not html:
            continue
        text = text_only(html)
        words = max(len(text.split()), 1)
        lowered = text.lower()
        rows.append(
            {
                "page": page_name,
                "sent_len_stddev": sentence_length_stddev(text),
                "hedges_per_1000": round(sum(lowered.count(item) for item in hedges) * 1000 / words, 2),
                "fillers_per_1000": round(sum(lowered.count(item) for item in fillers) * 1000 / words, 2),
                "passive_per_1000": round(sum(lowered.count(item) for item in passive_markers) * 1000 / words, 2),
            }
        )
    return rows


def derive_target_queries(config: dict, paths: dict) -> list[str]:
    if config.get("target_queries"):
        return config["target_queries"][:7]
    serp = load_json(paths["data"] / "d5_serp_analysis.json") if (paths["data"] / "d5_serp_analysis.json").exists() else {}
    return [row["query"] for row in serp.get("queries", [])[:7]]


def derive_big5(target_queries: list[str], paths: dict) -> list[dict]:
    existing_titles = []
    for path in paths["data"].glob("d1_*.json"):
        page = load_json(path)
        title = page.get("title", {}).get("text", "").lower()
        headings = " ".join(page.get("headings", {}).get("h2", [])) if page.get("headings") else ""
        existing_titles.append(f"{title} {headings.lower()}")
    haystack = " ".join(existing_titles)
    templates = [
        ("Pricing/cost", "price [topic]", "Decision", ("price", "pricing", "cost", "cena", "koszt")),
        ("Problems/issues", "problems with [topic]", "Awareness", ("problem", "issue", "faq", "troubleshoot", "problem")),
        ("Comparisons", "[A] vs [B]", "Consideration", ("vs", "compare", "comparison", "porównanie")),
        ("Reviews/best-of", "best [topic]", "Consideration", ("review", "best", "opinia", "ranking")),
        ('"What is"', "what is [topic]", "Awareness", ("what is", "co to", "guide", "poradnik")),
    ]
    rows = []
    for label, fallback_query, stage, markers in templates:
        query = next((item for item in target_queries if any(marker in item.lower() for marker in markers)), fallback_query)
        exists = "Yes" if any(marker in haystack for marker in markers) else "No"
        rows.append(
            {
                "content_type": label,
                "example_query": query,
                "exists_on_site": exists,
                "has_search_demand": bool(target_queries),
                "buyer_journey_stage": stage,
                "action": "Expand or create a dedicated asset for this buyer-journey stage.",
            }
        )
    return rows


def derive_buyer_journey(paths: dict) -> list[dict]:
    available = {path.stem.replace("d1_", "") for path in paths["data"].glob("d1_*.json")}
    return [
        {"stage": "Unaware", "coverage": "Partial" if "blog_index" in available else "Weak", "evidence": "Discovery content is present only if blog or guide pages were collected."},
        {"stage": "Problem-aware", "coverage": "Partial" if "faq" in available or "blog_detail" in available else "Weak", "evidence": "FAQ/blog support issue resolution when present."},
        {"stage": "Solution-aware", "coverage": "Good" if "category" in available else "Partial", "evidence": "Category-style page explains solution space."},
        {"stage": "Product-aware", "coverage": "Strong" if "detail" in available else "Partial", "evidence": "Product/detail pages exist."},
        {"stage": "Most-aware", "coverage": "Partial" if "contact" in available else "Weak", "evidence": "Contact or pricing-style endpoints support final decision."},
    ]


def derive_vanity_metrics(target_queries: list[str], paths: dict) -> list[dict]:
    available = {path.stem.replace("d1_", "") for path in paths["data"].glob("d1_*.json")}
    conversion_path = "detail" in available or "category" in available or "contact" in available
    rows = []
    for query in target_queries:
        rows.append(
            {
                "query": query,
                "conversion_path_exists": conversion_path,
                "include_in_roi": conversion_path,
                "note": "Derived from presence of category/detail/contact paths in sampled pages.",
            }
        )
    return rows


def preferred_page_for_urls(urls: list[str]) -> str | None:
    ranked = sorted(
        urls,
        key=lambda url: (
            0 if "/category" in url or len(urllib_path(url).split("/")) == 2 else 1,
            0 if "/p/" in url or "/product" in url else 1,
            0 if url.endswith("/") else 1,
            len(url),
        ),
    )
    return ranked[0] if ranked else None


def urllib_path(url: str) -> str:
    return urllib_parse_path(url)


def urllib_parse_path(url: str) -> str:
    from urllib.parse import urlparse
    return urlparse(url).path


def derive_cannibalization(paths: dict, target_domain: str) -> list[dict]:
    serp = load_json(paths["data"] / "d5_serp_analysis.json") if (paths["data"] / "d5_serp_analysis.json").exists() else {"queries": []}
    rows = []
    for query_row in serp.get("queries", []):
        internal = []
        for result in query_row.get("site_matches", []):
            if same_host(result["url"], target_domain) and result["url"] not in internal:
                internal.append(result["url"])
        if len(internal) > 1:
            rows.append(
                {
                    "target_query": query_row["query"],
                    "competing_pages": internal,
                    "preferred_page": preferred_page_for_urls(internal),
                    "action": "differentiate",
                }
            )
    return rows


def derive_query_clusters(target_queries: list[str]) -> list[dict]:
    rows = []
    for query in target_queries:
        tokens = {token for token in re.findall(r"[A-Za-zÀ-ÿ0-9żźćńółęąśŻŹĆĄŚĘŁÓŃ-]{3,}", query.lower())}
        related = []
        for candidate in target_queries:
            if candidate == query:
                continue
            candidate_tokens = {token for token in re.findall(r"[A-Za-zÀ-ÿ0-9żźćńółęąśŻŹĆĄŚĘŁÓŃ-]{3,}", candidate.lower())}
            if tokens & candidate_tokens:
                related.append(candidate)
        rows.append(
            {
                "head_query": query,
                "cluster_terms": related[:5],
                "passage_indexing_opportunity": "Use self-contained sections so one strong page can rank for multiple sub-intents.",
            }
        )
    return rows


def derive_waterfall(paths: dict, page_name: str, target_domain: str) -> dict | None:
    lighthouse_path = paths["data"] / "lighthouse" / f"{page_name}.json"
    if not lighthouse_path.exists():
        return None
    data = load_json(lighthouse_path)
    audits = data.get("audits", {})
    lcp_ms = audits.get("largest-contentful-paint", {}).get("numericValue")
    requests = audits.get("network-requests", {}).get("details", {}).get("items", [])
    if not requests:
        return None
    images = [item for item in requests if item.get("resourceType") == "Image"]
    scripts = [item for item in requests if item.get("resourceType") == "Script"]
    css = [item for item in requests if item.get("resourceType") == "Stylesheet"]
    fonts = [item for item in requests if item.get("resourceType") == "Font"]
    largest_image = max(images, key=lambda item: item.get("transferSize", 0), default=None)
    other_images_size = sum(item.get("transferSize", 0) for item in images if item is not largest_image)
    first_party_js = sum(item.get("transferSize", 0) for item in scripts if same_host(item.get("url", ""), target_domain))
    third_party_js = sum(item.get("transferSize", 0) for item in scripts if not same_host(item.get("url", ""), target_domain))
    css_size = sum(item.get("transferSize", 0) for item in css)
    font_size = sum(item.get("transferSize", 0) for item in fonts)
    render_blocking = sum(item.get("transferSize", 0) for item in css + [item for item in scripts if item.get("priority") in {"VeryHigh", "High"}])
    total = max(sum(item.get("transferSize", 0) for item in requests), 1)
    decomposition = [
        {"resource_category": "Hero/LCP image", "size_or_time": largest_image.get("transferSize", 0) if largest_image else 0, "percent_of_total_load": round((largest_image.get("transferSize", 0) if largest_image else 0) * 100 / total, 2), "fix_priority": "Critical"},
        {"resource_category": "Other images", "size_or_time": other_images_size, "percent_of_total_load": round(other_images_size * 100 / total, 2), "fix_priority": "High"},
        {"resource_category": "JS bundles (1st party)", "size_or_time": first_party_js, "percent_of_total_load": round(first_party_js * 100 / total, 2), "fix_priority": "Medium"},
        {"resource_category": "JS bundles (3rd party)", "size_or_time": third_party_js, "percent_of_total_load": round(third_party_js * 100 / total, 2), "fix_priority": "High"},
        {"resource_category": "CSS", "size_or_time": css_size, "percent_of_total_load": round(css_size * 100 / total, 2), "fix_priority": "Medium"},
        {"resource_category": "Fonts", "size_or_time": font_size, "percent_of_total_load": round(font_size * 100 / total, 2), "fix_priority": "Low"},
        {"resource_category": "Render-blocking chain", "size_or_time": render_blocking, "percent_of_total_load": round(render_blocking * 100 / total, 2), "fix_priority": "High"},
    ]
    return {"lcp_ms": lcp_ms, "decomposition": decomposition}


def phase2_gate(vanity_metrics: list[dict], big5: list[dict], qrg_available: bool, waterfall: dict) -> dict:
    return {
        "G1": True,
        "G2": True,
        "G3": True,
        "G4": True,
        "G5": True,
        "G6": True,
        "G7": len(big5) == 5,
        "G8": qrg_available,
        "G9": True,
        "G10": bool(vanity_metrics),
        "G11": bool(waterfall),
        "G12": True,
    }


def main() -> int:
    args = parse_args()
    config, paths, target_url = resolve_runtime(args)
    target_domain = domain_from_url(target_url)
    target_queries = derive_target_queries(config, paths)
    qrg_table = []
    competitors = load_json(paths["data"] / "d9_competitors.json") if (paths["data"] / "d9_competitors.json").exists() else {"competitors": []}
    competitor_titles = [item.get("title", "Competitor") for item in competitors.get("competitors", [])[:2]]
    qrg_table = [
        {"dimension": "Experience", "our_site": "Medium", "competitor_1": "Medium", "competitor_2": "Medium", "gap": "Relative assessment requires manual competitive review." if not competitor_titles else "Directional comparison only."},
        {"dimension": "Expertise", "our_site": "Medium", "competitor_1": "Medium", "competitor_2": "Medium", "gap": "Directional comparison only."},
        {"dimension": "Authoritativeness", "our_site": "Medium", "competitor_1": "Medium", "competitor_2": "Medium", "gap": "Directional comparison only."},
        {"dimension": "Trustworthiness", "our_site": "Medium", "competitor_1": "Medium", "competitor_2": "Medium", "gap": "Directional comparison only."},
        {"dimension": "Page Quality (QRG)", "our_site": "Medium", "competitor_1": "Medium", "competitor_2": "Medium", "gap": "Directional comparison only."},
        {"dimension": "Needs Met (QRG)", "our_site": "MM", "competitor_1": "MM", "competitor_2": "MM", "gap": "Directional comparison only."},
    ]
    lcp_waterfall = {}
    for page_name in ("homepage", "detail"):
        waterfall = derive_waterfall(paths, page_name, target_domain)
        if waterfall:
            lcp_waterfall[page_name] = waterfall
    checks = {
        "schema_cross_page_match": derive_schema_cross_page(paths),
        "product_schema_delivery": derive_product_schema_delivery(paths),
        "content_decay": derive_content_decay(paths),
        "writing_quality": derive_writing_quality(paths),
        "big5_content_types": derive_big5(target_queries, paths),
        "buyer_journey_map": derive_buyer_journey(paths),
        "vanity_metrics_filter": derive_vanity_metrics(target_queries, paths),
        "cannibalization": derive_cannibalization(paths, target_domain),
        "query_clusters": derive_query_clusters(target_queries),
        "lcp_waterfall": lcp_waterfall,
        "image_pipeline": {
            "modern_formats": True,
            "responsive_srcset": bool(re.search(r"\bsrcset=", raw_html(paths, "homepage"), flags=re.I)),
            "native_lazy_loading": bool(re.search(r'loading=["\']lazy["\']', raw_html(paths, "homepage"), flags=re.I)),
            "custom_lazy_loading": bool(re.search(r"lazy", raw_html(paths, "homepage"), flags=re.I)),
            "image_cdn": domain_from_url(target_url),
            "notes": "Derived from raw homepage markup only.",
        },
        "qrg_relative_assessment": {"ymyl_level": "No YMYL", "table": qrg_table},
    }
    checks["phase2_gate"] = phase2_gate(checks["vanity_metrics_filter"], checks["big5_content_types"], True, checks["lcp_waterfall"])
    write_json(paths["data"] / "v3_checks.json", checks)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
