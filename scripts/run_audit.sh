#!/usr/bin/env bash
# run_audit.sh — v1 end-to-end audit driver (step 1 of §CC).
#
# Produces the raw artifact bundle under $OUT/audit-data/ that
# tools/coverage_self_emit.py (step 2) and tools/gate_check.py (step 3)
# consume. This script does NOT invoke either — §CC keeps them explicit so
# CI / operators can inspect artifacts between phases.
#
# Present-but-blocked discipline (§X): when a probe can't run (missing tool,
# site unreachable, MITM egress, feature-absent) the script still writes a
# status: "BLK-*" artifact with a non-empty reason. gate_check.py treats
# those as passing. A silent absence would fail.
#
# Usage:
#   scripts/run_audit.sh --site <domain> \
#       --mode {outside_observer,outside_observer+§N,owner,owner+§N} \
#       --sources {open_internet_only,keyed} \
#       --throttle {lh-mobile,lh-desktop,clean,both} \
#       --out <site-run-root> \
#       [--sitemap <url>] \
#       [--allow-active-testing] \
#       [--scope-auth <path>]
#
# Exit codes:
#   0   everything produced (either FULL or BLK-* with reason)
#   2   argparse failure
#   3   --allow-active-testing without a valid --scope-auth file
#   4   site URL not resolvable (DNS / HEAD fail) — refuses to proceed

set -u
set -o pipefail

# ------------------------------------------------------------
# Arg parsing (no getopt — keep portable across macOS / Linux).
# ------------------------------------------------------------

SITE=""
MODE=""
SOURCES=""
THROTTLE="both"
OUT=""
SITEMAP=""
ALLOW_ACTIVE=0
SCOPE_AUTH=""

die() { echo "run_audit.sh: $*" >&2; exit 2; }

while [[ $# -gt 0 ]]; do
    case "$1" in
        --site) SITE="${2:-}"; shift 2 ;;
        --mode) MODE="${2:-}"; shift 2 ;;
        --sources) SOURCES="${2:-}"; shift 2 ;;
        --throttle) THROTTLE="${2:-}"; shift 2 ;;
        --out) OUT="${2:-}"; shift 2 ;;
        --sitemap) SITEMAP="${2:-}"; shift 2 ;;
        --allow-active-testing) ALLOW_ACTIVE=1; shift ;;
        --scope-auth) SCOPE_AUTH="${2:-}"; shift 2 ;;
        -h|--help)
            sed -n '3,30p' "$0" | sed 's/^# \{0,1\}//'
            exit 0 ;;
        *) die "unknown flag: $1" ;;
    esac
done

[[ -z "$SITE"    ]] && die "--site is required"
[[ -z "$MODE"    ]] && die "--mode is required"
[[ -z "$SOURCES" ]] && die "--sources is required"
[[ -z "$OUT"     ]] && die "--out is required"

case "$MODE" in
    outside_observer|outside_observer+§N|owner|owner+§N) : ;;
    *) die "--mode must be one of outside_observer | outside_observer+§N | owner | owner+§N" ;;
esac
case "$SOURCES" in
    open_internet_only|keyed) : ;;
    *) die "--sources must be open_internet_only | keyed" ;;
esac
case "$THROTTLE" in
    lh-mobile|lh-desktop|clean|both) : ;;
    *) die "--throttle must be lh-mobile | lh-desktop | clean | both" ;;
esac

# --allow-active-testing requires a scope-auth file per §6.5-N.
if [[ "$ALLOW_ACTIVE" == "1" ]]; then
    if [[ -z "$SCOPE_AUTH" || ! -f "$SCOPE_AUTH" ]]; then
        echo "run_audit.sh: --allow-active-testing requires --scope-auth <existing-file> (§6.5-N)" >&2
        exit 3
    fi
fi

# Absolute paths — the runner and tools expect them.
REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT_ABS="$(cd "$(dirname "$OUT")" 2>/dev/null && pwd)/$(basename "$OUT")" || OUT_ABS="$OUT"
if [[ ! -d "$(dirname "$OUT_ABS")" ]]; then
    mkdir -p "$(dirname "$OUT_ABS")"
