# -*- coding: utf-8 -*-
import json, re
from pathlib import Path
from bs4 import BeautifulSoup

CACHE = Path(__file__).parent

PAGES = [
    ("https://dozameh.com/", "home.html", "home_desktop"),
    ("https://dozameh.com/products/", "category_products.html", "category_desktop"),
    ("https://dozameh.com/products/kombikormovye-linii/", "category_kombikorm.html", "category_desktop"),
    ("https://dozameh.com/products/kombikormovye-linii/kombikormovaya-liniya-do-4-t-ch.html", "product_kombikorm_4t.html", "product_desktop"),
    ("https://dozameh.com/products/drobilki/zernodrobilka-vsasyvayushchaya-h-119-0.html", "product_drobilka.html", "product_desktop"),
    ("https://dozameh.com/products/drobilki/zernodrobilkavsasyvayushchaya-h-1191.html", "product_drobilka_h1191.html", "product_desktop"),
    ("https://dozameh.com/products/drobilki/zernodrobilka-vsasyvayushchaya-h-119-2.html", "product_drobilka_h1192.html", "product_desktop"),
    ("https://dozameh.com/products/kombikormovye-linii/mini-kombikormovyy-zavod-komplektatsiya-1.html", "product_mini1.html", "product_desktop"),
    ("https://dozameh.com/products/kombikormovye-linii/mini-kombikormovyy-zavod-komplektatsiya-2.html", "product_mini2.html", "product_desktop"),
    ("https://dozameh.com/products/kombikormovye-linii/minikombikormovy-zavod-komplektatsiya-3.html", "product_mini3.html", "product_desktop"),
    ("https://dozameh.com/stati/tekhnologiya-proizvodstva-kombikormov.html", "article_tech.html", "other"),
    ("https://dozameh.com/news/kompaniya-polnogo-proizvodstvennogo-czikla.html", "news_item.html", "other"),
]

WORD_RE = re.compile(r"[A-Za-zА-Яа-яЁё0-9]+(?:[-'][A-Za-zА-Яа-яЁё0-9]+)*")
SENT_SPLIT_RE = re.compile(r"(?<=[.!?…])\s+(?=[А-ЯA-Z0-9])")
PASSIVE_RE = re.compile(
    r"\b\w*(?:ается|аются|ялся|ялась|ялись|ился|илась|ились|уется|уются|ovan\w*)\b",
    re.IGNORECASE,
)


def text_of(el):
    return re.sub(r"\s+", " ", el.get_text(" ", strip=True)).strip() if el else None


def compute_lix(words, sentences):
    if not words or not sentences:
        return None
    n_words = len(words)
    n_sent = max(sentences, 1)
    long_words = sum(1 for w in words if len(w) > 6)
    return round((n_words / n_sent) + (long_words * 100.0 / n_words), 1)


def repeated_phrase_signal(words):
    if len(words) < 6:
        return 0.0
    grams = [" ".join(words[i:i+3]).lower() for i in range(len(words) - 2)]
    if not grams:
        return 0.0
    from collections import Counter
    c = Counter(grams)
    repeated = sum(v for v in c.values() if v > 1)
    return round(min(repeated / len(grams), 1.0), 3)


