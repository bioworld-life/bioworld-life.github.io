
#!/usr/bin/env python3
"""BioWorld player data + RSS feeds generator.
BioWorld/Big History content ONLY. Explicitly excludes MyVietnam
audiophile/music/CD/karaoke content. Reads data/articles.json,
data/concepts.json, data/library.json and assets/audio/*.mp3.
Run hourly by cron; player app also fetches live JSON at runtime.
"""
import json, os, re, html, urllib.request
from datetime import datetime, timezone
from email.utils import format_datetime, parsedate_to_datetime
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
    arts={a["id"]:a for a in load("data/articles.json")["articles"]}
    out+=book_tracks({t["id"] for t in out},arts)
    return out

# --- Audiobook auto-wiring (Henry Dec 20) ---
# Public/CC audio is auto-discovered hourly from archive.org items +
# local Drive manifests, deduped by track id. Private/commercial audio
# (Harari trilogy, commercial companions) is NEVER put in public
# tracks/feeds; only counts + a noindex private-shelf link are emitted.
ARCHIVE_ITEMS=[("bio-world-companion-audiobooks","book"),
 ("introduction-to-human-geography-chapter-1-en-vi","book"),
 ("bioworld-article-audio","article")]
def archive_files(ident):
    try:
        req=urllib.request.Request("https://archive.org/metadata/"+ident,
            headers={"User-Agent":"bioworld-player-builder"})
        with urllib.request.urlopen(req,timeout=25) as r:
            d=json.load(r)
        return [f for f in d.get("files",[]) if f["name"].lower().endswith(".mp3")]
    except Exception:
        return []
def humanize(stem):
    stem=re.sub(r"^\d+-","",stem); stem=stem.replace("-final","")
    return " ".join(w if w.isupper() else w.capitalize() for w in stem.split("-"))
def book_tracks(existing_ids, arts):
    out=[]
    for ident,kind in ARCHIVE_ITEMS:
        for f in archive_files(ident):
            name=f["name"]; stem=name[:-4]
            m=re.search(r"-(en|vi)$",stem.replace("-final",""))
            if not m: continue
            lang=m.group(1); base=stem.replace("-final","")[:-(len(lang)+1)]
            if kind=="article":
                a=arts.get(base)
                if not a: continue
                tid=f"article-{base}-{lang}"
                if tid in existing_ids: continue
                out.append({"id":tid,"kind":"article","article":base,"chapter":"article",
                  "lang":lang,"threshold":a.get("threshold",""),
                  "title":a[lang]["title"],"desc":a[lang].get("summary",""),
                  "url":f"https://archive.org/download/{ident}/{name}",
                  "bytes":int(f.get("size",0)),"duration":float(f.get("length",0) or 0),
                  "page":BASE+a["url"][lang]})
            else:
                tid=f"book-{base}-{lang}"
                if tid in existing_ids: continue
                title=humanize(base)
                if "human-geography" in base or "dia-ly-nhan-van" in base:
                    ch=re.search(r"(?:ch|chuong-)(\d+)",base)
                    n=ch.group(1) if ch else ""
                    title=(f"Introduction to Human Geography — Chapter {n}" if lang=="en"
                           else f"Địa Lý Nhân Văn — Chương {n}")
                out.append({"id":tid,"kind":"book","chapter":"book","lang":lang,
                  "threshold":"","title":title,
                  "desc":"Open textbook audiobook." if lang=="en" else "Sách nói giáo trình mở.",
                  "url":f"https://archive.org/download/{ident}/{name}",
                  "bytes":int(f.get("size",0)),"duration":float(f.get("length",0) or 0),
                  "page":f"{BASE}/{'vi/' if lang=='vi' else ''}player/#track={tid}"})
            existing_ids.add(out[-1]["id"])
    # Open Culture 9: VI abridged in Drive (direct stream), auto-parsed
    # from the lane manifest so new EN/VI uploads wire themselves in.
    oc_titles={"Animals":("Animals and Ethics 101","Động Vật và Đạo Đức"),
      "Create":("Create or Perish","Sáng Tạo Hay Lụi Tàn"),
      "Sound":("Sound Reasoning","Lập Luận Vững Chắc"),
      "Music":("Understanding Basic Music Theory","Lý Thuyết Âm Nhạc Căn Bản"),
      "Business Ethics":("Business Ethics","Đạo Đức Kinh Doanh"),
      "Marketing":("Core Concepts of Marketing","Khái Niệm Cốt Lõi Marketing"),
      "Fundamentals":("Business Fundamentals","Nền Tảng Kinh Doanh"),
      "Ed Psychology":("Educational Psychology","Tâm Lý Học Giáo Dục"),
      "Sociology":("Introduction to Sociology","Nhập Môn Xã Hội Học")}
    man=os.path.expanduser("~/workspace/openculture-textbooks/conversion/MANIFEST.md")
    if os.path.exists(man):
        text=open(man,encoding="utf-8",errors="ignore").read()
        for key,(en_t,vi_t) in oc_titles.items():
            slug=re.sub(r"[^a-z0-9]+","-",en_t.lower()).strip("-")
            tid=f"book-openculture-{slug}-vi"
            if tid in existing_ids: continue
            m=re.search(re.escape(key)+r" acct\d [^;\n]*?mp3 ([\d,]+) B \(([A-Za-z0-9_-]{20,})\)",text)
            if not m and key=="Animals":
                m=re.search(r"Animals VI Drive verified exact size ([\d,]+) bytes \(([A-Za-z0-9_-]{20,})\)",text)
            if not m and key=="Create":
                m=re.search(r"Create or Perish VI abridged DONE.*?exact size ([\d,]+) bytes \(file ([A-Za-z0-9_-]{20,})\)",text,re.S)
            if not m: continue
            out.append({"id":tid,"kind":"book","chapter":"book","lang":"vi","threshold":"",
              "title":vi_t+" (bản rút gọn)","desc":"Sách nói giáo trình mở.",
              "url":"https://drive.google.com/uc?export=download&id="+m.group(2),
              "bytes":int(m.group(1).replace(",","")),"duration":0,
              "page":f"{BASE}/vi/player/#track={tid}"})
            existing_ids.add(tid)
    return out
