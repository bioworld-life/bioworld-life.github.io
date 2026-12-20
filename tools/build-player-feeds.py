
#!/usr/bin/env python3
"""BioWorld player data + RSS feeds generator.
BioWorld/Big History content ONLY. Explicitly excludes MyVietnam
audiophile/music/CD/karaoke content. Reads data/articles.json,
data/concepts.json, data/library.json and assets/audio/*.mp3.
Run hourly by cron; player app also fetches live JSON at runtime.
"""
import json, os, re, html
from datetime import datetime, timezone
from email.utils import format_datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys as _sys;_sys.path.insert(0,os.path.join(ROOT,'tools'));import cjk_guard;cjk_guard.check(ROOT)
BASE = "https:" + "//bioworld-life.github.io"
BANNED = re.compile(r"audiophile|karaoke|myvietnam|\bcd\b|lossless|flac", re.I)
def load(p):
    with open(os.path.join(ROOT,p),encoding="utf-8") as f: return json.load(f)
def esc(s): return html.escape(str(s or ""), quote=True)
CHAPTERS = [
 ("big-history-project","overview","universe","Big History Project — Overview","Lịch Sử Vĩ Đại — Tổng Quan","How 13.8 billion years connect in one story.","13,8 tỷ năm nối thành một câu chuyện như thế nào."),
 ("chapter-1-universe","chapter-1","universe","Chapter 1 — Our Universe","Chương 1 — Vũ Trụ Của Chúng Ta","How everything began and first structures formed.","Mọi thứ bắt đầu và cấu trúc đầu tiên hình thành ra sao."),
 ("chapter-2-solar-system-earth","chapter-2","earth","Chapter 2 — Solar System & Earth","Chương 2 — Hệ Mặt Trời & Trái Đất","How planets, and one habitable planet, came together.","Các hành tinh và một hành tinh có thể sống hình thành thế nào."),
 ("chapter-3-life","chapter-3","life","Chapter 3 — Life","Chương 3 — Sự Sống","How chemistry became cells, evolution and ecosystems.","Hóa học trở thành tế bào, tiến hóa và hệ sinh thái ra sao."),
 ("chapter-4-humans","chapter-4","humans","Chapter 4 — Humans","Chương 4 — Con Người","How collective learning made our species different.","Học tập tập thể làm loài người khác biệt thế nào."),
 ("chapter-5-modern-revolution-future","chapter-5","future","Chapter 5 — Modern World & Future","Chương 5 — Thế Giới Hiện Đại & Tương Lai","How complexity accelerated — and what comes next.","Độ phức tạp tăng tốc ra sao — và điều gì tiếp theo."),
]
PLAYLISTS = [
 ("big-history-journey",{"en":"🌌 Big History Journey","vi":"🌌 Hành Trình Lịch Sử Vĩ Đại"},["chapter-1","chapter-2","chapter-3","chapter-4","chapter-5"]),
 ("science-and-meaning",{"en":"🔭 Science & Meaning","vi":"🔭 Khoa Học & Ý Nghĩa"},["overview","chapter-4","chapter-5"]),
 ("mysteries",{"en":"🌀 Mysteries of Existence","vi":"🌀 Bí Ẩn Tồn Tại"},["chapter-1","chapter-3","overview"]),
 ("philosophy-focus",{"en":"🧭 Philosophy & Focus","vi":"🧭 Triết Học & Tiêu Điểm"},["chapter-4","chapter-5","overview"]),
 ("inner-outer-world",{"en":"☯️ Inner World — Outer World","vi":"☯️ Thế Giới Bên Trong — Bên Ngoài"},["overview","chapter-3","chapter-4"]),
]
def tracks():
    out=[]
    for slug,cid,thr,en,vi,den,dvi in CHAPTERS:
        for lang,title,desc in (("en",en,den),("vi",vi,dvi)):
            fn=f"{slug}-{lang}.mp3"; p=os.path.join(ROOT,"assets/audio",fn)
            if not os.path.exists(p): continue
            out.append({"id":f"{cid}-{lang}","chapter":cid,"lang":lang,"threshold":thr,
              "title":title,"desc":desc,"url":f"{BASE}/assets/audio/{fn}",
              "bytes":os.path.getsize(p),"page":f"{BASE}/{'vi/' if lang=='vi' else ''}player/#track={cid}-{lang}"})
    # Full-article audio (Henry Dec 20): data/article-audio.json registry
    reg_path=os.path.join(ROOT,"data/article-audio.json")
    if os.path.exists(reg_path):
        reg=load("data/article-audio.json").get("articles",{})
        arts={a["id"]:a for a in load("data/articles.json")["articles"]}
        for aid,langs in reg.items():
            a=arts.get(aid)
            if not a: continue
            for lang,info in langs.items():
                out.append({"id":f"article-{aid}-{lang}","kind":"article","article":aid,
                  "chapter":"article","lang":lang,"threshold":a.get("threshold",""),
                  "title":info.get("title") or a[lang]["title"],
                  "desc":a[lang].get("summary",""),"url":info["url"],
                  "bytes":info.get("bytes",0),"duration":info.get("duration",0),
                  "page":BASE+a["url"][lang]})
    return out
