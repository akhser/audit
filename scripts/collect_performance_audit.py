#!/usr/bin/env python3
import argparse
import json
import os
import re
import shutil
import subprocess
import urllib.parse
from datetime import date
from pathlib import Path

from audit_core import (
    default_base_dir,
    ensure_audit_layout,
    fetch_url,
    load_config,
    load_json,
    slugify_site,
    write_json,
)
from review_gate import run_review_cycle


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Collect a compact performance audit bundle.")
    parser.add_argument("--target-url", help="Target homepage URL.")
    parser.add_argument("--site-slug", help="Site folder slug, e.g. google.")
    parser.add_argument("--audit-type", default="performance", help="Audit type folder.")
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


def url_slug(url: str) -> str:
    return re.sub(r"[^A-Za-z0-9]+", "_", url).strip("_")


def run_command(command: list[str], cwd: Path | None = None) -> tuple[int, str, str]:
    completed = subprocess.run(command, cwd=cwd, text=True, capture_output=True)
    return completed.returncode, completed.stdout, completed.stderr


def detect_chrome_path() -> str | None:
    candidates = [
        shutil.which("google-chrome-stable"),
        shutil.which("google-chrome"),
        shutil.which("chromium"),
        shutil.which("chromium-browser"),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    ]
    for candidate in candidates:
        if candidate and Path(candidate).exists():
            return candidate
    return None


def tool_dir(base_dir: Path) -> Path:
    return base_dir / "sites" / "botanic" / "performance" / ".tools"


def prepare_dirs(paths: dict) -> dict[str, Path]:
    extra = {
        "headers": paths["data"] / "headers",
        "inventory": paths["data"] / "inventory",
        "lighthouse": paths["data"] / "lighthouse",
    }
    for path in extra.values():
        path.mkdir(parents=True, exist_ok=True)
    return extra


def configured_pages(config: dict, target_url: str) -> dict[str, str]:
    pages = config.get("pages") or {}
    if pages:
        return pages
    return {"homepage": target_url}


def save_html_and_headers(url: str, paths: dict, extra: dict[str, Path]) -> dict:
    fetched = fetch_url(url)
    slug = url_slug(url)
    html_path = paths["data"] / f"html_{slug}.html"
    html_path.write_text(fetched["body"], encoding="utf-8")

    head_code, head_out, head_err = run_command(["curl", "-sS", "-I", "-L", url])
    get_code, get_out, get_err = run_command(["curl", "-sS", "-D", "-", "-o", "/dev/null", "-L", url])
    timing_code, timing_out, timing_err = run_command(
        [
            "curl",
            "-sS",
            "-o",
            "/dev/null",
            "-L",
            "-w",
            '{"namelookup":%{time_namelookup},"connect":%{time_connect},"appconnect":%{time_appconnect},"starttransfer":%{time_starttransfer},"total":%{time_total},"http_version":"%{http_version}"}',
            url,
        ]
    )

    (extra["headers"] / f"{slug}.txt").write_text(head_out if head_code == 0 else head_err, encoding="utf-8")
    (extra["headers"] / f"{slug}_get.txt").write_text(get_out if get_code == 0 else get_err, encoding="utf-8")
    if timing_code == 0 and timing_out.strip():
        try:
            timing = json.loads(timing_out)
        except json.JSONDecodeError:
            timing = {"raw": timing_out.strip(), "error": None}
    else:
        timing = {"raw": timing_err.strip(), "error": "curl timing failed"}
    write_json(extra["headers"] / f"{slug}_timing.json", timing)
    return {
        "url": fetched["final_url"],
        "status": fetched["status"],
        "error": fetched["error"],
        "html_path": str(html_path),
    }


def run_protocol_probe(target_url: str, paths: dict, tools: Path) -> dict:
    host = urllib.parse.urlparse(target_url).netloc
    code, out, err = run_command([str(tools / "protocol_probe.sh"), host], cwd=paths["audit_root"])
    if code == 0 and out.strip():
        try:
            payload = json.loads(out)
        except json.JSONDecodeError:
            payload = {"error": "protocol probe returned invalid json", "raw": out}
    else:
        payload = {"error": err.strip() or "protocol probe failed", "host": host}
    write_json(paths["data"] / "protocol.json", payload)
    return payload


