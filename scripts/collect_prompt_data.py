#!/usr/bin/env python3
import argparse
import json
import math
import shutil
import subprocess
import time
import urllib.parse
import urllib.request
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

from audit_core import default_base_dir, ensure_audit_layout, load_config, load_json, write_json


UA = "CodexPromptDrivenAudit/1.0"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Collect extra prompt-data artifacts without overwriting compact runner outputs.")
    parser.add_argument("--site-slug", required=True)
    parser.add_argument("--base-dir", type=Path, default=default_base_dir())
    parser.add_argument("--audit-type", choices=["seo", "performance", "security", "all"], default="all")
    return parser.parse_args()


def run_command(command: list[str], cwd: Path | None = None, timeout: int = 120) -> tuple[int, str, str]:
    completed = subprocess.run(command, cwd=cwd, text=True, capture_output=True, timeout=timeout)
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


def fetch_json(url: str) -> dict:
    request = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(request, timeout=45) as response:
            body = response.read().decode("utf-8", "ignore")
            return {"status": response.status, "url": response.geturl(), "data": json.loads(body), "error": None}
    except Exception as exc:  # noqa: BLE001
        return {"status": None, "url": url, "data": None, "error": str(exc)}


def extract_lighthouse_metrics(path: Path) -> dict | None:
    if not path.exists():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    audits = data.get("audits", {})
    requests = audits.get("network-requests", {}).get("details", {}).get("items", [])
    return {
        "score": data.get("categories", {}).get("performance", {}).get("score"),
        "lcp_ms": audits.get("largest-contentful-paint", {}).get("numericValue"),
        "fcp_ms": audits.get("first-contentful-paint", {}).get("numericValue"),
        "tbt_ms": audits.get("total-blocking-time", {}).get("numericValue"),
        "cls": audits.get("cumulative-layout-shift", {}).get("numericValue"),
        "ttfb_ms": audits.get("server-response-time", {}).get("numericValue"),
        "total_bytes": sum(item.get("transferSize", 0) for item in requests),
        "final_url": data.get("finalUrl"),
    }


def lighthouse_command(tools: Path, chrome_path: str, url: str, out_path: Path) -> list[str]:
    return [
        "npx",
        "--yes",
        "--prefix",
        str(tools),
        "lighthouse",
        url,
        f"--chrome-path={chrome_path}",
        "--quiet",
        "--preset=desktop",
        "--output=json",
        f"--output-path={out_path}",
        "--only-categories=performance",
    ]


def collect_seo_prompt_data(base_dir: Path, site_slug: str) -> None:
    paths = ensure_audit_layout(base_dir, site_slug, "seo")
    prompt_dir = paths["audit_root"] / "prompt-data"
    prompt_dir.mkdir(parents=True, exist_ok=True)
    summary = load_json(paths["findings"] / "summary.json")
    d5 = load_json(paths["data"] / "d5_serp_analysis.json")
    d9 = load_json(paths["data"] / "d9_competitors.json")
    d11 = load_json(paths["data"] / "d11_backlink_profile.json")
    payload = {
        "generated_at": datetime.now(UTC).isoformat(),
        "target_url": summary.get("target_url"),
        "sampled_pages": len(summary.get("business_context", {}).get("sampled_pages", [])),
        "query_count": len(d5.get("queries", [])),
        "competitor_count": len(d9.get("competitors", [])),
        "backlink_method": d11.get("method"),
        "prompt_gaps": [
            "No direct Google SERP feature extraction",
            "No analytics/GSC-backed ROI math",
            "No first-class QRG competitor assessment dataset",
        ],
    }
    write_json(prompt_dir / "collection_status.json", payload)