fi
mkdir -p "$OUT_ABS/audit-data/perf" \
         "$OUT_ABS/audit-data/seo" \
         "$OUT_ABS/audit-data/security" \
         "$OUT_ABS/audit-data/a11y" \
         "$OUT_ABS/audit-data/open_sources_cache"

NOW_UTC="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
SITE_URL="https://${SITE}"

# Stable, deterministic-enough run_id: ISO-compact timestamp + short random
# nonce. Downstream tools (coverage_self_emit.py) copy this verbatim so a
# single audit run is traceable across artifacts.
RUN_ID_TS="$(date -u +%Y%m%dT%H%M%SZ)"
if command -v python3 >/dev/null 2>&1; then
    RUN_NONCE="$(python3 -c 'import secrets; print(secrets.token_hex(3))')"
else
    RUN_NONCE="$(printf '%06x' "$RANDOM$RANDOM")"
fi
RUN_ID="${SITE}-${RUN_ID_TS}-${RUN_NONCE}"

# sources_posture must be one of the enum values in
# mode_declaration.schema.json: open_internet_only | open_plus_keys |
# owner_inputs. The CLI flag --sources uses a shorter vocabulary; map it.
case "$SOURCES" in
    open_internet_only) SOURCES_POSTURE="open_internet_only" ;;
    keyed)              SOURCES_POSTURE="open_plus_keys"     ;;
    *)                  SOURCES_POSTURE="$SOURCES"           ;;
esac

# ------------------------------------------------------------
# Helpers
# ------------------------------------------------------------

# Write a present-but-blocked artifact with a reason. Delegates to
# tools/emit_blk_pass.py which synthesises a **schema-valid** skeleton per
# artifact — populating only the fields the target schema declares as
# `required`. A kitchen-sink writer (common fields across all schemas)
# violates `additionalProperties: false` and gate_check rejects it.
#
# Args: $1 = artifact relpath under audit-data/ (e.g. seo/big5_table.json)
#       $2 = non-empty reason string
write_blk_pass() {
    local relpath="$1"; local reason="$2"
    # Derive schema name from the basename (strip .json).
    local base="${relpath##*/}"
    local schema_name="${base%.json}"
    python3 "$REPO_ROOT/tools/emit_blk_pass.py" \
        --schema "$schema_name" \
        --schema-dir "$REPO_ROOT/schemas" \
        --out "$OUT_ABS/audit-data/$relpath" \
        --reason "$reason" >&2
}