def rss(title,desc,link,items,lang="en"):
    now=format_datetime(datetime.now(timezone.utc))
    body=[]
    for it in items:
        enc=""
        if it.get("enclosure"):
            e=it["enclosure"]; enc=f'<enclosure url="{esc(e["url"])}" length="{e["bytes"]}" type="audio/mpeg"/>'
        body.append(f"<item><title>{esc(it['title'])}</title><link>{esc(it['link'])}</link>"
          f"<guid isPermaLink=\"false\">{esc(it['guid'])}</guid><description>{esc(it['desc'])}</description>"
          f"<pubDate>{now}</pubDate>{enc}</item>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" '
      'xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd"><channel>'
      f"<title>{esc(title)}</title><link>{esc(link)}</link><description>{esc(desc)}</description>"
      f"<language>{'vi' if lang=='vi' else 'en'}</language><lastBuildDate>{now}</lastBuildDate>"
      + "".join(body) + "</channel></rss>\n")
def main():
    art=load("data/articles.json")["articles"]; tr=tracks()
    for t in tr:
        assert not BANNED.search(t["title"]+t["url"]), t
    data={"generated":datetime.now(timezone.utc).isoformat(),"scope":"BioWorld/Big History only — no audiophile, music, CD or karaoke",
      "tracks":tr,"playlists":[{"id":i,"title":t,"chapters":c} for i,t,c in PLAYLISTS],
      "ecosystem":[{"id":"library","en":"📚 Library","vi":"📚 Thư Viện Sách","url":"/books/","url_vi":"/vi/books/"},
        {"id":"concepts","en":"💡 Concepts","vi":"💡 Khái Niệm","url":"/concepts/","url_vi":"/vi/concepts/"},
        {"id":"graph","en":"🕸️ Knowledge Graph","vi":"🕸️ Đồ Thị Tri Thức","url":"/graph/","url_vi":"/vi/graph/"},
        {"id":"timeline","en":"⏳ Timeline","vi":"⏳ Dòng Thời Gian","url":"/timeline/","url_vi":"/vi/timeline/"},
        {"id":"videos","en":"🎬 Videos","vi":"🎬 Video","url":"/category/videos/","url_vi":"/vi/category/videos/"},
        {"id":"educators","en":"🎓 Educators","vi":"🎓 Giáo Dục","url":"/educators/","url_vi":"/vi/educators/"}]}
    with open(os.path.join(ROOT,"data/player.json"),"w",encoding="utf-8") as f:
        json.dump(data,f,ensure_ascii=False,indent=1)
    os.makedirs(os.path.join(ROOT,"feeds"),exist_ok=True)
    def write(name,content):
        assert not BANNED.search(content.replace("no audiophile, music, CD or karaoke","").replace("không audiophile, nhạc, CD hay karaoke","")), name
        open(os.path.join(ROOT,"feeds",name),"w",encoding="utf-8").write(content)
    for lang in ("en","vi"):
        items=[{"title":t["title"],"link":t["page"],"guid":"bw-"+t["id"],"desc":t["desc"],
                "enclosure":{"url":t["url"],"bytes":t["bytes"]}} for t in tr if t["lang"]==lang]
        write(f"audio-{lang}.xml",rss(
          "Bio World Audio Lessons" if lang=="en" else "Bio World — Bài Học Âm Thanh",
          "Big History chapter audio lessons. BioWorld content only." if lang=="en" else "Bài học âm thanh Lịch Sử Vĩ Đại. Chỉ nội dung BioWorld.",
          f"{BASE}/{'vi/' if lang=='vi' else ''}player/",items,lang))
        for typ,name_en,name_vi in (("book","Books","Sách"),("concept","Key Concepts","Khái Niệm Then Chốt"),(None,"Articles","Bài Viết")):
            sel=[a for a in art if typ is None or a["type"]==typ]
            reg={}
            if os.path.exists(os.path.join(ROOT,"data/article-audio.json")):
                reg=load("data/article-audio.json").get("articles",{})
            items=[]
            for a in sel:
                it={"title":a[lang]["title"],"link":BASE+a["url"][lang],"guid":f"bw-{a['type']}-{a['id']}-{lang}",
                    "desc":a[lang].get("summary") or a[lang].get("definition") or ""}
                info=reg.get(a["id"],{}).get(lang)
                if info: it["enclosure"]={"url":info["url"],"bytes":info.get("bytes",0)}
                items.append(it)
            fn=f"{'articles' if typ is None else typ+'s'}-{lang}.xml"
            write(fn,rss(f"Bio World — {name_en}" if lang=="en" else f"Bio World — {name_vi}",
              "BioWorld/Big History encyclopedia updates only." if lang=="en" else "Cập nhật bách khoa BioWorld/Lịch Sử Vĩ Đại.",
              BASE+("/vi/" if lang=="vi" else "/"),items,lang))
    items=[{"title":t["title"],"link":t["page"],"guid":"bw-"+t["id"],"desc":t["desc"],
            "enclosure":{"url":t["url"],"bytes":t["bytes"]}} for t in tr]
    write("audio-all.xml",rss("Bio World Audio — EN + VI","All Big History audio lessons, English and Vietnamese.",BASE+"/player/",items))
    print(f"tracks={len(tr)} articles={len(art)} feeds=9")
if __name__=="__main__": main()
