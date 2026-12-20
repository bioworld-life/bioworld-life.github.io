#!/usr/bin/env python3
"""Build Bio World internal library from data/library.json.
Cards always open internal book pages in the same tab. External source is
only a small credit on the book page. Add a book = add one JSON record, rerun.
"""
import json, html, os, re
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys as _sys;_sys.path.insert(0,os.path.join(ROOT,'tools'));import cjk_guard;cjk_guard.check(ROOT)
D=json.load(open(os.path.join(ROOT,'data/library.json')))
CATS=D['categories']; BOOKS=D['books']; TH=D.get('thresholds',[]); THM={t['id']:t for t in TH}
CSS="""*{box-sizing:border-box}body{margin:0;font-family:'Be Vietnam Pro',system-ui,sans-serif;background:#07130c;color:#e7f5ec;line-height:1.65}a{color:#86efac}.wrap{max-width:1180px;margin:auto;padding:24px 18px 64px}.hero{padding:52px 20px 34px;text-align:center;background:radial-gradient(900px 420px at 50% -10%,#14532d,transparent),linear-gradient(#0a1f12,#07130c)}.hero h1{font-size:clamp(34px,6vw,64px);margin:0;background:linear-gradient(90deg,#86efac,#fde68a,#7dd3fc);-webkit-background-clip:text;color:transparent}.hero p{max-width:800px;margin:14px auto;color:#bbf7d0;font-size:18px}.lang{display:inline-block;border:1px solid #22c55e55;padding:8px 16px;border-radius:99px;text-decoration:none}.controls{display:flex;gap:10px;flex-wrap:wrap;margin:18px 0}input{flex:1;min-width:220px;padding:14px 16px;border-radius:14px;border:1px solid #22c55e44;background:#0c2416;color:#fff;font-size:16px}.chip{padding:10px 16px;border-radius:99px;border:1px solid #22c55e55;background:transparent;color:#bbf7d0;cursor:pointer}.chip.on{background:#16a34a;color:#fff}.shelf{margin:42px 0}.shelf h2{font-size:30px;margin:0}.shelf .sub{color:#a7f3d0}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:18px;margin-top:18px}.card{background:linear-gradient(160deg,#0e2a18,#0a1c11);border:1px solid #22c55e33;border-radius:20px;padding:20px;display:flex;flex-direction:column;gap:8px;color:inherit;text-decoration:none}.card:hover{border-color:#86efac}.cover{height:150px;border-radius:16px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;padding:16px;color:#fff}.cover .ic{font-size:44px}.cover b{font-size:19px;line-height:1.3}.org{color:#86efac;font-weight:600;margin:0}.card p{color:#d1fae5;margin:0}.tags span{display:inline-block;background:#14532d;padding:4px 10px;border-radius:99px;margin:2px;font-size:13px}.meta{font-size:13px;color:#a7f3d0}.btn{margin-top:auto;background:#16a34a;color:#fff;padding:12px;border-radius:12px;text-align:center;font-weight:700}.bookhero{display:grid;grid-template-columns:300px 1fr;gap:28px;align-items:start}.bigcover{min-height:380px;border-radius:22px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;padding:24px;color:#fff}.bigcover .ic{font-size:76px}.panel{background:#0c2416;border:1px solid #22c55e33;border-radius:18px;padding:22px;margin:18px 0}.flow{display:flex;gap:10px;flex-wrap:wrap;align-items:center}.flow span{background:#14532d;border-radius:12px;padding:12px 16px}.flow i{color:#fde68a;font-style:normal}details{background:#0a1c11;border-radius:12px;padding:12px 16px;margin:10px 0}summary{cursor:pointer;font-weight:700}.nav{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;margin:28px 0}.nav a{border:1px solid #22c55e55;border-radius:12px;padding:12px 16px;text-decoration:none}.credit{font-size:14px;color:#a7f3d0}audio{width:100%}@media(max-width:700px){.bookhero{grid-template-columns:1fr}.bigcover{min-height:260px}.grid{grid-template-columns:1fr}}"""
def e(x): return html.escape(str(x or ''))
def rel(lang,path): return ('../'+path) if lang=='vi' else path
def book_url(lang,b,from_home=False):
    if from_home: return ('vi/books/%s/'%b['slug']) if lang=='vi' else ('books/%s/'%b['slug'])
    return ('%s/'%b['slug'])