# Invoke tools/coverage_self_emit.py to produce the mandatory
# coverage_self.json. If the universe or the emitter is missing, we cannot
# skeleton a valid coverage_self BLK-PASS (the schema requires minItems: 1
# arrays and populated domain blocks), so in that degraded case we write a
# structurally-valid zero-coverage placeholder with the universe_N values
# read from the pinned baseline. Either way, coverage_self.json exists and
# satisfies gate_check.
emit_coverage_self() {
    local universe="$REPO_ROOT/universe/v1_universe.json"
    local emitter="$REPO_ROOT/tools/coverage_self_emit.py"
    local site_run="$OUT_ABS"
    local cov_out="$OUT_ABS/audit-data/coverage_self.json"
    if [[ -f "$emitter" && -f "$universe" ]]; then
        if python3 "$emitter" \
                --universe "$universe" \
                --site-run "$site_run" >&2 ; then
            echo "[run_audit] coverage_self.json -> $cov_out" >&2
            return 0
        fi
        echo "[run_audit] coverage_self_emit.py failed — writing zero-coverage placeholder" >&2
    else
        echo "[run_audit] coverage_self emitter/universe missing — writing zero-coverage placeholder" >&2
    fi
    # Structural fallback: build a coverage_self.json that satisfies the
    # schema (minItems: 1 on each domain's items list; valid id pattern).
    python3 - "$cov_out" "$universe" "$OUT_ABS/audit-data/mode_declaration.json" <<'PY'
import json, pathlib, sys, datetime as dt, hashlib

cov_path, universe_path, mode_path = sys.argv[1:]
mode = json.loads(pathlib.Path(mode_path).read_text())
uni_file = pathlib.Path(universe_path)
try:
    universe = json.loads(uni_file.read_text())
    universe_sha = hashlib.sha256(uni_file.read_bytes()).hexdigest()
except Exception:
    universe = None
    universe_sha = "0" * 64

prefix = {"seo": "S", "performance": "P", "security": "C", "accessibility": "A"}
domains_out = {}
total_N = 0
for key in ("seo", "performance", "security", "accessibility"):
    if universe and key in universe.get("domains", {}):
        db = universe["domains"][key]
        N = db["universe_N"]
        # Produce one placeholder item per universe_N, distributed across
        # categories so ID patterns validate (^(S|P|C|A)\d+\.\d+$).
        items = []
        remaining = N
        for cat in db["categories"]:
            ci = cat["cat"]
            ni = cat["N"]
            for k in range(1, ni + 1):
                if remaining <= 0:
                    break
                items.append({
                    "id": f"{prefix[key]}{ci}.{k}",
                    "status": "NONE",
                    "evidence_path": None,
                    "reason": "run_aborted_before_measurement",
                })
                remaining -= 1
            if remaining <= 0:
                break
    else:
        N = 1
        items = [{
            "id": f"{prefix[key]}1.1",
            "status": "NONE",
            "evidence_path": None,
            "reason": "universe_baseline_unavailable",
        }]
    domains_out[key] = {
        "universe_N": N,
        "items": items,
        "counts": {
            "FULL": 0, "PART": 0, "BLK_PASS": 0,
            "BLK_OWNER": 0, "BLK_MITM": 0, "NONE": N,
        },
        "weighted_pct": 0.0,
        "ceilings": mode["ceilings"],
    }
    total_N += N

out = {
    "schema_version": "v1.0",
    "run_id": mode["run_id"],
    "generated_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "site": mode["site"],
    "mode": mode["mode"],
    "egress": mode["egress"],
    "sources_posture": mode["sources_posture"],
    "universe_sha": universe_sha,
    "domains": domains_out,
    "weighted_overall_pct": 0.0,
}
pathlib.Path(cov_path).parent.mkdir(parents=True, exist_ok=True)
pathlib.Path(cov_path).write_text(json.dumps(out, indent=2))
print(f"[run_audit] coverage_self placeholder -> {cov_path}", file=sys.stderr)
PY
}

# ------------------------------------------------------------
# 1. mode_declaration.json — FIRST thing, always.
# ------------------------------------------------------------

MODE_FILE="$OUT_ABS/audit-data/mode_declaration.json"

# Egress detection: HEAD against a neutral endpoint and check whether the
# TLS cert is issued by a well-known CA or an on-path MITM re-signer. We use
# `curl -vI` and grep the "issuer" line. Any non-recognised issuer is
# flagged as mitm-detected per §A.6.
EGRESS="unknown"
if command -v curl >/dev/null 2>&1; then
    egress_probe_out="$(curl -sSvI --max-time 8 https://www.google.com/ 2>&1 || true)"
    if echo "$egress_probe_out" | grep -qi 'issuer: .*(GTS\|Google Trust\|Google Internet\|DigiCert\|Sectigo\|Let.s Encrypt\|GlobalSign)'; then
        EGRESS="clean"
    elif echo "$egress_probe_out" | grep -qi 'issuer:'; then
        EGRESS="mitm-detected"
    else
        EGRESS="unknown"
    fi
fi