def private_counts():
    # Counts only — no private URLs in public data.
    harari=37
    mf=os.path.expanduser("~/workspace/harari-vi/MANIFEST.md")
    if os.path.exists(mf):
        hits=re.findall(r"audio rendered (\d+)/52",open(mf,encoding="utf-8",errors="ignore").read())
        if hits: harari=int(hits[-1])
    return {"harari_chapters_rendered":min(harari,52),"harari_total":52,
      "commercial_companions":27,
      "private_page":"/harari/","private_page_vi":"/vi/harari/"}

def rss(title,desc,link,items,lang="en",feed_name=None):
    # Stable dates (Dec 20 fix): preserve each existing item's pubDate by guid,
    # so hourly rebuilds do not re-publish every item as new or churn commits.
    # Only genuinely new guids get the current time.
    now_dt=datetime.now(timezone.utc); now=format_datetime(now_dt)
    old={}
    if feed_name:
        fp=os.path.join(ROOT,"feeds",feed_name)
        if os.path.exists(fp):
            old=dict(re.findall(r"<guid[^>]*>([^<]+)</guid><description>.*?</description><pubDate>([^<]+)</pubDate>",
                                open(fp,encoding="utf-8").read()))
    body=[]; dates=[]
    for it in items:
        pub=old.get(it["guid"],now); dates.append(pub)
        enc=""
        if it.get("enclosure"):
            e=it["enclosure"]; enc=f'<enclosure url="{esc(e["url"])}" length="{e["bytes"]}" type="audio/mpeg"/>'
        body.append(f"<item><title>{esc(it['title'])}</title><link>{esc(it['link'])}</link>"
          f"<guid isPermaLink=\"false\">{esc(it['guid'])}</guid><description>{esc(it['desc'])}</description>"
          f"<pubDate>{pub}</pubDate>{enc}</item>")
    try:
        last=max(dates,key=lambda d:parsedate_to_datetime(d)) if dates else now
    except Exception:
        last=now
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" '
      'xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd"><channel>'
      f"<title>{esc(title)}</title><link>{esc(link)}</link><description>{esc(desc)}</description>"
      f"<language>{'vi' if lang=='vi' else 'en'}</language><lastBuildDate>{last}</lastBuildDate>"
      + "".join(body) + "</channel></rss>\n")

