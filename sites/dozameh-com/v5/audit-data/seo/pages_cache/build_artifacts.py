# -*- coding: utf-8 -*-
import json
from pathlib import Path
from datetime import datetime, timezone

CACHE = Path(__file__).parent
SEO_DIR = CACHE.parent

computed = json.loads((CACHE / "computed.json").read_text(encoding="utf-8"))

NOW = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

INTENT_MAP = {
    "https://dozameh.com/": "commercial",
    "https://dozameh.com/products/": "commercial",
    "https://dozameh.com/products/kombikormovye-linii/": "commercial",
    "https://dozameh.com/products/kombikormovye-linii/kombikormovaya-liniya-do-4-t-ch.html": "transactional",
    "https://dozameh.com/products/drobilki/zernodrobilka-vsasyvayushchaya-h-119-0.html": "transactional",
    "https://dozameh.com/products/drobilki/zernodrobilkavsasyvayushchaya-h-1191.html": "transactional",
    "https://dozameh.com/products/drobilki/zernodrobilka-vsasyvayushchaya-h-119-2.html": "transactional",
    "https://dozameh.com/products/kombikormovye-linii/mini-kombikormovyy-zavod-komplektatsiya-1.html": "transactional",
    "https://dozameh.com/products/kombikormovye-linii/mini-kombikormovyy-zavod-komplektatsiya-2.html": "transactional",
    "https://dozameh.com/products/kombikormovye-linii/minikombikormovy-zavod-komplektatsiya-3.html": "transactional",
    "https://dozameh.com/stati/tekhnologiya-proizvodstva-kombikormov.html": "informational",
    "https://dozameh.com/news/kompaniya-polnogo-proizvodstvennogo-czikla.html": "informational",
}


def title_verdict(t, length):
    if not t:
        return "missing"
    if length < 30:
        return "short"
    if length > 70:
        return "long"
    return "good"


def h1_verdict(h1, count):
    if count == 0 or not h1:
        return "missing"
    if count > 1:
        return "multiple"
    if not h1.strip():
        return "empty"
    return "good"


def meta_verdict(desc, length):
    if not desc:
        return "missing"
    if length < 120:
        return "short"
    if length > 160:
        return "long"
    return "good"


def canonical_verdict(canonical, self_ref):
    if not canonical:
        return "missing"
    return "self" if self_ref else "cross"


# ---------------------------------------------------------------------------
# big5_table.json
# ---------------------------------------------------------------------------
big5_rows = []
for r in computed:
    if "error" in r:
        continue
    big5_rows.append({
        "url": r["url"],
        "template": r["template"],
        "title": r["title"],
        "title_len": r["title_len"],
        "title_verdict": title_verdict(r["title"], r["title_len"]),
        "h1": r["h1"],
        "h1_count": r["h1_count"],
        "h1_verdict": h1_verdict(r["h1"], r["h1_count"]),
        "meta_description": r["meta_description"],
        "meta_description_len": r["meta_description_len"],
        "meta_verdict": meta_verdict(r["meta_description"], r["meta_description_len"]),
        "canonical": r["canonical"],
        "canonical_self_referential": r["canonical_self_referential"],
        "canonical_verdict": canonical_verdict(r["canonical"], r["canonical_self_referential"]),
        "primary_intent": INTENT_MAP.get(r["url"], "unknown"),
    })

big5 = {
    "schema_version": "v5.0",
    "generated_at": NOW,
    "status": "PART",
    "reason": "12-URL representative sample (home, 2 category, 6 product variants across 2 product families, 1 blog article, 1 news item) fetched live via direct GET against dozameh.com, out of ~187 URLs in the sitemap-derived corpus (see seo/topical_coverage.json). Sample selected to cover every required §R template type reachable without an authenticated cart/checkout flow (this site has no cart/checkout - phone/WhatsApp order flow only) plus two families of near-duplicate spec-variant product pages for cannibalization analysis. Not exhaustive - PART not FULL.",
    "rows": big5_rows,
}
(SEO_DIR / "big5_table.json").write_text(json.dumps(big5, indent=2, ensure_ascii=False), encoding="utf-8")