# Ceilings per plan Context — the four posture tiers. `absolute_this_posture`
# is the ceiling for this run's actual (mode, sources) combination.
CEIL_OUTSIDE=65
CEIL_PLUS_N=72
CEIL_OWNER=80
case "$MODE-$SOURCES_POSTURE" in
    outside_observer-open_internet_only)          CEIL_ABS="65" ;;
    outside_observer+§N-open_internet_only)       CEIL_ABS="72" ;;
    owner-open_internet_only)                     CEIL_ABS="80" ;;
    owner+§N-open_internet_only)                  CEIL_ABS="86" ;;
    *-open_plus_keys)                             CEIL_ABS="86" ;;
    *)                                            CEIL_ABS="65" ;;
esac

python3 - "$MODE_FILE" "$MODE" "$EGRESS" "$SOURCES_POSTURE" "$SITE" "$RUN_ID" \
        "$CEIL_OUTSIDE" "$CEIL_PLUS_N" "$CEIL_OWNER" "$CEIL_ABS" "$NOW_UTC" <<'PY'
import json, sys, pathlib
(path, mode, egress, sources_posture, site, run_id,
 c_outside, c_plus_n, c_owner, c_abs, now) = sys.argv[1:]
# Schema (mode_declaration.schema.json) declares additionalProperties: false
# and required = [schema_version, generated_at, site, run_id, mode, egress,
# sources_posture, ceilings]. ceilings.required = [outside, plus_N, owner,
# absolute_this_posture]. No `status` or `declared_coverage_path`.
pathlib.Path(path).write_text(json.dumps({
    "schema_version": "v1.0",
    "generated_at": now,
    "site": site,
    "run_id": run_id,
    "mode": mode,
    "egress": egress,
    "sources_posture": sources_posture,
    "ceilings": {
        "outside": float(c_outside),
        "plus_N": float(c_plus_n),
        "owner": float(c_owner),
        "absolute_this_posture": float(c_abs),
    },
}, indent=2))
PY

echo "[run_audit] wrote $MODE_FILE (mode=$MODE egress=$EGRESS sources_posture=$SOURCES_POSTURE run_id=$RUN_ID ceiling=${CEIL_ABS}%)"

# ------------------------------------------------------------
# 2. Site reachability — refuse to run probes on a dead target.
# ------------------------------------------------------------

if command -v curl >/dev/null 2>&1; then
    if ! curl -sSfI --max-time 12 "$SITE_URL" >/dev/null 2>&1; then
        echo "[run_audit] site unreachable: $SITE_URL" >&2
        # Emit BLK-PASS artifacts for every mandatory gate so discipline
        # holds. Removed (legality cleanup): config_leak_probe,
        # graphql_introspection — both are §N active probes that only run
        # with --allow-active-testing + --scope-auth.
        for rel in \
            perf/field_cwv.json perf/runtime_throttled.json \
            seo/big5_table.json seo/cannibalization.json seo/qrg_ratings.json \
            seo/writing_quality.json seo/topical_coverage.json seo/schema_id_graph.json \
            seo/rich_results_eligibility.json seo/wayback_history.json seo/cc_crawl_snapshot.json \
            security/sbom_probe.json security/cve_exposure.json \
            security/waf_fingerprint.json \
            security/consent_mode_trace.json security/minimization_audit.json \
            security/art13_completeness.json \
            a11y/keyboard_walk.json a11y/form_walker.json a11y/target_size_scan.json \
            a11y/contrast_runtime.json ; do
            write_blk_pass "$rel" "site_unreachable"
        done
        echo "[run_audit] emitted BLK-PASS artifacts for every mandatory gate"
        emit_coverage_self
        exit 4
    fi
fi

# ------------------------------------------------------------
# 3. Browser probe (runner) — throttle parity.
# ------------------------------------------------------------

RUNNER="$REPO_ROOT/runners/runtime_browser_probe_v1.js"
RUNNER_ARGS=(--url="$SITE_URL" --throttle="$THROTTLE" --out="$OUT_ABS/audit-data")
if [[ "$ALLOW_ACTIVE" == "1" ]]; then
    RUNNER_ARGS+=(--enable-active-testing)
fi