def card(lang,b,from_home=False):
    x=b[lang]; search=(b['en']['title']+' '+b['vi']['title']+' '+x['summary']+' '+' '.join(b['fields'])).lower()
    status={'available':('Open book page','Mở trang sách'),'in-production':('Summary · audio in production','Tóm lược · âm thanh đang làm')}[b['status']][lang=='vi']
    return f'''<a class="card" data-cat="{b.get('threshold',b['category'])}" data-cross="{' '.join(b.get('cross',[]))}" data-search="{e(search)}" href="{book_url(lang,b,from_home)}"><div class="cover" style="background:linear-gradient(150deg,{b['color']},#07130c)"><span class="ic">{b['icon']}</span><b>{e(x['title'])}</b></div><p class="org">{e(x['author'])}</p><p class="meta">{THM[b['threshold']]['icon']} {e(THM[b['threshold']][lang])} · {e(THM[b['threshold']]['time' if lang=='en' else 'time_vi'])}</p><p>{e(x['summary'])}</p><p class="tags">{''.join('<span>'+e(f)+'</span>' for f in b['fields'])}</p><span class="btn">{status} →</span></a>'''
def shelves(lang,from_home=False):
    out=[]
    for c in TH:
        bs=[b for b in BOOKS if b.get('threshold')==c['id']]
        journey=('journey/%s/'%c['id']) if from_home and lang=='en' else (('vi/journey/%s/'%c['id']) if from_home else ('../journey/%s/'%c['id']))
        media='' if bs else ('<p class="sub">Big History chapter, timeline media and learning path are integrated on the threshold page; quality books slot in here as they pass the gate.</p>' if lang=='en' else '<p class="sub">Chương Lịch Sử Vĩ Đại, phương tiện dòng thời gian và lộ trình học đã tích hợp ở trang ngưỡng; sách chất lượng sẽ vào đây khi qua cổng kiểm duyệt.</p>')
        out.append(f'''<section class="shelf" id="threshold-{c['id']}" data-shelf="{c['id']}"><h2>{c['icon']} {c['n']}. {e(c[lang])} · <span class="count">{len(bs)}</span></h2><p class="sub">{e(c['time' if lang=='en' else 'time_vi'])} · <a href="{journey}">{'Open threshold journey →' if lang=='en' else 'Mở hành trình ngưỡng →'}</a></p>{media}<div class="grid">{''.join(card(lang,b,from_home) for b in bs)}</div></section>''')
    return ''.join(out)
def journey_nav(lang,from_home=False):
    items=''
    for c in TH:
        href=('journey/%s/'%c['id']) if from_home and lang=='en' else (('vi/journey/%s/'%c['id']) if from_home else ('../journey/%s/'%c['id']))
        n=len([b for b in BOOKS if b.get('threshold')==c['id']])
        items+=f'<a class="chip" href="{href}">{c["icon"]} {c["n"]}. {e(c[lang])} · {n}</a>'
    return f'''<section class="panel"><h2>{'🌌 Start the Big History journey' if lang=='en' else '🌌 Bắt đầu hành trình Lịch Sử Vĩ Đại'}</h2><p>{'Every book, video and audio lesson belongs to a threshold in one story: Universe → Stars → Earth → Life → Humans → Agriculture → Modern Revolution → Future.' if lang=='en' else 'Mọi sách, video và bài học âm thanh thuộc một ngưỡng trong một câu chuyện: Vũ Trụ → Sao → Trái Đất → Sự Sống → Con Người → Nông Nghiệp → Cách Mạng Hiện Đại → Tương Lai.'}</p><div class="controls">{items}</div></section>'''
def controls(lang):
    chips=''.join(f'<button class="chip" data-f="{c["id"]}">{c["icon"]} {e(c[lang])}</button>' for c in TH)+''.join(f'<button class="chip" data-cross="{x}">{x}</button>' for x in ['mind','society','ecology','meaning'])
    return f'''<div class="controls"><input id="q" placeholder="{'Search books, authors, topics…' if lang=='en' else 'Tìm sách, tác giả, chủ đề…'}"><a class="chip" href="{'../#askq' if lang=='vi' else '../#askq'}">{'Ask Bio World' if lang=='en' else 'Hỏi Bio World'}</a></div><div class="controls" id="chips"><button class="chip on" data-f="">{'All' if lang=='en' else 'Tất cả'} · {len(BOOKS)}</button>{chips}</div><p id="showing" class="sub"></p>'''
