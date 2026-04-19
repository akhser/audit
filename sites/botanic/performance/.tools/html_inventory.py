#!/usr/bin/env python3
"""Parse HTML → script inventory, image inventory, resource hints, SSR markers."""
import json, re, sys, gzip, os, glob
from html.parser import HTMLParser

class Inv(HTMLParser):
    def __init__(self):
        super().__init__()
        self.scripts, self.images, self.links, self.styles, self.iframes = [], [], [], [], []
        self.inline_scripts = []
        self.meta = []
        self.speculation_rules = None
        self.html_attrs = {}
        self._in_script = False
        self._script_attrs = {}
        self._script_buf = []

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if tag == "html":
            self.html_attrs = d
        elif tag == "script":
            self._in_script = True
            self._script_attrs = d
            self._script_buf = []
            if d.get("src"):
                self.scripts.append({
                    "src": d.get("src"),
                    "async": "async" in d,
                    "defer": "defer" in d,
                    "type": d.get("type"),
                    "fetchpriority": d.get("fetchpriority"),
                    "crossorigin": d.get("crossorigin"),
                    "nomodule": "nomodule" in d,
                })
        elif tag == "img":
            self.images.append({
                "src": d.get("src") or d.get("data-src"),
                "loading": d.get("loading"),
                "fetchpriority": d.get("fetchpriority"),
                "decoding": d.get("decoding"),
                "srcset": d.get("srcset"),
                "sizes": d.get("sizes"),
                "alt": bool(d.get("alt")),
                "width": d.get("width"),
                "height": d.get("height"),
                "class": d.get("class"),
            })
        elif tag == "link":
            self.links.append({
                "rel": d.get("rel"),
                "href": d.get("href"),
                "as": d.get("as"),
                "media": d.get("media"),
                "fetchpriority": d.get("fetchpriority"),
                "crossorigin": d.get("crossorigin"),
                "imagesrcset": d.get("imagesrcset"),
            })
        elif tag == "style":
            self.styles.append({"media": d.get("media")})
        elif tag == "iframe":
            self.iframes.append({
                "src": d.get("src"),
                "loading": d.get("loading"),
                "sandbox": d.get("sandbox"),
                "title": d.get("title"),
            })
        elif tag == "meta":
            self.meta.append(d)

    def handle_endtag(self, tag):
        if tag == "script" and self._in_script:
            inner = "".join(self._script_buf)
            t = self._script_attrs.get("type", "")
            if t == "speculationrules":
                try:
                    self.speculation_rules = json.loads(inner)
                except Exception as e:
                    self.speculation_rules = {"parse_error": str(e)}
            if not self._script_attrs.get("src") and inner.strip():
                self.inline_scripts.append({
                    "type": t,
                    "length": len(inner),
                    "async": "async" in self._script_attrs,
                    "defer": "defer" in self._script_attrs,
                })
            self._in_script = False
            self._script_attrs = {}
            self._script_buf = []

    def handle_data(self, data):
        if self._in_script:
            self._script_buf.append(data)

def load(path):
    with open(path, "rb") as f:
        raw = f.read()
    if raw[:2] == b"\x1f\x8b":
        raw = gzip.decompress(raw)
    return raw.decode("utf-8", errors="replace")