def mv_audiobooks_feed(tr):
    # MyVietnam-player-compatible feed: one item per book/series,
    # <myvn:tracks> JSON [[title,url],...]. Private Harari item has
    # no public tracks, links the noindex private shelf only.
    groups={}
    for t in tr:
        if t.get("kind")=="book":
            key=re.sub(r"-(en|vi)$","",t["id"]); title=t["title"]
            title=re.sub(r" — (Chapter|Chương) \d+$","",title)
        elif t.get("kind")=="article":
            key="article-audio-"+t["lang"]
            title="Article Audio — English" if t["lang"]=="en" else "Âm Thanh Bài Viết — Tiếng Việt"
        elif not t.get("kind"):
            key="big-history-lessons-"+t["lang"]
            title="Big History Lessons — English" if t["lang"]=="en" else "Bài Học Lịch Sử Vĩ Đại — Tiếng Việt"
        else: continue
        g=groups.setdefault(key,{"title":title,"tracks":[],"lang":t["lang"]})
        g["tracks"].append([t["title"],t["url"]])
    items=[]
    for key,g in groups.items():
        items.append({"title":g["title"],"link":BASE+"/player/#"+key,"guid":"bw-mv-"+key,
          "desc":"BioWorld audiobook / audio series.","tracks":g["tracks"]})
    items.append({"title":"Harari Trilogy — Private Library","link":BASE+"/harari/",
      "guid":"bw-mv-harari-private","desc":"Sapiens · Homo Deus · 21 Lessons. Private shelf.",
      "tracks":[]})
    body=[]
    for it in items:
        trk=json.dumps(it["tracks"],ensure_ascii=False)
        body.append(f"<item><title>{esc(it['title'])}</title><link>{esc(it['link'])}</link>"
          f"<guid isPermaLink=\"false\">{esc(it['guid'])}</guid>"
          f"<description>{esc(it['desc'])}</description>"
          f"<category>BioWorld Books</category>"
          f"<myvn:tracks><![CDATA[{trk}]]></myvn:tracks></item>")
    xml=('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" '
      'xmlns:myvn="https://bioworld-life.github.io/ns/myvn"><channel>'
      "<title>BioWorld Audio Books</title><link>"+BASE+"/player/</link>"
      "<description>BioWorld books, open textbooks and article audio.</description>"
      +"".join(body)+"</channel></rss>\n")
    fp=os.path.join(ROOT,"feeds","audiobooks.xml")
    if not os.path.exists(fp) or open(fp,encoding="utf-8").read()!=xml:
        open(fp,"w",encoding="utf-8").write(xml)
    idx={"v":1,"kind":"books","shelves":["BioWorld Books"],
      "items":[[it["guid"],it["title"],"",0,"","#"+it["guid"].replace("bw-mv-",""),
                "BioWorld",len(it["tracks"])] for it in items]}
    ip=os.path.join(ROOT,"player","index-books.json")
    txt=json.dumps(idx,ensure_ascii=False)
    if not os.path.exists(ip) or open(ip,encoding="utf-8").read()!=txt:
        open(ip,"w",encoding="utf-8").write(txt)
    return len(items)