JS="""<script>const cards=[...document.querySelectorAll('.card[data-cat]')];let f='',cross='';function filt(){const q=document.getElementById('q').value.toLowerCase();let n=0;cards.forEach(c=>{const ok=(!q||c.dataset.search.includes(q))&&(!f||c.dataset.cat===f)&&(!cross||c.dataset.cross.includes(cross));c.style.display=ok?'':'none';if(ok)n++});document.querySelectorAll('.shelf').forEach(s=>{const v=[...s.querySelectorAll('.card[data-cat]')].filter(c=>c.style.display!=='none').length;s.style.display=v?'':'none';s.querySelector('.count').textContent=v});document.getElementById('showing').textContent=n+' / '+cards.length}document.getElementById('q').oninput=filt;document.querySelectorAll('#chips .chip').forEach(b=>b.onclick=()=>{document.querySelectorAll('#chips .chip').forEach(x=>x.classList.remove('on'));b.classList.add('on');f=b.dataset.f||'';cross=b.dataset.cross||'';filt()});filt()</script>"""
def page(lang,title,body,desc=''):
    other='../' if lang=='vi' else 'vi/'
    return f'''<!DOCTYPE html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)} — Bio World</title><meta name="description" content="{e(desc)}"><link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;600;800&display=swap" rel="stylesheet"><style>{CSS}</style></head><body>{body}</body></html>'''
def library_page(lang):
    title='The Library' if lang=='en' else 'Thư Viện Sách'
    body=f'''<header class="hero"><a class="lang" href="{'../../books/' if lang=='vi' else '../vi/books/'}">{'English' if lang=='vi' else 'Tiếng Việt'}</a><h1>{'📚 Bio World Library' if lang=='en' else '📚 Thư Viện Bio World'}</h1><p>{f'{len(BOOKS)} quality books on categorized shelves. Every card opens its own Bio World page here — summary, lessons, structure, quiz and audio.' if lang=='en' else f'{len(BOOKS)} cuốn sách chất lượng trên các kệ theo chủ đề. Mỗi thẻ mở trang Bio World riêng ngay tại đây — tóm lược, bài học, cấu trúc, trắc nghiệm và âm thanh.'}</p></header><main class="wrap">{journey_nav(lang)}{controls(lang)}{shelves(lang)}</main>{JS}'''
    path=os.path.join(ROOT,'vi/books/index.html' if lang=='vi' else 'books/index.html');os.makedirs(os.path.dirname(path),exist_ok=True);open(path,'w').write(page(lang,title,body))
