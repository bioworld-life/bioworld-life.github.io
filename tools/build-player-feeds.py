
#!/usr/bin/env python3
"""BioWorld player data + RSS feeds generator.
BioWorld/Big History content ONLY. Explicitly excludes MyVietnam
audiophile/music/CD/karaoke content. Reads data/articles.json,
data/concepts.json, data/library.json and assets/audio/*.mp3.
Run hourly by cron; player app also fetches live JSON at runtime.
"""
import json, os, re, html, urllib.request, subprocess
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
            try:
                dur=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",p],text=True).strip())
            except Exception:
                dur=0
            out.append({"id":f"{cid}-{lang}","chapter":cid,"lang":lang,"threshold":thr,
              "title":title,"desc":desc,"url":f"{BASE}/assets/audio/{fn}",
              "bytes":os.path.getsize(p),"duration":round(dur,2),"page":f"{BASE}/{'vi/' if lang=='vi' else ''}player/#track={cid}-{lang}"})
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
    out+=harari_tracks({t["id"] for t in out})
    out+=openstax_tracks({t["id"] for t in out})
    # Archive-port overrides (Henry Jan 1 all-audiobooks): track_id ->
    # archive.org url/bytes/duration; GUIDs (bw-<id>) unchanged.
    ovp=os.path.join(ROOT,"data/archive-overrides.json")
    if os.path.exists(ovp):
        ov=json.load(open(ovp,encoding="utf-8"))
        for t in out:
            if t["id"] in ov: t.update(ov[t["id"]])
    return out

def harari_tracks(existing_ids):
    # Harari audiobooks ported to archive.org (Henry Dec 28 + Jan 1
    # "port to archive and serve from there", all audiobooks).
    # Source of truth data/harari-tracks.json; preserve player.json
    # copies on rebuild so hourly cron never drops them.
    merged={}
    src=os.path.join(ROOT,"data/harari-tracks.json")
    if os.path.exists(src):
        for t in load("data/harari-tracks.json").get("tracks",[]):
            merged[t["id"]]=dict(t)
    pj=os.path.join(ROOT,"data/player.json")
    if os.path.exists(pj):
        for t in json.load(open(pj,encoding="utf-8")).get("tracks",[]):
            if t["id"] in merged:
                merged.setdefault(t["id"],dict(t))
    return [merged[i] for i in sorted(merged) if i not in existing_ids]
def openstax_tracks(existing_ids):
    # OpenStax wiring (Dec 28): source of truth data/openstax-tracks.json
    # (wiring writes there). Also preserve any openstax-* tracks already
    # in data/player.json so hourly rebuild never drops them (890->872).
    # Merge by id; an archive.org URL wins over a Drive URL so the
    # Drive->archive playback migration is never overwritten.
    merged={}
    src=os.path.join(ROOT,"data/openstax-tracks.json")
    if os.path.exists(src):
        for t in load("data/openstax-tracks.json").get("tracks",[]):
            if str(t.get("id","")).startswith("openstax-"):
                merged[t["id"]]=dict(t)
    pj=os.path.join(ROOT,"data/player.json")
    if os.path.exists(pj):
        for t in json.load(open(pj,encoding="utf-8")).get("tracks",[]):
            if not str(t.get("id","")).startswith("openstax-"):
                continue
            cur=merged.get(t["id"])
            if cur is None or ("archive.org" in t.get("url","")
                               and "archive.org" not in cur.get("url","")):
                merged[t["id"]]=dict(t)
    out=[]
    for tid in merged:
        if tid in existing_ids:
            continue
        t=merged[tid]; t.setdefault("kind","book")
        out.append(t); existing_ids.add(tid)
    return out

# --- Audiobook auto-wiring (Henry Dec 20) ---
# Public/CC audio is auto-discovered hourly from archive.org items +
# local Drive manifests, deduped by track id. Private/commercial audio
# (Harari trilogy, commercial companions) is NEVER put in public
# tracks/feeds; only counts + a noindex private-shelf link are emitted.
ARCHIVE_ITEMS=[("bioworld-why-nations-fail-en-vi","book"),("bioworld-why-nations-fail-vi","book"),
 ("bio-world-companion-audiobooks","book"),
 ("introduction-to-human-geography-chapter-1-en-vi","book"),
 ("bioworld-article-audio","article")]
