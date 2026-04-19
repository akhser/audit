#!/usr/bin/env python3
import argparse
import json
from datetime import date
from pathlib import Path

from audit_core import default_base_dir, ensure_audit_layout, load_config, load_json, slugify_site, write_json
from review_gate import run_review_cycle


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Render a compact SEO report from collected audit-data.")
    parser.add_argument("--target-url", help="Target homepage URL.")
    parser.add_argument("--site-slug", help="Site folder slug, e.g. google.")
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


def safe_load(path: Path, fallback):
    return load_json(path) if path.exists() else fallback


def page_names(paths: dict) -> list[str]:
    return sorted(path.stem.replace("d1_", "") for path in paths["data"].glob("d1_*.json"))


def sync_d4_from_performance(base_dir: Path, site_slug: str, paths: dict) -> list[dict]:
    perf_summary_path = base_dir / "sites" / site_slug / "performance" / "audit-data" / "summary.json"
    if not perf_summary_path.exists():
        return []
    perf_summary = load_json(perf_summary_path)
    d4_rows = []
    for row in perf_summary:
        mobile = row.get("mobile") or {}
        d4_rows.append(
            {
                "url": row.get("url"),
                "method": "lighthouse_local_estimate",
                "field_data": {
                    "lcp_ms": None,
                    "lcp_rating": None,
                    "inp_ms": None,
                    "inp_rating": None,
                    "cls": None,
                    "cls_rating": None,
                },
                "lab_data": {
                    "fcp_ms": mobile.get("fcp_ms"),
                    "lcp_ms": mobile.get("lcp_ms"),
                    "tbt_ms": mobile.get("tbt_ms"),
                    "cls": mobile.get("cls"),
                    "speed_index": mobile.get("speed_index"),
                },
                "lcp_element": None,
                "lcp_root_cause": "Derived from local Lighthouse summary",
                "total_js_bytes_gzip": mobile.get("total_js_bytes_gzip"),
                "total_image_bytes": mobile.get("total_image_bytes"),
                "total_css_bytes": mobile.get("total_css_bytes"),
                "total_page_weight_bytes": mobile.get("total_page_weight_bytes"),
                "ttfb_ms": mobile.get("ttfb_ms"),
                "render_blocking_resources": mobile.get("render_blocking_resources"),
                "js_execution_time_ms": mobile.get("js_execution_time_ms"),
                "mainthread_work_ms": mobile.get("mainthread_work_ms"),
                "confidence": "medium",
                "notes": "Imported from the local performance audit runner.",
            }
        )
    write_json(paths["data"] / "d4_performance.json", d4_rows)
    return d4_rows


def ensure_competitor_performance(paths: dict) -> list[dict]:
    out_path = paths["data"] / "d9_competitor_performance.json"
    if out_path.exists():
        return load_json(out_path)
    competitors = safe_load(paths["data"] / "d9_competitors.json", {}).get("competitors", [])
    rows = [
        {
            "url": row.get("url"),
            "status": "not_run",
            "runtime_error": "Competitor Lighthouse runs were not part of this compact render.",
            "score": None,
            "lcp_ms": None,
            "tbt_ms": None,
            "cls": None,
            "ttfb_ms": None,
            "js_execution_time_ms": None,
            "total_page_weight_bytes": None,
        }
        for row in competitors
    ]
    write_json(out_path, rows)
    return rows


def summarize_queries(serp: dict) -> list[dict]:
    rows = []
    for row in serp.get("queries", [])[:5]:
        rows.append(
            {
                "query": row["query"],
                "intent": row.get("intent"),
                "our_position": row.get("our_position"),
                "top_result": (row.get("top_3") or [{}])[0].get("url"),
                "notes": row.get("source"),
            }
        )
    return rows


