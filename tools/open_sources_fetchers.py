"""
open_sources_fetchers.py — v5 centralised client for open-internet data sources.

Constraint: no owner data, no paid APIs, no required API keys. Every call here
must be against a public endpoint that an outside observer can reach with a
common HTTP client. When an endpoint has a free-but-optional key (PSI), the
fetcher falls through to the unkeyed path when the key env var is absent.

Responsibilities:
  1. HTTP GET / POST with polite User-Agent and a per-host rate limit.
  2. Disk cache under audit-data/open_sources_cache/<sha256>.json with TTL.
  3. Uniform return shape {status, source, fetched_at, cached, body|error}.
  4. No third-party dependencies beyond stdlib + optional `requests` fallback.

Used by tools/gate_check.py, runners/runtime_browser_probe_v5.js (via subprocess),
and per-domain prompts that cite specific artifacts.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import pathlib
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------

CACHE_TTL_SEC = 24 * 60 * 60  # 24 h
USER_AGENT = "v5-audit-fetcher/1.0 (+https://github.com/siarhei-audit/v5)"
DEFAULT_TIMEOUT_S = 20
DEFAULT_RETRIES = 2

# Per-host minimum spacing between requests (seconds). Values chosen to respect
# published rate limits or to be polite where none is documented.
HOST_RATE_LIMIT_S: dict[str, float] = {
    "api.osv.dev": 0.3,
    "www.googleapis.com": 1.5,  # PSI unkeyed: ~400 req/day, slow it down
    "observatory-api.mdn.mozilla.net": 2.0,
    "api.ssllabs.com": 5.0,  # 1 assessment / 5s per docs
    "crt.sh": 2.0,
    "web.archive.org": 1.0,
    "index.commoncrawl.org": 1.0,
    "api.cloudflare.com": 1.0,
    "validator.schema.org": 1.0,
    "search.google.com": 2.0,
    "cloudflare-dns.com": 0.2,
    "dns.google": 0.2,
}

_last_hit: dict[str, float] = {}


# ---------------------------------------------------------------------------
# Cache
# ---------------------------------------------------------------------------


def _cache_dir(site_root: pathlib.Path) -> pathlib.Path:
    d = site_root / "audit-data" / "open_sources_cache"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _cache_key(method: str, url: str, body: bytes | None) -> str:
    h = hashlib.sha256()
    h.update(method.encode())
    h.update(b"\x00")
    h.update(url.encode())
    if body:
        h.update(b"\x00")
        h.update(body)
    return h.hexdigest()


def _cache_read(site_root: pathlib.Path, key: str) -> dict | None:
    p = _cache_dir(site_root) / f"{key}.json"
    if not p.exists():
        return None
    try:
        data = json.loads(p.read_text())
    except Exception:
        return None
    age = time.time() - data.get("_fetched_epoch", 0)
    if age > CACHE_TTL_SEC:
        return None
    return data


def _cache_write(site_root: pathlib.Path, key: str, payload: dict) -> None:
    p = _cache_dir(site_root) / f"{key}.json"
    p.write_text(json.dumps(payload, ensure_ascii=False, indent=2))


# ---------------------------------------------------------------------------
# HTTP
# ---------------------------------------------------------------------------


@dataclass
class FetchResult:
    ok: bool
    source: str
    url: str
    method: str
    http_status: int | None
    body: Any = None
    error: str | None = None
    fetched_at: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    cached: bool = False

    def to_dict(self) -> dict:
        return {
            "ok": self.ok,
            "source": self.source,
            "url": self.url,
            "method": self.method,
            "http_status": self.http_status,
            "body": self.body,
            "error": self.error,
            "fetched_at": self.fetched_at,
            "cached": self.cached,
        }


def _rate_limit(host: str) -> None:
    min_gap = HOST_RATE_LIMIT_S.get(host, 0.5)
    last = _last_hit.get(host, 0.0)
    wait = (last + min_gap) - time.time()
    if wait > 0:
        time.sleep(wait)
    _last_hit[host] = time.time()


def _http(
    method: str,
    url: str,
    *,
    body: bytes | None = None,
    headers: dict[str, str] | None = None,
    timeout: int = DEFAULT_TIMEOUT_S,
    retries: int = DEFAULT_RETRIES,
    site_root: pathlib.Path | None = None,
    source: str = "generic",
    accept_statuses: tuple[int, ...] = (200, 201, 204),
    parse_json: bool = True,
) -> FetchResult:
    parsed = urllib.parse.urlparse(url)
    host = parsed.netloc.lower()
    headers = dict(headers or {})
    headers.setdefault("User-Agent", USER_AGENT)
    if body is not None and "Content-Type" not in headers:
        headers["Content-Type"] = "application/json"

    key = _cache_key(method, url, body)
    if site_root is not None:
        cached = _cache_read(site_root, key)
        if cached is not None:
            return FetchResult(
                ok=cached.get("ok", False),
                source=source,
                url=url,
                method=method,
                http_status=cached.get("http_status"),
                body=cached.get("body"),
                error=cached.get("error"),
                fetched_at=cached.get("fetched_at")
                or datetime.now(timezone.utc).isoformat(),
                cached=True,
            )

    last_err: str | None = None
    for attempt in range(retries + 1):
        _rate_limit(host)
        req = urllib.request.Request(url, data=body, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read()
                status = resp.status
                ctype = resp.headers.get("content-type", "")
                parsed_body: Any
                if parse_json and ("json" in ctype or url.endswith(".json")):
                    try:
                        parsed_body = json.loads(raw.decode("utf-8", errors="replace"))
                    except Exception:
                        parsed_body = raw.decode("utf-8", errors="replace")
                else:
                    parsed_body = raw.decode("utf-8", errors="replace")
                ok = status in accept_statuses
                result = FetchResult(
                    ok=ok,
                    source=source,
                    url=url,
                    method=method,
                    http_status=status,
                    body=parsed_body,
                )
                if site_root is not None:
                    _cache_write(
                        site_root,
                        key,
                        {
                            **result.to_dict(),
                            "_fetched_epoch": time.time(),
                        },
                    )
                return result
        except urllib.error.HTTPError as e:
            last_err = f"HTTP {e.code}: {e.reason}"
            # 4xx responses aren't usually retriable; return immediately
            if 400 <= e.code < 500 and e.code not in (408, 429):
                try:
                    err_body = e.read().decode("utf-8", errors="replace")
                except Exception:
                    err_body = None
                return FetchResult(
                    ok=False,
                    source=source,
                    url=url,
                    method=method,
                    http_status=e.code,
                    body=err_body,
                    error=last_err,
                )
        except urllib.error.URLError as e:
            last_err = f"URLError: {e.reason}"
        except Exception as e:  # noqa: BLE001
            last_err = f"{type(e).__name__}: {e}"
        if attempt < retries:
            time.sleep(1.0 + attempt)

    return FetchResult(
        ok=False,
        source=source,
        url=url,
        method=method,
        http_status=None,
        error=last_err or "unknown_error",
    )


# ---------------------------------------------------------------------------
# Source-specific fetchers
# ---------------------------------------------------------------------------


def fetch_osv(
    ecosystem: str,
    name: str,
    version: str | None = None,
    *,
    site_root: pathlib.Path | None = None,
) -> FetchResult:
    """OSV.dev /v1/query — open, no key.

    Docs: https://google.github.io/osv.dev/api/
    """
    payload: dict[str, Any] = {"package": {"ecosystem": ecosystem, "name": name}}
    if version:
        payload["version"] = version
    return _http(
        "POST",
        "https://api.osv.dev/v1/query",
        body=json.dumps(payload).encode("utf-8"),
        site_root=site_root,
        source="osv.dev",
    )


def fetch_psi(
    url: str,
    strategy: str = "mobile",
    *,
    site_root: pathlib.Path | None = None,
) -> FetchResult:
    """PageSpeed Insights v5 — unkeyed public endpoint.

    Returns CrUX loadingExperience + originLoadingExperience inline when the URL
    has sufficient field data. Rate-limited; quota is ~400/day unkeyed.
    If PSI_KEY is set in env, it is appended (still public, just higher quota).
    """
    params = {
        "url": url,
        "strategy": strategy,
        "category": "performance",
    }
    key = os.environ.get("PSI_KEY")
    if key:
        params["key"] = key
    qs = urllib.parse.urlencode(params)
    return _http(
        "GET",
        f"https://www.googleapis.com/pagespeedonline/v5/runPagespeed?{qs}",
        site_root=site_root,
        source="psi_unkeyed" if not key else "psi_keyed",
        timeout=60,  # PSI can be slow
    )


def fetch_mozilla_observatory(
    host: str, *, site_root: pathlib.Path | None = None
) -> FetchResult:
    """Mozilla Observatory v2 — open, no key."""
    return _http(
        "POST",
        f"https://observatory-api.mdn.mozilla.net/api/v2/analyze?host={urllib.parse.quote(host)}",
        site_root=site_root,
        source="mozilla_observatory_v2",
    )


def fetch_ssl_labs(
    host: str,
    *,
    from_cache: bool = True,
    site_root: pathlib.Path | None = None,
) -> FetchResult:
    """SSL Labs API — open, rate-limited, no key.

    Docs: https://github.com/ssllabs/ssllabs-scan/blob/master/ssllabs-api-docs-v3.md
    """
    params = {"host": host, "publish": "off"}
    if from_cache:
        params["fromCache"] = "on"
        params["maxAge"] = "24"
    qs = urllib.parse.urlencode(params)
    return _http(
        "GET",
        f"https://api.ssllabs.com/api/v3/analyze?{qs}",
        site_root=site_root,
        source="ssl_labs",
        timeout=30,
    )


def fetch_crtsh(domain: str, *, site_root: pathlib.Path | None = None) -> FetchResult:
    """crt.sh CT-log query — open, no key."""
    qs = urllib.parse.urlencode({"q": domain, "output": "json"})
    return _http(
        "GET",
        f"https://crt.sh/?{qs}",
        site_root=site_root,
        source="crt.sh",
        timeout=60,  # crt.sh can be slow on popular domains
    )


def fetch_wayback_cdx(
    url_pattern: str,
    *,
    from_date: str | None = "20190101",
    limit: int = 500,
    site_root: pathlib.Path | None = None,
) -> FetchResult:
    """Wayback Machine CDX — open, no key.

    Docs: https://github.com/internetarchive/wayback/blob/master/wayback-cdx-server/README.md
    """
    params = {"url": url_pattern, "output": "json", "limit": str(limit)}
    if from_date:
        params["from"] = from_date
    qs = urllib.parse.urlencode(params)
    return _http(
        "GET",
        f"http://web.archive.org/cdx/search/cdx?{qs}",
        site_root=site_root,
        source="wayback_cdx",
    )


def fetch_cc_collinfo(*, site_root: pathlib.Path | None = None) -> FetchResult:
    """Common Crawl index list — open, no key."""
    return _http(
        "GET",
        "https://index.commoncrawl.org/collinfo.json",
        site_root=site_root,
        source="common_crawl_collinfo",
    )


def fetch_cc_index(
    index_id: str,
    url_pattern: str,
    *,
    site_root: pathlib.Path | None = None,
) -> FetchResult:
    """Common Crawl specific index query — open, no key."""
    qs = urllib.parse.urlencode({"url": url_pattern, "output": "json"})
    return _http(
        "GET",
        f"https://index.commoncrawl.org/{index_id}-index?{qs}",
        site_root=site_root,
        source=f"common_crawl_{index_id}",
        timeout=60,
    )


def fetch_cloudflare_radar(
    endpoint: str,
    params: dict[str, str] | None = None,
    *,
    site_root: pathlib.Path | None = None,
) -> FetchResult:
    """Cloudflare Radar — open summary endpoints (no key for basic endpoints)."""
    qs = urllib.parse.urlencode(params or {})
    url = f"https://api.cloudflare.com/client/v4/radar/{endpoint.lstrip('/')}"
    if qs:
        url += f"?{qs}"
    return _http("GET", url, site_root=site_root, source="cloudflare_radar")


def fetch_doh(
    name: str,
    rrtype: str = "A",
    *,
    resolver: str = "cloudflare",
    site_root: pathlib.Path | None = None,
) -> FetchResult:
    """DNS-over-HTTPS — open, no key. resolver=cloudflare|google."""
    if resolver == "cloudflare":
        url = f"https://cloudflare-dns.com/dns-query?name={urllib.parse.quote(name)}&type={rrtype}"
        headers = {"Accept": "application/dns-json"}
        source = "cloudflare_doh"
    elif resolver == "google":
        url = f"https://dns.google/resolve?name={urllib.parse.quote(name)}&type={rrtype}"
        headers = {"Accept": "application/dns-json"}
        source = "google_doh"
    else:
        raise ValueError(f"unknown resolver: {resolver}")
    return _http("GET", url, headers=headers, site_root=site_root, source=source)


def fetch_schema_validator(
    jsonld_or_url: str,
    *,
    site_root: pathlib.Path | None = None,
) -> FetchResult:
    """validator.schema.org — open, no key.

    If the argument looks like a URL, asks the validator to fetch it (this
    GET path currently 405s against Google's front end as of 2026-08 — kept
    for when it's restored). Otherwise wraps the JSON-LD snippet in a
    minimal HTML document and POSTs it form-encoded, which is the contract
    the live endpoint actually accepts (verified empirically 2026-08-07;
    the '{"code": ...}' JSON-body shape used previously always returned
    fetchError=NOT_FOUND).
    """
    if jsonld_or_url.startswith(("http://", "https://")):
        qs = urllib.parse.urlencode({"url": jsonld_or_url})
        url = f"https://validator.schema.org/validate?{qs}"
        return _http("GET", url, site_root=site_root, source="validator_schema_org")
    html_doc = (
        "<html><head><script type=\"application/ld+json\">"
        + jsonld_or_url
        + "</script></head><body></body></html>"
    )
    payload = urllib.parse.urlencode({"html": html_doc, "contentType": "text/html"}).encode("utf-8")
    return _http(
        "POST",
        "https://validator.schema.org/validate",
        body=payload,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        site_root=site_root,
        source="validator_schema_org",
    )


# ---------------------------------------------------------------------------
# Removed (legality cleanup 2026-04-24):
#   fetch_rrt_public — scraped the user-facing Google Rich Results Test HTML
#   page. Google Terms of Service explicitly forbid automated access to
#   their products without a sanctioned API, so this was a ToS violation
#   (contract-law, not criminal, but still disallowed under our
#   "open_internet_only + no ToS violations" posture).
#
#   Replacement: fetch_schema_validator() against validator.schema.org —
#   which IS sanctioned for programmatic use — remains the sole source for
#   rich_results_eligibility.json. Google RRT parity is not needed since
#   both tools run the same underlying JSON-LD validator.
# ---------------------------------------------------------------------------


def fetch_security_headers(
    host: str, *, site_root: pathlib.Path | None = None
) -> FetchResult:
    """securityheaders.com — open, HTML report (no JSON API publicly without key).

    The response is HTML; caller extracts the grade via regex. Keeps us within
    open_internet_only posture.
    """
    qs = urllib.parse.urlencode({"q": host, "hide": "on", "followRedirects": "on"})
    return _http(
        "GET",
        f"https://securityheaders.com/?{qs}",
        site_root=site_root,
        source="securityheaders_com",
        parse_json=False,
    )


# ---------------------------------------------------------------------------
# CLI entrypoint (so the runner can shell out)
# ---------------------------------------------------------------------------


def _cli() -> int:
    parser = argparse.ArgumentParser(prog="open_sources_fetchers")
    parser.add_argument(
        "--site-root",
        required=True,
        help="Path to the per-site audit root (contains audit-data/)",
    )
    parser.add_argument(
        "--out", required=True, help="Where to write the JSON result"
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("osv")
    p.add_argument("--ecosystem", required=True)
    p.add_argument("--name", required=True)
    p.add_argument("--version", default=None)

    p = sub.add_parser("psi")
    p.add_argument("--url", required=True)
    p.add_argument("--strategy", default="mobile", choices=["mobile", "desktop"])

    p = sub.add_parser("observatory")
    p.add_argument("--host", required=True)

    p = sub.add_parser("ssllabs")
    p.add_argument("--host", required=True)

    p = sub.add_parser("crtsh")
    p.add_argument("--domain", required=True)

    p = sub.add_parser("wayback")
    p.add_argument("--url-pattern", required=True)
    p.add_argument("--from-date", default="20190101")
    p.add_argument("--limit", type=int, default=500)

    p = sub.add_parser("cc-collinfo")

    p = sub.add_parser("cc-index")
    p.add_argument("--index-id", required=True)
    p.add_argument("--url-pattern", required=True)

    p = sub.add_parser("radar")
    p.add_argument("--endpoint", required=True)
    p.add_argument("--params", default="{}")

    p = sub.add_parser("doh")
    p.add_argument("--name", required=True)
    p.add_argument("--rrtype", default="A")
    p.add_argument("--resolver", default="cloudflare", choices=["cloudflare", "google"])

    p = sub.add_parser("schema-validator")
    p.add_argument("--input", required=True, help="URL or JSON-LD snippet")

    # `rrt` subcommand removed (legality cleanup 2026-04-24 — Google ToS).
    # Use `schema-validator` instead.

    p = sub.add_parser("security-headers")
    p.add_argument("--host", required=True)

    args = parser.parse_args()
    site_root = pathlib.Path(args.site_root).resolve()

    r: FetchResult
    if args.cmd == "osv":
        r = fetch_osv(args.ecosystem, args.name, args.version, site_root=site_root)
    elif args.cmd == "psi":
        r = fetch_psi(args.url, args.strategy, site_root=site_root)
    elif args.cmd == "observatory":
        r = fetch_mozilla_observatory(args.host, site_root=site_root)
    elif args.cmd == "ssllabs":
        r = fetch_ssl_labs(args.host, site_root=site_root)
    elif args.cmd == "crtsh":
        r = fetch_crtsh(args.domain, site_root=site_root)
    elif args.cmd == "wayback":
        r = fetch_wayback_cdx(
            args.url_pattern,
            from_date=args.from_date,
            limit=args.limit,
            site_root=site_root,
        )
    elif args.cmd == "cc-collinfo":
        r = fetch_cc_collinfo(site_root=site_root)
    elif args.cmd == "cc-index":
        r = fetch_cc_index(args.index_id, args.url_pattern, site_root=site_root)
    elif args.cmd == "radar":
        params = json.loads(args.params)
        r = fetch_cloudflare_radar(args.endpoint, params, site_root=site_root)
    elif args.cmd == "doh":
        r = fetch_doh(args.name, args.rrtype, resolver=args.resolver, site_root=site_root)
    elif args.cmd == "schema-validator":
        r = fetch_schema_validator(args.input, site_root=site_root)
    elif args.cmd == "security-headers":
        r = fetch_security_headers(args.host, site_root=site_root)
    else:
        parser.error(f"unknown cmd: {args.cmd}")
        return 2

    out_path = pathlib.Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(r.to_dict(), ensure_ascii=False, indent=2))
    return 0 if r.ok else 1


if __name__ == "__main__":
    sys.exit(_cli())