def lighthouse_command(tools: Path, chrome_path: str, url: str, out_path: Path, desktop: bool) -> list[str]:
    command = [
        "npx",
        "--yes",
        "--prefix",
        str(tools),
        "lighthouse",
        url,
        f"--chrome-path={chrome_path}",
        "--quiet",
        "--output=json",
        f"--output-path={out_path}",
        "--only-categories=performance",
    ]
    if desktop:
        command.append("--preset=desktop")
    return command


def run_lighthouse(tools: Path, chrome_path: str | None, pages: dict[str, str], extra: dict[str, Path]) -> list[dict]:
    results = []
    if not chrome_path:
        return [{"status": "failed", "runtime_error": "Chrome not found; Lighthouse skipped."}]
    for label, url in pages.items():
        slug = url_slug(url)
        for preset in ("mobile", "desktop"):
            out_path = extra["lighthouse"] / f"lh_{preset}_{slug}.json"
            code, _out, err = run_command(
                lighthouse_command(tools, chrome_path, url, out_path, desktop=preset == "desktop"),
                cwd=extra["lighthouse"],
            )
            results.append(
                {
                    "label": label,
                    "url": url,
                    "preset": preset,
                    "status": "ok" if code == 0 and out_path.exists() else "failed",
                    "runtime_error": None if code == 0 and out_path.exists() else err.strip() or "Lighthouse failed.",
                    "output": str(out_path),
                }
            )
    return results


def run_node_probe(tools: Path, script_name: str, args: list[str], cwd: Path, out_path: Path, timeout: int = 120) -> dict:
    env = os.environ.copy()
    env["PATH"] = str(Path(tools) / "node_modules" / ".bin") + ":" + env.get("PATH", "")
    try:
        completed = subprocess.run(
            ["node", str(tools / script_name), *args, str(out_path)],
            cwd=cwd,
            text=True,
            capture_output=True,
            timeout=timeout,
            env=env,
        )
        return {
            "script": script_name,
            "status": "ok" if completed.returncode == 0 and out_path.exists() else "failed",
            "stdout": completed.stdout.strip(),
            "stderr": completed.stderr.strip(),
        }
    except subprocess.TimeoutExpired as exc:
        return {
            "script": script_name,
            "status": "failed",
            "stdout": exc.stdout.strip() if exc.stdout else "",
            "stderr": f"timed out after {timeout}s",
        }


def run_python_tool(tools: Path, script_name: str, cwd: Path) -> dict:
    code, out, err = run_command(["python3", str(tools / script_name)], cwd=cwd)
    return {
        "script": script_name,
        "status": "ok" if code == 0 else "failed",
        "stdout": out.strip(),
        "stderr": err.strip(),
    }


def collect_probe_artifacts(config: dict, paths: dict, tools: Path, pages: dict[str, str]) -> dict:
    probe_status = {}
    homepage = next(iter(pages.values()))
    for url in pages.values():
        slug = url_slug(url)
        probe_status[f"attribution_{slug}"] = run_node_probe(
            tools,
            "attribution_probe.mjs",
            [url],
            paths["audit_root"],
            paths["data"] / f"attribution_{slug}.json",
            timeout=75,
        )
    probe_status["sw_homepage"] = run_node_probe(
        tools,
        "sw_probe.mjs",
        [homepage],
        paths["audit_root"],
        paths["data"] / f"sw_{url_slug(homepage)}.json",
        timeout=45,
    )
    probe_status["bfcache"] = run_node_probe(tools, "bfcache_probe.mjs", [homepage], paths["audit_root"], paths["data"] / "bfcache.json", timeout=45)

    flow_pages = config.get("flow_pages") or list(pages.values())[:3]
    if len(flow_pages) >= 3:
        probe_status["flow"] = run_node_probe(tools, "flow_trace.mjs", flow_pages[:3], paths["audit_root"], paths["data"] / "flow.json", timeout=90)
    else:
        write_json(paths["data"] / "flow.json", {"status": "skipped", "reason": "Need at least three pages for flow trace."})
        probe_status["flow"] = {"status": "skipped", "stdout": "", "stderr": ""}

    probe_status["inventory"] = run_python_tool(tools, "html_inventory.py", paths["audit_root"])
    write_json(paths["data"] / "thirdparty.json", {"status": "not_run", "reason": "Isolation probe not part of the compact runner."})
    write_json(paths["data"] / "psi_status.json", {"status": "not_requested", "reason": "Local Lighthouse was used instead of PSI."})
    write_json(paths["data"] / "probe_status.json", probe_status)
    return probe_status