def collect_performance_prompt_data(base_dir: Path, site_slug: str) -> None:
    paths = ensure_audit_layout(base_dir, site_slug, "performance")
    prompt_dir = paths["audit_root"] / "prompt-data"
    prompt_dir.mkdir(parents=True, exist_ok=True)
    config = load_config(paths["audit_root"] / "config.json")
    pages = config.get("pages") or {"homepage": config.get("target_url")}

    psi_rows = []
    for label, url in pages.items():
        encoded = urllib.parse.quote(url, safe="")
        for strategy in ("mobile", "desktop"):
            psi_url = f"https://www.googleapis.com/pagespeedonline/v5/runPagespeed?url={encoded}&strategy={strategy}&category=performance"
            result = fetch_json(psi_url)
            row = {"label": label, "url": url, "strategy": strategy, "status": result["status"], "error": result["error"]}
            data = result["data"] or {}
            if isinstance(data, dict):
                lighthouse = data.get("lighthouseResult", {})
                audits = lighthouse.get("audits", {})
                loading = data.get("loadingExperience", {})
                row["field_lcp"] = ((loading.get("metrics", {}) or {}).get("LARGEST_CONTENTFUL_PAINT_MS") or {}).get("percentile")
                row["field_inp"] = ((loading.get("metrics", {}) or {}).get("INTERACTION_TO_NEXT_PAINT") or {}).get("percentile")
                row["field_cls"] = ((loading.get("metrics", {}) or {}).get("CUMULATIVE_LAYOUT_SHIFT_SCORE") or {}).get("percentile")
                row["lab_score"] = lighthouse.get("categories", {}).get("performance", {}).get("score")
                row["lab_lcp"] = audits.get("largest-contentful-paint", {}).get("numericValue")
            psi_rows.append(row)
            time.sleep(1.2)
    write_json(prompt_dir / "psi_results.json", psi_rows)

    competitors = []
    seo_config = load_config(base_dir / "sites" / site_slug / "seo" / "config.json")
    competitor_urls = seo_config.get("competitors", [])[:2]
    chrome = detect_chrome_path()
    tools = tool_dir(base_dir)
    for index, url in enumerate(competitor_urls, start=1):
        out_path = prompt_dir / f"competitor_{index}.json"
        row = {"url": url, "status": "skipped", "error": None}
        if chrome and tools.exists():
            code, _out, err = run_command(lighthouse_command(tools, chrome, url, out_path), cwd=prompt_dir, timeout=180)
            row["status"] = "ok" if code == 0 and out_path.exists() else "failed"
            row["error"] = None if row["status"] == "ok" else (err.strip() or "lighthouse failed")
            if out_path.exists():
                row["metrics"] = extract_lighthouse_metrics(out_path)
        else:
            row["error"] = "Chrome/tools unavailable"
        competitors.append(row)
        time.sleep(1.5)
    write_json(prompt_dir / "competitor_benchmarks.json", competitors)

    collection_status = {
        "generated_at": datetime.now(UTC).isoformat(),
        "psi_collected": len(psi_rows),
        "competitor_benchmarks": len(competitors),
        "gaps": [
            "CrUX history / tail data not collected without API-backed history",
            "Third-party resilience probe still not implemented separately",
        ],
    }
    write_json(prompt_dir / "collection_status.json", collection_status)


def shannon_entropy(text: str) -> float:
    if not text:
        return 0.0
    counts = Counter(text)
    total = len(text)
    return -sum((count / total) * math.log2(count / total) for count in counts.values())


def collect_security_prompt_data(base_dir: Path, site_slug: str) -> None:
    paths = ensure_audit_layout(base_dir, site_slug, "security")
    prompt_dir = paths["audit_root"] / "prompt-data"
    prompt_dir.mkdir(parents=True, exist_ok=True)
    config = load_config(paths["audit_root"] / "config.json")
    target_url = config.get("target_url")
    nonce_samples = []
    for idx in range(20):
        code, out, err = run_command(["curl", "-sS", "-D", "-", "-o", "/dev/null", "-L", "-A", UA, target_url], timeout=45)
        payload = out if code == 0 else err
        nonce = None
        marker = "content-security-policy-report-only:"
        for line in payload.splitlines():
            lower = line.lower()
            if lower.startswith(marker):
                parts = line.split("nonce-", 1)
                if len(parts) == 2:
                    nonce = parts[1].split("'", 1)[0]
                break
        nonce_samples.append({"sample": idx + 1, "nonce": nonce, "entropy_bits_per_char": round(shannon_entropy(nonce or ""), 3)})
        time.sleep(0.35)
    avg_entropy = round(sum(row["entropy_bits_per_char"] for row in nonce_samples if row["nonce"]) / max(sum(1 for row in nonce_samples if row["nonce"]), 1), 3)
    write_json(
        prompt_dir / "nonce_entropy.json",
        {
            "generated_at": datetime.now(UTC).isoformat(),
            "samples": nonce_samples,
            "samples_with_nonce": sum(1 for row in nonce_samples if row["nonce"]),
            "avg_entropy_bits_per_char": avg_entropy,
        },
    )

    summary = load_json(paths["data"] / "summary.json")
    issuer_cn = ((summary.get("tls") or {}).get("issuer") or {}).get("commonName")
    environment_note = {
        "generated_at": datetime.now(UTC).isoformat(),
        "issuer_common_name": issuer_cn,
        "possible_tls_interception": bool(issuer_cn and "google" not in issuer_cn.lower()),
        "note": "Transport-layer findings may be environment-specific if a local interception proxy terminates TLS.",
    }
    write_json(prompt_dir / "environment_notes.json", environment_note)

    write_json(
        prompt_dir / "collection_status.json",
        {
            "generated_at": datetime.now(UTC).isoformat(),
            "nonce_sampling_runs": 20,
            "gaps": [
                "No Semgrep codebase scan artifact available from public target surface",
                "No authenticated/API-owner evidence for deeper OAuth or JWT analysis",
            ],
        },
    )


def main() -> int:
    args = parse_args()
    if args.audit_type in {"seo", "all"}:
        collect_seo_prompt_data(args.base_dir, args.site_slug)
    if args.audit_type in {"performance", "all"}:
        collect_performance_prompt_data(args.base_dir, args.site_slug)
    if args.audit_type in {"security", "all"}:
        collect_security_prompt_data(args.base_dir, args.site_slug)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