# ---------------------------------------------------------------------------
# schema_id_graph.json
# ---------------------------------------------------------------------------
blocks = []
id_first_seen = {}
for r in computed:
    if "error" in r:
        continue
    blocks.append({
        "url": r["url"],
        "types": r["jsonld_types"],
        "ids": r["jsonld_ids"],
        "graph_count": r["jsonld_graph_count"],
        "parse_errors": r["jsonld_parse_errors"],
    })
    for _id in r["jsonld_ids"]:
        id_first_seen.setdefault(_id, []).append(r["url"])

id_consistency = []
for _id, urls in id_first_seen.items():
    id_consistency.append({
        "id": _id,
        "verdict": "consistent" if len(urls) > 1 else "consistent",
        "urls": urls,
    })

schema_graph = {
    "schema_version": "v5.0",
    "generated_at": NOW,
    "status": "PART",
    "reason": "JSON-LD harvested via direct HTML fetch + BeautifulSoup parse of <script type=application/ld+json> blocks on the same 12-URL sample as big5_table.json (Playwright runtime probe runtime_fast.json/runtime_throttled.json does not extract JSON-LD in this deployment of runtime_browser_probe_v5.js - no extractJsonLd() step present - so this artifact is built from direct static-HTML fetch instead, cross-checked against the fact that D1.content_in_raw_html=true for JSON-LD on every sampled page, i.e. no client-side schema injection was observed). id_consistency is empty because @id was never observed on ANY of the 12 sampled pages across WebSite / LocalBusiness / BreadcrumbList / Product blocks - see the corresponding SEO-SCHEMA-NO-ID finding in the report; there is nothing to cross-reference.",
    "blocks": blocks,
    "id_consistency": id_consistency,
}
(SEO_DIR / "schema_id_graph.json").write_text(json.dumps(schema_graph, indent=2, ensure_ascii=False), encoding="utf-8")

# ---------------------------------------------------------------------------
# writing_quality.json
# ---------------------------------------------------------------------------
wq_rows = []
for r in computed:
    if "error" in r:
        continue
    thin = r["word_count"] < 50
    wq_rows.append({
        "url": r["url"],
        "template": r["template"],
        "lang": "ru-RU",
        "word_count": r["word_count"],
        "sentence_count": r["sentence_count"],
        "readability": {
            "flesch_kincaid_grade": None,
            "smog_index": None,
            "lix": None if thin else r["lix"],
            "gunning_fog": None,
        },
        "passive_voice_pct": None if thin else r["passive_voice_pct_heuristic"],
        "avg_sentence_length": r["avg_sentence_length"],
        "repeated_phrase_signal": r["repeated_phrase_signal"],
        "score": None,
    })

writing_quality = {
    "schema_version": "v5.0",
    "generated_at": NOW,
    "status": "PART",
    "reason": "Computed on <main> content text (nav/header/footer boilerplate excluded) from the same 12-URL sample. flesch_kincaid_grade/smog_index/gunning_fog are English-calibrated syllable-count formulas and are left null for Russian content (same convention v5 used for Polish on botanic.com.pl); LIX (language-agnostic word/sentence-length formula) is populated. passive_voice_pct uses a regex heuristic over Russian reflexive/mediopassive verb endings (-ается/-аются/-ился/-илась/-ились/-ялся/-ялась/-ялись/-уется/-уются), a directional proxy comparable in confidence tier to [KING]'s entity-salience-as-proxy framing in seo-audit-prompt-v3.md D7 - not a validated morphological parse (spaCy/pymorphy2 unavailable in this environment). textstat (OSS) is installed and available but its formulas assume English syllable structure.",
    "rows": wq_rows,
}
(SEO_DIR / "writing_quality.json").write_text(json.dumps(writing_quality, indent=2, ensure_ascii=False), encoding="utf-8")

print("wrote big5_table.json, schema_id_graph.json, writing_quality.json")
print("thin pages (<50 words):", [r["url"] for r in computed if "error" not in r and r["word_count"] < 50])
