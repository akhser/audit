#!/usr/bin/env python3
"""bin/analyze.py — single entry point for a full v5 audit.

Usage:
    python3 bin/analyze.py <site>
    python3 bin/analyze.py botanic.com.pl
    python3 bin/analyze.py https://example.com --mode outside_observer
    python3 bin/analyze.py example.com --domains seo,security

What it does end-to-end (no mocks, all real):

    Phase 0  sanity: site reachable? claude CLI present? Playwright installed?
                     (auto-install Playwright if missing)
    Phase 1  scripts/run_audit.sh → runtime probe (3 clean + 3 throttled runs)
                                  + open-sources fetchers
                                  + mode_declaration.json
                                  + BLK-PASS stubs for every gate
    Phase 2  For each of {seo, performance, security, accessibility} in parallel:
               claude -p <prompt>  --permission-mode bypassPermissions
                                   --add-dir <site-run-root>
             The LLM reads audit-data/, overwrites the BLK-PASS stubs with real
             content, and writes audit-report/<domain>-audit-report.md.
    Phase 3  re-emit coverage_self.json (now with real FULL/PART/BLK-OWNER statuses)
    Phase 4  gate_check.py — must exit 0.
    Phase 5  integrated_review_summary.md + strict_panel_30_rescored.md + v4_vs_v5_delta.md
             via one final claude -p pass that reads every per-domain report.
    Phase 6  print a compact final summary table.

Design notes:
    * Sequential runner (Phase 1) then concurrent LLMs (Phase 2).
    * Each LLM invocation streams its stdout to sites/<site>/v5/logs/<domain>.log
      so you can tail it in a second pane.
    * Idempotent: re-running on the same site reuses Phase 1 output unless
      --force-runner is set; --force-llm re-invokes LLMs even if the artifacts
      already read FULL.
    * Legality-clean: exactly the same constraints as elite-additions-v5.md §AA.
      §N flags (--allow-active-testing, --scope-auth) pass through to the
      invoked prompts unchanged.

Exit codes:
    0   full success — all gates pass, coverage_self.json emitted
    1   runner failure (Phase 1)
    2   one or more LLM domain runs failed
    3   gate_check found blocking failures
    4   environment not ready (claude missing, site unreachable, etc.)
"""
from __future__ import annotations

import argparse
import concurrent.futures as _f
import dataclasses
import datetime as _dt
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import textwrap
import time
import urllib.request

# Resolve repo root as the parent of bin/
REPO = pathlib.Path(__file__).resolve().parent.parent


# --------------------------------------------------------------------------- #
# Config
# --------------------------------------------------------------------------- #

DOMAIN_PROMPTS: dict[str, str] = {
    "seo":            "seo-audit-prompt-v3.5.md",
    "performance":    "performance-audit-prompt-v7.5.md",
    "security":       "security-audit-prompt-v6.5.md",
    "accessibility":  "accessibility-audit-prompt-v1.1.md",
}

DOMAIN_REPORT_NAME: dict[str, str] = {
    "seo":           "seo-audit-report.md",
    "performance":   "performance-audit-report.md",
    "security":      "security-audit-report.md",
    "accessibility": "accessibility-audit-report.md",
}


@dataclasses.dataclass
class Env:
    site: str                    # host-only form, e.g. "botanic.com.pl"
    url: str                     # full URL, e.g. "https://botanic.com.pl"
    out: pathlib.Path            # sites/<site>/v5
    mode: str                    # outside_observer | outside_observer+§N | owner | owner+§N
    sources: str                 # open_internet_only | keyed
    domains: list[str]
    parallel: int        # number of concurrent LLM workers (1 = serial)
    force_runner: bool
    force_llm: bool
    dry_run: bool
    claude_bin: str
    model: str | None
    skip_integration: bool
    allow_active_testing: bool
    scope_auth: str | None


# --------------------------------------------------------------------------- #
# Logging helpers
# --------------------------------------------------------------------------- #