def archive_files(ident):
    # Fail loud (Dec 22 regression): a transient archive.org metadata
    # failure must never silently drop book tracks (866 -> 797).
    # Abort non-zero before anything is written/published.
    try:
        req=urllib.request.Request("https://archive.org/metadata/"+ident,
            headers={"User-Agent":"bioworld-player-builder"})
        with urllib.request.urlopen(req,timeout=25) as r:
            d=json.load(r)
    except Exception as e:
        raise SystemExit(f"ABORT: archive.org metadata fetch failed for {ident}: {e!r} — publishing nothing")
    files=[f for f in d.get("files",[]) if f["name"].lower().endswith(".mp3")]
    if not files:
        raise SystemExit(f"ABORT: archive.org item {ident} returned no MP3 files — publishing nothing")
    return files
def humanize(stem):
    stem=re.sub(r"^\d+-","",stem); stem=stem.replace("-final","")
    return " ".join(w if w.isupper() else w.capitalize() for w in stem.split("-"))
VI_BOOK_TITLES={
 "why-nations-fail-preface-chapter-1":"Vì Sao Các Quốc Gia Thất Bại — Lời Tựa và Chương Một",
 "an-introduction-to-biological-aging-theory":"Nhập Môn Lý Thuyết Lão Hóa Sinh Học",
 "anatomy-and-physiology-2e":"Giải Phẫu và Sinh Lý Học (Ấn Bản 2)",
 "behaviour-development-and-evolution":"Hành Vi, Phát Triển và Tiến Hóa",
 "biology-2e":"Sinh Học (Ấn Bản 2)",
 "biology-and-its-makers":"Sinh Học và Những Người Tạo Nên Nó",
 "biology-answering-the-big-questions-of-life":"Sinh Học Trả Lời Những Câu Hỏi Lớn Của Sự Sống",
 "biology-for-beginners":"Sinh Học Cho Người Mới Bắt Đầu",
 "bone-wars":"Cuộc Chiến Xương",
 "boundless-biology":"Sinh Học Không Giới Hạn",
 "ck-12-biology":"Sinh Học CK-12",
 "ck-12-life-science":"Khoa Học Sự Sống CK-12",
 "concepts-of-biology-1st-canadian-edition":"Khái Niệm Sinh Học — Ấn Bản Canada Thứ Nhất",
 "concepts-of-biology":"Khái Niệm Sinh Học",
 "freebookcentre-biology-books-online":"Sách Sinh Học Trực Tuyến FreeBookCentre",
 "fundamentals-of-cell-biology":"Nền Tảng Sinh Học Tế Bào",
 "general-biology-wikibooks":"Sinh Học Đại Cương Wikibooks",
 "guide-to-life-science-careers":"Hướng Dẫn Nghề Nghiệp Khoa Học Sự Sống",
 "ibiology":"iBiology",
 "introduction-to-cancer-biology":"Nhập Môn Sinh Học Ung Thư",
 "introduction-to-systems-biology":"Nhập Môn Sinh Học Hệ Thống",
 "kimball-s-biology-pages":"Trang Sinh Học Kimball",
 "mathematical-biology":"Sinh Học Toán Học",
 "open-library-biology":"Thư Viện Mở — Sinh Học",
 "open-textbook-library-biology":"Thư Viện Giáo Trình Mở — Sinh Học",
 "practical-biology":"Sinh Học Thực Hành",
 "proteomics":"Hệ Protein Học",
 "radiobiology-textbook":"Giáo Trình Sinh Học Phóng Xạ",
 "rediscovering-biology":"Khám Phá Lại Sinh Học",
 "sensory-systems":"Hệ Giác Quan",
 "tissue-engineering":"Kỹ Thuật Mô",
 "u-of-alberta-biological-sciences-guide":"Hướng Dẫn Khoa Học Sinh Học Đại Học Alberta",
 "astronomy-2e":"Thiên Văn Học (Ấn Bản 2)",
 "college-physics-2e":"Vật Lý Đại Học (Ấn Bản 2)",
 "college-physics-ap-courses-2e":"Vật Lý Đại Học Cho Khóa AP (Ấn Bản 2)",
 "physics-high-school":"Vật Lý Trung Học",
 "university-physics-volume-1":"Vật Lý Đại Học — Tập 1",
 "university-physics-volume-2":"Vật Lý Đại Học — Tập 2",
 "university-physics-volume-3":"Vật Lý Đại Học — Tập 3",
}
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
                title=VI_BOOK_TITLES.get(base,humanize(base)) if lang=="vi" else humanize(base)
                if "human-geography" in base or "dia-ly-nhan-van" in base:
                    ch=re.search(r"(?:ch|chuong-)(\d+)",base)
                    n=ch.group(1) if ch else ""
                    title=(f"Introduction to Human Geography — Chapter {n}" if lang=="en"
                           else f"Địa Lý Nhân Văn — Chương {n}")
                out.append({"id":tid,"kind":"book","chapter":"book","lang":lang,
                  "threshold":"","title":title,
                  "desc":("Complete-book audiobook chapter." if ident.startswith("bioworld-why-nations-fail") else "Open textbook audiobook.") if lang=="en" else ("Chương sách nói đầy đủ." if ident.startswith("bioworld-why-nations-fail") else "Sách nói giáo trình mở."),
                  "url":f"https://archive.org/download/{ident}/{name}",
                  "bytes":int(f.get("size",0)),"duration":float(f.get("length",0) or 0),
                  "page":f"{BASE}/{'vi/' if lang=='vi' else ''}player/#track={tid}"})
            existing_ids.add(out[-1]["id"])
    # Open Culture 9 (verified 2026-12-22): full EN hosted in Drive for 6
    # (Marketing/Educational Psychology/Sociology EN MP3 uploads failed -
    # local only, NOT listed until hosted); full VI replaces the condensed
    # VI for 5; condensed VI kept (with real duration) for the other 4.
    # All Whisper spot PASS per conversion MANIFEST/logs. Drive ids/sizes
    # re-measured in Drive folder listing 2026-12-22; durations from the
    # render json sidecars. Pure EN titles / pure VI titles.
    oc=[
     # slug, lang, title, drive_id, bytes, duration
     ("animals-and-ethics-101","en","Animals and Ethics 101","16eTg0BPSwtzZaebr_zX9D_1XIdQsKujm",167076525,10442.19),
     ("create-or-perish","en","Create or Perish","1Fl-EY68ecaHvdVRsFd3IbT3uQV0z1oi7",900489645,22512.19),
     ("sound-reasoning","en","Sound Reasoning","1dUK0BpteP8wuiiBTtCQi5a8CIYpZzYNy",772812525,19320.25),
     ("understanding-basic-music-theory","en","Understanding Basic Music Theory","1_hGEr4lyKgKXEYqmQvA8jPs88r3NYe1N",905744685,22643.55),
     ("business-ethics","en","Business Ethics","1afEy2bHVtmwjy9ym8Lq0OIjQfJd9sMEO",982499565,24562.42),
     ("business-fundamentals","en","Business Fundamentals","1i6tllKzGJ4dwdYx80HDnROrtqmtTlV0B",2170945005,54273.57),
     ("animals-and-ethics-101","vi","Động Vật và Đạo Đức","1vugpf8M9bkLT1zCXKbZRx4z8MmavAPFo",425893485,10647.27),
     ("create-or-perish","vi","Sáng Tạo Hay Lụi Tàn","1ivGZd9mZXz9bZEkSTOi1JC43maODmgrv",860512365,21512.74),
     ("sound-reasoning","vi","Lập Luận Vững Chắc","1sVJ9T3stToPBlSYh1tpFe5ICvmWqBRMS",769627245,19240.62),
     ("understanding-basic-music-theory","vi","Lý Thuyết Âm Nhạc Căn Bản","19aM8n-5eYmfVEQ4tqkqbh2Mw1ag9hxDo",923525805,23088.08),
     ("business-ethics","vi","Đạo Đức Kinh Doanh","19Hrfm9KvxGKKjSKg6v4rPruouclxIkEc",993844845,24846.05),
     ("core-concepts-of-marketing","vi","Khái Niệm Cốt Lõi Marketing (bản rút gọn)","1i98UM6BS8-F3gQkDuAoEOGEJrA6wgYdx",12183405,304.51),
     ("business-fundamentals","vi","Nền Tảng Kinh Doanh (bản rút gọn)","1L2Qtawk7A4SdRsIPVplTEVeo4H0Cp0lc",12363885,309.04),
     ("educational-psychology","vi","Tâm Lý Học Giáo Dục (bản rút gọn)","1EvITYkdsldcuECE4qO5mxh8Q3nHBkGAH",11676525,291.86),
     ("introduction-to-sociology","vi","Nhập Môn Xã Hội Học (bản rút gọn)","1XIb-rVRy5YFWL5Q27sebsDf-Fp2vum5G",11221485,280.48),
    ]
    for slug,lang,title,drive_id,nbytes,dur in oc:
        tid=f"book-openculture-{slug}-{lang}"
        if tid in existing_ids: continue
        out.append({"id":tid,"kind":"book","chapter":"book","lang":lang,"threshold":"",
          "title":title,
          "desc":"Open textbook audiobook." if lang=="en" else "Sách nói giáo trình mở.",
          "url":"https://drive.usercontent.google.com/download?export=download&confirm=t&id="+drive_id,
          "bytes":nbytes,"duration":dur,
          "page":f"{BASE}/{'vi/' if lang=='vi' else ''}player/#track={tid}"})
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
            # All audiobooks in feed -> player (Henry Dec 22): chapter
            # tracks group into ONE book item per language (Human
            # Geography was 20 one-track items), sorted by chapter.
            hm=re.match(r"book-(sapiens|homo-deus|21-lessons)-ch\d+-(en|vi)$",t["id"])
            if hm:
                key=f"book-{hm.group(1)}-{hm.group(2)}"
                title=re.sub(r" — (Chapter|Chương) .*$","",t["title"])
            elif "human-geography" in t["id"] or "dia-ly-nhan-van" in t["id"]:
                key="book-human-geography-"+t["lang"]
                title=("Introduction to Human Geography" if t["lang"]=="en"
                       else "Địa Lý Nhân Văn")
            else:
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
        def _chap(trk):
            m=re.search(r"(?:Chapter|Chương) (\d+)",trk[0])
            return int(m.group(1)) if m else 0
        g["tracks"].sort(key=_chap)
        items.append({"title":g["title"],"link":BASE+"/player/#"+key,"guid":"bw-mv-"+key,
          "desc":"BioWorld audiobook / audio series.","tracks":g["tracks"]})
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
    # Fail-loud regression guard: never publish a track-count drop vs
    # the existing data/player.json (transient upstream failure once
    # silently dropped 69 book tracks, 866 -> 797). Abort before writes.
    pj_guard=os.path.join(ROOT,"data/player.json")
    if os.path.exists(pj_guard):
        try:
            prev_count=len(json.load(open(pj_guard,encoding="utf-8")).get("tracks",[]))
        except Exception as e:
            raise SystemExit(f"ABORT: existing data/player.json unreadable: {e!r} — publishing nothing")
        if len(tr)<prev_count:
            raise SystemExit(f"ABORT: track count would drop {prev_count} -> {len(tr)} — publishing nothing")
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
          "Bio World Audio Lessons — English Only" if lang=="en" else "Bio World — Bài Học Âm Thanh, Chỉ Tiếng Việt",
          "Big History chapter audio lessons. BioWorld content only." if lang=="en" else "Bài học âm thanh Lịch Sử Vĩ Đại. Chỉ nội dung BioWorld.",
          f"{BASE}/{'vi/' if lang=='vi' else ''}player/",items,lang,f"audio-{lang}.xml"))
        for typ,name_en,name_vi in (("book","Books","Sách"),("concept","Key Concepts","Khái Niệm Then Chốt"),(None,"Articles","Bài Viết")):
            sel=[a for a in art if typ is None or a["type"]==typ]
            reg={}
            if os.path.exists(os.path.join(ROOT,"data/article-audio.json")):
                reg=load("data/article-audio.json").get("articles",{})
            items=[]
            for a in sel:
                it={"title":a[lang]["title"],"link":BASE+a["url"][lang],
                    "guid":(f"bw-booksummary-{a['id']}-{lang}" if typ=="book" else f"bw-{a['type']}-{a['id']}-{lang}"),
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
