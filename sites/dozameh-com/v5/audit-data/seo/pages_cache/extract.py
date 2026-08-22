import json, re, sys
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

def text_of(el):
    return re.sub(r"\s+", " ", el.get_text(" ", strip=True)).strip() if el else None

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

    viewport_tag = soup.find("meta", attrs={"name": re.compile("^viewport$", re.I)})
    viewport = viewport_tag.get("content") if viewport_tag else None

    # JSON-LD blocks
    jsonld_blocks = []
    for script in soup.find_all("script", attrs={"type": "application/ld+json"}):
        raw = script.string or script.get_text() or ""
        raw = raw.strip()
        if not raw:
            continue
        try:
            parsed = json.loads(raw)
        except Exception as e:
            jsonld_blocks.append({"raw_len": len(raw), "parse_error": str(e)})
            continue
        jsonld_blocks.append({"raw_len": len(raw), "parsed": parsed})

    # visible text word count (strip script/style/nav/footer/header)
    body = soup.find("body")
    word_count = 0
    sentence_count = 0
    visible_text = ""
    if body:
        for tag in body.find_all(["script", "style", "noscript"]):
            tag.decompose()
        visible_text = text_of(body) or ""
        words = re.findall(r"[A-Za-zА-Яа-яЁё0-9]+(?:[-'][A-Za-zА-Яа-яЁё0-9]+)*", visible_text)
        word_count = len(words)
        sentences = re.split(r"(?<=[.!?…])\s+(?=[А-ЯA-Z0-9])", visible_text)
        sentence_count = len([s for s in sentences if len(s.strip()) > 1])

    # images
    imgs = soup.find_all("img")
    imgs_no_alt = sum(1 for i in imgs if not i.get("alt", "").strip())

    # nav links count (rough)
    links = soup.find_all("a", href=True)

    return {
        "url": url,
        "template": template,
        "title": title,
        "title_len": len(title) if title else 0,
        "h1_texts": h1_texts,
        "h1_count": len(h1s),
        "meta_description": meta_desc,
        "meta_description_len": len(meta_desc) if meta_desc else 0,
        "meta_robots": meta_robots,
        "canonical": canonical,
        "html_lang": html_lang,
        "viewport": viewport,
        "jsonld_blocks": jsonld_blocks,
        "word_count": word_count,
        "sentence_count": sentence_count,
        "total_images": len(imgs),
        "images_without_alt": imgs_no_alt,
        "total_links": len(links),
        "visible_text_sample": visible_text[:600],
    }

results = []
for url, fname, template in PAGES:
    try:
        r = extract(url, fname, template)
        results.append(r)
    except Exception as e:
        results.append({"url": url, "template": template, "error": str(e)})

out_path = CACHE / "extracted.json"
out_path.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
print(f"wrote {out_path} with {len(results)} pages")