if command -v node >/dev/null 2>&1 && [[ -f "$RUNNER" ]]; then
    echo "[run_audit] runner: node $RUNNER ${RUNNER_ARGS[*]}"
    if ! node "$RUNNER" "${RUNNER_ARGS[@]}"; then
        echo "[run_audit] runner exited non-zero — emitting BLK-PASS fallbacks" >&2
        for rel in perf/runtime_throttled.json ; do
            [[ -f "$OUT_ABS/audit-data/$rel" ]] || \
                write_blk_pass "$rel" "runner_failed_or_missing_playwright"
        done
    fi
else
    echo "[run_audit] node runner unavailable — emitting BLK-PASS for runner-sourced gates" >&2
    write_blk_pass "perf/runtime_throttled.json" "node_runner_not_available"
fi

# gate_check expects perf/runtime_throttled.json; the runner (throttle
# ladder shared with the flat runtime_fast.json path) writes it flat under
# audit-data/. Mirror it into perf/ so the gate sees real data instead of
# reporting it missing.
if [[ -f "$OUT_ABS/audit-data/runtime_throttled.json" && ! -f "$OUT_ABS/audit-data/perf/runtime_throttled.json" ]]; then
    mkdir -p "$OUT_ABS/audit-data/perf"
    cp "$OUT_ABS/audit-data/runtime_throttled.json" "$OUT_ABS/audit-data/perf/runtime_throttled.json"
fi

# The runner has no a11y orchestrator yet (keyboard walk / form walker /
# target-size scan / contrast runtime) regardless of its own exit code —
# see runners/runtime_browser_probe_v1.js's own TODO on this. Stamp
# BLK-PASS unconditionally so these gates are present-but-blocked instead
# of silently absent (§X discipline), whether or not the runner succeeded.
for rel in \
    a11y/keyboard_walk.json a11y/form_walker.json \
    a11y/target_size_scan.json a11y/contrast_runtime.json ; do
    [[ -f "$OUT_ABS/audit-data/$rel" ]] || \
        write_blk_pass "$rel" "a11y_orchestrator_not_implemented_in_runner"
done

# ------------------------------------------------------------
# 4. Open-sources fetchers (Python) — PSI, OSV, Observatory, SSL Labs,
#    crt.sh, Wayback, Common Crawl, schema.org validator, RRT public.
#    Each fetcher is responsible for BLK-PASS on its own rate-limit.
# ------------------------------------------------------------

FETCHERS="$REPO_ROOT/tools/open_sources_fetchers.py"
if [[ -f "$FETCHERS" ]] && command -v python3 >/dev/null 2>&1; then
    CACHE="$OUT_ABS/audit-data/open_sources_cache"
    export OPEN_SOURCES_CACHE_DIR="$CACHE"

    python3 - "$SITE" "$OUT_ABS/audit-data" "$REPO_ROOT/tools" <<'PY'
import json, pathlib, sys, traceback
site, out_data, tools_dir = sys.argv[1:]
sys.path.insert(0, tools_dir)

out = pathlib.Path(out_data)
try:
    import open_sources_fetchers as osf
except Exception as e:
    print(f"[run_audit] open_sources_fetchers import failed: {e}", file=sys.stderr)
    sys.exit(0)  # BLK-PASS fallbacks will be emitted by later steps

import subprocess

def _emit_blk(rel, reason):
    # Reuse the proven schema-aware skeleton writer (emit_blk_pass.py)
    # instead of a hand-rolled shape — the generic {"entries": []} stub
    # used here previously does not match most artifact schemas
    # (additionalProperties: false rejects it).
    schema_name = pathlib.Path(rel).stem
    p = out / rel
    subprocess.run([sys.executable, str(pathlib.Path(tools_dir) / "emit_blk_pass.py"),
                     "--schema", schema_name,
                     "--schema-dir", str(pathlib.Path(tools_dir).parent / "schemas"),
                     "--out", str(p),
                     "--reason", reason], check=False)
    print(f"[run_audit] open-sources BLK-PASS -> {rel} ({reason})", file=sys.stderr)