def extract_lighthouse_metrics(path: Path) -> dict | None:
    if not path.exists():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    audits = data.get("audits", {})
    requests = audits.get("network-requests", {}).get("details", {}).get("items", [])
    scripts = [item for item in requests if item.get("resourceType") == "Script"]
    images = [item for item in requests if item.get("resourceType") == "Image"]
    css = [item for item in requests if item.get("resourceType") == "Stylesheet"]
    return {
        "score": data.get("categories", {}).get("performance", {}).get("score"),
        "fcp_ms": audits.get("first-contentful-paint", {}).get("numericValue"),
        "lcp_ms": audits.get("largest-contentful-paint", {}).get("numericValue"),
        "tbt_ms": audits.get("total-blocking-time", {}).get("numericValue"),
        "cls": audits.get("cumulative-layout-shift", {}).get("numericValue"),
        "speed_index": audits.get("speed-index", {}).get("numericValue"),
        "ttfb_ms": audits.get("server-response-time", {}).get("numericValue"),
        "js_execution_time_ms": audits.get("bootup-time", {}).get("numericValue"),
        "mainthread_work_ms": audits.get("mainthread-work-breakdown", {}).get("numericValue"),
        "render_blocking_resources": len(audits.get("render-blocking-resources", {}).get("details", {}).get("items", [])),
        "total_page_weight_bytes": sum(item.get("transferSize", 0) for item in requests),
        "total_js_bytes_gzip": sum(item.get("transferSize", 0) for item in scripts),
        "total_image_bytes": sum(item.get("transferSize", 0) for item in images),
        "total_css_bytes": sum(item.get("transferSize", 0) for item in css),
        "final_url": data.get("finalUrl"),
    }


def summarize_performance(pages: dict[str, str], extra: dict[str, Path], paths: dict) -> list[dict]:
    summary = []
    attribution_summary = []
    for label, url in pages.items():
        slug = url_slug(url)
        mobile = extract_lighthouse_metrics(extra["lighthouse"] / f"lh_mobile_{slug}.json")
        desktop = extract_lighthouse_metrics(extra["lighthouse"] / f"lh_desktop_{slug}.json")
        attribution_path = paths["data"] / f"attribution_{slug}.json"
        attribution = json.loads(attribution_path.read_text(encoding="utf-8")) if attribution_path.exists() else {}
        nav_timing = attribution.get("navTiming") if isinstance(attribution.get("navTiming"), dict) else {}
        flow = nav_timing.get("derived", {}) if isinstance(nav_timing.get("derived"), dict) else {}
        direct_api = attribution.get("directAPI") if isinstance(attribution.get("directAPI"), dict) else {}
        direct_lcp = direct_api.get("lcp") if isinstance(direct_api.get("lcp"), dict) else {}
        summary.append(
            {
                "label": label,
                "url": url,
                "mobile": mobile,
                "desktop": desktop,
                "observed_runtime": {
                    "cache_hit_rate": flow.get("cacheHitRate"),
                    "connection_reuse_rate": flow.get("connectionReuseRate"),
                    "unique_hosts": flow.get("uniqueHosts"),
                    "total_transfer_bytes": flow.get("totalTransferBytes"),
                },
            }
        )
        attribution_summary.append(
            {
                "label": label,
                "url": url,
                "loaf_events": len(attribution.get("loaf", [])),
                "long_tasks": len(attribution.get("longTasks", [])),
                "observed_lcp_ms": direct_lcp.get("value"),
                "observed_cls": direct_api.get("cls"),
                "observed_longest_interaction_ms": direct_api.get("longestInteraction"),
            }
        )
    write_json(paths["data"] / "summary.json", summary)
    write_json(paths["findings"] / "attribution_summary.json", attribution_summary)
    return summary


def severity_from_summary(row: dict) -> tuple[str, list[str]]:
    issues = []
    mobile = row.get("mobile") or {}
    desktop = row.get("desktop") or {}
    lcp = mobile.get("lcp_ms") or 0
    tbt = mobile.get("tbt_ms") or 0
    cls = max(mobile.get("cls") or 0, desktop.get("cls") or 0)
    if lcp > 4000:
        issues.append(f"mobile LCP {lcp:.0f} ms")
    if tbt > 600:
        issues.append(f"mobile TBT {tbt:.0f} ms")
    if cls > 0.25:
        issues.append(f"worst CLS {cls:.3f}")
    if issues:
        return ("critical", issues)
    if lcp > 2500 or tbt > 300 or cls > 0.1:
        if lcp > 2500:
            issues.append(f"mobile LCP {lcp:.0f} ms")
        if tbt > 300:
            issues.append(f"mobile TBT {tbt:.0f} ms")
        if cls > 0.1:
            issues.append(f"worst CLS {cls:.3f}")
        return ("high", issues)
    return ("good", [f"mobile score {mobile.get('score')}"])


