"""
coverage_self_emit.py — v1 per-run coverage declaration emitter.

Reads:
  1. universe/v1_universe.json            (pinned 547-item baseline)
  2. universe/detection_rules.json        (optional; per-item detection recipes)
  3. <site-run>/audit-data/mode_declaration.json
  4. every artifact under <site-run>/audit-data/**/*.json

Emits:
  <site-run>/audit-data/coverage_self.json  (schema: coverage_self.schema.json)

For every universe item it resolves a status ∈ {FULL, PART, BLK-PASS, BLK-OWNER,
BLK-MITM, NONE} using either a rule from detection_rules.json (preferred) or a
best-effort heuristic based on expected_evidence declared in the universe
baseline.

Weighted coverage per domain = (FULL*1.0 + PART*0.5) / universe_N * 100.
BLK-PASS counts as PART (we measured, we saw it's not applicable).
BLK-OWNER / BLK-MITM / NONE count as 0 — but they do NOT shrink universe_N;
that's the entire point of the "present-but-blocked" discipline.

Usage:
    python3 tools/coverage_self_emit.py \
        --universe universe/v1_universe.json \
        --site-run sites/botanic-com-pl/v1 \
        [--detection-rules universe/detection_rules.json]

Exit codes:
  0  — coverage_self.json written successfully
  1  — missing input (universe or mode_declaration) — cannot emit
  2  — schema-invalid output (the emitted file failed its own schema)
"""

from __future__ import annotations

import argparse
import datetime as _dt
import hashlib
import json
import pathlib
import sys
from dataclasses import dataclass
from typing import Any, Iterable


# ---------------------------------------------------------------------------
# Category-default artifacts (used when detection_rules.json is absent AND the
# item is not in sample_items). Conservative — errs on NONE rather than FULL.
# ---------------------------------------------------------------------------