def build_summary(config: dict, target_url: str, paths: dict, d4_rows: list[dict]) -> dict:
    profile = safe_load(paths["data"] / "site-profile.json", {})
    headers = safe_load(paths["data"] / "d3_headers.json", {})
    service_files = safe_load(paths["data"] / "d2_service_files.json", {})
    serp = safe_load(paths["data"] / "d5_serp_analysis.json", {"queries": []})
    checks = safe_load(paths["data"] / "v3_checks.json", {})
    pages = page_names(paths)

    findings = {"critical": [], "high": [], "medium": []}
    if d4_rows:
        slow_pages = [row["url"] for row in d4_rows if (row.get("lab_data") or {}).get("lcp_ms", 0) and (row["lab_data"]["lcp_ms"] or 0) > 4000]
        if slow_pages:
            findings["critical"].append(f"Sampled pages with poor lab LCP: {', '.join(slow_pages[:3])}.")
    if not headers.get("csp"):
        findings["high"].append("No enforced CSP header detected in the sampled response headers.")
    if service_files.get("llms_status") not in {200, None}:
        findings["medium"].append("No `llms.txt` detected on the target origin.")
    if not safe_load(paths["data"] / "d6_entity_knowledge_graph.json", {}).get("brand", {}).get("knowledge_panel"):
        findings["medium"].append("Brand entity confidence remains directional only.")
    if not findings["critical"] and not findings["high"] and not findings["medium"]:
        findings["medium"].append("No large SEO regressions were derived from the sampled surfaces.")

    summary = {
        "target_url": target_url,
        "generated_at": date.today().isoformat(),
        "audit_version": "compact-v3-render",
        "site_profile": {
            "site_type": profile.get("site_type") or config.get("site_type_hint"),
            "scale": profile.get("scale"),
            "stack": profile.get("stack"),
            "audience": profile.get("audience") or config.get("audience"),
            "business_goal": profile.get("business_goal") or config.get("business_goal"),
        },
        "business_context": {
            "brand_name": config.get("brand_name"),
            "sampled_pages": pages,
            "target_queries": summarize_queries(serp),
        },
        "verification_matrix": [
            {"id": "D1", "value": f"Collected page snapshots for: {', '.join(pages)}"},
            {"id": "D2", "value": f"robots.txt status {service_files.get('robots_status')}, sitemap URLs {service_files.get('sitemap', {}).get('total_urls')}"},
            {"id": "D3", "value": f"HSTS={headers.get('hsts')} CSP={headers.get('csp')} compression={headers.get('compression')}"},
            {"id": "D4", "value": f"Imported {len(d4_rows)} performance summaries"} if d4_rows else {"id": "D4", "value": "No performance summary imported"},
            {"id": "D5", "value": f"Collected {len(serp.get('queries', []))} SERP proxy rows"},
            {"id": "V3", "value": f"Phase-2 gate: {checks.get('phase2_gate')}"},
        ],
        "findings_by_severity": findings,
        "ratings": {
            "crawlability_indexation": 7 if service_files.get("robots_status") == 200 else 5,
            "semantic_entities": 6 if safe_load(paths["data"] / "d6_entity_knowledge_graph.json", {}).get("brand") else 4,
            "page_experience": 8 if not d4_rows else min(8, max(2, 10 - int(max((row.get('lab_data') or {}).get('lcp_ms', 0) for row in d4_rows) / 1000))),
        },
    }
    return summary


def build_roadmap(summary: dict, paths: dict) -> dict:
    quick_wins = []
    if summary["findings_by_severity"]["critical"]:
        quick_wins.append(
            {
                "priority": 1,
                "action": "Fix page-experience issues on the slowest sampled templates.",
                "implementation_steps": [
                    "Use the local performance audit bundle to identify oversized assets.",
                    "Retest after payload and main-thread reductions.",
                ],
            }
        )
    if summary["findings_by_severity"]["high"]:
        quick_wins.append(
            {
                "priority": len(quick_wins) + 1,
                "action": "Strengthen response-header hygiene and entity trust signals.",
                "implementation_steps": [
                    "Add or tighten CSP and adjacent security headers where feasible.",
                    "Expand entity corroboration and owned-profile consistency.",
                ],
            }
        )
    quick_wins.append(
        {
            "priority": len(quick_wins) + 1,
            "action": "Convert sampled keyword opportunities into page-specific improvements.",
            "implementation_steps": [
                "Map each tracked query to one preferred landing page.",
                "Remove overlap where multiple sampled pages compete for the same intent.",
            ],
        }
    )
    roadmap = {
        "target_url": summary["target_url"],
        "generated_at": summary["generated_at"],
        "quick_wins_top_10": quick_wins,
        "sprint_roadmap": {
            "sprint_1": {"focus": "Fix core technical hygiene and performance blockers."},
            "sprint_2": {"focus": "Refine intent mapping, metadata, and trust signals."},
            "ongoing": {"focus": "Monitor rankings, entity confidence, and regressions."},
        },
    }
    write_json(paths["strategy"] / "roadmap.json", roadmap)
    return roadmap


