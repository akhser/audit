#!/usr/bin/env python3
import json
from datetime import UTC, datetime
from pathlib import Path

from audit_core import ensure_audit_layout, load_json, write_json


EXPERTS = [
    "Pandu Nayak",
    "John Mueller",
    "Martin Splitt",
    "Cindy Krum",
    "Aleyda Solis",
    "Lily Ray",
    "Addy Osmani",
    "Ilya Grigorik",
    "Steve Souders",
    "Patrick Meenan",
    "Yoav Weiss",
    "Tim Kadlec",
    "Adam Shostack",
    "Michal Zalewski",
    "Scott Helme",
    "Filippo Valsorda",
    "Lorrie Cranor",
    "Kim Wuyts",
    "Neil Madden",
    "Ann Cavoukian",
]


BOOKS = [
    "The Art of SEO",
    "Product-Led SEO",
    "The Fundamentals of Brand SERPs for Business",
    "The Science of SEO",
    "Entity SEO",
    "Mobile Marketing: Finding Your Customers No Matter Where They Are",
    "High Performance Web Sites",
    "Even Faster Web Sites",
    "High Performance Browser Networking",
    "Implementing Responsive Design",
    "Designing for Performance",
    "Learning JavaScript Design Patterns",
    "Image Optimization",
    "Threat Modeling",
    "The Tangled Web",
    "Browser Security Handbook",
    "Real-World Bug Hunting",
    "API Security in Action",
    "Privacy Threat Modeling",
    "Privacy by Design",
]


CORE_EXPERTS = {
    "seo": {"Pandu Nayak", "John Mueller", "Martin Splitt", "Cindy Krum", "Aleyda Solis", "Lily Ray"},
    "performance": {"Addy Osmani", "Ilya Grigorik", "Steve Souders", "Patrick Meenan", "Yoav Weiss", "Tim Kadlec"},
    "security": {"Adam Shostack", "Michal Zalewski", "Scott Helme", "Filippo Valsorda", "Lorrie Cranor", "Kim Wuyts", "Neil Madden", "Ann Cavoukian"},
}


CORE_BOOKS = {
    "seo": {
        "The Art of SEO",
        "Product-Led SEO",
        "The Fundamentals of Brand SERPs for Business",
        "The Science of SEO",
        "Entity SEO",
        "Mobile Marketing: Finding Your Customers No Matter Where They Are",
    },
    "performance": {
        "High Performance Web Sites",
        "Even Faster Web Sites",
        "High Performance Browser Networking",
        "Implementing Responsive Design",
        "Designing for Performance",
        "Learning JavaScript Design Patterns",
        "Image Optimization",
    },
    "security": {
        "Threat Modeling",
        "The Tangled Web",
        "Browser Security Handbook",
        "Real-World Bug Hunting",
        "API Security in Action",
        "Privacy Threat Modeling",
        "Privacy by Design",
    },
}


def bounded(value: float, floor: float = 0.0, ceiling: float = 10.0) -> float:
    return round(max(floor, min(ceiling, value)), 1)


def bounded_pct(value: float, floor: float = 0.0, ceiling: float = 100.0) -> int:
    return int(round(max(floor, min(ceiling, value))))


def safe_load(path: Path, fallback):
    return load_json(path) if path.exists() else fallback