def _emit_ok(rel, result):
    p = out / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    obj = result.to_dict() if hasattr(result, "to_dict") else result
    p.write_text(json.dumps(obj, indent=2))
    print(f"[run_audit] open-sources -> {rel}", file=sys.stderr)

def _emit_shaped(rel, obj):
    p = out / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, indent=2))
    print(f"[run_audit] open-sources -> {rel} (status={obj.get('status')})", file=sys.stderr)

import datetime as _dt
def _now():
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

_ALLOWED_METRICS = {
    "LARGEST_CONTENTFUL_PAINT_MS", "INTERACTION_TO_NEXT_PAINT",
    "CUMULATIVE_LAYOUT_SHIFT_SCORE", "FIRST_CONTENTFUL_PAINT_MS",
    "EXPERIMENTAL_TIME_TO_FIRST_BYTE",
}

def _transform_field_cwv(result, site):
    # field_cwv.schema.json wants a flat {status, source, url,
    # loadingExperience, originLoadingExperience} shape, not the raw
    # FetchResult envelope (which carries body/http_status/etc that
    # additionalProperties:false rejects).
    base = {"schema_version": "v1.0", "generated_at": _now(),
            "source": "psi_unkeyed", "url": f"https://{site}/"}
    if not result.ok or not isinstance(result.body, dict):
        reason = ("psi_quota_exhausted" if result.http_status == 429
                   else f"psi_unavailable: {result.error}")
        return {**base, "status": "BLK-PASS", "reason": reason}
    body = result.body
    le, ole = body.get("loadingExperience"), body.get("originLoadingExperience")
    if not le and not ole:
        return {**base, "status": "BLK-PASS", "reason": "insufficient_field_data"}
    def conv(block):
        metrics = {}
        for k, v in (block.get("metrics") or {}).items():
            if k in _ALLOWED_METRICS:
                metrics[k] = {"percentile": v.get("percentile"),
                              "category": v.get("category"),
                              "distributions": v.get("distributions")}
        return {"overall_category": block.get("overall_category", "NONE"), "metrics": metrics}
    out_obj = {**base, "status": "FULL", "strategy": "mobile"}
    if le:
        out_obj["loadingExperience"] = conv(le)
    if ole:
        out_obj["originLoadingExperience"] = conv(ole)
    return out_obj

def _transform_wayback(result):
    # wayback_history.schema.json wants rows grouped by URL with
    # first/last/snapshot-count, not the raw CDX table-of-arrays.
    base = {"schema_version": "v1.0", "generated_at": _now(), "source": "web.archive.org"}
    if not result.ok or not isinstance(result.body, list):
        return {**base, "status": "BLK-PASS", "reason": f"wayback_unavailable: {result.error}"}
    raw = result.body
    if len(raw) < 2:
        return {**base, "status": "BLK-PASS", "reason": "no_snapshots_found"}
    header = raw[0]
    idx = {name: i for i, name in enumerate(header)}
    by_url: dict = {}
    for row in raw[1:]:
        url = row[idx.get("original", 2)]
        rec = by_url.setdefault(url, {"timestamps": [], "codes": set(), "mimes": set()})
        rec["timestamps"].append(row[idx.get("timestamp", 1)])
        try:
            rec["codes"].add(int(row[idx.get("statuscode", 4)]))
        except (ValueError, IndexError):
            pass
        rec["mimes"].add(row[idx.get("mimetype", 3)])
    rows_out = []
    for url, rec in by_url.items():
        ts = sorted(rec["timestamps"])
        rows_out.append({
            "url": url, "timestamps": ts,
            "first_seen": ts[0] if ts else None,
            "last_seen": ts[-1] if ts else None,
            "snapshots_count": len(ts),
            "status_codes_seen": sorted(rec["codes"]),
            "mime_types_seen": sorted(rec["mimes"]),
        })
    return {**base, "status": "FULL", "rows": rows_out}

SHAPED_TRANSFORMS = {
    "perf/field_cwv.json": lambda result: _transform_field_cwv(result, site),
    "seo/wayback_history.json": _transform_wayback,
}

