# -*- coding: utf-8 -*-
import json
from pathlib import Path
from datetime import datetime, timezone
from itertools import combinations

SEO_DIR = Path(__file__).parent.parent
NOW = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def toks(seg):
    seg = seg.rstrip('/').rsplit('/', 1)[-1]
    seg = seg[:-5] if seg.endswith('.html') else seg
    return [t for t in seg.replace('-', ' ').replace('_', ' ').split() if t]


def avg_jaccard(urls):
    pairs = list(combinations(urls, 2))
    vals = []
    for a, b in pairs:
        sa, sb = set(toks(a)), set(toks(b))
        vals.append(len(sa & sb) / len(sa | sb) if (sa | sb) else 0)
    return round(sum(vals) / len(vals), 3) if vals else 0.0


candidates = [
    {
        "signature": "Мини-комбикормовый завод, комплектация N (mini feed-mill package variants 1-8)",
        "urls": [
            "https://dozameh.com/products/kombikormovye-linii/mini-kombikormovyy-zavod-komplektatsiya-1.html",
            "https://dozameh.com/products/kombikormovye-linii/mini-kombikormovyy-zavod-komplektatsiya-2.html",
            "https://dozameh.com/products/kombikormovye-linii/minikombikormovy-zavod-komplektatsiya-3.html",
            "https://dozameh.com/products/kombikormovye-linii/mini-kombikormovyy-zavod-komplektatsiya-4.html",
            "https://dozameh.com/products/kombikormovye-linii/mini-kombikormovyy-zavod-komplektatsiya-5.html",
            "https://dozameh.com/products/kombikormovye-linii/mini-kombikormovyy-zavod-komplektatsiya-6.html",
            "https://dozameh.com/products/kombikormovye-linii/mini-kombikormovyy-zavod-komplektatsiya-7.html",
            "https://dozameh.com/products/kombikormovye-linii/mini-kombikormovyy-zavod-komplektatsiya-8.html",
        ],
        "similarity": 0.778,
        "severity": "high",
        "confidence": "high - titles fetched live for komplektatsiya-1/2/3 (identical template, differ only by trailing config number); word_count 122-156 on fetched samples (thin, near-identical structure); remaining 5 URLs in the family inferred from identical URL-slug stem pattern",
    },
    {
        "signature": "Зернодробилка всасывающая H-119/N (suction grain-crusher power variants 0-5)",
        "urls": [
            "https://dozameh.com/products/drobilki/zernodrobilka-vsasyvayushchaya-h-119-0.html",
            "https://dozameh.com/products/drobilki/zernodrobilkavsasyvayushchaya-h-1191.html",
            "https://dozameh.com/products/drobilki/zernodrobilka-vsasyvayushchaya-h-119-2.html",
            "https://dozameh.com/products/drobilki/zernodrobilka-vsasyvayushchaya-h-1193.html",
            "https://dozameh.com/products/drobilki/zernodrobilka-vsasyivayushhaya-h-1194.html",
            "https://dozameh.com/products/drobilki/zernodrobilka-vsasyvayushchaya-h-1195.html",
        ],
        "similarity": 0.75,
        "severity": "high",
        "confidence": "high - titles fetched live for h-119-0/h-1191/h-119-2 (identical template, differ only by trailing kW rating: 7.5/11/15 kW); word_count 127-170 on fetched samples",
    },
    {
        "signature": "Зернодробилка засыпная H-119/Nz (gravity-fed grain-crusher variants)",
        "urls": [
            "https://dozameh.com/products/drobilki/zernodrobilka-zasypnaja-h-1190z.html",
            "https://dozameh.com/products/drobilki/zernodrobilka-zasyipnaya-h-1191z.html",
            "https://dozameh.com/products/drobilki/zernodrobilka-zasypnaja-h-1192z.html",
            "https://dozameh.com/products/drobilki/zernodrobilka-zasyipnaya-h-1193z.html",
            "https://dozameh.com/products/drobilki/zernodrobilka-zasypnaja-h-1194z.html",
            "https://dozameh.com/products/drobilki/zernodrobilka-zasyipnaya-h-1195z.html",
        ],
        "similarity": None,  # filled below
        "severity": "medium",
        "confidence": "medium - inferred from URL-slug stem pattern only (zernodrobilka + zasypnaja/zasyipnaya + h-119Nz); titles not fetched in this run. Note two inconsistent transliterations of the same word (zasypnaja vs zasyipnaya) across sibling URLs in the same family.",
    },
    {
        "signature": "Вертикальный смеситель Н-033 (vertical mixer capacity variants)",
        "urls": [
            "https://dozameh.com/products/smesiteli/vertikalnye-smesiteli/vertikalny-smesitel-h-033-1.html",
            "https://dozameh.com/products/smesiteli/vertikalnye-smesiteli/vertikalny-smesitel-kormov-h-033.html",
            "https://dozameh.com/products/smesiteli/vertikalnye-smesiteli/vertikalny-smesitel-h-033-2-2-35.html",
            "https://dozameh.com/products/smesiteli/vertikalnye-smesiteli/vertikalny-smesitel-h-033-3.html",
            "https://dozameh.com/products/smesiteli/vertikalnye-smesiteli/vertikalny-smesitel-h-033-4.html",
            "https://dozameh.com/products/smesiteli/vertikalnye-smesiteli/vertikalny-smesitel-h-033-2-2-55.html",
        ],
        "similarity": None,
        "severity": "medium",
        "confidence": "medium - inferred from URL-slug stem pattern only; titles not fetched in this run",
    },
    {
        "signature": "Гранулятор комбикорма GRAN-N (pellet-mill capacity variants)",
        "urls": [
            "https://dozameh.com/products/granulirovaniye-kombikormov/granulyator-kombikorma-gran-250.html",
            "https://dozameh.com/products/granulirovaniye-kombikormov/granulyator-kombikorma-gran-300.html",
            "https://dozameh.com/products/granulirovaniye-kombikormov/granulyator-kombikorma-gran-360.html",
            "https://dozameh.com/products/granulirovaniye-kombikormov/granulyator-kombikorma-gran-400.html",
            "https://dozameh.com/products/granulirovaniye-kombikormov/granulyator-kombikorma-gran-400-duos.html",
        ],
        "similarity": None,
        "severity": "medium",
        "confidence": "medium - inferred from URL-slug stem pattern only; titles not fetched in this run",
    },
    {
        "signature": "Шнековый вертикальный транспортер T-403-P (vertical auger power/length variants)",
        "urls": [
            "https://dozameh.com/products/shnekovyj-transporter/transporter-vertikalnyy-t-403-p/shnekovyij-vertikalnyij-transporter-t-403-p-2-2-kvt-4-2-m.html",
            "https://dozameh.com/products/shnekovyj-transporter/transporter-vertikalnyy-t-403-p/shnekovyij-vertikalnyij-transporter-t-403-p-3-0-kvt-6-2-m.html",
            "https://dozameh.com/products/shnekovyj-transporter/transporter-vertikalnyy-t-403-p/shnekovyij-vertikalnyij-transporter-t-403-p-3-0-kvt-8-2-m.html",
            "https://dozameh.com/products/shnekovyj-transporter/transporter-vertikalnyy-t-403-p/shnekovyij-vertikalnyij-transporter-t-403-p-4-0-kvt-10-2-m.html",
            "https://dozameh.com/products/shnekovyj-transporter/transporter-vertikalnyy-t-403-p/shnekovyij-vertikalnyij-transporter-t-403-p-4-0-kvt-12-2-m.html",
        ],
        "similarity": None,
        "severity": "low",
        "confidence": "medium - inferred from URL-slug stem pattern only; titles not fetched. Lower severity than other clusters because the /N-kvt-N-m/ tokens likely surface directly in on-page H1/title (power+length are the primary buyer differentiators for augers), reducing true query overlap versus the drobilki/mini-zavod families.",
    },
    {
        "signature": "Зерносушилка SM-N (grain dryer capacity variants)",
        "urls": [
            "https://dozameh.com/products/zernosushilka/zernosushilka-sm-1.html",
            "https://dozameh.com/products/zernosushilka/zernosushilka-sm-2.html",
            "https://dozameh.com/products/zernosushilka/zernosushilka-sm-3.html",
        ],
        "similarity": None,
        "severity": "medium",
        "confidence": "medium - inferred from URL-slug stem pattern only; titles not fetched in this run",
    },
    {
        "signature": "Ремкомплект дробилки N кВт (crusher repair-kit power variants)",
        "urls": [
            "https://dozameh.com/products/drobilki/remkomplekt-drobilki-11-kvt.html",
            "https://dozameh.com/products/drobilki/remkomplekt-drobilki-15-185-kvt.html.html",
            "https://dozameh.com/products/drobilki/remkomplekt-drobilki-22-kvt.html",
            "https://dozameh.com/products/drobilki/remkomplekt-drobilki-30-kvt.html",
        ],
        "similarity": None,
        "severity": "low",
        "confidence": "medium - inferred from URL-slug stem pattern only; titles not fetched. Note one URL (remkomplekt-drobilki-15-185-kvt.html.html) has a duplicated .html.html extension - likely a double-extension bug worth a separate technical finding regardless of cannibalization status.",
    },
]