def write_report(summary: dict, roadmap: dict, target_url: str, paths: dict) -> None:
    service_files = safe_load(paths["data"] / "d2_service_files.json", {})
    headers = safe_load(paths["data"] / "d3_headers.json", {})
    serp = safe_load(paths["data"] / "d5_serp_analysis.json", {"queries": []})
    perf = safe_load(paths["data"] / "d4_performance.json", [])
    review_gap = safe_load(paths["data"] / "gap_register.json", {})
    pages = []
    for name in summary["business_context"].get("sampled_pages", []):
        page = safe_load(paths["data"] / f"d1_{name}.json", {})
        pages.append(
            {
                "name": name,
                "url": page.get("url"),
                "title": (page.get("title") or {}).get("text"),
                "meta_description": (page.get("meta_description") or {}).get("length"),
                "h1_count": len(page.get("h1", [])),
                "word_count": page.get("visible_text_word_count"),
                "content_in_raw_html": page.get("content_in_raw_html"),
            }
        )
    lines = [
        f"# SEO Audit Report v3: {target_url}",
        "",
        f"Date: {summary['generated_at']}",
        f"Target: {target_url}",
        f"Site type: {summary['site_profile'].get('site_type')}",
        f"Scale: {summary['site_profile'].get('scale')}",
        f"Stack: {summary['site_profile'].get('stack')}",
        "",
        "## Data Collection Log",
        "",
        "| Dataset | Status | Notes |",
        "|---|---|---|",
    ]
    for row in summary["verification_matrix"]:
        lines.append(f"| {row['id']} | Collected | {row['value']} |")
    lines.extend(
        [
            "",
            "## Executive Summary",
            "",
            "This document is evidence-first: it summarizes the observed page snapshots, service files, headers, search-surface proxies, and imported performance data collected for the target. Review-gate artifacts are kept separate from the main audit narrative.",
            "",
            "## Observed Page Samples",
            "",
            "| Page | URL | Title | Meta Desc Len | H1 Count | Visible Words | Raw HTML Content |",
            "|---|---|---|---:|---:|---:|---|",
        ]
    )
    for page in pages:
        lines.append(
            f"| {page['name']} | {page['url']} | {(page['title'] or '')[:80]} | {page['meta_description'] or 0} | {page['h1_count'] or 0} | {page['word_count'] or 0} | {page['content_in_raw_html']} |"
        )
    lines.extend(
        [
            "",
            "## Service Files And Headers",
            "",
            f"- `robots.txt`: status `{service_files.get('robots_status')}`",
            f"- `sitemap.xml`: discovered URLs `{(service_files.get('sitemap') or {}).get('total_urls')}`",
            f"- `llms.txt`: status `{service_files.get('llms_status')}`",
            f"- `ai.txt`: status `{service_files.get('ai_status')}`",
            f"- HSTS observed: `{headers.get('hsts')}`",
            f"- CSP observed: `{headers.get('csp')}`",
            f"- Compression observed: `{headers.get('compression')}`",
            "",
            "## Search Evidence",
            "",
            "| Query | Intent | Our Position | Top Result | Notes |",
            "|---|---|---:|---|---|",
        ]
    )
    for row in summary["business_context"].get("target_queries", []):
        lines.append(f"| {row['query']} | {row.get('intent')} | {row.get('our_position')} | {row.get('top_result')} | {row.get('notes')} |")
    lines.extend(
        [
            "",
            "## Imported Performance Signals",
            "",
            "| URL | LCP | TBT | TTFB | JS Exec | Page Weight |",
            "|---|---:|---:|---:|---:|---:|",
        ]
    )
    for row in perf:
        lab = row.get("lab_data") or {}
        lines.append(
            f"| {row.get('url')} | {round(lab.get('lcp_ms') or 0)} ms | {round(lab.get('tbt_ms') or 0)} ms | {round(row.get('ttfb_ms') or 0)} ms | {round(row.get('js_execution_time_ms') or 0)} ms | {round(row.get('total_page_weight_bytes') or 0)} B |"
        )
    lines.extend(
        [
            "",
            "## Findings By Severity",
            "",
        ]
    )
    for severity in ("critical", "high", "medium"):
        lines.append(f"### {severity.title()}")
        for finding in summary["findings_by_severity"][severity]:
            lines.append(f"- {finding}")
        if not summary["findings_by_severity"][severity]:
            lines.append("- None.")
        lines.append("")
    lines.extend(
        [
            "## Quick Wins",
            "",
        ]
    )
    for item in roadmap["quick_wins_top_10"]:
        lines.append(f"{item['priority']}. {item['action']}")
    lines.extend(
        [
            "",
            "## Validation Gate",
            "",
            f"- Passed: `{review_gap.get('passed')}`",
            f"- Min expert score: `{(review_gap.get('aggregate') or {}).get('min_expert_score')}`",
            f"- Min book coverage: `{(review_gap.get('aggregate') or {}).get('min_book_coverage')}`",
            "- Detailed review artifacts: `audit-data/expert_review.json`, `audit-data/book_coverage.json`, `audit-data/gap_register.json`.",
        ]
    )
    (paths["report"] / "seo-audit-report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_severity(summary: dict, paths: dict) -> None:
    lines = [
        "# Severity Classification",
        "",
        "| Severity | Finding |",
        "|---|---|",
    ]
    for severity in ("critical", "high", "medium"):
        for finding in summary["findings_by_severity"][severity]:
            lines.append(f"| {severity.upper()} | {finding} |")
    (paths["findings"] / "severity_classification.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = parse_args()
    config, paths, target_url, site_slug = resolve_runtime(args)
    d4_rows = sync_d4_from_performance(args.base_dir, site_slug, paths)
    ensure_competitor_performance(paths)
    summary = build_summary(config, target_url, paths, d4_rows)
    write_json(paths["findings"] / "summary.json", summary)
    roadmap = build_roadmap(summary, paths)
    write_report(summary, roadmap, target_url, paths)
    write_severity(summary, paths)
    run_review_cycle(args.base_dir, site_slug, "seo")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