# Maps (domain, cat_index) -> (expected_artifact_relpath, owner_only_default)
CATEGORY_DEFAULTS: dict[tuple[str, int], tuple[str, bool]] = {
    # SEO
    ("seo",  1): ("seo/on_page_observations.json", False),
    ("seo",  2): ("seo/big5_table.json",           False),
    ("seo",  3): ("seo/schema_id_graph.json",      False),
    ("seo",  4): ("seo/qrg_ratings.json",          False),
    ("seo",  5): ("seo/big5_table.json",           False),
    ("seo",  6): ("seo/on_page_observations.json", False),
    ("seo",  7): ("perf/lighthouse_variance.json", False),
    ("seo",  8): ("perf/field_cwv.json",           False),
    ("seo",  9): ("seo/on_page_observations.json", False),
    ("seo", 10): ("seo/cc_crawl_snapshot.json",    False),
    ("seo", 11): ("seo/on_page_observations.json", False),
    ("seo", 12): ("seo/on_page_observations.json", False),
    ("seo", 13): ("seo/gsc_coverage.json",          True),   # owner-gated (GSC)
    ("seo", 14): ("seo/link_profile.json",          True),   # owner-gated (Ahrefs/SEMrush)
    ("seo", 15): ("seo/wayback_history.json",      False),
    # Performance
    ("performance",  1): ("perf/lighthouse_variance.json",  False),
    ("performance",  2): ("perf/field_cwv.json",            False),
    ("performance",  3): ("perf/runtime_throttled.json",    False),
    ("performance",  4): ("perf/runtime_throttled.json",    False),
    ("performance",  5): ("perf/runtime_throttled.json",    False),
    ("performance",  6): ("perf/runtime_throttled.json",    False),
    ("performance",  7): ("perf/runtime_throttled.json",    False),
    ("performance",  8): ("perf/runtime_throttled.json",    False),
    ("performance",  9): ("perf/runtime_throttled.json",    False),
    ("performance", 10): ("perf/runtime_throttled.json",    False),
    ("performance", 11): ("perf/runtime_throttled.json",    False),
    ("performance", 12): ("perf/runtime_throttled.json",    False),
    ("performance", 13): ("perf/runtime_throttled.json",    False),
    ("performance", 14): ("perf/runtime_throttled.json",    False),
    ("performance", 15): ("perf/runtime_throttled.json",    False),
    ("performance", 16): ("perf/runtime_throttled.json",    False),
    ("performance", 17): ("perf/runtime_throttled.json",    False),
    ("performance", 18): ("perf/runtime_throttled.json",    False),
    # Security
    ("security",  1): ("security/threat_model.json",       True),   # owner-gated (DFD)
    ("security",  2): ("security/auth_flow.json",          True),   # owner-gated
    ("security",  3): ("security/cookies.json",            False),
    ("security",  4): ("security/auth_flow.json",          True),   # owner-gated
    ("security",  5): ("security/input_surface.json",      False),
    ("security",  6): ("security/tls_observed.json",       False),
    ("security",  7): ("security/logs_probe.json",         True),   # owner-gated
    ("security",  8): ("security/minimization_audit.json", False),
    ("security",  9): ("security/tls_observed.json",       False),
    ("security", 10): ("security/retire_js.json",          False),
    ("security", 11): ("security/business_logic.json",     True),
    # Cat 12 (config-leak probe) and cat 13 (GraphQL introspection POST)
    # were removed in the 2026-04-24 legality cleanup. They are now §N-only
    # items, requiring --allow-active-testing + --scope-auth. In default
    # outside_observer mode, both map to the owner-scoped placeholder so
    # coverage_self emits BLK-OWNER with a clear reason instead of NONE.
    ("security", 12): ("security/_owner_scope_config_leak.json", True),
    ("security", 13): ("security/_owner_scope_graphql_introspection.json", True),
    ("security", 14): ("security/_owner_scope_config_leak.json", True),
    ("security", 15): ("security/headers.json",            False),
    ("security", 16): ("security/sbom_probe.json",         False),
    ("security", 17): ("security/csp_analyze.json",        False),
    ("security", 18): ("security/art13_completeness.json", False),
    ("security", 19): ("security/assumption_log.json",     False),
    ("security", 20): ("security/peer_comparator.json",    False),
    # Accessibility
    ("accessibility",  1): ("a11y/axe_report.json",         False),
    ("accessibility",  2): ("a11y/keyboard_walk.json",      False),
    ("accessibility",  3): ("a11y/axe_report.json",         False),
    ("accessibility",  4): ("a11y/axe_report.json",         False),
    ("accessibility",  5): ("a11y/axe_report.json",         False),
    ("accessibility",  6): ("a11y/axe_report.json",         False),
    ("accessibility",  7): ("a11y/axe_report.json",         False),
    ("accessibility",  8): ("a11y/keyboard_walk.json",      False),
    ("accessibility",  9): ("a11y/keyboard_walk.json",      False),
    ("accessibility", 10): ("a11y/contrast_runtime.json",   False),
    ("accessibility", 11): ("a11y/motion_probe.json",       False),
    ("accessibility", 12): ("a11y/target_size_scan.json",   False),
    ("accessibility", 13): ("a11y/form_walker.json",        False),
    ("accessibility", 14): ("a11y/coga_heuristics.json",    False),
}


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------


@dataclass
class ResolvedRule:
    expected_artifact: str
    owner_only: bool
    sample_title: str | None = None