def book_page(lang,i,b):
    x=b[lang]; prev=BOOKS[i-1]; nxt=BOOKS[(i+1)%len(BOOKS)]
    chapters=x.get('chapters') or ('Orientation · Core ideas · Evidence and examples · Practice · Further reading' if lang=='en' else 'Định hướng · Ý tưởng cốt lõi · Bằng chứng và ví dụ · Thực hành · Đọc thêm')
    parts=[p.strip() for p in chapters.split('·')]
    flow='<i>→</i>'.join(f'<span>{e(p)}</span>' for p in parts)
    audio=''
    if b.get('audio_url'): audio=f'<audio controls preload="none" src="{e(b["audio_url"])}"></audio>'
    elif b['access']=='private': audio='<p>'+('🎧 Vietnamese audiobook is in private production for Henry. Public page carries the original summary and lessons; private player link is shared separately.' if lang=='en' else '🎧 Sách nói tiếng Việt đang sản xuất riêng cho Henry. Trang công khai có tóm lược và bài học nguyên tác; liên kết nghe riêng được chia sẻ riêng.')+'</p>'
    else: audio='<p>'+('🎧 Companion audio lesson is being prepared in the Bio World audio lane; this page will host the player.' if lang=='en' else '🎧 Bài học âm thanh đồng hành đang được chuẩn bị; trang này sẽ chứa trình phát.')+'</p>'
    source=f'<p class="credit">Source credit: <a href="{e(b["source_url"])}" rel="noopener">{e(b["source_url"])}</a></p>' if b.get('source_url') else ''
    quiz=[('What is the central question of this book?','Use the summary above: name the problem, the evidence, and why it matters.'),('Which chapter would you read first, and why?','Choose from the structure map and connect it to a question in your life.'),('What one idea will you practice this week?','Turn one lesson into a small, measurable action.')] if lang=='en' else [('Câu hỏi trung tâm của cuốn sách là gì?','Dùng phần tóm lược: nêu vấn đề, bằng chứng và vì sao nó quan trọng.'),('Bạn sẽ đọc chương nào trước, vì sao?','Chọn từ bản đồ cấu trúc và nối với một câu hỏi trong đời sống của bạn.'),('Một ý tưởng nào bạn sẽ thực hành tuần này?','Biến một bài học thành hành động nhỏ, đo được.')]
    body=f'''<main class="wrap"><p><a href="../">{'← All books' if lang=='en' else '← Tất cả sách'}</a> · <a href="{'../../books/'+b['slug']+'/' if lang=='vi' else '../../vi/books/'+b['slug']+'/'}">{'English' if lang=='vi' else 'Tiếng Việt'}</a></p><section class="bookhero"><div class="bigcover" style="background:linear-gradient(150deg,{b['color']},#07130c)"><span class="ic">{b['icon']}</span><h1>{e(x['title'])}</h1><p>{e(x['author'])}</p></div><div><h1>{e(x['title'])}</h1><p class="org">{e(x['author'])}</p><p>{e(x['summary'])}</p><p class="tags">{''.join('<span>'+e(f)+'</span>' for f in b['fields'])}</p><p class="credit">{e(b['license'])}</p>{source}</div></section>
<section class="panel"><h2>{'Big History position' if lang=='en' else 'Vị trí trong Lịch Sử Vĩ Đại'}</h2><p>{THM[b['threshold']]['icon']} <b>{THM[b['threshold']]['n']}. {e(THM[b['threshold']][lang])}</b> · {e(THM[b['threshold']]['time' if lang=='en' else 'time_vi'])}</p><div class="flow">{''.join(f'<span style="opacity:{1 if t['id']==b['threshold'] else .45}">{t['icon']} {t['n']}</span><i>→</i>' for t in TH)}</div><p><a href="{'../../../journey/'+b['threshold']+'/' if lang=='vi' else '../../journey/'+b['threshold']+'/'}">{'Threshold journey & learning path →' if lang=='en' else 'Hành trình ngưỡng & lộ trình học →'}</a> · <a href="{'../../../big-history/'+THM[b['threshold']]['chapter'] if lang=='vi' else '../../big-history/'+THM[b['threshold']]['chapter']}">{'Big History chapter →' if lang=='en' else 'Chương Lịch Sử Vĩ Đại →'}</a></p><h3>{'Related in this threshold' if lang=='en' else 'Liên quan trong ngưỡng này'}</h3><ul>{''.join(f'<li><a href="../{r['slug']}/">{e(r[lang]['title'])}</a></li>' for r in [x for x in BOOKS if x.get('threshold')==b['threshold'] and x['slug']!=b['slug']][:4])}</ul></section>
<section class="panel"><h2>{'Rich summary & lessons' if lang=='en' else 'Tóm lược & bài học'}</h2><p>{e(x['summary'])}</p><ul><li>{'Read for the central question, not only facts.' if lang=='en' else 'Đọc để tìm câu hỏi trung tâm, không chỉ dữ kiện.'}</li><li>{'Connect each chapter to Big History: energy, complexity and new thresholds.' if lang=='en' else 'Nối mỗi chương với Lịch Sử Vĩ Đại: năng lượng, độ phức tạp và các ngưỡng mới.'}</li><li>{'Finish with one practice you can test in daily life.' if lang=='en' else 'Kết thúc bằng một thực hành có thể thử trong đời sống.'}</li></ul></section>
<section class="panel"><h2>{'Chapter structure map' if lang=='en' else 'Bản đồ cấu trúc chương'}</h2><div class="flow">{flow}</div></section>
<section class="panel"><h2>{'Listen' if lang=='en' else 'Nghe sách'}</h2>{audio}</section>
<section class="panel"><h2>{'Quiz & reflection' if lang=='en' else 'Trắc nghiệm & suy ngẫm'}</h2>{''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q,a in quiz)}<p><a href="{'../../../#askq' if lang=='vi' else '../../#askq'}">{'Ask Bio World about this topic →' if lang=='en' else 'Hỏi Bio World về chủ đề này →'}</a></p></section>
<nav class="nav"><a href="../{prev['slug']}/">← {e(prev[lang]['title'])}</a><a href="../">{'All books' if lang=='en' else 'Tất cả sách'}</a><a href="../{nxt['slug']}/">{e(nxt[lang]['title'])} →</a></nav></main>'''
    path=os.path.join(ROOT,('vi/books/%s/index.html'%b['slug']) if lang=='vi' else ('books/%s/index.html'%b['slug']));os.makedirs(os.path.dirname(path),exist_ok=True);open(path,'w').write(page(lang,x['title'],body,x['summary']))