def detect(html):
    # Framework / SSR markers
    markers = {
        "next": bool(re.search(r"__NEXT_DATA__|/_next/static", html)),
        "nuxt": bool(re.search(r"__NUXT__|_nuxt/", html)),
        "sveltekit": bool(re.search(r"/_app/immutable", html)),
        "astro": bool(re.search(r"astro-island|/_astro/", html)),
        "qwik": bool(re.search(r"q:container|q:base|qwik/core", html)),
        "remix": bool(re.search(r"_remixContext|__remixManifest", html)),
        "angular": bool(re.search(r"ng-version|ngcontent", html)),
        "vue": bool(re.search(r"data-v-|__VUE__|__vue_app__", html)),
        "react_csr_shell": bool(re.search(r'<div id="root"></div>|<div id="app"></div>', html)),
        "rsc": bool(re.search(r'_flight|react-server-dom', html)),
        "jquery": bool(re.search(r'jquery', html, re.I)),
        "gtm": bool(re.search(r'GTM-[A-Z0-9]+', html)),
        "ga4": bool(re.search(r'G-[A-Z0-9]+|gtag\(|googletagmanager\.com/gtag', html)),
        "facebook_pixel": bool(re.search(r'fbq\(|connect\.facebook\.net/.+fbevents', html)),
        "cookiebot": bool(re.search(r'cookiebot', html, re.I)),
        "onetrust": bool(re.search(r'onetrust|otBannerSdk', html, re.I)),
        "hotjar": bool(re.search(r'hotjar', html, re.I)),
        "intercom": bool(re.search(r'intercom', html, re.I)),
        "idosell_saas": bool(re.search(r'DCSaaS|data-fmc|iaiscripts', html, re.I)),
        "workbox": bool(re.search(r'workbox|__WB_MANIFEST', html)),
        "service_worker_register": bool(re.search(r'serviceWorker\.register', html)),
        "speculation_rules_inline": bool(re.search(r'type=["\']speculationrules', html)),
        "react_compiler": bool(re.search(r'react/compiler-runtime|"use memo"', html)),
        "view_transitions_js": bool(re.search(r'startViewTransition\(', html)),
        "view_transitions_css": bool(re.search(r'@view-transition|view-transition-name', html)),
        "scheduler_yield": bool(re.search(r'scheduler\.yield\(', html)),
        "requestidlecallback": bool(re.search(r'requestIdleCallback\(', html)),
        "import_on_interaction": bool(re.search(r'addEventListener\([^)]+\)[^}]*?\bimport\(', html, re.DOTALL)),
        "webpack_chunks": bool(re.search(r'__webpack_require__\.e\(', html)),
        "vite_preload": bool(re.search(r'__vitePreload\(', html)),
    }
    return markers

def scripts_critical(scripts):
    # Scripts in head without async/defer/module == render-blocking
    blocking = [s for s in scripts if not (s.get("async") or s.get("defer") or s.get("type") == "module")]
    return blocking

if __name__ == "__main__":
    os.makedirs("./audit-data/inventory", exist_ok=True)
    for html_file in glob.glob("./audit-data/html_*.html"):
        slug = os.path.basename(html_file).replace("html_", "").replace(".html", "")
        html = load(html_file)
        p = Inv()
        p.feed(html)
        out = {
            "source_file": html_file,
            "html_bytes_decoded": len(html),
            "html_attrs": p.html_attrs,
            "scripts": p.scripts,
            "inline_scripts": p.inline_scripts,
            "images": p.images,
            "links": p.links,
            "styles_count": len(p.styles),
            "iframes": p.iframes,
            "meta": p.meta,
            "speculation_rules": p.speculation_rules,
            "framework_markers": detect(html),
            "counts": {
                "scripts_external": len(p.scripts),
                "scripts_inline": len(p.inline_scripts),
                "images": len(p.images),
                "iframes": len(p.iframes),
                "stylesheets": len([l for l in p.links if (l.get("rel") or "").lower() == "stylesheet"]),
                "preloads": len([l for l in p.links if (l.get("rel") or "").lower() == "preload"]),
                "preconnects": len([l for l in p.links if (l.get("rel") or "").lower() == "preconnect"]),
                "dns_prefetches": len([l for l in p.links if (l.get("rel") or "").lower() == "dns-prefetch"]),
                "prefetches": len([l for l in p.links if (l.get("rel") or "").lower() == "prefetch"]),
                "modulepreloads": len([l for l in p.links if (l.get("rel") or "").lower() == "modulepreload"]),
            },
            "render_blocking_scripts_in_head": len(scripts_critical(p.scripts)),
            "images_without_dims": len([i for i in p.images if not (i.get("width") and i.get("height"))]),
            "images_without_alt": len([i for i in p.images if not i.get("alt")]),
            "images_without_lazy": len([i for i in p.images if not i.get("loading")]),
        }
        out_path = f"./audit-data/inventory/{slug}.json"
        with open(out_path, "w") as f:
            json.dump(out, f, indent=2)
        print(f"wrote {out_path}: {out['counts']}")