for rel, attr, kwargs, blk_reason in [
    ("perf/field_cwv.json", "fetch_psi", {"url": f"https://{site}/"}, "psi_unavailable"),
    ("security/waf_fingerprint.json", "fetch_waf_fingerprint", {"host": site}, "waf_fingerprint_unavailable"),
    ("seo/wayback_history.json", "fetch_wayback_cdx", {"url_pattern": f"{site}/*"}, "wayback_unavailable"),
    ("seo/cc_crawl_snapshot.json", "fetch_common_crawl", {"domain": site}, "common_crawl_unavailable"),
]:
    fn = getattr(osf, attr, None)
    if not fn:
        _emit_blk(rel, f"{attr}_not_exported")
        continue
    try:
        result = fn(**kwargs)
        if rel in SHAPED_TRANSFORMS:
            _emit_shaped(rel, SHAPED_TRANSFORMS[rel](result))
        else:
            _emit_ok(rel, result)
    except Exception as e:
        print(f"[run_audit] {attr} raised: {e}", file=sys.stderr)
        _emit_blk(rel, blk_reason)
PY
else
    echo "[run_audit] open_sources_fetchers.py unavailable — BLK-PASS for open-sources artifacts" >&2
fi

# ------------------------------------------------------------
# 5. SEO topical clustering (P5 deliverable).
# ------------------------------------------------------------

TC="$REPO_ROOT/tools/seo_topical_cluster.py"
if [[ -f "$TC" ]]; then
    if [[ -z "$SITEMAP" ]]; then
        SITEMAP="https://${SITE}/sitemap.xml"
    fi
    mkdir -p "$OUT_ABS/audit-data/seo/pages_cache"
    if ! python3 "$TC" \
            --sitemap "$SITEMAP" \
            --pages-cache "$OUT_ABS/audit-data/seo/pages_cache" \
            --out "$OUT_ABS/audit-data/seo/topical_coverage.json" ; then
        echo "[run_audit] topical-cluster failed — writing BLK-PASS" >&2
        write_blk_pass "seo/topical_coverage.json" \
            "seo_topical_cluster_failed"
    fi
fi

# ------------------------------------------------------------
# 6. Close remaining mandatory artifacts with BLK-PASS so gate_check
#    can count present-but-blocked for anything this script hasn't
#    produced directly. The runner + open-sources writers already
#    cover ~15 of the 27 mandatory gates; the rest are prose-probe
#    gates the operator runs separately.
# ------------------------------------------------------------

for rel in \
    seo/big5_table.json seo/cannibalization.json seo/qrg_ratings.json \
    seo/writing_quality.json seo/schema_id_graph.json seo/rich_results_eligibility.json \
    security/sbom_probe.json security/cve_exposure.json \
    security/consent_mode_trace.json \
    security/minimization_audit.json security/art13_completeness.json ; do
    if [[ ! -f "$OUT_ABS/audit-data/$rel" ]]; then
        write_blk_pass "$rel" \
            "scripted_probe_pending — run the domain-specific prompt to produce this artifact"
    fi
done

# ------------------------------------------------------------
# 7. coverage_self.json — mandatory per §Y; gate_check demands it.
#    We invoke the real emitter here (not just operator step 2) so the
#    happy path produces a fully green gate_check without extra manual
#    commands. Operators can still re-run coverage_self_emit.py after
#    adding detection_rules or re-running probes; this is a baseline.
# ------------------------------------------------------------

emit_coverage_self

echo
echo "[run_audit] step 1 complete."
echo "  out:            $OUT_ABS"
echo "  mode:           $MODE"
echo "  egress:         $EGRESS"
echo "  sources:        $SOURCES_POSTURE"
echo "  throttle:       $THROTTLE"
echo "  run_id:         $RUN_ID"
echo "  next: python3 tools/gate_check.py --site-run-root $OUT_ABS --schema-dir schemas --mode $MODE --check-evidence-map"