def write_findings(summary: list[dict], protocol: dict, paths: dict) -> None:
    rows = []
    findings = []
    for row in summary:
        severity, issues = severity_from_summary(row)
        rows.append((row["label"], severity.upper(), ", ".join(issues)))
        findings.append(f"### {row['label']}\n- Severity: `{severity}`\n- Signals: {', '.join(issues)}\n")

    severity_md = [
        "# Severity Classification",
        "",
        "| Page | Severity | Signals |",
        "|---|---|---|",
    ]
    for label, severity, issues in rows:
        severity_md.append(f"| {label} | {severity} | {issues} |")
    severity_md.extend(
        [
            "",
            "## Transport",
            "",
            f"- HTTP version: `{(protocol.get('curl_timing') or {}).get('http_version')}`",
            f"- HTTP/3 advertised: `{protocol.get('http3_advertised')}`",
            f"- TLS info: `{protocol.get('tls_info')}`",
        ]
    )
    (paths["findings"] / "severity_classification.md").write_text("\n".join(severity_md), encoding="utf-8")
    (paths["findings"] / "findings.md").write_text("# Findings\n\n" + "\n".join(findings), encoding="utf-8")


def write_strategy(summary: list[dict], protocol: dict, paths: dict) -> None:
    actions = []
    for row in summary:
        mobile = row.get("mobile") or {}
        if (mobile.get("lcp_ms") or 0) > 2500:
            actions.append(f"- Improve `{row['label']}` LCP by shrinking image/script transfer and reducing render-blocking resources.")
        if (mobile.get("tbt_ms") or 0) > 300:
            actions.append(f"- Reduce `{row['label']}` main-thread work and third-party JavaScript.")
    if not protocol.get("http3_advertised"):
        actions.append("- Review HTTP/3 / Alt-Svc exposure; the target currently does not advertise it in the collected headers.")
    if not actions:
        actions.append("- Keep current performance posture; no large regressions were observed in the sampled pages.")
    strategy = "# Strategy\n\n## Priority Actions\n\n" + "\n".join(actions) + "\n"
    (paths["strategy"] / "strategy.md").write_text(strategy, encoding="utf-8")


