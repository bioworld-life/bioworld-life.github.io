#!/usr/bin/env python3
"""Wire OpenStax book pages' main player to real archive.org tracks.

Source of truth: data/openstax-tracks.json. Idempotent. Run after any
encyclopedia/library rebuild, which otherwise emits generic
bioworld-article-audio/<slug>-<lang>.mp3 URLs that may not exist.
"""
import html, json, os, re
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tracks = json.load(open(os.path.join(ROOT, "data/openstax-tracks.json"), encoding="utf-8"))["tracks"]
by_slug_lang = defaultdict(list)
titles = {}
for t in tracks:
    m = re.search(r"/books/([^/]+)/?$", t["page"])
    if not m:
        continue
    slug = m.group(1)
    by_slug_lang[(slug, t["lang"])].append(t)
    titles.setdefault(slug, {})[t["lang"]] = t["title"].split(" — ")[0]

patched = 0
for slug in sorted({s for s, _ in by_slug_lang}):
    for page_lang in ("en", "vi"):
        rel = f"{'vi/' if page_lang == 'vi' else ''}books/{slug}/index.html"
        path = os.path.join(ROOT, rel)
        if not os.path.exists(path):
            print("missing page", rel)
            continue
        cfg = {
            "bookId": slug,
            "title": titles[slug].get(page_lang) or titles[slug].get("en", slug),
            "rights_allow": any(t.get("rights_allow") for t in tracks if re.search(r"/books/([^/]+)/?$", t["page"]) and re.search(r"/books/([^/]+)/?$", t["page"]).group(1) == slug),
            "privateMode": False,
            "defaultLanguage": page_lang,
            "autoAdvance": True,
            "languages": {},
        }
        for lang in ("en", "vi"):
            chapters = []
            for t in by_slug_lang.get((slug, lang), []):
                chapters.append({
                    "id": t["id"],
                    "title": t["title"],
                    "audioUrl": t["url"],
                    "pdfUrl": t.get("pdfUrl",""),
                    "pdfPage": t.get("pdfPage", 1),
                    "transcriptCues": t.get("transcriptCues") or [{"start": 0, "text": t["title"]}],
                })
            if chapters:
                cfg["languages"][lang] = {
                    "label": "English" if lang == "en" else "Tiếng Việt",
                    "chapters": chapters,
                }
        s = open(path, encoding="utf-8").read()
        enc = html.escape(json.dumps(cfg, ensure_ascii=False), quote=True)
        s2, n = re.subn(
            r'(<div class="bw-player" data-player=")[^"]*(")',
            lambda m: m.group(1) + enc + m.group(2),
            s, count=1,
        )
        # Cache-bust player assets on these pages (stale {BW_V} placeholder).
        s2 = s2.replace("/assets/player.js?v={BW_V}", "/assets/player.js?v=20261228a")
        s2 = s2.replace("/assets/encyclopedia.js?v={BW_V}", "/assets/encyclopedia.js?v=20261228a")
        s2 = s2.replace("/assets/player.css?v={BW_V}", "/assets/player.css?v=20261228a")
        s2 = s2.replace("/assets/encyclopedia.css?v={BW_V}", "/assets/encyclopedia.css?v=20261228a")
        if n and s2 != s:
            open(path, "w", encoding="utf-8").write(s2)
            patched += 1
            print("patched", rel, {l: len(v["chapters"]) for l, v in cfg["languages"].items()})
print(f"patched={patched} slugs={len({s for s, _ in by_slug_lang})}")