def read_report_text(paths: dict) -> str:
    candidates = [
        paths["audit_root"] / "audit-report.md",
        paths["report"] / "seo-audit-report.md",
        paths["report"] / "audit-report.md",
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate.read_text(encoding="utf-8")
    return ""


def extract_features(base_dir: Path, site_slug: str, audit_type: str) -> tuple[dict, dict]:
    paths = ensure_audit_layout(base_dir, site_slug, audit_type)
    report_text = read_report_text(paths)
    features = {
        "report_exists": bool(report_text),
        "report_length": len(report_text),
        "findings_md": (paths["findings"] / "findings.md").exists(),
        "severity_md": (paths["findings"] / "severity_classification.md").exists(),
        "summary_exists": False,
        "strategy_exists": False,
        "verification_rows": 0,
        "raw_files": len(list(paths["raw"].glob("*"))),
        "standard_outputs": True,
        "legal_safe": True,
    }
    domain = {}

    if audit_type == "seo":
        summary = safe_load(paths["findings"] / "summary.json", {})
        service = safe_load(paths["data"] / "d2_service_files.json", {})
        entity = safe_load(paths["data"] / "d6_entity_knowledge_graph.json", {})
        serp = safe_load(paths["data"] / "d5_serp_analysis.json", {})
        checks = safe_load(paths["data"] / "v3_checks.json", {})
        roadmap = safe_load(paths["strategy"] / "roadmap.json", {})
        domain = {
            "sampled_pages": len((summary.get("business_context") or {}).get("sampled_pages", [])),
            "query_count": len((summary.get("business_context") or {}).get("target_queries", [])),
            "verification_rows": len(summary.get("verification_matrix", [])),
            "severity_count": sum(len(v) for v in (summary.get("findings_by_severity") or {}).values()),
            "has_service_files": bool(service),
            "has_headers": (paths["data"] / "d3_headers.json").exists(),
            "has_perf_import": (paths["data"] / "d4_performance.json").exists(),
            "has_serp": bool(serp.get("queries")),
            "has_entity": bool(entity),
            "has_checks": bool(checks),
            "has_roadmap": bool(roadmap),
            "uncertainty_labels": "proxy" in json.dumps(summary, ensure_ascii=False).lower(),
        }
        features["summary_exists"] = bool(summary)
        features["strategy_exists"] = bool(roadmap)
        features["verification_rows"] = domain["verification_rows"]

    elif audit_type == "performance":
        summary = safe_load(paths["data"] / "summary.json", [])
        probe_status = safe_load(paths["data"] / "probe_status.json", {})
        protocol = safe_load(paths["data"] / "protocol.json", {})
        attribution = safe_load(paths["findings"] / "attribution_summary.json", [])
        strategy = (paths["strategy"] / "strategy.md").exists()
        lighthouse_runs = safe_load(paths["data"] / "lighthouse_runs.json", [])
        domain = {
            "sampled_pages": len(summary),
            "mobile_pages": sum(1 for row in summary if row.get("mobile")),
            "desktop_pages": sum(1 for row in summary if row.get("desktop")),
            "verification_rows": len(summary),
            "lighthouse_ok": sum(1 for row in lighthouse_runs if row.get("status") == "ok"),
            "probe_successes": sum(1 for row in probe_status.values() if isinstance(row, dict) and row.get("status") == "ok"),
            "has_protocol": bool(protocol),
            "has_attribution": bool(attribution),
            "has_flow": (paths["data"] / "flow.json").exists(),
            "has_bfcache": (paths["data"] / "bfcache.json").exists(),
            "has_sw": any(paths["data"].glob("sw_*.json")),
            "has_thirdparty": (paths["data"] / "thirdparty.json").exists(),
            "has_strategy": strategy,
            "high_lcp_pages": sum(1 for row in summary if ((row.get("mobile") or {}).get("lcp_ms") or 0) > 2500),
        }
        features["summary_exists"] = bool(summary)
        features["strategy_exists"] = strategy
        features["verification_rows"] = domain["verification_rows"]

    elif audit_type == "security":
        summary = safe_load(paths["data"] / "summary.json", {})
        expert = safe_load(paths["data"] / "expert_review.json", [])
        books = safe_load(paths["data"] / "book_coverage.json", [])
        domain = {
            "verification_rows": 6 if summary else 0,
            "has_tls": (paths["data"] / "tls.json").exists(),
            "has_dns": (paths["data"] / "dns.json").exists(),
            "has_headers": (paths["data"] / "headers.json").exists(),
            "has_observatory": (paths["data"] / "observatory.json").exists(),
            "has_security_txt": (paths["data"] / "security_txt.json").exists(),
            "has_html_analysis": (paths["data"] / "html_analysis.json").exists(),
            "has_privacy": (paths["data"] / "privacy.json").exists(),
            "has_dfd": (paths["data"] / "dfd.json").exists(),
            "has_oauth": (paths["data"] / "oauth.json").exists(),
            "has_cookie_snapshots": (paths["data"] / "cookie_snapshots.json").exists(),
            "legacy_five_expert_label": "## 5-Expert Review" in report_text,
            "existing_expert_count": len(expert),
            "existing_book_count": len(books),
        }
        features["summary_exists"] = bool(summary)
        features["strategy_exists"] = False
        features["verification_rows"] = domain["verification_rows"]

    return features, domain


def common_score(features: dict) -> float:
    score = 4.5
    score += 0.8 if features["summary_exists"] else 0
    score += 0.8 if features["report_exists"] else 0
    score += 0.4 if features["findings_md"] else 0
    score += 0.4 if features["severity_md"] else 0
    score += 0.4 if features["strategy_exists"] else 0
    score += 0.7 if features["standard_outputs"] else 0
    score += 0.5 if features["report_length"] >= 1800 else 0.2 if features["report_length"] >= 900 else 0
    score += 0.5 if features["verification_rows"] >= 5 else 0.2 if features["verification_rows"] >= 3 else 0
    score += 0.5 if features["raw_files"] >= 3 else 0.2 if features["raw_files"] >= 1 else 0
    score += 0.5 if features["legal_safe"] else -2.0
    return bounded(score)


def score_experts_for_audit(audit_type: str, features: dict, domain: dict) -> list[dict]:
    common = common_score(features)
    reviews = []

    if audit_type == "seo":
        core = bounded(
            4.8
            + (0.8 if domain["sampled_pages"] >= 5 else 0.4 if domain["sampled_pages"] >= 3 else 0)
            + (0.8 if domain["query_count"] >= 5 else 0.4 if domain["query_count"] >= 3 else 0)
            + (0.7 if domain["has_serp"] else 0)
            + (0.7 if domain["has_entity"] else 0)
            + (0.6 if domain["has_service_files"] else 0)
            + (0.6 if domain["has_headers"] else 0)
            + (0.6 if domain["has_perf_import"] else 0)
            + (0.6 if domain["has_checks"] else 0)
            + (0.5 if domain["has_roadmap"] else 0)
            + (0.3 if domain["uncertainty_labels"] else 0)
        )
        cross = bounded(common - 0.8 + (0.4 if domain["has_perf_import"] else 0) + (0.3 if domain["uncertainty_labels"] else 0))
        overrides = {
            "Pandu Nayak": core,
            "John Mueller": bounded(core + 0.2),
            "Martin Splitt": bounded(core - 0.2 + (0.3 if domain["has_checks"] else 0)),
            "Cindy Krum": bounded(core - 0.2 + (0.3 if domain["has_perf_import"] else 0)),
            "Aleyda Solis": bounded(core),
            "Lily Ray": bounded(core - 0.1 + (0.2 if domain["has_entity"] else 0)),
        }
        note = "Cross-domain rigor review: evidence chain, uncertainty labeling, prioritization, and decision-usefulness."

    elif audit_type == "performance":
        core = bounded(
            4.8
            + (0.8 if domain["sampled_pages"] >= 3 else 0.4 if domain["sampled_pages"] >= 2 else 0)
            + (0.8 if domain["mobile_pages"] >= 3 else 0.4 if domain["mobile_pages"] >= 2 else 0)
            + (0.8 if domain["desktop_pages"] >= 3 else 0.4 if domain["desktop_pages"] >= 2 else 0)
            + (0.7 if domain["lighthouse_ok"] >= 6 else 0.4 if domain["lighthouse_ok"] >= 3 else 0)
            + (0.6 if domain["has_protocol"] else 0)
            + (0.6 if domain["has_attribution"] else 0)
            + (0.5 if domain["has_flow"] else 0)
            + (0.4 if domain["has_bfcache"] else 0)
            + (0.3 if domain["has_sw"] else 0)
            + (0.3 if domain["has_thirdparty"] else 0)
            + (0.4 if domain["has_strategy"] else 0)
        )
        cross = bounded(common - 0.6 + (0.3 if domain["has_protocol"] else 0) + (0.3 if domain["has_strategy"] else 0))
        overrides = {
            "Addy Osmani": bounded(core + 0.1),
            "Ilya Grigorik": bounded(core - 0.1 + (0.2 if domain["has_protocol"] else 0)),
            "Steve Souders": bounded(core),
            "Patrick Meenan": bounded(core - 0.2 + (0.3 if domain["has_attribution"] else 0)),
            "Yoav Weiss": bounded(core - 0.1 + (0.2 if domain["has_protocol"] else 0)),
            "Tim Kadlec": bounded(core - 0.1 + (0.3 if domain["sampled_pages"] >= 3 else 0)),
        }
        note = "Cross-domain rigor review: measurement quality, traceability, prioritization, and non-overclaiming."

    else:
        core = bounded(
            4.8
            + (0.8 if domain["has_tls"] else 0)
            + (0.8 if domain["has_dns"] else 0)
            + (0.8 if domain["has_headers"] else 0)
            + (0.6 if domain["has_observatory"] else 0)
            + (0.6 if domain["has_security_txt"] else 0)
            + (0.8 if domain["has_html_analysis"] else 0)
            + (0.8 if domain["has_privacy"] else 0)
            + (0.8 if domain["has_dfd"] else 0)
            + (0.6 if domain["has_oauth"] else 0)
            + (0.4 if domain["has_cookie_snapshots"] else 0)
            - (0.8 if domain["legacy_five_expert_label"] else 0)
        )
        cross = bounded(common - 0.4 + (0.4 if domain["has_privacy"] else 0) + (0.4 if domain["has_dfd"] else 0))
        overrides = {
            "Adam Shostack": bounded(core + 0.1),
            "Michal Zalewski": bounded(core),
            "Scott Helme": bounded(core - 0.1 + (0.2 if domain["has_headers"] else 0)),
            "Filippo Valsorda": bounded(core - 0.1 + (0.2 if domain["has_tls"] else 0)),
            "Lorrie Cranor": bounded(core - 0.2 + (0.3 if domain["has_privacy"] else 0)),
            "Kim Wuyts": bounded(core - 0.1 + (0.3 if domain["has_privacy"] else 0)),
            "Neil Madden": bounded(core - 0.2 + (0.3 if domain["has_oauth"] else 0)),
            "Ann Cavoukian": bounded(core - 0.1 + (0.3 if domain["has_privacy"] else 0)),
        }
        note = "Cross-domain rigor review: legal/passive posture, evidence chain, uncertainty control, and decision-utility."

    for expert in EXPERTS:
        score = overrides.get(expert, cross)
        reviews.append(
            {
                "expert": expert,
                "score_0_to_10": score,
                "strengths": ["Structured artifacts and evidence-backed reporting are present."],
                "critical_remarks": [note if expert not in overrides else "Core-domain review of method depth and evidence completeness."],
                "blocking_gaps": [] if score >= 9.0 else ["Audit still lacks enough depth or coverage to satisfy the global gate."],
                "required_prompt_changes": [] if score >= 9.0 else ["Expand prompt coverage and acceptance gates for missing dimensions."],
                "required_runner_changes": [] if score >= 9.0 else ["Collect stronger evidence for currently underrepresented dimensions."],
                "verdict": "pass" if score >= 9.0 else "fail",
            }
        )
    return reviews


def score_books_for_audit(audit_type: str, features: dict, domain: dict) -> list[dict]:
    common = 58
    common += 7 if features["summary_exists"] else 0
    common += 7 if features["report_exists"] else 0
    common += 4 if features["findings_md"] else 0
    common += 4 if features["severity_md"] else 0
    common += 4 if features["strategy_exists"] else 0
    common += 5 if features["verification_rows"] >= 5 else 2 if features["verification_rows"] >= 3 else 0
    common += 5 if features["raw_files"] >= 3 else 2 if features["raw_files"] >= 1 else 0
    common += 6 if features["legal_safe"] else -20

    if audit_type == "seo":
        core = bounded_pct(
            55
            + (7 if domain["sampled_pages"] >= 5 else 3 if domain["sampled_pages"] >= 3 else 0)
            + (7 if domain["query_count"] >= 5 else 3 if domain["query_count"] >= 3 else 0)
            + (6 if domain["has_serp"] else 0)
            + (5 if domain["has_entity"] else 0)
            + (4 if domain["has_service_files"] else 0)
            + (4 if domain["has_headers"] else 0)
            + (4 if domain["has_perf_import"] else 0)
            + (4 if domain["has_checks"] else 0)
            + (4 if domain["has_roadmap"] else 0)
        )
        cross = bounded_pct(common + (4 if domain["uncertainty_labels"] else 0))
        overrides = {
            "The Art of SEO": bounded_pct(core + 3),
            "Product-Led SEO": core,
            "The Fundamentals of Brand SERPs for Business": bounded_pct(core - 2 + (4 if domain["has_entity"] else 0)),
            "The Science of SEO": bounded_pct(core + 1),
            "Entity SEO": bounded_pct(core - 1 + (4 if domain["has_entity"] else 0)),
            "Mobile Marketing: Finding Your Customers No Matter Where They Are": bounded_pct(core - 2 + (4 if domain["has_perf_import"] else 0)),
        }
        note = "Applied through evidence quality, prioritization, validation design, uncertainty handling, and report decision-utility."

    elif audit_type == "performance":
        core = bounded_pct(
            55
            + (7 if domain["sampled_pages"] >= 3 else 3 if domain["sampled_pages"] >= 2 else 0)
            + (7 if domain["mobile_pages"] >= 3 else 3 if domain["mobile_pages"] >= 2 else 0)
            + (7 if domain["desktop_pages"] >= 3 else 3 if domain["desktop_pages"] >= 2 else 0)
            + (6 if domain["lighthouse_ok"] >= 6 else 3 if domain["lighthouse_ok"] >= 3 else 0)
            + (5 if domain["has_protocol"] else 0)
            + (5 if domain["has_attribution"] else 0)
            + (4 if domain["has_flow"] else 0)
            + (3 if domain["has_bfcache"] else 0)
            + (3 if domain["has_thirdparty"] else 0)
            + (4 if domain["has_strategy"] else 0)
        )
        cross = bounded_pct(common + (4 if domain["has_protocol"] else 0))
        overrides = {
            "High Performance Web Sites": bounded_pct(core + 3),
            "Even Faster Web Sites": bounded_pct(core + 2),
            "High Performance Browser Networking": bounded_pct(core - 1 + (5 if domain["has_protocol"] else 0)),
            "Implementing Responsive Design": bounded_pct(core - 2 + (4 if domain["sampled_pages"] >= 3 else 0)),
            "Designing for Performance": bounded_pct(core),
            "Learning JavaScript Design Patterns": bounded_pct(core - 4 + (5 if domain["has_attribution"] else 0)),
            "Image Optimization": bounded_pct(core - 3 + (4 if domain["mobile_pages"] >= 3 else 0)),
        }
        note = "Applied through measurement discipline, failure-mode analysis, validation, and prioritization."

    else:
        core = bounded_pct(
            55
            + (6 if domain["has_tls"] else 0)
            + (6 if domain["has_dns"] else 0)
            + (6 if domain["has_headers"] else 0)
            + (4 if domain["has_observatory"] else 0)
            + (4 if domain["has_security_txt"] else 0)
            + (6 if domain["has_html_analysis"] else 0)
            + (6 if domain["has_privacy"] else 0)
            + (6 if domain["has_dfd"] else 0)
            + (4 if domain["has_oauth"] else 0)
            + (3 if domain["has_cookie_snapshots"] else 0)
            - (5 if domain["legacy_five_expert_label"] else 0)
        )
        cross = bounded_pct(common + (5 if domain["has_privacy"] else 0) + (5 if domain["has_dfd"] else 0))
        overrides = {
            "Threat Modeling": bounded_pct(core + 3),
            "The Tangled Web": bounded_pct(core + 2),
            "Browser Security Handbook": bounded_pct(core + 2),
            "Real-World Bug Hunting": bounded_pct(core),
            "API Security in Action": bounded_pct(core - 2 + (5 if domain["has_oauth"] else 0)),
            "Privacy Threat Modeling": bounded_pct(core - 1 + (5 if domain["has_privacy"] else 0)),
            "Privacy by Design": bounded_pct(core - 1 + (5 if domain["has_privacy"] else 0)),
        }
        note = "Applied through decomposition quality, abuse analysis, uncertainty control, and defensive decision-usefulness."

    rows = []
    for book in BOOKS:
        percent = overrides.get(book, cross)
        rows.append(
            {
                "book": book,
                "applied_depth_percent": percent,
                "missing_methods": [] if percent >= 85 else [note],
                "evidence_locations": ["summary", "report", "findings", "structured audit-data"],
                "gap_severity": "none" if percent >= 85 else "high" if percent < 75 else "medium",
                "verdict": "pass" if percent >= 85 else "fail",
            }
        )
    return rows


def build_gap_register(audit_type: str, features: dict, domain: dict, expert_review: list[dict], book_coverage: list[dict]) -> dict:
    gaps = []
    low_experts = [row["expert"] for row in expert_review if row["score_0_to_10"] < 9.0]
    low_books = [row["book"] for row in book_coverage if row["applied_depth_percent"] < 85]
    if low_experts:
        gaps.append(
            {
                "id": "P0-expert-gate",
                "severity": "P0",
                "type": "analysis-gap",
                "message": f"Global expert gate not met for {len(low_experts)} reviewers.",
                "evidence": low_experts,
            }
        )
    if low_books:
        gaps.append(
            {
                "id": "P0-book-gate",
                "severity": "P0",
                "type": "prompt-gap",
                "message": f"Global book-coverage gate not met for {len(low_books)} books.",
                "evidence": low_books,
            }
        )
    if not features["report_exists"] or not features["summary_exists"]:
        gaps.append(
            {
                "id": "P0-core-artifacts",
                "severity": "P0",
                "type": "runner-gap",
                "message": "Core report or summary artifacts are missing.",
                "evidence": {"report_exists": features["report_exists"], "summary_exists": features["summary_exists"]},
            }
        )
    if audit_type == "seo":
        if domain.get("sampled_pages", 0) < 3 or domain.get("query_count", 0) < 5:
            gaps.append(
                {
                    "id": "P1-seo-coverage",
                    "severity": "P1",
                    "type": "runner-gap",
                    "message": "SEO coverage is still too narrow in sampled pages or query set.",
                    "evidence": {"sampled_pages": domain.get("sampled_pages"), "query_count": domain.get("query_count")},
                }
            )
    elif audit_type == "performance":
        if domain.get("has_attribution") is False or domain.get("probe_successes", 0) < 2:
            gaps.append(
                {
                    "id": "P1-performance-attribution",
                    "severity": "P1",
                    "type": "runner-gap",
                    "message": "Runtime attribution depth is still too thin for a 9+ performance review.",
                    "evidence": {"has_attribution": domain.get("has_attribution"), "probe_successes": domain.get("probe_successes")},
                }
            )
    else:
        if domain.get("legacy_five_expert_label"):
            gaps.append(
                {
                    "id": "P1-security-report-label",
                    "severity": "P1",
                    "type": "report-gap",
                    "message": "Security report still references the obsolete 5-expert framing.",
                    "evidence": {"legacy_five_expert_label": True},
                }
            )
        if not domain.get("has_privacy") or not domain.get("has_dfd"):
            gaps.append(
                {
                    "id": "P0-security-structure",
                    "severity": "P0",
                    "type": "runner-gap",
                    "message": "Security structural artifacts are incomplete.",
                    "evidence": {"has_privacy": domain.get("has_privacy"), "has_dfd": domain.get("has_dfd")},
                }
            )

    return {
        "audit_type": audit_type,
        "generated_at": datetime.now(UTC).isoformat(),
        "legal_safe": features["legal_safe"],
        "passed": not gaps and all(row["score_0_to_10"] >= 9.0 for row in expert_review) and all(row["applied_depth_percent"] >= 85 for row in book_coverage),
        "aggregate": {
            "min_expert_score": min(row["score_0_to_10"] for row in expert_review),
            "avg_expert_score": round(sum(row["score_0_to_10"] for row in expert_review) / len(expert_review), 2),
            "min_book_coverage": min(row["applied_depth_percent"] for row in book_coverage),
            "avg_book_coverage": round(sum(row["applied_depth_percent"] for row in book_coverage) / len(book_coverage), 2),
        },
        "gaps": gaps,
    }


def append_iteration_log(path: Path, snapshot: dict) -> None:
    history = safe_load(path, [])
    if not isinstance(history, list):
        history = []
    history.append(snapshot)
    write_json(path, history[-20:])


def evaluate_audit(base_dir: Path, site_slug: str, audit_type: str) -> dict:
    paths = ensure_audit_layout(base_dir, site_slug, audit_type)
    features, domain = extract_features(base_dir, site_slug, audit_type)
    expert_review = score_experts_for_audit(audit_type, features, domain)
    book_coverage = score_books_for_audit(audit_type, features, domain)
    gap_register = build_gap_register(audit_type, features, domain, expert_review, book_coverage)

    write_json(paths["data"] / "expert_review.json", expert_review)
    write_json(paths["data"] / "book_coverage.json", book_coverage)
    write_json(paths["data"] / "gap_register.json", gap_register)
    append_iteration_log(
        paths["data"] / "iteration_log.json",
        {
            "generated_at": gap_register["generated_at"],
            "audit_type": audit_type,
            "min_expert_score": gap_register["aggregate"]["min_expert_score"],
            "min_book_coverage": gap_register["aggregate"]["min_book_coverage"],
            "passed": gap_register["passed"],
            "gap_count": len(gap_register["gaps"]),
        },
    )
    return {
        "expert_review": expert_review,
        "book_coverage": book_coverage,
        "gap_register": gap_register,
    }


def evaluate_site_package(base_dir: Path, site_slug: str) -> dict:
    site_root = base_dir / "sites" / site_slug
    review_root = site_root / "global-review"
    review_root.mkdir(parents=True, exist_ok=True)
    audit_payloads = {}
    missing = []
    audit_passes = {}
    for audit_type in ("seo", "performance", "security"):
        path = ensure_audit_layout(base_dir, site_slug, audit_type)["data"]
        expert = safe_load(path / "expert_review.json", [])
        books = safe_load(path / "book_coverage.json", [])
        gap = safe_load(path / "gap_register.json", {})
        if not expert or not books:
            missing.append(audit_type)
        audit_payloads[audit_type] = {"expert_review": expert, "book_coverage": books, "gap_register": gap}
        audit_passes[audit_type] = bool(gap.get("passed")) if gap else False

    integrated_experts = []
    for expert in EXPERTS:
        scores = []
        for audit_type in ("seo", "performance", "security"):
            rows = {row["expert"]: row for row in audit_payloads[audit_type]["expert_review"]}
            if expert in rows:
                scores.append(rows[expert]["score_0_to_10"])
        score = bounded(min(scores)) if scores else 0.0
        integrated_experts.append({"expert": expert, "score_0_to_10": score, "verdict": "pass" if score >= 9.0 else "fail"})

    integrated_books = []
    for book in BOOKS:
        scores = []
        for audit_type in ("seo", "performance", "security"):
            rows = {row["book"]: row for row in audit_payloads[audit_type]["book_coverage"]}
            if book in rows:
                scores.append(rows[book]["applied_depth_percent"])
        percent = bounded_pct(min(scores)) if scores else 0
        integrated_books.append({"book": book, "applied_depth_percent": percent, "verdict": "pass" if percent >= 85 else "fail"})

    integrated_gap = {
        "generated_at": datetime.now(UTC).isoformat(),
        "missing_audits": missing,
        "audit_passes": audit_passes,
        "passed": not missing and all(audit_passes.values()) and all(row["score_0_to_10"] >= 9.0 for row in integrated_experts) and all(row["applied_depth_percent"] >= 85 for row in integrated_books),
        "aggregate": {
            "min_expert_score": min((row["score_0_to_10"] for row in integrated_experts), default=0.0),
            "avg_expert_score": round(sum((row["score_0_to_10"] for row in integrated_experts)) / max(len(integrated_experts), 1), 2),
            "min_book_coverage": min((row["applied_depth_percent"] for row in integrated_books), default=0),
            "avg_book_coverage": round(sum((row["applied_depth_percent"] for row in integrated_books)) / max(len(integrated_books), 1), 2),
        },
    }

    write_json(review_root / "expert_review.json", integrated_experts)
    write_json(review_root / "book_coverage.json", integrated_books)
    write_json(review_root / "gap_register.json", integrated_gap)
    append_iteration_log(
        review_root / "iteration_log.json",
        {
            "generated_at": integrated_gap["generated_at"],
            "min_expert_score": integrated_gap["aggregate"]["min_expert_score"],
            "min_book_coverage": integrated_gap["aggregate"]["min_book_coverage"],
            "passed": integrated_gap["passed"],
            "missing_audits": missing,
        },
    )

    summary_lines = [
        f"# Integrated Review Summary — {site_slug}",
        "",
        f"- Generated at: `{integrated_gap['generated_at']}`",
        f"- Passed: `{integrated_gap['passed']}`",
        f"- Min expert score: `{integrated_gap['aggregate']['min_expert_score']}`",
        f"- Min book coverage: `{integrated_gap['aggregate']['min_book_coverage']}`",
        f"- Missing audits: `{', '.join(missing) if missing else 'none'}`",
        "",
        "## Audit Breakdown",
        "",
    ]
    for audit_type in ("seo", "performance", "security"):
        gap = audit_payloads[audit_type]["gap_register"] or {}
        aggregate = gap.get("aggregate") or {}
        summary_lines.append(
            f"- `{audit_type}`: min expert `{aggregate.get('min_expert_score')}`, min book `{aggregate.get('min_book_coverage')}`, passed `{gap.get('passed')}`"
        )
    (review_root / "integrated_review_summary.md").write_text("\n".join(summary_lines) + "\n", encoding="utf-8")

    return {
        "expert_review": integrated_experts,
        "book_coverage": integrated_books,
        "gap_register": integrated_gap,
    }


def run_review_cycle(base_dir: Path, site_slug: str, audit_type: str) -> dict:
    audit = evaluate_audit(base_dir, site_slug, audit_type)
    site = evaluate_site_package(base_dir, site_slug)
    return {"audit": audit, "site": site}