def write_report(summary: list[dict], protocol: dict, site_slug: str, target_url: str, paths: dict, review: dict | None = None) -> None:
    attribution = load_json(paths["findings"] / "attribution_summary.json") if (paths["findings"] / "attribution_summary.json").exists() else []
    strategy_text = (paths["strategy"] / "strategy.md").read_text(encoding="utf-8") if (paths["strategy"] / "strategy.md").exists() else ""
    lines = [
        f"# Performance Audit — {site_slug}",
        "",
        f"**Date:** {date.today().isoformat()}",
        "**Prompt version:** compact-local-runner",
        f"**Target:** {target_url}",
        "",
        "## TL;DR",
        "",
        "Local Lighthouse and Puppeteer probes were run against the configured Google pages. The table below summarizes the sampled mobile and desktop results.",
        "",
        "| Page | Mobile score | Mobile LCP | Mobile TBT | Worst CLS | Desktop score |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for row in summary:
        mobile = row.get("mobile") or {}
        desktop = row.get("desktop") or {}
        worst_cls = max(mobile.get("cls") or 0, desktop.get("cls") or 0)
        lines.append(
            f"| {row['label']} | {mobile.get('score')} | {round(mobile.get('lcp_ms') or 0)} ms | {round(mobile.get('tbt_ms') or 0)} ms | {worst_cls:.3f} | {desktop.get('score')} |"
        )
    lines.extend(
        [
            "",
            "## Observed Runtime Evidence",
            "",
            "| Page | TTFB | JS Exec | Main-thread | Page Weight | JS Bytes | Image Bytes |",
            "|---|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for row in summary:
        mobile = row.get("mobile") or {}
        lines.append(
            f"| {row['label']} | {round(mobile.get('ttfb_ms') or 0)} ms | {round(mobile.get('js_execution_time_ms') or 0)} ms | {round(mobile.get('mainthread_work_ms') or 0)} ms | {round(mobile.get('total_page_weight_bytes') or 0)} B | {round(mobile.get('total_js_bytes_gzip') or 0)} B | {round(mobile.get('total_image_bytes') or 0)} B |"
        )
    lines.extend(
        [
            "",
            "## Attribution Snapshot",
            "",
            "| Page | LoAF Events | Long Tasks | Observed LCP | Observed CLS | Longest Interaction |",
            "|---|---:|---:|---:|---:|---:|",
        ]
    )
    for row in attribution:
        lines.append(
            f"| {row.get('label')} | {row.get('loaf_events') or 0} | {row.get('long_tasks') or 0} | {row.get('observed_lcp_ms') or 'n/a'} | {row.get('observed_cls') or 'n/a'} | {row.get('observed_longest_interaction_ms') or 'n/a'} |"
        )
    lines.extend(
        [
            "",
            "## Transport Snapshot",
            "",
            f"- Host: `{protocol.get('host')}`",
            f"- HTTP version: `{(protocol.get('curl_timing') or {}).get('http_version')}`",
            f"- HTTP/3 advertised: `{protocol.get('http3_advertised')}`",
            f"- TLS: `{protocol.get('tls_info')}`",
            "",
            "## Key Findings",
            "",
        ]
    )
    for row in summary:
        severity, issues = severity_from_summary(row)
        lines.append(f"- `{severity}` `{row['label']}`: {', '.join(issues)}")
    if strategy_text:
        lines.extend(
            [
                "",
                "## Priority Actions",
                "",
            ]
        )
        for line in strategy_text.splitlines():
            if line.startswith("- "):
                lines.append(line)
    lines.extend(
        [
            "",
            "## Validation Gate",
            "",
            f"- Passed: `{(review or {}).get('gap_register', {}).get('passed')}`",
            f"- Min expert score: `{((review or {}).get('gap_register', {}).get('aggregate') or {}).get('min_expert_score')}`",
            f"- Min book coverage: `{((review or {}).get('gap_register', {}).get('aggregate') or {}).get('min_book_coverage')}`",
            "- Detailed review artifacts: `audit-data/expert_review.json`, `audit-data/book_coverage.json`, `audit-data/gap_register.json`.",
            "",
            "## Artifacts",
            "",
            "- `audit-data/lighthouse/` contains raw Lighthouse JSON for each sampled page and preset.",
            "- `audit-data/headers/` contains HEAD / GET headers and curl timing.",
            "- `audit-data/attribution_*.json`, `bfcache.json`, `flow.json`, and `sw_*.json` contain Puppeteer-based runtime probes.",
            "- `audit-findings/` contains condensed severity and findings markdown.",
            "- `audit-data/expert_review.json`, `book_coverage.json`, `gap_register.json`, and `iteration_log.json` track the internal validation gate.",
        ]
    )
    (paths["audit_root"] / "audit-report.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    args = parse_args()
    config, paths, target_url, site_slug = resolve_runtime(args)
    tools = tool_dir(args.base_dir)
    if not tools.exists():
        raise SystemExit(f"tools directory not found: {tools}")

    extra = prepare_dirs(paths)
    pages = configured_pages(config, target_url)
    write_json(paths["audit_root"] / "config.resolved.json", {"target_url": target_url, "site_slug": site_slug, "pages": pages})

    page_fetches = {label: save_html_and_headers(url, paths, extra) for label, url in pages.items()}
    write_json(paths["data"] / "page_fetches.json", page_fetches)

    chrome_path = detect_chrome_path()
    protocol = run_protocol_probe(target_url, paths, tools)
    lighthouse_runs = run_lighthouse(tools, chrome_path, pages, extra)
    write_json(paths["data"] / "lighthouse_runs.json", lighthouse_runs)
    collect_probe_artifacts(config, paths, tools, pages)
    summary = summarize_performance(pages, extra, paths)
    write_findings(summary, protocol, paths)
    write_strategy(summary, protocol, paths)
    write_report(summary, protocol, site_slug, target_url, paths)
    review = run_review_cycle(args.base_dir, site_slug, "performance")
    write_report(summary, protocol, site_slug, target_url, paths, review=review["audit"])
    final_review = run_review_cycle(args.base_dir, site_slug, "performance")
    write_report(summary, protocol, site_slug, target_url, paths, review=final_review["audit"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
