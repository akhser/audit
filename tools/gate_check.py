"""
gate_check.py — v1 mandatory-artifact gate checker.

For a given site-run directory (e.g. sites/botanic-com-pl/v1/), verifies that
every mandatory v1 JSON artifact is:

  1. Present on disk,
  2. Parseable as JSON,
  3. Valid against its schemas/*.schema.json,
  4. Has either status in {FULL, PART} with evidence, or status in {BLK-*, NONE}
     with a non-empty reason (the "present-but-blocked" discipline).

Exits 0 iff all mandatory gates pass. Non-zero otherwise, with a per-artifact
report to stdout. Invoked as the last step before the runner writes the final
audit report; the report-writing prompt is instructed to refuse to finalise a
report while gate_check is failing.

Uses jsonschema when available; falls back to a minimal "required fields +
enum" checker implemented in stdlib so the tool works in sandboxed environments.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import sys
from dataclasses import dataclass, field
from typing import Any

try:
    import jsonschema  # type: ignore

    _HAS_JSONSCHEMA = True
except ImportError:  # pragma: no cover
    _HAS_JSONSCHEMA = False


# ---------------------------------------------------------------------------
# Gate registry — what must exist, where, under which schema.
# ---------------------------------------------------------------------------
#
# Every entry:
#   artifact_relpath  — relative to <site-run>/audit-data/
#   schema_name       — filename in schemas/ (without the .schema.json suffix)
#   mandatory_in      — list of modes; artifact must exist in those modes
#   blocking          — if True, failure aborts the run gate; if False, warning only
#
# Modes: outside_observer, outside_observer+§N, owner, owner+§N
# A missing-but-not-mandatory artifact in the current mode is skipped.


@dataclass(frozen=True)
class Gate:
    artifact_relpath: str
    schema_name: str
    mandatory_in: tuple[str, ...]
    blocking: bool = True
    domain: str = "cross"


GATES: tuple[Gate, ...] = (
    # Cross-cutting
    Gate("mode_declaration.json", "mode_declaration",
         ("outside_observer", "outside_observer+§N", "owner", "owner+§N"),
         True, "cross"),
    Gate("coverage_self.json", "coverage_self",
         ("outside_observer", "outside_observer+§N", "owner", "owner+§N"),
         True, "cross"),

    # Performance
    Gate("perf/field_cwv.json", "field_cwv",
         ("outside_observer", "outside_observer+§N", "owner", "owner+§N"),
         True, "performance"),
    Gate("perf/runtime_throttled.json", "runtime_throttled",
         ("outside_observer", "outside_observer+§N", "owner", "owner+§N"),
         True, "performance"),

    # SEO Gate G1..G6 (hard blocker; the big lever from the coverage analysis)
    Gate("seo/big5_table.json", "big5_table",
         ("outside_observer", "outside_observer+§N", "owner", "owner+§N"),
         True, "seo"),
    Gate("seo/cannibalization.json", "cannibalization",
         ("outside_observer", "outside_observer+§N", "owner", "owner+§N"),
         True, "seo"),
    Gate("seo/qrg_ratings.json", "qrg_ratings",
         ("outside_observer", "outside_observer+§N", "owner", "owner+§N"),
         True, "seo"),
    Gate("seo/writing_quality.json", "writing_quality",
         ("outside_observer", "outside_observer+§N", "owner", "owner+§N"),
         True, "seo"),
    Gate("seo/topical_coverage.json", "topical_coverage",
         ("outside_observer", "outside_observer+§N", "owner", "owner+§N"),
         True, "seo"),
    Gate("seo/schema_id_graph.json", "schema_id_graph",
         ("outside_observer", "outside_observer+§N", "owner", "owner+§N"),
         True, "seo"),
    Gate("seo/rich_results_eligibility.json", "rich_results_eligibility",
         ("outside_observer", "outside_observer+§N", "owner", "owner+§N"),
         True, "seo"),
    Gate("seo/wayback_history.json", "wayback_history",
         ("outside_observer", "outside_observer+§N", "owner", "owner+§N"),
         False, "seo"),
    Gate("seo/cc_crawl_snapshot.json", "cc_crawl_snapshot",
         ("outside_observer", "outside_observer+§N", "owner", "owner+§N"),
         False, "seo"),

    # Security
    Gate("security/sbom_probe.json", "sbom_probe",
         ("outside_observer", "outside_observer+§N", "owner", "owner+§N"),
         True, "security"),
    Gate("security/cve_exposure.json", "cve_exposure",
         ("outside_observer", "outside_observer+§N", "owner", "owner+§N"),
         True, "security"),
    # Removed (legality cleanup 2026-04-24):
    #   - config_leak_probe    (targeted probes of clearly-unintended files
    #                           — grey zone in EU/PL without explicit owner
    #                           scope-auth; §N-gated only)
    #   - graphql_introspection (active POST probe — §N-gated only)
    # These live under --allow-active-testing + --scope-auth now. Running
    # without that flag emits no artifact; gate_check stops demanding them.
    Gate("security/waf_fingerprint.json", "waf_fingerprint",
         ("outside_observer", "outside_observer+§N", "owner", "owner+§N"),
         True, "security"),
    Gate("security/consent_mode_trace.json", "consent_mode_trace",
         ("outside_observer", "outside_observer+§N", "owner", "owner+§N"),
         True, "security"),
    Gate("security/minimization_audit.json", "minimization_audit",
         ("outside_observer", "outside_observer+§N", "owner", "owner+§N"),
         True, "security"),
    Gate("security/art13_completeness.json", "art13_completeness",
         ("outside_observer", "outside_observer+§N", "owner", "owner+§N"),
         True, "security"),

    # Accessibility
    Gate("a11y/keyboard_walk.json", "keyboard_walk",
         ("outside_observer", "outside_observer+§N", "owner", "owner+§N"),
         True, "accessibility"),
    Gate("a11y/form_walker.json", "form_walker",
         ("outside_observer", "outside_observer+§N", "owner", "owner+§N"),
         True, "accessibility"),
    Gate("a11y/target_size_scan.json", "target_size_scan",
         ("outside_observer", "outside_observer+§N", "owner", "owner+§N"),
         True, "accessibility"),
    Gate("a11y/contrast_runtime.json", "contrast_runtime",
         ("outside_observer", "outside_observer+§N", "owner", "owner+§N"),
         True, "accessibility"),
)


# ---------------------------------------------------------------------------
# Minimal stdlib fallback validator
# ---------------------------------------------------------------------------


def _minimal_validate(schema: dict, instance: Any, path: str = "$") -> list[str]:
    """Best-effort schema validation using only stdlib.

    Supports: type, required, enum, const, properties, items, additionalProperties,
    pattern (basic), minimum/maximum, format (ignored). Good enough to catch
    "wrong shape" and "missing required" — not spec-complete.
    """
    errs: list[str] = []

    def check_type(expected: Any, value: Any, where: str) -> None:
        py_map = {
            "object": dict,
            "array": list,
            "string": str,
            "number": (int, float),
            "integer": int,
            "boolean": bool,
            "null": type(None),
        }
        if isinstance(expected, list):
            if not any(
                isinstance(value, py_map[t]) if t != "null" else value is None
                for t in expected
            ):
                errs.append(f"{where}: type not in {expected} (got {type(value).__name__})")
        elif expected:
            py = py_map.get(expected)
            if py is None:
                return
            if expected == "null":
                if value is not None:
                    errs.append(f"{where}: expected null")
            elif not isinstance(value, py):
                errs.append(f"{where}: expected {expected}, got {type(value).__name__}")

    if "$ref" in schema:
        # Cross-file refs aren't resolved in this fallback; the real
        # jsonschema validator handles them. Skip here to avoid false positives.
        return errs
    if "const" in schema:
        if instance != schema["const"]:
            errs.append(f"{path}: expected const {schema['const']!r}, got {instance!r}")
    if "enum" in schema and instance not in schema["enum"]:
        errs.append(f"{path}: {instance!r} not in enum {schema['enum']}")
    if "type" in schema:
        check_type(schema["type"], instance, path)

    if isinstance(instance, dict):
        for req in schema.get("required", []):
            if req not in instance:
                errs.append(f"{path}: missing required '{req}'")
        props = schema.get("properties", {})
        for k, v in instance.items():
            if k in props:
                errs.extend(_minimal_validate(props[k], v, f"{path}.{k}"))
        add = schema.get("additionalProperties")
        if add is False:
            for k in instance:
                if k not in props:
                    errs.append(f"{path}: additional property '{k}' not allowed")
    elif isinstance(instance, list):
        items_schema = schema.get("items")
        if isinstance(items_schema, dict):
            for i, it in enumerate(instance):
                errs.extend(_minimal_validate(items_schema, it, f"{path}[{i}]"))

    return errs


def _validate(schema: dict, instance: Any, schema_dir: pathlib.Path) -> list[str]:
    if _HAS_JSONSCHEMA:
        try:
            resolver = jsonschema.RefResolver(
                base_uri=f"file://{schema_dir}/", referrer=schema
            )
            v = jsonschema.Draft7Validator(schema, resolver=resolver)
            return [
                f"${'.'.join(map(str, e.absolute_path))}: {e.message}"
                for e in sorted(v.iter_errors(instance), key=lambda x: x.path)
            ]
        except Exception as e:  # noqa: BLE001
            return [f"validator error: {e}"]
    return _minimal_validate(schema, instance)


# ---------------------------------------------------------------------------
# Per-artifact status/reason discipline
# ---------------------------------------------------------------------------


def _status_discipline(instance: Any) -> list[str]:
    """Reject 'silent skip': if status is BLK-*/NONE the artifact must carry a
    non-empty `reason`; if status is FULL/PART it must carry an `evidence_path`
    or equivalent non-empty body.
    """
    if not isinstance(instance, dict):
        return []
    status = instance.get("status")
    if status in {"BLK-PASS", "BLK-OWNER", "BLK-MITM", "NONE"}:
        if not instance.get("reason"):
            return [f"status={status} requires non-empty `reason`"]
    if status in {"FULL", "PART"}:
        # For FULL/PART we expect either a meaningful body key or an
        # explicit evidence_path (coverage_self.json style).
        meaningful = [
            k for k in instance
            if k not in {"schema_version", "generated_at", "status", "reason", "source"}
            and instance[k] not in (None, [], {}, "")
        ]
        if not meaningful:
            return [f"status={status} but artifact body is empty"]
    return []


# ---------------------------------------------------------------------------
# Runner
# ---------------------------------------------------------------------------


@dataclass
class GateResult:
    gate: Gate
    exists: bool = False
    parsed_ok: bool = False
    schema_ok: bool = False
    discipline_ok: bool = False
    errors: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        if self.gate.artifact_relpath not in _current_mode_artifacts():
            return True
        return self.exists and self.parsed_ok and self.schema_ok and self.discipline_ok


_MODE: str = ""


def _current_mode_artifacts() -> set[str]:
    return {g.artifact_relpath for g in GATES if _MODE in g.mandatory_in}


def _load_schema(schema_dir: pathlib.Path, name: str) -> dict | None:
    p = schema_dir / f"{name}.schema.json"
    if not p.exists():
        return None
    return json.loads(p.read_text(encoding="utf-8"))


def run(
    site_run_root: pathlib.Path,
    schema_dir: pathlib.Path,
    mode: str,
    *,
    verbose: bool = False,
) -> list[GateResult]:
    global _MODE
    _MODE = mode
    results: list[GateResult] = []
    audit_data = site_run_root / "audit-data"
    audit_data.mkdir(parents=True, exist_ok=True)

    for gate in GATES:
        if mode not in gate.mandatory_in:
            continue
        r = GateResult(gate=gate)
        path = audit_data / gate.artifact_relpath
        if not path.exists():
            r.errors.append(f"missing artifact at {path}")
            results.append(r)
            continue
        r.exists = True
        try:
            instance = json.loads(path.read_text(encoding="utf-8"))
            r.parsed_ok = True
        except Exception as e:
            r.errors.append(f"parse error: {e}")
            results.append(r)
            continue
        schema = _load_schema(schema_dir, gate.schema_name)
        if schema is None:
            r.errors.append(f"schema {gate.schema_name}.schema.json missing")
            results.append(r)
            continue
        schema_errs = _validate(schema, instance, schema_dir)
        if schema_errs:
            r.errors.extend(schema_errs[:8])
            if len(schema_errs) > 8:
                r.errors.append(f"...and {len(schema_errs) - 8} more schema errors")
        else:
            r.schema_ok = True
        disc_errs = _status_discipline(instance)
        if disc_errs:
            r.errors.extend(disc_errs)
        else:
            r.discipline_ok = True
        results.append(r)

    return results


# ---------------------------------------------------------------------------
# §Z evidence-map check (P6)
# ---------------------------------------------------------------------------
#
# Policy: every domain's final report must contain an evidence-map table with
# ≥ 6 canon-source rows keyed on (canon_source | universe_item_id |
# artifact_path | gate_status). Missing this table is §9.6 shortcut
# (book-coverage-footer theatre) — drops the strict-panel score.
#
# This check is advisory/non-blocking in gate_check (the §9.6 penalty is
# panel-enforced), but surfaces the violation explicitly so it can't be
# silently shipped.


_EVIDENCE_MAP_HEADING_RE = __import__("re").compile(
    # §<version>-E or "Section <version>-E" or "Evidence map" anywhere in
    # the heading line (not just as the first token — real reports write
    # headings like "## §25 — Evidence map (§Z, ...)" where a section
    # number precedes it). Require the literal "-E" suffix on the §-form
    # to avoid matching §…-EXTRAS.
    r"^#+\s.*(?:§[\w\.]+-E\b|Section\s+[\w\.]+-E\b|Evidence[\s-]?[Mm]ap).*$",
    __import__("re").MULTILINE,
)
_TABLE_HEADER_RE = __import__("re").compile(
    r"^\s*\|\s*Canon\s*source.*\|\s*Universe.*\|\s*Artifact.*\|\s*Gate\s*status\s*\|",
    __import__("re").IGNORECASE | __import__("re").MULTILINE,
)
_DOMAIN_LABELS = ("performance", "seo", "security", "accessibility", "a11y")


def check_evidence_map(
    report_paths: list[pathlib.Path], *, min_rows: int = 6
) -> list[str]:
    """Scan every domain report for a §E evidence-map table with ≥ min_rows
    data rows. Returns a list of violation strings (empty = clean).

    Handles tables that appear inline as Markdown OR inside fenced code
    blocks (the perf v7.5 prompt uses a fenced ``` example). Section
    boundaries ignore headings inside code fences.
    """
    import re as _re

    violations: list[str] = []
    for rp in report_paths:
        if not rp.exists():
            violations.append(f"{rp}: missing (no domain report found)")
            continue
        body = rp.read_text(errors="ignore")
        head_m = _EVIDENCE_MAP_HEADING_RE.search(body)
        if not head_m:
            violations.append(f"{rp}: no evidence-map heading (§E / Evidence map)")
            continue
        # Slice from the §E heading forward; stop at the next top-level
        # heading that is NOT inside a fenced code block.
        start = head_m.end()
        tail_body = body[start:]
        fence_open = False
        section_end = len(tail_body)
        for line_start, line in _iter_lines(tail_body):
            stripped = line.lstrip()
            if stripped.startswith("```"):
                fence_open = not fence_open
                continue
            if fence_open:
                continue
            # Next "real" heading terminates the §E section.
            if _re.match(r"^#+\s+\S", line):
                section_end = line_start
                break
        section = tail_body[:section_end]

        th_m = _TABLE_HEADER_RE.search(section)
        if not th_m:
            violations.append(
                f"{rp}: §E heading present but no table header "
                "(Canon source | Universe | Artifact | Gate status)"
            )
            continue
        # Count data rows following the header. Ignore separator row and
        # leading blank lines produced by the preceding-`\s*` match; stop on
        # the first blank line AFTER at least one pipe row has been seen.
        tail = section[th_m.end() :]
        data_rows = 0
        seen_table_row = False
        for ln in tail.splitlines():
            s = ln.strip()
            if not s:
                if seen_table_row:
                    break
                continue
            # Separator rows like |:--|:--|:--|:--|
            if _re.fullmatch(r"\|[\s\-:|]+\|", s):
                seen_table_row = True
                continue
            if s.startswith("|") and s.count("|") >= 4:
                seen_table_row = True
                data_rows += 1
                continue
            # Anything else terminates the table.
            if seen_table_row:
                break
        if data_rows < min_rows:
            violations.append(
                f"{rp}: evidence-map has {data_rows} row(s), minimum {min_rows} "
                "required per §Z"
            )
    return violations


def _iter_lines(text: str):
    """Yield (start_offset, line_without_trailing_newline) for each line."""
    pos = 0
    for part in text.splitlines(keepends=True):
        raw = part.rstrip("\n\r")
        yield pos, raw
        pos += len(part)


def _discover_report_paths(site_run_root: pathlib.Path) -> list[pathlib.Path]:
    """Heuristic: accept either a single `audit-report.md`, or per-domain
    reports under common names — checked both flat under site_run_root and
    under site_run_root/audit-report/, since that's the convention every
    actual run in this repo uses (matches bin/analyze.py's
    `{env.out}/audit-report/{report_name}`)."""
    paths: list[pathlib.Path] = []
    candidate_dirs = (site_run_root, site_run_root / "audit-report")
    single_names = ("audit-report.md",)
    domain_names = (
        "performance-audit-report.md",
        "seo-audit-report.md",
        "security-audit-report.md",
        "accessibility-audit-report.md",
    )
    for name in single_names + domain_names:
        for d in candidate_dirs:
            p = d / name
            if p.exists():
                paths.append(p)
                break
    return paths


# ---------------------------------------------------------------------------


def report(results: list[GateResult], *, mode: str) -> tuple[int, int, int]:
    total = len(results)
    passed = sum(1 for r in results if r.ok)
    failed = total - passed
    blockers = sum(1 for r in results if not r.ok and r.gate.blocking)
    print(f"\ngate_check — mode={mode}")
    print(f"  gates evaluated: {total}")
    print(f"  passed:          {passed}")
    print(f"  failed:          {failed} ({blockers} blocking)")
    print()
    for r in results:
        tick = "✓" if r.ok else ("✗" if r.gate.blocking else "⚠")
        print(f"  {tick} [{r.gate.domain:>13}] {r.gate.artifact_relpath}")
        for err in r.errors:
            print(f"        → {err}")
    return total, passed, blockers


def main() -> int:
    # Windows consoles default stdout/stderr to cp1252, which can't encode
    # the ✓/✗/⚠ glyphs the report below prints — reconfigure defensively
    # rather than requiring callers to set PYTHONIOENCODING.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(prog="gate_check")
    parser.add_argument("--site-run-root", required=True)
    parser.add_argument("--schema-dir", required=True)
    parser.add_argument(
        "--mode",
        required=True,
        choices=[
            "outside_observer",
            "outside_observer+§N",
            "owner",
            "owner+§N",
        ],
    )
    parser.add_argument("--verbose", action="store_true")
    parser.add_argument(
        "--check-evidence-map",
        action="store_true",
        help="Also verify each domain report carries a §Z evidence-map "
        "table with ≥ 6 canon-source rows (advisory/non-blocking).",
    )
    parser.add_argument(
        "--evidence-map-min-rows",
        type=int,
        default=6,
        help="Minimum canon-source rows required in each §E table (default 6).",
    )
    args = parser.parse_args()

    site_run_root = pathlib.Path(args.site_run_root).resolve()
    schema_dir = pathlib.Path(args.schema_dir).resolve()

    if not _HAS_JSONSCHEMA and args.verbose:
        print(
            "warning: jsonschema not installed; using stdlib fallback "
            "(pip install jsonschema for strict draft-07 validation)",
            file=sys.stderr,
        )

    results = run(site_run_root, schema_dir, args.mode, verbose=args.verbose)
    _total, _passed, blockers = report(results, mode=args.mode)

    if args.check_evidence_map:
        report_paths = _discover_report_paths(site_run_root)
        if not report_paths:
            print(
                "\n§Z evidence-map: no audit-report.md or per-domain reports "
                "found under site-run root — skipping (will check at finalise "
                "time).",
                file=sys.stderr,
            )
        else:
            violations = check_evidence_map(
                report_paths, min_rows=args.evidence_map_min_rows
            )
            print(f"\n§Z evidence-map check ({len(report_paths)} report file(s)):")
            if not violations:
                print(f"  ✓ all reports carry ≥ {args.evidence_map_min_rows} "
                      "canon-source rows")
            else:
                for v in violations:
                    print(f"  ⚠ {v}")
                print(
                    "  (advisory — the §9.6 theatre penalty is panel-enforced)"
                )

    return 1 if blockers > 0 else 0


if __name__ == "__main__":
    sys.exit(main())