def threshold_page(lang,c):
    bs=[b for b in BOOKS if b.get('threshold')==c['id']]
    chap=c['chapter']; audio=f"../../assets/audio/{chap.replace('.html','')}-{lang}.mp3" if lang=='en' else f"../../../assets/audio/{chap.replace('.html','')}-{lang}.mp3"
    # chapter audio names: chapter-1-universe-en.mp3 etc; project page separate
    body=f'''<main class="wrap"><p><a href="../../books/">{'← Library' if lang=='en' else '← Thư viện'}</a> · <a href="{'../../journey/'+c['id']+'/' if lang=='vi' else '../../vi/journey/'+c['id']+'/'}">{'English' if lang=='vi' else 'Tiếng Việt'}</a></p>{journey_nav(lang)}<section class="panel"><h1>{c['icon']} {c['n']}. {e(c[lang])}</h1><p>{e(c['time' if lang=='en' else 'time_vi'])}</p><p>{'One threshold in the Big History story. Books, audio and video below are parts of this chapter — not orphans.' if lang=='en' else 'Một ngưỡng trong câu chuyện Lịch Sử Vĩ Đại. Sách, âm thanh và video dưới đây là phần của chương này — không rời rạc.'}</p><p><a href="{'../../big-history/'+chap if lang=='vi' else '../../big-history/'+chap}">{'Read the Big History chapter →' if lang=='en' else 'Đọc chương Lịch Sử Vĩ Đại →'}</a> · <a href="{'../../#interactive-timeline' if lang=='en' else '../../../vi/#interactive-timeline'}">{'Interactive timeline →' if lang=='en' else 'Dòng thời gian tương tác →'}</a></p><h2>{'Chapter audio' if lang=='en' else 'Âm thanh chương'}</h2><audio controls preload="none" src="{audio}"></audio><p class="credit">Henry Phạm Đức Hải · Bio World Big History audiobook</p></section><section class="panel"><h2>{'Learning path' if lang=='en' else 'Lộ trình học'} · {len(bs)}</h2><ol>{''.join(f'<li><a href="../../books/{b['slug']}/">{e(b[lang]['title'])}</a> — {e(b[lang]['summary'])}</li>' for b in bs) or ('<li>'+('Media first; quality books slot in after gate.' if lang=='en' else 'Phương tiện trước; sách chất lượng sẽ vào sau cổng kiểm duyệt.')+'</li>')}</ol></section><div class="grid">{''.join(card(lang,b) for b in bs)}</div></main>'''
    # card links from journey need ../../books/slug
    body=body.replace('href="','href="../../books/').replace('href="../../books/../../','href="../../').replace('href="../../books/#','href="../../#')
    path=os.path.join(ROOT,('vi/journey/%s/index.html'%c['id']) if lang=='vi' else ('journey/%s/index.html'%c['id']));os.makedirs(os.path.dirname(path),exist_ok=True);open(path,'w').write(page(lang,c[lang],body))

for lang in ('en','vi'):
    library_page(lang)
    for c in TH: threshold_page(lang,c)
    for i,b in enumerate(BOOKS): book_page(lang,i,b)