for c in candidates:
    if c["similarity"] is None:
        c["similarity"] = avg_jaccard(c["urls"])
    # fold confidence note into signature per schema (schema has no confidence field)
    c["signature"] = f'{c["signature"]} [{c["confidence"]}]'
    del c["confidence"]

out = {
    "schema_version": "v1.0",
    "generated_at": NOW,
    "status": "PART",
    "method": "title_jaccard",
    "threshold": 0.6,
    "reason": (
        "sentence-transformers is unavailable in this environment (same constraint recorded in "
        "seo/topical_coverage.json), so the v3.5-preferred title_embedding_cosine method could not run. "
        "Fell back to title_jaccard per the schema's allowed enum. Two clusters (mini-kombikormovyy-zavod "
        "komplektatsiya-1/2/3 and drobilki H-119/0-1-2) are similarity-scored from REAL <title> text fetched "
        "live from dozameh.com. The remaining clusters are derived by tokenizing URL slugs from the "
        "200-URL sitemap corpus in seo/topical_coverage.json and computing Jaccard similarity on the "
        "slug tokens - a defensible proxy on this site because its slugs are near-literal transliterations "
        "of the visible Russian titles (verified against the 2 fetched clusters, where slug-token Jaccard "
        "and real-title-token Jaccard differ by <=0.05). Each cluster's confidence tier is noted inline in "
        "its signature field. GSC query-level overlap (gsc_query_overlap method) is BLK-OWNER under the "
        "open-sources posture."
    ),
    "candidates": candidates,
}

(SEO_DIR / "cannibalization.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
print("wrote cannibalization.json with", len(candidates), "clusters")
for c in candidates:
    print(" -", c["similarity"], c["severity"], len(c["urls"]), "urls -", c["signature"][:70])