def main():
    art=load("data/articles.json")["articles"]; tr=tracks()
    for t in tr:
        assert not BANNED.search(t["title"]+t["url"]), t
    data={"generated":datetime.now(timezone.utc).isoformat(),"scope":"BioWorld/Big History only — no audiophile, music, CD or karaoke",
      "tracks":tr,"playlists":[{"id":i,"title":t,"chapters":c} for i,t,c in PLAYLISTS],
      "private":private_counts(),
      "queued_books":[b["slug"] for b in load("data/library.json")["books"]
        if b["slug"] in ("astronomy-2e","chemistry-2e","chemistry-atoms-first-2e",
        "organic-chemistry","college-physics-2e","college-physics-ap-courses-2e",
        "physics-high-school","university-physics-volume-1","university-physics-volume-2",
        "university-physics-volume-3","biology-2e","introduction-to-sociology-3e")],
      "ecosystem":[{"id":"library","en":"📚 Library","vi":"📚 Thư Viện Sách","url":"/books/","url_vi":"/vi/books/"},
        {"id":"concepts","en":"💡 Concepts","vi":"💡 Khái Niệm","url":"/concepts/","url_vi":"/vi/concepts/"},
        {"id":"graph","en":"🕸️ Knowledge Graph","vi":"🕸️ Đồ Thị Tri Thức","url":"/graph/","url_vi":"/vi/graph/"},
        {"id":"timeline","en":"⏳ Timeline","vi":"⏳ Dòng Thời Gian","url":"/timeline/","url_vi":"/vi/timeline/"},
        {"id":"videos","en":"🎬 Videos","vi":"🎬 Video","url":"/category/videos/","url_vi":"/vi/category/videos/"},
        {"id":"educators","en":"🎓 Educators","vi":"🎓 Giáo Dục","url":"/educators/","url_vi":"/vi/educators/"}]}
    pj=os.path.join(ROOT,"data/player.json")
    if os.path.exists(pj):
        try:
            prev=json.load(open(pj,encoding="utf-8"))
            if {k:v for k,v in prev.items() if k!="generated"}=={k:v for k,v in data.items() if k!="generated"}:
                data["generated"]=prev.get("generated",data["generated"])
        except Exception:
            pass
    new_text=json.dumps(data,ensure_ascii=False,indent=1)
    if not os.path.exists(pj) or open(pj,encoding="utf-8").read()!=new_text:
        open(pj,"w",encoding="utf-8").write(new_text)
    os.makedirs(os.path.join(ROOT,"feeds"),exist_ok=True)
    def write(name,content):
        assert not BANNED.search(content.replace("no audiophile, music, CD or karaoke","").replace("không audiophile, nhạc, CD hay karaoke","")), name
        fp=os.path.join(ROOT,"feeds",name)
        if not os.path.exists(fp) or open(fp,encoding="utf-8").read()!=content:
            open(fp,"w",encoding="utf-8").write(content)
    for lang in ("en","vi"):
        items=[{"title":t["title"],"link":t["page"],"guid":"bw-"+t["id"],"desc":t["desc"],
                "enclosure":{"url":t["url"],"bytes":t["bytes"]}} for t in tr if t["lang"]==lang]
        write(f"audio-{lang}.xml",rss(
          "Bio World Audio Lessons" if lang=="en" else "Bio World — Bài Học Âm Thanh",
          "Big History chapter audio lessons. BioWorld content only." if lang=="en" else "Bài học âm thanh Lịch Sử Vĩ Đại. Chỉ nội dung BioWorld.",
          f"{BASE}/{'vi/' if lang=='vi' else ''}player/",items,lang,f"audio-{lang}.xml"))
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
            if typ=="book":
                items+=[{"title":t["title"],"link":t["page"],"guid":"bw-"+t["id"],
                  "desc":t["desc"],"enclosure":{"url":t["url"],"bytes":t["bytes"]}}
                  for t in tr if t["lang"]==lang and t.get("kind")=="book"]
            fn=f"{'articles' if typ is None else typ+'s'}-{lang}.xml"
            write(fn,rss(f"Bio World — {name_en}" if lang=="en" else f"Bio World — {name_vi}",
              "BioWorld/Big History encyclopedia updates only." if lang=="en" else "Cập nhật bách khoa BioWorld/Lịch Sử Vĩ Đại.",
              BASE+("/vi/" if lang=="vi" else "/"),items,lang,fn))
    items=[{"title":t["title"],"link":t["page"],"guid":"bw-"+t["id"],"desc":t["desc"],
            "enclosure":{"url":t["url"],"bytes":t["bytes"]}} for t in tr]
    write("audio-all.xml",rss("Bio World Audio — EN + VI","All Big History audio lessons, English and Vietnamese.",BASE+"/player/",items,"en","audio-all.xml"))
    print(f"tracks={len(tr)} articles={len(art)} feeds=9 mv_items={mv_audiobooks_feed(tr)}")
if __name__=="__main__": main()