# Patch home first library part, preserve Big History onward
for lang,path in [('en','index.html'),('vi','vi/index.html')]:
    s=open(os.path.join(ROOT,path)).read()
    start=s.index('<div class="controls"><input id="askq"') if 'id="askq"' in s else s.index('<div class="controls"><input id="q"')
    end=s.index('<section id="big-history">')
    ask=f'''<div class="controls"><input id="askq" placeholder="{'Ask: e.g. how do cells make energy?' if lang=='en' else 'Hỏi: ví dụ tế bào tạo năng lượng thế nào?'}"><button class="chip on" id="askbtn">{'Ask' if lang=='en' else 'Hỏi'}</button></div><div id="answer"></div>'''
    lib=journey_nav(lang,True)+f'''<h2>{'📚 The Library' if lang=='en' else '📚 Thư Viện Sách'} · {len(BOOKS)}</h2><p style="color:#bbf7d0">{'Categorized shelves. Every book opens inside Bio World — summary, lessons, structure, quiz and audio.' if lang=='en' else 'Các kệ theo chủ đề. Mỗi cuốn sách mở ngay trong Bio World — tóm lược, bài học, cấu trúc, trắc nghiệm và âm thanh.'} <a href="{'vi/books/' if lang=='vi' else 'books/'}">{'Open full library →' if lang=='en' else 'Mở thư viện đầy đủ →'}</a></p>{controls(lang)}{shelves(lang,True)}'''
    # controls links ../#askq wrong on home; fix
    lib=lib.replace('href="../#askq"','href="#askq"')
    s=s[:start]+ask+lib+s[end:]
    if '.shelf{' not in s: s=s.replace('</style>',CSS.split('audio{width:100%}')[0].split('.shelf{',1)[1].join(['.shelf{',''])+'</style>',1) if False else s
    extra='.shelf{margin:42px 0}.shelf h2{font-size:30px}.sub{color:#a7f3d0}.cover{height:150px;border-radius:16px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;padding:16px;color:#fff}.cover .ic{font-size:44px}.cover b{font-size:19px;line-height:1.3}a.card{color:inherit;text-decoration:none}a.card:hover{border-color:#86efac}'
    if '.shelf{' not in s: s=s.replace('</style>',extra+'</style>',1)
    s=re.sub(r"const cards=\[\.\.\.document\.querySelectorAll\('\.card'\)\];.*?document\.querySelectorAll\('#chips \.chip'\)\.forEach\(b=>b\.onclick=.*?\}\);", JS[8:-9].replace('const cards','const cards'),s,flags=re.S)
    slugmap={b[lang]['title']:b['slug'] for b in BOOKS}
    s=s.replace("box.innerHTML='<b>Best matches for you:</b><br>'+scored.map(x=>`• <a href=\"${x.b.u}\">", "box.innerHTML='<b>Best matches for you:</b><br>'+scored.map(x=>`• <a href=\""+('vi/books/' if lang=='vi' else 'books/')+"${("+json.dumps(slugmap)+")[x.b.t]||''}/\">")
    # Ask results internal, no target blank; KB urls replaced by slug lookup via title map injected
    s=s.replace('target="_blank" rel="noopener">','>')
    # footer wording
    s=s.replace('Every book links to its publisher; licenses credited per title.','Every book opens inside Bio World; publisher/source credited on its page.')
    open(os.path.join(ROOT,path),'w').write(s)
# sitemap
urls=['https://bioworld-life.github.io/','https://bioworld-life.github.io/vi/','https://bioworld-life.github.io/books/','https://bioworld-life.github.io/vi/books/']+[f"https://bioworld-life.github.io/journey/{c['id']}/" for c in TH]+[f"https://bioworld-life.github.io/vi/journey/{c['id']}/" for c in TH]+[f"https://bioworld-life.github.io/books/{b['slug']}/" for b in BOOKS]+[f"https://bioworld-life.github.io/vi/books/{b['slug']}/" for b in BOOKS]
old=open(os.path.join(ROOT,'sitemap.xml')).read(); oldurls=re.findall(r'<loc>(.*?)</loc>',old)
for u in oldurls:
    if u not in urls: urls.append(u)
open(os.path.join(ROOT,'sitemap.xml'),'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+'\n'.join(f'<url><loc>{u}</loc></url>' for u in urls)+'\n</urlset>\n')
print('built',len(BOOKS),'books x2 + library x2, sitemap',len(urls))

# Britannica-style encyclopedia + concepts (data-driven)
import runpy as _runpy;_runpy.run_path(os.path.join(ROOT,"tools/build-encyclopedia.py"))
