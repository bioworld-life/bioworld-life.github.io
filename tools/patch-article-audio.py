#!/usr/bin/env python3
"""Wire data/article-audio.json into article pages' Listen player.
Idempotent: replaces the bw-player data-player config chapters with
full-article audio (EN+VI) for every registered article id.
Run after each render batch; safe to re-run."""
import json, os, re, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
reg = json.load(open(os.path.join(ROOT, "data/article-audio.json"), encoding="utf-8"))["articles"]
arts = {a["id"]: a for a in json.load(open(os.path.join(ROOT, "data/articles.json"), encoding="utf-8"))["articles"]}
patched = 0
for aid, langs in reg.items():
    a = arts.get(aid)
    if not a:
        print("skip unknown", aid); continue
    for lang in ("en", "vi"):
        path = os.path.join(ROOT, a["url"][lang].strip("/"), "index.html")
        if not os.path.exists(path):
            print("missing page", path); continue
        s = open(path, encoding="utf-8").read()
        cfg = {"bookId": aid, "title": a[lang]["title"], "rights_allow": False,
               "privateMode": False, "defaultLanguage": lang, "autoAdvance": False,
               "languages": {}}
        for l in ("en", "vi"):
            if l in langs:
                cfg["languages"][l] = {"label": "English" if l == "en" else "Tiếng Việt",
                    "chapters": [{"id": "article", "title": langs[l]["title"],
                                  "audioUrl": langs[l]["url"], "pdfUrl": "", "pdfPage": 1,
                                  "transcriptCues": langs[l].get("transcriptCues", [])}]}
        enc = html.escape(json.dumps(cfg, ensure_ascii=False), quote=True)
        s2, n = re.subn(r'(<div class="bw-player" data-player=")[^"]*(")', r"\g<1>" + enc.replace("\\", "\\\\") + r"\g<2>", s, count=1)
        if n and s2 != s:
            open(path, "w", encoding="utf-8").write(s2); patched += 1
print(f"patched={patched} registered={len(reg)}")