def _ts() -> str:
    return _dt.datetime.now().strftime("%H:%M:%S")


def log(section: str, msg: str) -> None:
    print(f"[{_ts()}] [{section}] {msg}", flush=True)


def log_err(section: str, msg: str) -> None:
    print(f"[{_ts()}] [{section}] ERROR: {msg}", file=sys.stderr, flush=True)


# --------------------------------------------------------------------------- #
# Phase 0 — environment sanity
# --------------------------------------------------------------------------- #

def _normalise_site(raw: str) -> tuple[str, str]:
    """Return (host, full_url)."""
    raw = raw.strip()
    if raw.startswith(("http://", "https://")):
        url = raw.rstrip("/")
        host = re.sub(r"^https?://", "", url).split("/", 1)[0]
    else:
        host = raw.split("/", 1)[0]
        url = f"https://{host}"
    return host, url


def _reachable(url: str, timeout: float = 15.0) -> tuple[bool, int | None, str]:
    """HEAD-then-GET liveness probe — no auth, no cookies."""
    req = urllib.request.Request(url, method="HEAD",
                                 headers={"User-Agent": "v5-analyze/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return True, r.status, ""
    except Exception as he:
        # Some sites 405 HEAD — fall back to GET.
        try:
            req2 = urllib.request.Request(url, method="GET",
                                          headers={"User-Agent": "v5-analyze/1.0"})
            with urllib.request.urlopen(req2, timeout=timeout) as r:
                return True, r.status, ""
        except Exception as ge:
            return False, None, f"HEAD: {he!r}; GET: {ge!r}"


def _have(cmd: str) -> bool:
    return shutil.which(cmd) is not None


def _claude_env() -> dict:
    """Env for `claude -p` subprocess.

    Strips BUN_OPTIONS because Claude Code CLI (Bun-bundled binary on macOS
    as of v2.1.32) passes `--use-system-ca` from BUN_OPTIONS into its
    internal arg parser, which rejects it with
    `error: unknown option '--use-system-ca'`. This causes every `claude -p`
    to exit before producing any output. Observed 2026-04-24.
    """
    e = os.environ.copy()
    e.pop("BUN_OPTIONS", None)
    return e


def _ensure_playwright(env: Env) -> bool:
    """Auto-install Playwright + Chromium if missing.
    Returns True if Playwright is runnable afterwards; False on hard failure.
    """
    probe = REPO / "runners" / "runtime_browser_probe_v5.js"
    if not probe.exists():
        log_err("env", f"probe not found at {probe}")
        return False

    check = subprocess.run(
        ["node", "-e", "require('playwright').chromium; console.log('ok')"],
        cwd=str(REPO), capture_output=True, text=True, timeout=30,
    )
    if check.returncode == 0 and "ok" in check.stdout:
        log("env", "playwright present")
        return True

    log("env", "playwright missing — installing (npm i playwright + chromium)")
    if env.dry_run:
        log("env", "[dry-run] would: npm install playwright && npx playwright install chromium")
        return True

    npm_i = subprocess.run(
        ["npm", "install", "--no-audit", "--no-fund", "playwright"],
        cwd=str(REPO), text=True, timeout=900,
    )
    if npm_i.returncode != 0:
        log_err("env", "npm install playwright failed")
        return False

    pw_i = subprocess.run(
        ["npx", "--yes", "playwright", "install", "chromium"],
        cwd=str(REPO), text=True, timeout=900,
    )
    if pw_i.returncode != 0:
        log_err("env", "playwright install chromium failed")
        return False

    re_check = subprocess.run(
        ["node", "-e", "require('playwright').chromium; console.log('ok')"],
        cwd=str(REPO), capture_output=True, text=True, timeout=30,
    )
    if re_check.returncode == 0 and "ok" in re_check.stdout:
        log("env", "playwright installed")
        return True
    log_err("env", "playwright still not resolvable after install")
    return False


def phase0(env: Env) -> bool:
    log("phase0", f"site={env.site} url={env.url} mode={env.mode} sources={env.sources}")
    log("phase0", f"domains={','.join(env.domains)} parallel={env.parallel} "
                  f"(N domain LLMs at once; default 1 after 2026-04-24 Jetsam OOM)")
    log("phase0", f"out={env.out}")

    # claude CLI
    if not _have(env.claude_bin):
        log_err("phase0",
                f"'{env.claude_bin}' not found on PATH — required for LLM phase. "
                f"Install: https://docs.claude.com/en/docs/claude-code. "
                f"Override with --claude-bin if the binary has a different name.")
        return False
    log("phase0", f"claude CLI: {shutil.which(env.claude_bin)}")

    # node + python
    for c in ("node", "python3", "npm"):
        if not _have(c):
            log_err("phase0", f"'{c}' not found on PATH")
            return False

    # reachability
    ok, status, reason = _reachable(env.url)
    if not ok:
        log_err("phase0", f"site unreachable: {reason}")
        log("phase0", "will still run, but expect BLK-PASS everywhere")
    else:
        log("phase0", f"site reachable (HTTP {status})")

    # Playwright — needed for both Phase 1 probe AND Phase 2 A11y prompt
    if "performance" in env.domains or "accessibility" in env.domains:
        if not _ensure_playwright(env):
            log_err("phase0", "Playwright not available — perf + a11y will degrade to BLK-PASS")
            # don't fail hard — allow BLK-PASS discipline to record the gap

    env.out.mkdir(parents=True, exist_ok=True)
    (env.out / "logs").mkdir(exist_ok=True)
    (env.out / "audit-data").mkdir(exist_ok=True)
    (env.out / "audit-report").mkdir(exist_ok=True)

    return True


# --------------------------------------------------------------------------- #
# Phase 1 — deterministic runner
# --------------------------------------------------------------------------- #

def phase1_runner(env: Env) -> bool:
    marker = env.out / "audit-data" / "mode_declaration.json"
    if marker.exists() and not env.force_runner:
        log("phase1", f"reusing existing runner output at {marker} (--force-runner to redo)")
        return True

    cmd = [
        "bash", str(REPO / "scripts" / "run_audit.sh"),
        "--site", env.site,
        "--mode", env.mode,
        "--sources", env.sources,
        "--throttle", "both",
        "--out", str(env.out),
    ]
    if env.allow_active_testing:
        cmd.append("--allow-active-testing")
        if env.scope_auth:
            cmd += ["--scope-auth", env.scope_auth]

    log("phase1", f"exec: {' '.join(cmd)}")
    if env.dry_run:
        return True

    log_path = env.out / "logs" / "phase1_runner.log"
    with log_path.open("wb") as f:
        p = subprocess.run(cmd, cwd=str(REPO), stdout=f, stderr=subprocess.STDOUT)
    if p.returncode != 0:
        log_err("phase1", f"runner exit={p.returncode} (see {log_path})")
        return False
    log("phase1", f"runner ok (log: {log_path})")
    return True


# --------------------------------------------------------------------------- #
# Phase 2 — per-domain LLM invocation
# --------------------------------------------------------------------------- #

def _domain_prompt_text(env: Env, domain: str) -> str:
    """Compose the prompt fed to `claude -p` for one domain.

    The system-level spec for each domain lives in its own file (e.g.
    seo-audit-prompt-v3.5.md). This wrapper tells the LLM which site and
    which output dir to operate on, and enforces the BLK-PASS overwrite
    discipline.
    """
    prompt_file = DOMAIN_PROMPTS[domain]
    report_name = DOMAIN_REPORT_NAME[domain]

    return textwrap.dedent(f"""\
        You are running the v5 {domain.upper()} audit on a live site.

        Site:              {env.url}
        Site (host):       {env.site}
        Site-run root:     {env.out}
        Mode:              {env.mode}
        Sources posture:   {env.sources}

        Your full specification is in the file below. READ IT FIRST, cover to
        cover, before taking any action. It defines every gate, every required
        JSON artifact, every schema, and every legality constraint:

            {prompt_file}

        Additional mandatory reading (global gates):
            elite-additions-v5.md
            global-review-criteria-v1.5.md

        Working rules:

        1. Phase 1 (deterministic runner) has already emitted:
             - {env.out}/audit-data/mode_declaration.json   (authoritative)
             - {env.out}/audit-data/coverage_self.json      (will be re-emitted)
             - {env.out}/audit-data/runtime_fast.json
             - {env.out}/audit-data/perf/runtime_throttled.json
             - {env.out}/audit-data/throttle_parity.json
             - {env.out}/audit-data/{domain if domain != 'performance' else 'perf'}/*.json
               (placeholders with status:"BLK-PASS" reason:"scripted_probe_pending")

           Your job is to REPLACE the BLK-PASS stubs for the {domain} domain
           with real content derived from the live site + the runner outputs
           + open-sources fetchers. Use WebFetch, Bash, Read, Write, Edit
           freely. Every artifact you write MUST validate against its schema
           in schemas/.

        2. Every domain-mandated gate in the spec's §X table MUST exist and
           be schema-valid on disk when you finish. BLK-PASS / BLK-OWNER is
           allowed only with an explicit `reason` field explaining why no
           FULL evidence was collectable from open sources. Silent absence
           is a §9 shortcut.

        3. After populating the JSON artifacts, render the analyst report:
             {env.out}/audit-report/{report_name}
           Opening block must be the §Mode declaration verbatim from
           mode_declaration.json. Evidence-map table (§Z) must cite
           universe_v5 item IDs and artifact paths.

        4. Legality: follow elite-additions-v5.md §AA strictly. The open-
           sources host allowlist is binding. No RRT HTML-scraping, no config-
           leak HEAD probing, no XSS canary, no GraphQL introspection POSTs
           (all those are §N-only and require --allow-active-testing which
           is {'ON' if env.allow_active_testing else 'OFF'} for this run).

        5. When done, end your response with exactly the line:
             {domain.upper()} AUDIT COMPLETE

        Begin now.
        """).rstrip() + "\n"


def phase2_one_domain(env: Env, domain: str) -> tuple[str, bool, str]:
    """Invoke `claude -p` for one domain. Returns (domain, ok, log_path)."""
    log_path = env.out / "logs" / f"phase2_{domain}.log"
    prompt_text = _domain_prompt_text(env, domain)
    (env.out / "logs" / f"phase2_{domain}.prompt.txt").write_text(prompt_text)

    cmd = [env.claude_bin, "-p",
           "--permission-mode", "bypassPermissions",
           "--add-dir", str(REPO),
           "--add-dir", str(env.out)]
    if env.model:
        cmd += ["--model", env.model]

    log("phase2", f"[{domain}] starting (log: {log_path.name})")
    if env.dry_run:
        log("phase2", f"[{domain}] [dry-run] cmd: {' '.join(cmd)} <<<prompt>>>")
        return domain, True, str(log_path)

    t0 = time.time()
    with log_path.open("wb") as lf:
        lf.write(f"# prompt ({len(prompt_text)} bytes)\n".encode())
        lf.write(prompt_text.encode())
        lf.write(b"\n\n# === claude -p output ===\n")
        lf.flush()
        try:
            p = subprocess.run(cmd, cwd=str(REPO), input=prompt_text,
                               text=True, stdout=lf, stderr=subprocess.STDOUT,
                               env=_claude_env(),
                               timeout=60 * 90)  # 90-min hard cap per domain
        except subprocess.TimeoutExpired:
            log_err("phase2", f"[{domain}] timeout after 90min")
            return domain, False, str(log_path)
    dt = int(time.time() - t0)
    ok = p.returncode == 0
    log("phase2", f"[{domain}] done in {dt}s exit={p.returncode}")
    return domain, ok, str(log_path)


def phase2(env: Env) -> dict[str, bool]:
    """Run domain LLMs with env.parallel concurrent workers.

    Note: keep this <=2 on 32GB macs with IntelliJ/VM/Chrome running —
    each `claude -p` carries Node+Bun runtime + full prompt+reply context
    (~2–3 GB peak); 4-wide fan-out on 2026-04-24 triggered Jetsam OOM.
    """
    results: dict[str, bool] = {}
    workers = max(1, min(env.parallel, len(env.domains)))
    if workers > 1:
        with _f.ThreadPoolExecutor(max_workers=workers) as ex:
            futs = {ex.submit(phase2_one_domain, env, d): d for d in env.domains}
            for fut in _f.as_completed(futs):
                d, ok, _ = fut.result()
                results[d] = ok
    else:
        for d in env.domains:
            _d, ok, _ = phase2_one_domain(env, d)
            results[_d] = ok
    return results


# --------------------------------------------------------------------------- #
# Phase 3 — re-emit coverage_self.json
# --------------------------------------------------------------------------- #

def phase3(env: Env) -> bool:
    cmd = ["python3", str(REPO / "tools" / "coverage_self_emit.py"),
           "--universe", str(REPO / "universe" / "v5_universe.json"),
           "--site-run", str(env.out)]
    log("phase3", f"exec: {' '.join(cmd)}")
    if env.dry_run:
        return True
    p = subprocess.run(cmd, cwd=str(REPO), text=True)
    return p.returncode == 0


# --------------------------------------------------------------------------- #
# Phase 4 — gate_check
# --------------------------------------------------------------------------- #

def phase4(env: Env) -> tuple[bool, dict]:
    cmd = ["python3", str(REPO / "tools" / "gate_check.py"),
           "--site-run-root", str(env.out),
           "--schema-dir", str(REPO / "schemas"),
           "--mode", env.mode,
           "--check-evidence-map"]
    log("phase4", f"exec: {' '.join(cmd)}")
    if env.dry_run:
        return True, {}
    p = subprocess.run(cmd, cwd=str(REPO), capture_output=True, text=True)
    sys.stdout.write(p.stdout)
    sys.stdout.write(p.stderr)
    # Parse the "gates evaluated / passed / failed" trailer.
    summary = {"passed": None, "failed": None, "evaluated": None}
    for line in p.stdout.splitlines():
        m = re.match(r"\s*(gates evaluated|passed|failed):\s*(\d+)", line)
        if m:
            key = m.group(1).split()[-1]
            summary[key] = int(m.group(2))
    return p.returncode == 0, summary


# --------------------------------------------------------------------------- #
# Phase 5 — integration (cross-domain)
# --------------------------------------------------------------------------- #

def phase5_integration(env: Env) -> bool:
    if env.skip_integration:
        log("phase5", "skipped by flag")
        return True
    log_path = env.out / "logs" / "phase5_integration.log"
    prompt = textwrap.dedent(f"""\
        Produce the v5 cross-domain integration artifacts for site {env.url}.

        Site-run root: {env.out}

        Read every file under {env.out}/audit-report/ and
        {env.out}/audit-data/coverage_self.json. Then write, in the same
        audit-report/ directory:

          1. integrated_review_summary.md   — one-page executive summary
             citing each domain's top 3 findings, overall weighted coverage,
             and the biggest open ticket.
          2. strict_panel_30_rescored.md    — 30-expert panel rescoring that
             cites coverage_self.json and refuses to award FULL to any item
             the file declares NONE or BLK-*.
          3. v4_vs_v5_delta.md              — honest delta vs the prior v4
             run at sites/{env.site}/v4/ (coverage %, new findings, removed
             findings, methodology deltas).

        Follow elite-additions-v5.md §Z (evidence-map) and §AA (open-sources).
        Every rescored row must cite a coverage_self.json line.

        When done, end with exactly: INTEGRATION COMPLETE
        """).rstrip() + "\n"

    cmd = [env.claude_bin, "-p",
           "--permission-mode", "bypassPermissions",
           "--add-dir", str(REPO),
           "--add-dir", str(env.out)]
    if env.model:
        cmd += ["--model", env.model]

    log("phase5", f"starting integration (log: {log_path.name})")
    if env.dry_run:
        return True
    with log_path.open("wb") as lf:
        lf.write(prompt.encode())
        lf.write(b"\n\n# === claude -p output ===\n")
        lf.flush()
        try:
            p = subprocess.run(cmd, cwd=str(REPO), input=prompt,
                               text=True, stdout=lf, stderr=subprocess.STDOUT,
                               env=_claude_env(),
                               timeout=60 * 45)
        except subprocess.TimeoutExpired:
            log_err("phase5", "integration timeout (45min)")
            return False
    log("phase5", f"integration exit={p.returncode}")
    return p.returncode == 0


# --------------------------------------------------------------------------- #
# Phase 6 — final summary
# --------------------------------------------------------------------------- #

def phase6_summary(env: Env, phase2_res: dict, gates_ok: bool, gate_summary: dict) -> None:
    print()
    print("=" * 72)
    print(f"v5 AUDIT — {env.site} — {env.mode} / {env.sources}")
    print("=" * 72)

    # Per-domain status.
    print("\nPer-domain LLM runs:")
    for d in env.domains:
        ok = phase2_res.get(d, False)
        print(f"  {'OK ' if ok else 'FAIL'}  {d:13s}  log: logs/phase2_{d}.log")

    # Gate summary
    print("\nGates:")
    if gate_summary:
        print(f"  evaluated: {gate_summary.get('evaluated')}   "
              f"passed: {gate_summary.get('passed')}   "
              f"failed: {gate_summary.get('failed')}   "
              f"overall: {'OK' if gates_ok else 'FAIL'}")
    else:
        print("  (gate_check not run)")

    # coverage_self.json
    cov = env.out / "audit-data" / "coverage_self.json"
    if cov.exists():
        try:
            d = json.loads(cov.read_text())
            print("\nCoverage (from coverage_self.json):")
            for block in d.get("by_domain", []):
                print(f"  {block['domain']:13s}  "
                      f"weighted={block['weighted_pct']:5.1f}%   "
                      f"FULL={block['full']:>3} "
                      f"PART={block['part']:>3} "
                      f"BLK-OWNER={block.get('blk_owner',0):>3} "
                      f"BLK-MITM={block.get('blk_mitm',0):>3} "
                      f"NONE={block['none']:>3}")
            print(f"\n  OVERALL weighted: {d.get('overall_weighted_pct')}%")
        except Exception as e:
            log_err("phase6", f"coverage_self.json parse: {e}")

    # Artifact paths
    print("\nArtifacts:")
    print(f"  {env.out}/audit-report/")
    print(f"  {env.out}/audit-data/coverage_self.json")
    print(f"  {env.out}/audit-data/mode_declaration.json")
    print(f"  {env.out}/logs/")
    print()


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #

def _parse_domains(raw: str) -> list[str]:
    picked = [x.strip() for x in raw.split(",") if x.strip()]
    for p in picked:
        if p not in DOMAIN_PROMPTS:
            raise SystemExit(f"--domains: unknown domain '{p}'. "
                             f"Valid: {','.join(DOMAIN_PROMPTS)}")
    return picked


def parse_args(argv: list[str] | None = None) -> Env:
    ap = argparse.ArgumentParser(
        prog="analyze.py",
        description="Single entry point for a full v5 audit.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    ap.add_argument("site", help="host or URL, e.g. botanic.com.pl or https://example.com")
    ap.add_argument("--out", default=None,
                    help="output dir (default: sites/<site>/v5)")
    ap.add_argument("--mode",
                    default="outside_observer",
                    choices=["outside_observer", "outside_observer+§N", "owner", "owner+§N"])
    ap.add_argument("--sources", default="open_internet_only",
                    choices=["open_internet_only", "keyed"])
    ap.add_argument("--domains", default="seo,performance,security,accessibility",
                    help="comma-separated subset (default: all 4)")
    ap.add_argument("--parallel", type=int, default=1, metavar="N",
                    help="how many domain LLMs to run in parallel (default: 1 — "
                         "serial; observed Jetsam OOM at N=4 on 32GB mac with "
                         "IntelliJ+VM+Chrome. Raise only if you know you have "
                         "~3GB headroom per extra worker.)")
    ap.add_argument("--sequential", action="store_true",
                    help="(legacy alias) equivalent to --parallel 1")
    ap.add_argument("--force-runner", action="store_true",
                    help="redo Phase 1 even if mode_declaration.json already exists")
    ap.add_argument("--force-llm", action="store_true",
                    help="re-invoke LLMs even if domain artifacts already read FULL")
    ap.add_argument("--dry-run", action="store_true",
                    help="print plan, execute nothing")
    ap.add_argument("--claude-bin", default="claude",
                    help="path to claude CLI (default: look up 'claude' on PATH)")
    ap.add_argument("--model", default=None,
                    help="override model passed to claude -p (default: CLI default)")
    ap.add_argument("--skip-integration", action="store_true",
                    help="skip Phase 5 integration (strict panel + delta)")
    ap.add_argument("--allow-active-testing", action="store_true",
                    help="pass §N to the runner — requires --scope-auth")
    ap.add_argument("--scope-auth", default=None,
                    help="signed scope-auth file (required with --allow-active-testing)")
    a = ap.parse_args(argv)

    if a.allow_active_testing and not a.scope_auth:
        ap.error("--allow-active-testing requires --scope-auth <signed-file>")

    host, url = _normalise_site(a.site)
    # Existing repo convention: sites/<host-with-dots-replaced-by-dashes>/v5
    # e.g. botanic.com.pl -> sites/botanic-com-pl/v5
    dir_slug = host.replace(".", "-")
    out = pathlib.Path(a.out) if a.out else REPO / "sites" / dir_slug / "v5"
    out = out.resolve()

    # Resolve parallelism: --sequential forces 1, else --parallel N (default 1).
    workers = 1 if a.sequential else max(1, a.parallel)

    return Env(
        site=host, url=url, out=out,
        mode=a.mode, sources=a.sources,
        domains=_parse_domains(a.domains),
        parallel=workers,
        force_runner=a.force_runner, force_llm=a.force_llm,
        dry_run=a.dry_run,
        claude_bin=a.claude_bin, model=a.model,
        skip_integration=a.skip_integration,
        allow_active_testing=a.allow_active_testing,
        scope_auth=a.scope_auth,
    )


def main(argv: list[str] | None = None) -> int:
    env = parse_args(argv)

    # Phase 0
    if not phase0(env):
        return 4

    # Phase 1
    if not phase1_runner(env):
        return 1

    # Phase 2 (fan-out)
    phase2_res = phase2(env)
    any_failed = any(not v for v in phase2_res.values())

    # Phase 3 — re-emit coverage_self.json regardless (honest record)
    phase3(env)

    # Phase 4 — gate_check
    gates_ok, gate_summary = phase4(env)

    # Phase 5 — integration
    if gates_ok and not any_failed:
        phase5_integration(env)
    else:
        log("phase5", "skipping integration — gates failing or Phase-2 errors "
                     "(fix those first, then re-run with --skip-runner)")

    # Phase 6 — summary
    phase6_summary(env, phase2_res, gates_ok, gate_summary)

    if not gates_ok:
        return 3
    if any_failed:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
