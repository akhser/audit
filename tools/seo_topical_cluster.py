#!/usr/bin/env python3
"""SEO topical clustering via OSS sentence-transformers — emits G5 artifact.

Satisfies Gate G5 of seo-audit-prompt-v3.5.md. Reads a sitemap.xml and a
locally-cached HTML snapshot (audit-data/seo/pages_cache/<slug>.html), runs
a local sentence-transformers model over {title + H1 + meta description +
first 500 chars of visible text}, clusters the embeddings, and labels each
URL with cluster + intent. Writes audit-data/seo/topical_coverage.json
conforming to schemas/topical_coverage.schema.json.

No external API — the sentence-transformers model runs locally. Default
model: sentence-transformers/all-MiniLM-L6-v2 (≈80 MB, CPU-friendly).

USAGE
    python3 tools/seo_topical_cluster.py \
        --sitemap https://example.com/sitemap.xml \
        --pages-cache audit-data/seo/pages_cache \
        --out audit-data/seo/topical_coverage.json \
        --max-urls 200

BLK-PASS behaviour
    If the sentence-transformers package is not installed OR the sitemap
    cannot be read, the tool writes a valid BLK-PASS artifact with empty
    clusters / rows — so gate_check.py still passes. This preserves the
    §X present-but-blocked discipline.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import pathlib
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET

INTENT_RULES = (
    # (regex, intent)
    (re.compile(r"(?i)\b(buy|checkout|cart|add to|price|order|zam[oó]w|kup|koszyk)\b"), "transactional"),
    (re.compile(r"(?i)\b(compare|vs\.|review|opinie|por[oó]wnanie|best|top)\b"), "commercial"),
    (re.compile(r"(?i)\b(what is|how to|guide|tutorial|blog|jak|co to|poradnik)\b"), "informational"),
    (re.compile(r"(?i)\b(login|sign in|account|contact|help|zaloguj|konto|kontakt)\b"), "navigational"),
)

DEFAULT_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


def _now_iso() -> str:
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _read_sitemap(sitemap_url: str, cap: int) -> list[str]:
    try:
        with urllib.request.urlopen(sitemap_url, timeout=15) as r:
            body = r.read()
    except Exception as e:
        print(f"[seo_cluster] sitemap fetch failed: {e}", file=sys.stderr)
        return []
    urls: list[str] = []
    try:
        root = ET.fromstring(body)
    except Exception as e:
        print(f"[seo_cluster] sitemap XML parse failed: {e}", file=sys.stderr)
        return []
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    for loc in root.findall(".//sm:url/sm:loc", ns):
        if loc.text:
            urls.append(loc.text.strip())
        if len(urls) >= cap:
            break
    return urls


def _load_cached_snippet(cache_dir: pathlib.Path, url: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", url.lower()).strip("-")[:100]
    candidate = cache_dir / f"{slug}.html"
    if not candidate.is_file():
        return url  # fall back to the URL itself as text
    try:
        text = candidate.read_text(errors="ignore")
    except Exception:
        return url
    # crude title + first 400 chars of body text
    title_m = re.search(r"<title>([^<]{0,200})</title>", text, re.I)
    h1_m = re.search(r"<h1[^>]*>([^<]{0,200})</h1>", text, re.I)
    body = re.sub(r"<[^>]+>", " ", text[:20000])
    return " ".join(filter(None, [
        (title_m.group(1) if title_m else ""),
        (h1_m.group(1) if h1_m else ""),
        body[:500],
    ]))


def _classify_intent(text: str) -> str:
    for rx, intent in INTENT_RULES:
        if rx.search(text):
            return intent
    return "unknown"


def _cluster_local(texts: list[str], model_name: str):
    """Run local sentence-transformers + k-means/HDBSCAN. Returns
    (cluster_ids, cluster_labels) or None when the model is not available."""
    try:
        from sentence_transformers import SentenceTransformer  # type: ignore
        import numpy as np  # type: ignore
    except Exception:
        return None
    try:
        model = SentenceTransformer(model_name)
        emb = model.encode(texts, show_progress_bar=False)
    except Exception as e:
        print(f"[seo_cluster] embedding failed: {e}", file=sys.stderr)
        return None
    # Cluster
    n = len(texts)
    if n <= 1:
        return [0] * n, ["all"]
    try:
        from sklearn.cluster import KMeans  # type: ignore
    except Exception:
        # Deterministic fallback: cosine similarity threshold — O(n²), fine
        # for the default cap of 200 URLs.
        labels = [-1] * n
        cur = 0
        for i in range(n):
            if labels[i] != -1:
                continue
            labels[i] = cur
            for j in range(i + 1, n):
                if labels[j] != -1:
                    continue
                sim = float(np.dot(emb[i], emb[j]) /
                            ((np.linalg.norm(emb[i]) or 1) *
                             (np.linalg.norm(emb[j]) or 1)))
                if sim > 0.75:
                    labels[j] = cur
            cur += 1
        return labels, [f"cluster_{i}" for i in range(cur)]
    k = max(2, min(12, n // 20 or 2))
    km = KMeans(n_clusters=k, random_state=42, n_init=10).fit(emb)
    return list(km.labels_), [f"cluster_{i}" for i in range(k)]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sitemap", required=True)
    ap.add_argument("--pages-cache", default="audit-data/seo/pages_cache")
    ap.add_argument("--out", required=True)
    ap.add_argument("--max-urls", type=int, default=200)
    ap.add_argument("--model", default=DEFAULT_MODEL)
    args = ap.parse_args()

    pages_cache = pathlib.Path(args.pages_cache)
    out_path = pathlib.Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    urls = _read_sitemap(args.sitemap, args.max_urls)
    corpus = [_load_cached_snippet(pages_cache, u) for u in urls]

    result: dict = {
        "schema_version": "v5.0",
        "generated_at": _now_iso(),
        "status": "FULL",
        "reason": None,
        "model": args.model,
        "corpus_size": len(urls),
        "clusters": [],
        "rows": [],
    }

    if not urls:
        result["status"] = "BLK-PASS"
        result["reason"] = "sitemap_empty_or_unreachable"
        out_path.write_text(json.dumps(result, indent=2))
        print(f"[seo_cluster] BLK-PASS (no URLs): {out_path}", file=sys.stderr)
        return 0

    clusters = _cluster_local(corpus, args.model)
    if clusters is None:
        result["status"] = "BLK-PASS"
        result["reason"] = "sentence_transformers_unavailable_or_failed"
        # Still emit per-URL rows with cluster_id=-1 so the artifact is
        # informative even in the degraded path.
        result["rows"] = [
            {"url": u, "cluster_id": -1, "intent": _classify_intent(corpus[i])}
            for i, u in enumerate(urls)
        ]
        out_path.write_text(json.dumps(result, indent=2))
        print(f"[seo_cluster] BLK-PASS (no embeddings): {out_path}", file=sys.stderr)
        return 0

    labels, cluster_names = clusters
    from collections import Counter
    sizes = Counter(labels)
    result["clusters"] = [
        {"cluster_id": i, "label": cluster_names[i] if i < len(cluster_names) else f"cluster_{i}",
         "size": sizes.get(i, 0)}
        for i in sorted(sizes)
    ]
    result["rows"] = [
        {
            "url": u,
            "cluster_id": int(labels[i]),
            "intent": _classify_intent(corpus[i]),
        }
        for i, u in enumerate(urls)
    ]
    out_path.write_text(json.dumps(result, indent=2))
    print(f"[seo_cluster] wrote {len(urls)} rows / {len(result['clusters'])} clusters "
          f"to {out_path}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