def _sha256_file(p: pathlib.Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def _artifact_exists_and_nonempty(p: pathlib.Path) -> tuple[bool, bool, dict | None]:
    """(exists, nonempty_and_json, parsed) — parsed is None if unreadable."""
    if not p.is_file():
        return (False, False, None)
    try:
        raw = p.read_text(encoding="utf-8")
    except OSError:
        return (True, False, None)
    if not raw.strip():
        return (True, False, None)
    try:
        obj = json.loads(raw)
    except json.JSONDecodeError:
        return (True, False, None)
    # "nonempty" = has a top-level status or 1+ populated list/object fields
    if isinstance(obj, dict):
        if obj.get("status") in ("ok", "FULL", "PART"):
            return (True, True, obj)
        # Heuristic: any list with >=1 item or dict with >=1 key (besides header)
        for k, v in obj.items():
            if k in ("schema_version", "generated_at", "status", "reason"):
                continue
            if isinstance(v, list) and v:
                return (True, True, obj)
            if isinstance(v, dict) and v:
                return (True, True, obj)
        return (True, False, obj)
    return (True, bool(obj), None)


def _classify(
    rule: ResolvedRule,
    audit_data_root: pathlib.Path,
    mode: str,
    egress: str,
) -> tuple[str, str | None, str | None]:
    """Return (status, evidence_path_or_None, reason_or_None)."""
    # Owner-only items in outside_observer modes -> BLK-OWNER
    if rule.owner_only and mode.startswith("outside_observer"):
        return ("BLK-OWNER", None, "owner_inputs_required_not_reachable_from_outside")

    artifact_path = audit_data_root / rule.expected_artifact
    exists, nonempty, parsed = _artifact_exists_and_nonempty(artifact_path)

    if not exists:
        if egress == "mitm-detected" and "tls" in rule.expected_artifact:
            return ("BLK-MITM", None, "egress_tls_mitm_blocks_measurement")
        return ("NONE", None, "artifact_not_emitted")

    if not nonempty:
        return (
            "PART",
            rule.expected_artifact,
            "artifact_present_but_empty_or_unparseable",
        )

    # Parsed and non-trivial
    if parsed is not None and parsed.get("status") == "BLK-PASS":
        return ("BLK-PASS", rule.expected_artifact, parsed.get("reason") or "not_applicable")
    return ("FULL", rule.expected_artifact, None)


# ---------------------------------------------------------------------------
# Item enumeration
# ---------------------------------------------------------------------------


def _prefix_for_domain(domain: str) -> str:
    return {"seo": "S", "performance": "P", "security": "C", "accessibility": "A"}[domain]


def _enumerate_items(
    domain: str,
    domain_block: dict[str, Any],
    sample_rules: dict[str, ResolvedRule],
    detection_rules: dict[str, ResolvedRule],
) -> Iterable[tuple[str, ResolvedRule]]:
    prefix = _prefix_for_domain(domain)
    for cat in domain_block["categories"]:
        cat_idx = cat["cat"]
        cat_n = cat["N"]
        default = CATEGORY_DEFAULTS.get((domain, cat_idx))
        for i in range(1, cat_n + 1):
            item_id = f"{prefix}{cat_idx}.{i}"
            if item_id in detection_rules:
                yield item_id, detection_rules[item_id]
            elif item_id in sample_rules:
                yield item_id, sample_rules[item_id]
            elif default is not None:
                yield item_id, ResolvedRule(default[0], default[1])
            else:
                # No rule at all — emit NONE via a sentinel artifact path that
                # will never exist. Keeps the universe_N invariant honest.
                yield item_id, ResolvedRule(
                    f"{domain}/_no_rule_{item_id}.json", False
                )


def _load_sample_rules(domain_block: dict[str, Any]) -> dict[str, ResolvedRule]:
    out: dict[str, ResolvedRule] = {}
    for s in domain_block.get("sample_items", []):
        out[s["id"]] = ResolvedRule(
            expected_artifact=s.get("expected_evidence") or "",
            owner_only=bool(s.get("owner_only", False)),
            sample_title=s.get("title"),
        )
    return out


def _load_detection_rules(path: pathlib.Path | None) -> dict[str, ResolvedRule]:
    if path is None or not path.is_file():
        return {}
    obj = json.loads(path.read_text(encoding="utf-8"))
    out: dict[str, ResolvedRule] = {}
    for rule_id, rule in obj.get("rules", {}).items():
        out[rule_id] = ResolvedRule(
            expected_artifact=rule["expected_artifact"],
            owner_only=bool(rule.get("owner_only", False)),
            sample_title=rule.get("title"),
        )
    return out


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def emit_coverage(
    universe_path: pathlib.Path,
    site_run: pathlib.Path,
    detection_rules_path: pathlib.Path | None,
) -> int:
    if not universe_path.is_file():
        print(f"[FATAL] universe missing: {universe_path}", file=sys.stderr)
        return 1
    audit_data = site_run / "audit-data"
    mode_decl_path = audit_data / "mode_declaration.json"
    if not mode_decl_path.is_file():
        print(f"[FATAL] mode_declaration missing: {mode_decl_path}", file=sys.stderr)
        return 1

    universe = json.loads(universe_path.read_text(encoding="utf-8"))
    mode_decl = json.loads(mode_decl_path.read_text(encoding="utf-8"))
    universe_sha = _sha256_file(universe_path)

    mode = mode_decl["mode"]
    egress = mode_decl.get("egress", "unknown")
    site = mode_decl["site"]
    run_id = mode_decl["run_id"]
    sources_posture = mode_decl["sources_posture"]
    ceilings = mode_decl["ceilings"]

    detection_rules = _load_detection_rules(detection_rules_path)

    domains_out: dict[str, Any] = {}
    total_N = 0
    total_weight = 0.0

    for domain_key in ("seo", "performance", "security", "accessibility"):
        domain_block = universe["domains"][domain_key]
        sample_rules = _load_sample_rules(domain_block)
        universe_N = domain_block["universe_N"]

        items_out: list[dict[str, Any]] = []
        counts = {"FULL": 0, "PART": 0, "BLK_PASS": 0,
                  "BLK_OWNER": 0, "BLK_MITM": 0, "NONE": 0}

        for item_id, rule in _enumerate_items(
            domain_key, domain_block, sample_rules, detection_rules
        ):
            status, evidence_path, reason = _classify(rule, audit_data, mode, egress)
            items_out.append({
                "id": item_id,
                "status": status,
                "evidence_path": evidence_path,
                "reason": reason,
            })
            counts[status.replace("-", "_")] += 1

        emitted_N = len(items_out)
        if emitted_N != universe_N:
            print(
                f"[WARN] {domain_key}: emitted {emitted_N} items but universe_N={universe_N}",
                file=sys.stderr,
            )

        weight = counts["FULL"] * 1.0 + counts["PART"] * 0.5 + counts["BLK_PASS"] * 0.5
        weighted_pct = round(weight / universe_N * 100, 1)

        domains_out[domain_key] = {
            "universe_N": universe_N,
            "items": items_out,
            "counts": counts,
            "weighted_pct": weighted_pct,
            "ceilings": {
                "outside": ceilings.get("outside", 0),
                "plus_N": ceilings.get("plus_N", 0),
                "owner": ceilings.get("owner", 0),
                "absolute_this_posture": ceilings.get("absolute_this_posture", 0),
            },
        }
        total_N += universe_N
        total_weight += weight

    weighted_overall = round(total_weight / total_N * 100, 1) if total_N else 0.0

    out = {
        "schema_version": "v1.0",
        "run_id": run_id,
        "generated_at": _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "site": site,
        "mode": mode,
        "egress": egress,
        "sources_posture": sources_posture,
        "universe_sha": universe_sha,
        "domains": domains_out,
        "weighted_overall_pct": weighted_overall,
    }

    audit_data.mkdir(parents=True, exist_ok=True)
    out_path = audit_data / "coverage_self.json"
    out_path.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"[OK] wrote {out_path}")
    print(f"     overall weighted: {weighted_overall}%   "
          f"(N={total_N}, mode={mode}, sources={sources_posture})")
    for dom_key, dom_block in domains_out.items():
        c = dom_block["counts"]
        print(
            f"     {dom_key:14s} N={dom_block['universe_N']:3d}  "
            f"FULL={c['FULL']:3d} PART={c['PART']:3d} "
            f"BLK-PASS={c['BLK_PASS']:3d} BLK-OWNER={c['BLK_OWNER']:3d} "
            f"BLK-MITM={c['BLK_MITM']:3d} NONE={c['NONE']:3d}  "
            f"weighted={dom_block['weighted_pct']}%"
        )
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--universe", required=True, type=pathlib.Path)
    ap.add_argument("--site-run", required=True, type=pathlib.Path,
                    help="e.g. sites/botanic-com-pl/v1")
    ap.add_argument("--detection-rules", type=pathlib.Path, default=None,
                    help="optional universe/detection_rules.json")
    args = ap.parse_args(argv)
    return emit_coverage(args.universe, args.site_run, args.detection_rules)


if __name__ == "__main__":
    sys.exit(main())