def extract(url, fname, template):
    html = (CACHE / fname).read_text(encoding="utf-8", errors="replace")
    soup = BeautifulSoup(html, "lxml")

    title_tag = soup.find("title")
    title = text_of(title_tag)
    h1s = soup.find_all("h1")
    h1_texts = [text_of(h) for h in h1s]
    meta_desc_tag = soup.find("meta", attrs={"name": re.compile("^description$", re.I)})
    meta_desc = meta_desc_tag.get("content").strip() if meta_desc_tag and meta_desc_tag.get("content") else None
    meta_robots_tag = soup.find("meta", attrs={"name": re.compile("^robots$", re.I)})
    meta_robots = meta_robots_tag.get("content").strip() if meta_robots_tag and meta_robots_tag.get("content") else None
    canonical_tag = soup.find("link", rel=lambda v: v and "canonical" in v)
    canonical = canonical_tag.get("href").strip() if canonical_tag and canonical_tag.get("href") else None
    html_tag = soup.find("html")
    html_lang = html_tag.get("lang") if html_tag else None

    # JSON-LD blocks (types/ids/parse errors)
    jsonld_types = []
    jsonld_ids = []
    parse_errors = []
    graph_count = 0
    for script in soup.find_all("script", attrs={"type": "application/ld+json"}):
        raw = (script.string or script.get_text() or "").strip()
        if not raw:
            continue
        graph_count += 1
        try:
            parsed = json.loads(raw)
        except Exception as e:
            snippet = raw[:60].replace("\n", " ")
            parse_errors.append(f"block starting '{snippet}...': {type(e).__name__}: {e}")
            continue
        blocks = parsed if isinstance(parsed, list) else [parsed]
        for b in blocks:
            if isinstance(b, dict):
                t = b.get("@type")
                if isinstance(t, list):
                    jsonld_types.extend(t)
                elif t:
                    jsonld_types.append(t)
                if b.get("@id"):
                    jsonld_ids.append(b["@id"])
                if "@graph" in b and isinstance(b["@graph"], list):
                    for g in b["@graph"]:
                        if isinstance(g, dict):
                            gt = g.get("@type")
                            if gt:
                                jsonld_types.append(gt)
                            if g.get("@id"):
                                jsonld_ids.append(g["@id"])

    # Main content extraction (fallback to body)
    main = soup.find("main") or soup.find("body")
    content_extracted_from = "main" if soup.find("main") else "body"
    words, sentence_count, main_text = [], 0, ""
    if main:
        main_copy = BeautifulSoup(str(main), "lxml")
        for tag in main_copy.find_all(["script", "style", "noscript"]):
            tag.decompose()
        main_text = text_of(main_copy) or ""
        words = WORD_RE.findall(main_text)
        sentences = SENT_SPLIT_RE.split(main_text)
        sentence_count = len([s for s in sentences if len(s.strip()) > 1])

    lix = compute_lix(words, sentence_count)
    passive_matches = PASSIVE_RE.findall(main_text)
    passive_pct = round(min(len(passive_matches) / max(sentence_count, 1) * 100, 100.0), 1) if sentence_count else None
    rep_signal = repeated_phrase_signal([w.lower() for w in words])
    avg_sent_len = round(len(words) / sentence_count, 1) if sentence_count else None

    imgs = soup.find_all("img")
    imgs_no_alt = sum(1 for i in imgs if not i.get("alt", "").strip())

    return {
        "url": url,
        "template": template,
        "title": title,
        "title_len": len(title) if title else 0,
        "h1": h1_texts[0] if h1_texts else None,
        "h1_count": len(h1s),
        "meta_description": meta_desc,
        "meta_description_len": len(meta_desc) if meta_desc else 0,
        "meta_robots": meta_robots,
        "canonical": canonical,
        "canonical_self_referential": bool(canonical and canonical.rstrip("/") == url.rstrip("/")),
        "html_lang": html_lang,
        "jsonld_types": jsonld_types,
        "jsonld_ids": jsonld_ids,
        "jsonld_parse_errors": parse_errors,
        "jsonld_graph_count": graph_count,
        "content_extracted_from": content_extracted_from,
        "word_count": len(words),
        "sentence_count": sentence_count,
        "lix": lix,
        "passive_voice_pct_heuristic": passive_pct,
        "avg_sentence_length": avg_sent_len,
        "repeated_phrase_signal": rep_signal,
        "total_images": len(imgs),
        "images_without_alt": imgs_no_alt,
        "main_text_full": main_text,
    }


results = []
for url, fname, template in PAGES:
    try:
        results.append(extract(url, fname, template))
    except Exception as e:
        results.append({"url": url, "template": template, "error": str(e)})

out_path = CACHE / "computed.json"
out_path.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
print(f"wrote {out_path} with {len(results)} pages")
for r in results:
    if "error" in r:
        print("ERROR", r["url"], r["error"])
    else:
        print(r["url"], "| words:", r["word_count"], "| sent:", r["sentence_count"], "| lix:", r["lix"],
              "| passive%:", r["passive_voice_pct_heuristic"], "| rep:", r["repeated_phrase_signal"],
              "| jsonld_types:", r["jsonld_types"], "| ids:", r["jsonld_ids"], "| errs:", r["jsonld_parse_errors"])
