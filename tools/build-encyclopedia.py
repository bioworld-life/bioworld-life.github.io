#!/usr/bin/env python3
"""Britannica-style dynamic encyclopedia + concept graph for Bio World.
Data-driven: data/library.json -> data/articles.json + data/concepts.json,
home/browse/category/concept/graph pages EN+VI. Internal pages only."""
import json,html,os,re,datetime,glob
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys as _sys;_sys.path.insert(0,os.path.join(ROOT,'tools'));import cjk_guard;cjk_guard.check(ROOT)
D=json.load(open(os.path.join(ROOT,'data/library.json')));BOOKS=D['books'];TH=D['thresholds'];THM={t['id']:t for t in TH}
def e(x):return html.escape(str(x or ''))
CATS=[
('biographies','👤','Biographies','Tiểu Sử'),('animals-nature','🦋','Animals & Nature','Động Vật & Thiên Nhiên'),
('history-society','🏛️','History & Society','Lịch Sử & Xã Hội'),('science-tech','🔬','Science & Tech','Khoa Học & Công Nghệ'),
('geography-travel','🌍','Geography & Travel','Địa Lý & Du Hành'),('arts-culture','🎨','Arts & Culture','Nghệ Thuật & Văn Hóa'),
('procon','⚖️','ProCon','Tranh Luận Hai Chiều'),('money','💰','Money','Kinh Tế & Tiền Bạc'),
('games-quizzes','🎮','Games & Quizzes','Trò Chơi & Trắc Nghiệm'),('videos','🎥','Videos','Video'),
('ai-revolution','🤖','AI Revolution','Cách Mạng Trí Tuệ Nhân Tạo')]
CATM={c[0]:c for c in CATS}
def cat_of(b):
 s=b['slug'];f=set(b['fields'])
 if s in ('sapiens','homo-deus','21-lessons-21st-century','biology-and-its-makers','bone-wars','lives-of-a-cell'):return 'biographies'
 if b['category']=='ecology' or 'Ecology' in f or 'Botany' in f:return 'animals-nature'
 if b['category'] in ('human','society') or 'History' in f:return 'history-society'
 if b['category']=='philosophy':return 'arts-culture'
 if 'Geography' in f:return 'geography-travel'
 if 'Economics' in f:return 'money'
 return 'science-tech'
# Concept seed: slug,en,vi,fields,threshold,diagram
CONCEPTS=[
('cell','Cell','Tế Bào',['Cell'],'life','cell'),('dna','DNA','DNA',['Genetics','Cell'],'life','dna-to-protein'),
('gene','Gene','Gen',['Genetics'],'life','dna-to-protein'),('protein','Protein','Protein',['Cell','Genetics'],'life','dna-to-protein'),
('photosynthesis','Photosynthesis','Quang Hợp',['Cell','Ecology'],'life','photosynthesis-respiration'),
('respiration','Cellular Respiration','Hô Hấp Tế Bào',['Cell'],'life','photosynthesis-respiration'),
('evolution','Evolution','Tiến Hóa',['Evolution'],'life','evolution-tree'),('natural-selection','Natural Selection','Chọn Lọc Tự Nhiên',['Evolution'],'life','evolution-tree'),
('species','Species','Loài',['Evolution','Ecology'],'life','evolution-tree'),('ecosystem','Ecosystem','Hệ Sinh Thái',['Ecology'],'life','food-web'),
('food-web','Food Web','Lưới Thức Ăn',['Ecology'],'life','food-web'),('energy-pyramid','Energy Pyramid','Tháp Năng Lượng',['Ecology'],'life','energy-pyramid'),
('feedback-loop','Feedback Loop','Vòng Phản Hồi',['Ecology','Methods'],'life','feedback-loop'),
('genetics','Genetics','Di Truyền Học',['Genetics'],'life','dna-to-protein'),('mutation','Mutation','Đột Biến',['Genetics','Evolution'],'life','dna-to-protein'),
('mitosis','Mitosis','Nguyên Phân',['Cell'],'life','cell-division'),('meiosis','Meiosis','Giảm Phân',['Cell','Genetics'],'life','cell-division'),
('anatomy','Anatomy','Giải Phẫu Học',['Anatomy'],'life','human-systems'),('physiology','Physiology','Sinh Lý Học',['Physiology'],'life','human-systems'),
('homeostasis','Homeostasis','Cân Bằng Nội Môi',['Physiology','Health'],'life','feedback-loop'),
('immune-system','Immune System','Hệ Miễn Dịch',['Health','Anatomy'],'life','human-systems'),
('cancer','Cancer','Ung Thư',['Health','Cell'],'life','cell-division'),('aging','Aging','Lão Hóa',['Health','Evolution'],'life','human-systems'),
('brain','Brain','Bộ Não',['Neuroscience','Anatomy'],'humans','human-systems'),('neuron','Neuron','Tế Bào Thần Kinh',['Neuroscience'],'humans','human-systems'),
('consciousness','Consciousness','Ý Thức',['Neuroscience','Philosophy'],'humans','human-systems'),
('psychology','Psychology','Tâm Lý Học',['Psychology'],'humans','human-systems'),('habit','Habit','Thói Quen',['Habits','Psychology'],'humans','feedback-loop'),
('collective-learning','Collective Learning','Học Tập Thể',['History','Society'],'humans','research-workflow'),
('agriculture','Agriculture','Nông Nghiệp',['History','Ecology'],'agriculture','energy-pyramid'),
('civilization','Civilization','Văn Minh',['History','Society'],'agriculture','food-web'),
('institutions','Institutions','Thể Chế',['Economics','History'],'agriculture','feedback-loop'),
('money','Money','Tiền Bạc',['Economics','History'],'agriculture','feedback-loop'),
('empire','Empire','Đế Chế',['History'],'agriculture','evolution-tree'),('science','Science','Khoa Học',['Research','Methods'],'modern','scientific-method'),
('scientific-method','Scientific Method','Phương Pháp Khoa Học',['Methods','Research'],'modern','scientific-method'),
('technology','Technology','Công Nghệ',['Technology','AI'],'modern','research-workflow'),
('artificial-intelligence','Artificial Intelligence','Trí Tuệ Nhân Tạo',['AI','Technology'],'future','research-workflow'),
('automation','Automation','Tự Động Hóa',['Technology','Economics'],'future','feedback-loop'),
('future','The Future','Tương Lai',['Future'],'future','evolution-tree'),('universe','Universe','Vũ Trụ',['Physics','Philosophy'],'universe','evolution-tree'),
('big-bang','Big Bang','Vụ Nổ Lớn',['Physics','History'],'universe','evolution-tree'),
('stars','Stars','Các Ngôi Sao',['Physics'],'stars','energy-pyramid'),('elements','Chemical Elements','Nguyên Tố Hóa Học',['Physics','Cell'],'stars','dna-to-protein'),
('earth','Earth','Trái Đất',['Ecology','Geography'],'earth','food-web'),('climate','Climate','Khí Hậu',['Ecology','Geography'],'earth','feedback-loop'),
('geography','Geography','Địa Lý',['Geography'],'earth','food-web'),('philosophy','Philosophy','Triết Học',['Philosophy'],'humans','scientific-method'),
('ethics','Ethics','Đạo Đức Học',['Ethics','Philosophy'],'humans','feedback-loop'),
('meaning','Meaning','Ý Nghĩa',['Philosophy','Future'],'future','evolution-tree'),
('systems-biology','Systems Biology','Sinh Học Hệ Thống',['Methods','Cell'],'life','feedback-loop'),
('proteomics','Proteomics','Hệ Protein Học',['Methods','Genetics'],'life','dna-to-protein'),
('tissue-engineering','Tissue Engineering','Kỹ Thuật Mô',['Health','Cell'],'life','cell-division'),
('radiobiology','Radiobiology','Sinh Học Phóng Xạ',['Health','Methods'],'life','cell'),
('sensory-systems','Sensory Systems','Hệ Giác Quan',['Anatomy','Physiology'],'life','human-systems'),
('plant-ecology','Plant Ecology','Sinh Thái Thực Vật',['Botany','Ecology'],'life','food-web'),
('population','Population','Quần Thể & Dân Số',['Ecology','Society'],'agriculture','energy-pyramid'),
('complexity','Complexity','Độ Phức Tạp',['History','Methods'],'universe','feedback-loop'),
('energy','Energy','Năng Lượng',['Physics','Ecology'],'universe','energy-pyramid'),
('information','Information','Thông Tin',['Genetics','AI'],'life','dna-to-protein'),
('language','Language','Ngôn Ngữ',['History','Psychology'],'humans','research-workflow'),
('culture','Culture','Văn Hóa',['History','Society'],'humans','food-web'),
('economics','Economics','Kinh Tế Học',['Economics'],'agriculture','feedback-loop'),
('inequality','Inequality','Bất Bình Đẳng',['Economics','Society'],'modern','energy-pyramid'),
('robots','Robots','Robot',['Technology','AI'],'future','research-workflow'),
('esotericism','Esotericism','Huyền Học',['Philosophy','History'],'agriculture','evolution-tree'),
('tao','Tao','Đạo',['Philosophy','Physics'],'universe','feedback-loop'),
('careers','Life-Science Careers','Nghề Khoa Học Sự Sống',['Research','Catalog'],'future','research-workflow')]
def concept_books(fields):return [b for b in BOOKS if set(fields)&set(b['fields'])][:8]
concepts=[]
for slug,en,vi,fields,th,diag in CONCEPTS:
 bs=concept_books(fields)
 concepts.append({'slug':slug,'icon':'💡','color':'#0e7490','fields':fields,'threshold':th,'diagram':diag,
 'en':{'title':en,'definition':f'{en} is a key concept linking {", ".join(fields).lower()} to the Big History story.','explanation':f'In Bio World, {en.lower()} is studied through evidence, examples and connections: what it is, how it works, why it emerged at the {THM[th]["en"]} threshold, and what it changes today.','example':f'See it in action in {bs[0]["en"]["title"] if bs else "the Big History chapter"}.'},
 'vi':{'title':vi,'definition':f'{vi} là khái niệm then chốt nối {", ".join(fields).lower()} với câu chuyện Lịch Sử Vĩ Đại.','explanation':f'Trong Bio World, {vi.lower()} được học qua bằng chứng, ví dụ và liên hệ: nó là gì, vận hành thế nào, vì sao xuất hiện ở ngưỡng {THM[th]["vi"]}, và hôm nay nó thay đổi điều gì.','example':f'Xem trong {bs[0]["vi"]["title"] if bs else "chương Lịch Sử Vĩ Đại"}.'},
 'books':[b['slug'] for b in bs],'related':[]})
for c in concepts:
 c['related']=[x['slug'] for x in concepts if x['slug']!=c['slug'] and (set(x['fields'])&set(c['fields']) or x['threshold']==c['threshold'])][:6]
# Deep enrichment overlay (68 concepts EN+VI), preserving stable slugs/URLs/books/diagrams
ALIAS={'cellular-respiration':'respiration','ai':'artificial-intelligence','chemical-elements':'elements','robot':'robots','life-science-careers':'careers'}
deep={}
for fn in sorted(glob.glob(os.path.join(ROOT,'data/enrichment/concepts-*.json'))):
 for dc in json.load(open(fn))['concepts']:deep[ALIAS.get(dc['slug'],dc['slug'])]=dc
assert len(deep)==68 and set(deep)=={c['slug'] for c in concepts}, (len(deep),set(deep)^{c['slug'] for c in concepts})
for c in concepts:
 dc=deep[c['slug']];c['sources']=dc.get('sources',[]);c['diagram_spec']=dc.get('diagram')
 c['related']=[ALIAS.get(r,r) for r in dc.get('related',[]) if ALIAS.get(r,r) in deep and ALIAS.get(r,r)!=c['slug']][:8] or c['related']
 for lang in ('en','vi'):
  x=dict(dc[lang]);x['audio_script']=x.pop('audio_script',x.pop('audio_script_90s',''));c[lang].update(x)
# Category/event/educator enrichment: 128 items
ENR=json.load(open(os.path.join(ROOT,'data/enrichment/categories-events-educators.json')))
THNUM={1:'universe',2:'stars',3:'earth',4:'earth',5:'life',6:'humans',7:'agriculture',8:'modern'}
CATMAP={'biographies':'biographies','pro_con':'procon','money':'money','geography':'geography-travel','arts_culture':'arts-culture','videos':'videos','today_in_history':'history-society','educator_lesson_plans':'games-quizzes'}
def enrich_items():
 out=[]
 for cat,items in ENR['categories'].items():
  for x in items:out.append((cat,x))
 for cat in ('videos','today_in_history','educator_lesson_plans'):
  for x in ENR[cat]:out.append((cat,x))
 return out
ENRICH=enrich_items();assert len(ENRICH)==128
ELAB_TAX={};ELAB=[]
for fn in sorted(glob.glob(os.path.join(ROOT,'data/enrichment/elaboration-*.json'))):
 d=json.load(open(fn))
 for _cat,_subs in d.get('taxonomy',{}).items():
  _have={x['id'] for x in ELAB_TAX.setdefault(_cat,[])}
  ELAB_TAX[_cat]+=[x for x in _subs if x['id'] not in _have]
 ELAB+=d.get('items',[])
SUBM={(cat,sub['id']):sub for cat,subs in ELAB_TAX.items() for sub in subs}
def enrich_url(cat,x,lang):
 base='/vi/' if lang=='vi' else '/';slug=x.get('slug') or x['id']
 if cat=='today_in_history':return base+'timeline/'+slug+'/'
 if cat=='educator_lesson_plans':return base+'educators/'+slug+'/'
 return base+'articles/'+slug+'/'

articles=[]
for i,b in enumerate(BOOKS):
 cat=cat_of(b)
 articles.append({'id':b['slug'],'type':'book','icon':b['icon'],'color':b['color'],'category':cat,
 'category_label':{'en':CATM[cat][2],'vi':CATM[cat][3]},'threshold':b['threshold'],
 'threshold_label':{'en':THM[b['threshold']]['en'],'vi':THM[b['threshold']]['vi']},'fields':b['fields'],
 'en':b['en'],'vi':b['vi'],'url':{'en':f"/books/{b['slug']}/",'vi':f"/vi/books/{b['slug']}/"},
 'updated':'2026-12-19','path_order':b.get('path_order',i),'trending':b['slug'] in ('sapiens','biology-2e','atomic-habits','why-nations-fail','tao-of-physics')})
for i,c in enumerate(concepts):
 cat='science-tech' if c['threshold'] in ('life','universe','stars','earth') else ('history-society' if c['threshold'] in ('agriculture','modern') else 'arts-culture' if 'Philosophy' in c['fields'] else 'science-tech')
 articles.append({'id':'concept-'+c['slug'],'type':'concept','icon':'💡','color':c['color'],'category':cat,
 'category_label':{'en':CATM[cat][2],'vi':CATM[cat][3]},'threshold':c['threshold'],
 'threshold_label':{'en':THM[c['threshold']]['en'],'vi':THM[c['threshold']]['vi']},'fields':c['fields'],
 'en':{'title':c['en']['title'],'author':'Bio World Concept Encyclopedia','summary':c['en']['definition']},
 'vi':{'title':c['vi']['title'],'author':'Bách Khoa Khái Niệm Bio World','summary':c['vi']['definition']},
 'url':{'en':f"/concepts/{c['slug']}/",'vi':f"/vi/concepts/{c['slug']}/"},'updated':'2026-12-19','path_order':100+i,'trending':c['slug'] in ('evolution','cell','collective-learning','artificial-intelligence','complexity')})
for t in TH:
 articles.append({'id':'threshold-'+t['id'],'type':'threshold','icon':t['icon'],'color':'#14532d','category':'history-society',
 'category_label':{'en':'History & Society','vi':'Lịch Sử & Xã Hội'},'threshold':t['id'],
 'threshold_label':{'en':t['en'],'vi':t['vi']},'fields':['Big History'],
 'en':{'title':f"{t['n']}. {t['en']}",'author':'Big History · Henry Phạm Đức Hải','summary':f"Threshold {t['n']} · {t['time']}. Books, audio, video and learning path in one place."},
 'vi':{'title':f"{t['n']}. {t['vi']}",'author':'Lịch Sử Vĩ Đại · Henry Phạm Đức Hải','summary':f"Ngưỡng {t['n']} · {t['time_vi']}. Sách, âm thanh, video và lộ trình học trong một nơi."},
 'url':{'en':f"/journey/{t['id']}/",'vi':f"/vi/journey/{t['id']}/"},'updated':'2026-12-19','path_order':t['n'],'trending':t['id'] in ('life','humans','future')})
for i,(cat,x) in enumerate(ENRICH):
 cm=CATMAP[cat];th=THNUM.get(x.get('threshold'), 'modern')
 if cat in ('pro_con','money') and x.get('threshold')==8:th='future'
 articles.append({'id':x['id'],'type':cat,'icon':CATM[cm][1],'color':'#14532d','category':cm,
 'category_label':{'en':CATM[cm][2],'vi':CATM[cm][3]},'threshold':th,
 'threshold_label':{'en':THM[th]['en'],'vi':THM[th]['vi']},'fields':x.get('related_concepts',[])+x.get('related_books',[]),
 'en':{'title':x['en']['title'],'author':'Bio World Encyclopedia','summary':x['en']['summary']},
 'vi':{'title':x['vi']['title'],'author':'Bách Khoa Bio World','summary':x['vi']['summary']},
 'url':{'en':enrich_url(cat,x,'en'),'vi':enrich_url(cat,x,'vi')},'updated':'2026-12-19','path_order':200+i,'trending':i<5})
for i,x in enumerate(ELAB):
 cm=x['category'];th=x['threshold'];sub=SUBM.get((cm,x['subcategory']),{'en':x['subcategory'],'vi':x['subcategory']})
 articles.append({'id':x['id'],'type':x.get('type','article'),'icon':x.get('icon',CATM[cm][1]),'color':'#0e7490','category':cm,
 'category_label':{'en':CATM[cm][2],'vi':CATM[cm][3]},'subcategory':x['subcategory'],
 'subcategory_label':{'en':sub['en'],'vi':sub['vi']},'threshold':th,
 'threshold_label':{'en':THM[th]['en'],'vi':THM[th]['vi']},'fields':x.get('fields',[])+x.get('related',[]),
 'en':{'title':x['en']['title'],'author':'Bio World Encyclopedia','summary':x['en']['summary']},
 'vi':{'title':x['vi']['title'],'author':'Bách Khoa Bio World','summary':x['vi']['summary']},
 'url':{'en':f"/articles/{x['id']}/",'vi':f"/vi/articles/{x['id']}/"},'updated':'2026-12-19','path_order':400+i,'trending':i%17==0})
for a in articles:
 a.setdefault('subcategory','');a.setdefault('subcategory_label',{'en':'','vi':''})
json.dump({'generated':datetime.date.today().isoformat(),'categories':[{'id':c[0],'icon':c[1],'en':c[2],'vi':c[3],'subcategories':ELAB_TAX.get(c[0],[])} for c in CATS],'thresholds':TH,'articles':articles},open(os.path.join(ROOT,'data/articles.json'),'w'),ensure_ascii=False,indent=1)
json.dump({'concepts':concepts,'edges':[{'from':c['slug'],'to':r} for c in concepts for r in c['related']]},open(os.path.join(ROOT,'data/concepts.json'),'w'),ensure_ascii=False,indent=1)
CSS=open(os.path.join(ROOT,'tools/build-library.py')).read().split('CSS="""')[1].split('"""')[0]
BW_V='20261219f'
BW_MOBILE_FIX='<style id="bw-mobile-fix">html,body{overflow-x:clip;max-width:100%}.nav-burger,.nav-quick{display:none}.topbar-in{max-width:1440px!important;flex-wrap:wrap!important;row-gap:4px!important}.topnav{flex:1 1 auto;flex-wrap:wrap!important;justify-content:flex-end;overflow:visible!important;row-gap:2px}.topnav a{padding:6px 8px!important;font-size:13px!important}@media(max-width:1100px){.topnav{justify-content:flex-start}}@media(max-width:860px){.hero{padding:22px 16px 14px!important}.hero h1{font-size:clamp(28px,8.5vw,38px)!important;line-height:1.15}.hero p{font-size:15px!important;margin:8px auto!important;line-height:1.5}.topbar{position:sticky;top:0;z-index:50}.topbar-in{display:flex!important;flex-direction:row!important;flex-wrap:wrap;align-items:center!important;padding:9px 12px!important;gap:8px!important}.brand{margin-right:auto;font-size:20px}.nav-quick{display:flex;gap:6px;align-items:center}.nav-quick a{color:#d1fae5;text-decoration:none;border:1px solid #22c55e55;border-radius:99px;padding:7px 10px;font-size:15px;line-height:1}.nav-burger{display:grid;place-items:center;width:42px;height:38px;border-radius:12px;border:1px solid #22c55e66;background:#0c2416;color:#e7f5ec;font-size:20px;cursor:pointer}.topnav{display:none!important;width:100%;flex-direction:column;gap:2px;max-height:70vh;overflow-y:auto;padding:8px 2px 4px;border-top:1px solid #22c55e33}.topbar.open .topnav{display:flex!important}.topnav a{padding:12px 14px!important;font-size:16px!important;border-radius:12px;white-space:normal!important}.grid{grid-template-columns:1fr!important}.feature,.article-layout{grid-template-columns:1fr!important}.feature-main{min-height:220px!important;padding:22px!important}.wrap{padding:18px 14px 48px!important}img,video,iframe{max-width:100%}}</style>'
def topbar(lang):
 root='/vi/' if lang=='vi' else '/'
 links=''.join(f'<a href="{root}category/{c[0]}/">{c[1]} {e(c[3] if lang=="vi" else c[2])}</a>' for c in CATS)
 return f'<nav class="topbar"><div class="topbar-in"><a class="brand" href="{root}">Bio<span>World</span></a><div class="nav-quick"><a href="{root}browse/" aria-label="Search">🔎</a><a href="{root}player/" aria-label="Player">🎧</a></div><button class="nav-burger" type="button" aria-label="Menu" aria-expanded="false" onclick="var b=this.closest(\'.topbar\');b.classList.toggle(\'open\');this.setAttribute(\'aria-expanded\',b.classList.contains(\'open\'));this.textContent=b.classList.contains(\'open\')?\'✕\':\'☰\'">☰</button><div class="topnav"><a href="{root}browse/">🔎 {"Duyệt" if lang=="vi" else "Browse"}</a><a href="{root}concepts/">💡 {"Khái Niệm" if lang=="vi" else "Concepts"}</a><a href="{root}graph/">🕸️ {"Đồ Thị" if lang=="vi" else "Graph"}</a>{links}<a href="{root}apps/">📱 Apps</a><a href="{"/" if lang=="vi" else "/vi/"}">{"English" if lang=="vi" else "Tiếng Việt"}</a></div></div></nav>'
def page(lang,title,body,desc=''):
 return f'''<!DOCTYPE html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)} — Bio World</title><meta name="description" content="{e(desc)}"><link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;600;800&display=swap" rel="stylesheet"><link rel="stylesheet" href="/assets/encyclopedia.css?v={BW_V}"><link rel="stylesheet" href="/assets/player.css?v={BW_V}"><style>{CSS}</style>{BW_MOBILE_FIX}</head><body>{topbar(lang)}{body}<script src="/assets/player.js?v={BW_V}" defer></script><script src="/assets/encyclopedia.js?v={BW_V}" defer></script></body></html>'''
def write(path,s):os.makedirs(os.path.dirname(path),exist_ok=True);open(path,'w').write(s)
AUDIO_REG={}
try:AUDIO_REG=json.load(open(os.path.join(ROOT,'data/article-audio.json')))['articles']
except Exception:pass
def player_block(lang,book_id,title,threshold,transcript='',pdf_url=''):
 reg=AUDIO_REG.get(book_id)
 if reg:
  cfg={'bookId':book_id,'title':title,'rights_allow':False,'privateMode':False,'defaultLanguage':lang,'autoAdvance':False,
  'languages':{l:{'label':'English' if l=='en' else 'Tiếng Việt','chapters':[{'id':'article','title':reg[l]['title'],'audioUrl':reg[l]['url'],'pdfUrl':'','pdfPage':1,'transcriptCues':reg[l].get('transcriptCues',[])}]} for l in ('en','vi') if l in reg}}
  return f'<div class="bw-player" data-player="{e(json.dumps(cfg,ensure_ascii=False))}"></div>'+(f'<details><summary>{"Bản ghi bài học 90 giây" if lang=="vi" else "90-second lesson transcript"}</summary><p>{e(transcript)}</p></details>' if transcript else '')
 chap=THM[threshold]['chapter'].replace('.html','')
 cfg={'bookId':book_id,'title':title,'rights_allow':bool(pdf_url),'privateMode':False,'defaultLanguage':lang,'autoAdvance':False,
 'languages':{l:{'label':'English' if l=='en' else 'Tiếng Việt','chapters':[{'id':'lesson','title':('Big History lesson' if l=='en' else 'Bài học Lịch Sử Vĩ Đại'),'audioUrl':f'/assets/audio/{chap}-{l}.mp3','pdfUrl':pdf_url,'pdfPage':1,'transcriptCues':[]}]} for l in ('en','vi')}}
 return f'<div class="bw-player" data-player="{e(json.dumps(cfg,ensure_ascii=False))}"></div>'+(f'<details><summary>{"Bản ghi bài học 90 giây" if lang=="vi" else "90-second lesson transcript"}</summary><p>{e(transcript)}</p></details>' if transcript else '')
def searchbox(lang):
 return f'''<form class="searchbox" id="ency-form" role="search"><input id="ency-search" autocomplete="off" placeholder="{"Tìm khái niệm, sách, tác giả, ngưỡng…" if lang=="vi" else "Search concepts, books, authors, thresholds…"}" aria-label="Search"><button type="submit">🔎</button><div class="suggest" id="suggest" hidden></div></form>'''
def home_block(lang):
 root='/vi/' if lang=='vi' else '/'
 cats=''.join(f'<a class="cat" href="{root}category/{c[0]}/"><span class="ic2">{c[1]}</span><b>{e(c[3] if lang=="vi" else c[2])}</b><span>{sum(1 for a in articles if a["category"]==c[0])} {"bài" if lang=="vi" else ("article" if sum(1 for a in articles if a["category"]==c[0])==1 else "articles")}</span></a>' for c in CATS)
 return f'''<section id="encyclopedia"><p class="eyebrow">{"Bách khoa sống · Lịch Sử Vĩ Đại" if lang=="vi" else "Living encyclopedia · Big History"}</p><h2 style="font-size:clamp(32px,5vw,54px);margin:6px 0">{"Khám phá mọi thứ, từ Vũ Trụ đến tương lai" if lang=="vi" else "Explore everything, from the Universe to the future"}</h2>{searchbox(lang)}
 <div class="feature"><a class="feature-main" id="daily-article" href="{root}browse/"><span class="eyebrow">{"Bài của ngày" if lang=="vi" else "Article of the day"}</span><h2>Bio World</h2></a><div class="rail" id="trending"></div></div>
 <h2>{"Duyệt theo chủ đề" if lang=="vi" else "Browse by category"}</h2><div class="catgrid">{cats}</div>
 <h2>{"Mới cập nhật" if lang=="vi" else "Recently updated"}</h2><div class="grid" id="recent"></div>
 <section class="panel" id="today-history"><span class="eyebrow">{"Hôm Nay Trong Lịch Sử" if lang=="vi" else "Today in History"}</span><h2 id="today-title">Big History</h2><p id="today-text"></p><p><a href="{root}timeline/">{"Dòng thời gian sự kiện →" if lang=="vi" else "Significant events timeline →"}</a> · <a href="{root}educators/">{"Tài nguyên giáo viên →" if lang=="vi" else "Educator resources →"}</a></p><blockquote>“{"Chúng ta là cách vũ trụ tự biết chính mình." if lang=="vi" else "We are a way for the universe to know itself."}” — Carl Sagan</blockquote></section>
 <p><a class="chip" href="{root}browse/">{"Tìm & lọc toàn bộ →" if lang=="vi" else "Search & filter everything →"}</a> <a class="chip" href="{root}concepts/">💡 {len(concepts)} {"khái niệm" if lang=="vi" else "concepts"}</a> <a class="chip" href="{root}graph/">🕸️ {"Đồ thị tương tác" if lang=="vi" else "Interactive graph"}</a></p></section>'''
# Patch homes: insert topbar+encyclopedia after hero, remove old static library shelves before Big History
for lang,path in [('en','index.html'),('vi','vi/index.html')]:
 s=open(os.path.join(ROOT,path)).read()
 if '/assets/encyclopedia.css' not in s:s=s.replace('</style>','</style><link rel="stylesheet" href="/assets/encyclopedia.css?v={BW_V}">',1)
 if '/assets/player.css' not in s:s=s.replace('</head>','<link rel="stylesheet" href="/assets/player.css?v={BW_V}"></head>',1)
 if '/assets/encyclopedia.js' not in s:s=s.replace('</body>','<script src="/assets/player.js?v={BW_V}" defer></script><script src="/assets/encyclopedia.js?v={BW_V}" defer></script></body>')
 s=re.sub(r'<nav class="topbar">.*?</nav>','',s,flags=re.S)
 s=s.replace('<main class="wrap">',topbar(lang)+'<main class="wrap">',1)
 end=s.find('<section id="big-history">')
 starts=[x for x in [s.find('<section id="encyclopedia">'),s.find('<div class="controls"><input id="askq"')] if x!=-1]
 if starts and end!=-1:
  ask=f'<div class="controls"><input id="askq" placeholder="{"Hỏi: ví dụ tế bào tạo năng lượng thế nào?" if lang=="vi" else "Ask: e.g. how do cells make energy?"}"><button class="chip on" id="askbtn">{"Hỏi" if lang=="vi" else "Ask"}</button></div><div id="answer"></div>'
  s=s[:min(starts)]+home_block(lang)+ask+s[end:]
 open(os.path.join(ROOT,path),'w').write(s)
# Browse + category pages
for lang in ('en','vi'):
 root='/vi/' if lang=='vi' else '/';base='vi/' if lang=='vi' else ''
 opts=''.join(f'<option value="{c[0]}">{c[1]} {e(c[3] if lang=="vi" else c[2])}</option>' for c in CATS)
 thopts=''.join(f'<option value="{t["id"]}">{t["icon"]} {e(t[lang])}</option>' for t in TH)
 body=f'''<main class="wrap"><h1>{"Duyệt Bách Khoa" if lang=="vi" else "Browse the Encyclopedia"}</h1>{searchbox(lang)}<div class="toolbar"><input id="browse-q" placeholder="{"Lọc theo từ khóa…" if lang=="vi" else "Filter by keyword…"}"><select id="browse-cat"><option value="">{"Mọi chủ đề" if lang=="vi" else "All categories"}</option>{opts}</select><select id="browse-sub"><option value="">{"Mọi tiểu mục" if lang=="vi" else "All subcategories"}</option></select><select id="browse-threshold"><option value="">{"Mọi ngưỡng" if lang=="vi" else "All thresholds"}</option>{thopts}</select><select id="browse-sort"><option value="relevance">{"Liên quan" if lang=="vi" else "Relevance"}</option><option value="recent">{"Mới nhất" if lang=="vi" else "Recently updated"}</option><option value="title">{"Tên A–Z" if lang=="vi" else "Title A–Z"}</option><option value="path">{"Lộ trình học" if lang=="vi" else "Learning path"}</option></select><span class="resultmeta" id="browse-meta"></span></div><div class="grid" id="browse-grid"></div></main>'''
 write(os.path.join(ROOT,base+'browse/index.html'),page(lang,'Browse',body))
 for c in CATS:
  extra=''
  if c[0]=='videos':
   vids=[('yqc9zX04DXs','David Christian — Big History in 18 minutes','David Christian — Lịch Sử Vĩ Đại trong 18 phút'),('0uMVZ6FOu3I','Big History threshold video','Video ngưỡng Lịch Sử Vĩ Đại'),('CAjiDkoZntI','Big History threshold video','Video ngưỡng Lịch Sử Vĩ Đại'),('yHOrayogv1E','Big History threshold video','Video ngưỡng Lịch Sử Vĩ Đại')]
   extra='<div class="video-grid">'+''.join(f'<section class="panel"><iframe class="video" loading="lazy" src="https://www.youtube-nocookie.com/embed/{v[0]}" title="{e(v[2] if lang=="vi" else v[1])}" allowfullscreen></iframe><p>{e(v[2] if lang=="vi" else v[1])}</p><p class="credit">TED / Big History Project · embedded, credited</p></section>' for v in vids)+'</div>'
  if c[0]=='games-quizzes':
   extra=f'''<section class="panel quizbox" id="mini-quiz"><h2>{"Thử thách nhanh" if lang=="vi" else "Quick challenge"}</h2><p>{"Ngưỡng nào đưa học tập thể vào lịch sử?" if lang=="vi" else "Which threshold brought collective learning into history?"}</p><button data-ok="0">{"Sự Sống" if lang=="vi" else "Life"}</button><button data-ok="1">{"Con Người" if lang=="vi" else "Humans"}</button><button data-ok="0">{"Nông Nghiệp" if lang=="vi" else "Agriculture"}</button><p id="quiz-msg"></p><p><a href="{root}#quiz">{"155 câu trắc nghiệm →" if lang=="vi" else "155-question quizzes →"}</a></p></section><script>document.querySelectorAll('#mini-quiz button').forEach(b=>b.onclick=()=>{{b.className=b.dataset.ok==='1'?'right':'wrong';document.getElementById('quiz-msg').textContent=b.dataset.ok==='1'?'✓':'✗';localStorage.setItem('bioworld-quiz-humans',b.dataset.ok)}})</script>'''
  if c[0]=='procon':
   topics=[('Will AI make humans obsolete?','AI có làm con người lỗi thời?','artificial-intelligence'),('Is aging a disease to cure?','Lão hóa có phải bệnh cần chữa?','aging'),('Do institutions decide national success?','Thể chế có quyết định thành công quốc gia?','institutions')]
   extra=''.join(f'<section class="panel"><h2>{e(t[1] if lang=="vi" else t[0])}</h2><p><b>{"Ủng hộ:" if lang=="vi" else "For:"}</b> {"bằng chứng và cơ chế trong sách liên quan." if lang=="vi" else "evidence and mechanisms in the linked books."} <b>{"Phản biện:" if lang=="vi" else "Against:"}</b> {"giới hạn, ngoại lệ và chi phí ẩn." if lang=="vi" else "limits, exceptions and hidden costs."}</p><a href="{root}concepts/{t[2]}/">{"Đọc khái niệm →" if lang=="vi" else "Read the concept →"}</a></section>' for t in topics)
  subs=ELAB_TAX.get(c[0],[])
  if subs:
   extra+='<section class="panel"><h2>'+('Tiểu Mục' if lang=='vi' else 'Subcategories')+' · '+str(len(subs))+'</h2><div class="grid">'+''.join(f'<a class="card" href="{root}browse/?cat={c[0]}&sub={sub["id"]}"><b>{e(sub[lang])}</b><p>{e(sub.get("desc_"+lang,""))}</p><p class="meta">{sum(1 for a in articles if a["category"]==c[0] and a.get("subcategory")==sub["id"])} {"bài mới" if lang=="vi" else "new articles"}</p></a>' for sub in subs)+'</div></section>'
  body=f'''<main class="wrap"><h1>{c[1]} {e(c[3] if lang=="vi" else c[2])}</h1>{searchbox(lang)}{extra}<div class="toolbar"><input id="browse-q" placeholder="{"Lọc…" if lang=="vi" else "Filter…"}"><select id="browse-cat" hidden><option value="{c[0]}" selected>{c[0]}</option></select><select id="browse-sub"><option value="">{"Mọi tiểu mục" if lang=="vi" else "All subcategories"}</option></select><select id="browse-threshold"><option value="">{"Mọi ngưỡng" if lang=="vi" else "All thresholds"}</option>{thopts}</select><select id="browse-sort"><option value="relevance">{"Liên quan" if lang=="vi" else "Relevance"}</option><option value="recent">{"Mới nhất" if lang=="vi" else "Recent"}</option><option value="title">A–Z</option><option value="path">{"Lộ trình" if lang=="vi" else "Path"}</option></select><span class="resultmeta" id="browse-meta"></span></div><div class="grid" id="browse-grid"></div></main>'''
  write(os.path.join(ROOT,base+f'category/{c[0]}/index.html'),page(lang,c[3] if lang=='vi' else c[2],body))
 # Concepts index + pages
 cards=''.join(f'<a class="card" href="{c["slug"]}/"><div class="cover" style="background:linear-gradient(150deg,{c["color"]},#07130c)"><span class="ic">💡</span><b>{e(c[lang]["title"])}</b></div><p>{e(c[lang]["definition"])}</p><p class="meta">{THM[c["threshold"]]["icon"]} {e(THM[c["threshold"]][lang])} · {len(c["books"])} {"sách" if lang=="vi" else "books"}</p></a>' for c in concepts)
 write(os.path.join(ROOT,base+'concepts/index.html'),page(lang,'Concepts',f'<main class="wrap"><h1>💡 {"Bách Khoa Khái Niệm" if lang=="vi" else "Concept Encyclopedia"} · {len(concepts)}</h1>{searchbox(lang)}<p><a class="chip" href="{root}graph/">🕸️ {"Đồ thị khái niệm" if lang=="vi" else "Concept graph"}</a></p><div class="grid">{cards}</div></main>'))
 for c in concepts:
  x=c[lang];bs=[next(b for b in BOOKS if b['slug']==s) for s in c['books']]
  rel=[next(y for y in concepts if y['slug']==s) for s in c['related']]
  chap=THM[c['threshold']]['chapter'];audio=f"/assets/audio/{chap.replace('.html','')}-{lang}.mp3"
  body=f'''<main class="wrap"><p><a href="../">← {"Khái niệm" if lang=="vi" else "Concepts"}</a></p><div class="article-layout"><aside class="panel toc"><b>{"Mục lục" if lang=="vi" else "Contents"}</b><a href="#definition">{"Định nghĩa" if lang=="vi" else "Definition"}</a><a href="#explanation">{"Giải thích" if lang=="vi" else "Explanation"}</a><a href="#media">{"Sơ đồ & âm thanh" if lang=="vi" else "Diagram & audio"}</a><a href="#books">{"Sách liên quan" if lang=="vi" else "Related books"}</a><a href="#quiz">{"Trắc nghiệm" if lang=="vi" else "Quiz"}</a><a href="#sources">{"Nguồn" if lang=="vi" else "Sources"}</a></aside><article>
  <p class="eyebrow">{THM[c['threshold']]['icon']} {e(THM[c['threshold']][lang])}</p><h1 style="font-size:clamp(36px,6vw,64px);margin:8px 0">{e(x['title'])}</h1>
  <section class="panel" id="definition"><h2>{"Định nghĩa" if lang=="vi" else "Definition"}</h2><p>{e(x['definition'])}</p></section>
  <section class="panel" id="explanation"><h2>{"Giải thích" if lang=="vi" else "Explanation"}</h2><p>{e(x['explanation'])}</p><p><b>{"Ví dụ:" if lang=="vi" else "Example:"}</b> {e(x['example'])}</p><h3>{"Cơ chế" if lang=="vi" else "Mechanism"}</h3><p>{e(x.get('mechanism',''))}</p><h3>{"Hiểu lầm thường gặp" if lang=="vi" else "Common misconception"}</h3><p>{e(x.get('misconception',''))}</p></section>
  <section class="panel" id="media"><h2>{"Sơ đồ & âm thanh" if lang=="vi" else "Diagram & audio"}</h2><img loading="lazy" style="width:100%;border-radius:16px" src="/assets/diagrams-{lang}/{c['diagram']}-{lang}.svg" alt="{e(x['title'])}">{player_block(lang,'concept-'+c['slug'],x['title'],c['threshold'],x.get('audio_script',''))}<p class="credit">{"Âm thanh chương Lịch Sử Vĩ Đại · Henry Phạm Đức Hải · " if lang=="vi" else "Big History chapter audio · Henry Phạm Đức Hải · "}<a href="{root}big-history/{chap}">{"bản ghi/chương" if lang=="vi" else "transcript/chapter"}</a></p></section>
  <section class="panel" id="books"><h2>{"Sách & khái niệm liên quan" if lang=="vi" else "Related books & concepts"}</h2><ul>{''.join(f'<li><a href="{root}books/{b["slug"]}/">{e(b[lang]["title"])}</a></li>' for b in bs)}</ul><p>{' · '.join(f'<a href="../{r["slug"]}/">{e(r[lang]["title"])}</a>' for r in rel)}</p><p><a href="{root}journey/{c['threshold']}/">{"Ngưỡng & lộ trình học →" if lang=="vi" else "Threshold & learning path →"}</a> · <a href="{root}graph/?node={c['slug']}">{"Mở trong đồ thị →" if lang=="vi" else "Open in graph →"}</a></p></section>
  <section class="panel" id="quiz"><h2>{"Trắc nghiệm" if lang=="vi" else "Quiz"}</h2><details><summary>{e(x.get('quiz',{}).get('question',''))}</summary><p>{e(x.get('quiz',{}).get('answer',''))}</p></details><p><a href="{root}#askq">{"Hỏi Bio World →" if lang=="vi" else "Ask Bio World →"}</a></p></section>
  <section class="panel" id="sources"><h2>{"Nguồn & trích dẫn" if lang=="vi" else "Sources & citation"}</h2><ul>{''.join('<li>'+e(src.get('title',''))+(' — '+e(src.get('publisher') or src.get('author_or_publisher') or '') if src.get('publisher') or src.get('author_or_publisher') else '')+(' · '+e(src.get('license','')) if src.get('license') else '')+(' · '+e(src.get('chapter','')) if src.get('chapter') else '')+'</li>' for src in c.get('sources',[]))}</ul><p class="cite">Bio World. “{e(x['title'])}.” Concept Encyclopedia, updated 2026-12-19. {"Sách nguồn ghi công trên từng trang sách; phương tiện riêng không công khai." if lang=="vi" else "Source books credited on each book page; private media is not public."}</p></section>
  </article></div></main>'''
  write(os.path.join(ROOT,base+f'concepts/{c["slug"]}/index.html'),page(lang,x['title'],body,x['definition']))
 # Graph page: clickable nodes, lazy media panel
 nodes=json.dumps([{'slug':c['slug'],'title':c[lang]['title'],'threshold':c['threshold'],'related':c['related'],'books':c['books'],'definition':c[lang]['definition'],'audio':'/assets/audio/'+THM[c['threshold']]['chapter'].replace('.html','')+'-'+lang+'.mp3'} for c in concepts],ensure_ascii=False)
 body=f'''<main class="wrap"><h1>🕸️ {"Đồ Thị Khái Niệm & Ngưỡng" if lang=="vi" else "Concept & Threshold Graph"}</h1><p>{"Bấm một nút để mở âm thanh/video, sách liên quan và trắc nghiệm. Phương tiện chỉ tải khi bấm." if lang=="vi" else "Click a node for audio/video, related books and quiz. Media loads only on click."}</p><div class="controls" id="graph-nodes"></div><section class="panel" id="node-panel"></section></main>
 <script>const N={nodes};const box=document.getElementById('graph-nodes'),panel=document.getElementById('node-panel');
 function openNode(slug){{const n=N.find(x=>x.slug===slug)||N[0];localStorage.setItem('bioworld-node',n.slug);
 panel.innerHTML=`<h2>💡 ${{n.title}}</h2><p>{'Ngưỡng' if lang=='vi' else 'Threshold'}: ${{n.threshold}}</p><p>${{n.definition}}</p><audio controls preload="none" src="${{n.audio}}"></audio><div class="video-grid"><iframe class="video" loading="lazy" src="https://www.youtube-nocookie.com/embed/yqc9zX04DXs" title="Big History" allowfullscreen></iframe></div><p class="credit">TED / Big History Project · Henry Phạm Đức Hải audio · {'bản ghi ở chương' if lang=='vi' else 'transcript in chapter'}</p><p><a href="{root}concepts/${{n.slug}}/"> {'Mở bài khái niệm →' if lang=='vi' else 'Open concept article →'}</a></p><h3>{'Liên quan' if lang=='vi' else 'Related'}</h3><p>${{n.related.map(r=>`<button class="chip" onclick="openNode('${{r}}')">${{r}}</button>`).join(' ')}}</p><details><summary>{'Trắc nghiệm nhanh' if lang=='vi' else 'Quick quiz'}</summary><p>{'Nối khái niệm này với một sách và một ngưỡng.' if lang=='vi' else 'Connect this concept to one book and one threshold.'}</p></details>`}}
 box.innerHTML=N.map(n=>`<button class="chip" onclick="openNode('${{n.slug}}')">${{n.title}}</button>`).join('');
 openNode(new URLSearchParams(location.search).get('node')||localStorage.getItem('bioworld-node')||'evolution');</script>'''
 write(os.path.join(ROOT,base+'graph/index.html'),page(lang,'Graph',body))
# Enhance book article pages with TOC/citation/concepts (idempotent marker)
for lang in ('en','vi'):
 root='/vi/' if lang=='vi' else '/';base='vi/' if lang=='vi' else ''
 for b in BOOKS:
  p=os.path.join(ROOT,base+f'books/{b["slug"]}/index.html');s=open(p).read()
  _keep=re.search(r'<section class="panel" id="ency-article-tools">.*?</section>',s,flags=re.S)
  s=re.sub(r'<section class="panel" id="ency-article-tools">.*?</section>','',s,flags=re.S)
  rel=[c for c in concepts if b['slug'] in c['books']][:8]
  pdf=b.get('pdf_url','') if str(b.get('pdf_url','')).lower().endswith('.pdf') else ''
  tools=f'''<section class="panel" id="ency-article-tools"><h2>{"Nghe & đọc tại chỗ" if lang=="vi" else "Listen & read inline"}</h2>{player_block(lang,'book-'+b['slug'],b[lang]['title'],b['threshold'],'',pdf)}<p class="credit">{"Âm thanh công khai là bài học ngưỡng Lịch Sử Vĩ Đại; audiobook/sách riêng chỉ hiện khi có liên kết riêng được cấp. PDF chỉ nhúng khi có URL PDF thật và quyền cho phép." if lang=="vi" else "Public audio is the Big History threshold lesson; private book audio appears only with an authorized private link. PDF embeds only with a real PDF URL and rights."}</p><h2>{"Mục lục & khái niệm" if lang=="vi" else "Contents & key concepts"}</h2><p>{' · '.join(f'<a href="{root}concepts/{c["slug"]}/">{e(c[lang]["title"])}</a>' for c in rel)}</p><p class="cite">{"Trích dẫn:" if lang=="vi" else "Cite:"} Bio World. “{e(b[lang]['title'])}.” Updated 2026-12-19. {"Nguồn/ghi công và giấy phép ở trên; âm thanh riêng không công khai." if lang=="vi" else "Source credit and license above; private audio is not public."}</p></section>'''
  s=s.replace('<nav class="nav">',(_keep.group(0) if _keep else tools)+'<nav class="nav">',1)
  if '/assets/encyclopedia.css' not in s:s=s.replace('</style>','</style><link rel="stylesheet" href="/assets/encyclopedia.css?v={BW_V}">',1)
  if '/assets/player.css' not in s:s=s.replace('</head>','<link rel="stylesheet" href="/assets/player.css?v={BW_V}"></head>',1)
  if '/assets/player.js' not in s:s=s.replace('</body>','<script src="/assets/player.js?v={BW_V}" defer></script><script src="/assets/encyclopedia.js?v={BW_V}" defer></script></body>',1)
  s=re.sub(r'<nav class="topbar">.*?</nav>','',s,flags=re.S)
  s=s.replace('<main class="wrap">',topbar(lang)+'<main class="wrap">',1)
  open(p,'w').write(s)
# Canadian Encyclopedia patterns: Today in History, events, educators
EVENTS=[
('01-01','Universe','Vũ Trụ','A new year begins — start at the Big Bang, 13.8 billion years ago.','Năm mới bắt đầu — khởi đầu từ Vụ Nổ Lớn, 13,8 tỉ năm trước.','universe'),
('02-12','Darwin Day','Ngày Darwin','Charles Darwin was born in 1809; evolution unifies biology.','Charles Darwin sinh năm 1809; tiến hóa thống nhất sinh học.','life'),
('03-20','Equinox','Xuân Phân','Earth’s tilt makes the seasons; ecology follows light.','Độ nghiêng Trái Đất tạo mùa; sinh thái theo ánh sáng.','earth'),
('04-22','Earth Day','Ngày Trái Đất','Planetary stewardship: ecosystems, climate and collective learning.','Chăm sóc hành tinh: hệ sinh thái, khí hậu và học tập thể.','earth'),
('05-22','Biodiversity Day','Ngày Đa Dạng Sinh Học','Life’s variety is evolution’s living archive.','Đa dạng sự sống là kho lưu trữ sống của tiến hóa.','life'),
('06-21','Solstice','Hạ Chí','Solar energy drives photosynthesis and food webs.','Năng lượng mặt trời nuôi quang hợp và lưới thức ăn.','life'),
('07-20','Moon Landing','Đặt Chân Lên Mặt Trăng','Apollo 11 landed in 1969 — collective learning leaves Earth.','Apollo 11 hạ cánh năm 1969 — học tập thể rời Trái Đất.','modern'),
('08-12','Youth Day','Ngày Thanh Niên','Young learners inherit the future threshold.','Người trẻ thừa hưởng ngưỡng tương lai.','future'),
('09-21','Peace Day','Ngày Hòa Bình','Institutions and empathy shape civilization.','Thể chế và đồng cảm định hình văn minh.','agriculture'),
('10-04','Space Week','Tuần Lễ Vũ Trụ','Sputnik launched in 1957; the Modern Revolution accelerates.','Sputnik phóng năm 1957; Cách Mạng Hiện Đại tăng tốc.','modern'),
('11-24','Origin of Species','Nguồn Gốc Các Loài','Darwin published in 1859.','Darwin xuất bản năm 1859.','life'),
('12-19','Bio World','Bio World','Henry’s bilingual Big History encyclopedia grows.','Bách khoa Lịch Sử Vĩ Đại song ngữ của Henry lớn lên.','future')]
json.dump({'events':[{'date':d,'en':en,'vi':vi,'text_en':te,'text_vi':tv,'threshold':th} for d,en,vi,te,tv,th in EVENTS]},open(os.path.join(ROOT,'data/events.json'),'w'),ensure_ascii=False,indent=1)
for lang in ('en','vi'):
 root='/vi/' if lang=='vi' else '/';base='vi/' if lang=='vi' else ''
 items=''.join(f'<section class="panel"><span class="eyebrow">{d}</span><h2>{e(vi if lang=="vi" else en)}</h2><p>{e(tv if lang=="vi" else te)}</p><a href="{root}journey/{th}/">{THM[th]["icon"]} {e(THM[th][lang])} →</a></section>' for d,en,vi,te,tv,th in EVENTS)
 write(os.path.join(ROOT,base+'timeline/index.html'),page(lang,'Timeline',f'<main class="wrap"><h1>⏳ {"Dòng Thời Gian Sự Kiện" if lang=="vi" else "Significant Events Timeline"}</h1>{searchbox(lang)}{items}</main>'))
 edu=f'''<main class="wrap"><h1>🍎 {"Tài Nguyên Giáo Viên" if lang=="vi" else "Educator Resources"}</h1>{searchbox(lang)}<section class="panel"><h2>{"Kế hoạch bài học" if lang=="vi" else "Lesson plans"}</h2><ol><li>{"Chọn một ngưỡng và một khái niệm." if lang=="vi" else "Choose one threshold and one concept."}</li><li>{"Đọc bài, nghe âm thanh, xem sơ đồ." if lang=="vi" else "Read the article, listen, view the diagram."}</li><li>{"Làm trắc nghiệm và nối với đời sống." if lang=="vi" else "Take the quiz and connect it to daily life."}</li></ol></section><section class="panel"><h2>{"Lộ trình theo lớp" if lang=="vi" else "Classroom paths"}</h2><p>{' · '.join(f'<a href="{root}journey/{t["id"]}/">{t["icon"]} {e(t[lang])}</a>' for t in TH)}</p></section><section class="panel"><h2>{"Thảo luận & đánh giá" if lang=="vi" else "Discussion & assessment"}</h2><ul><li>{"Bằng chứng nào mạnh nhất?" if lang=="vi" else "What is the strongest evidence?"}</li><li>{"Điều gì thay đổi ở ngưỡng này?" if lang=="vi" else "What changed at this threshold?"}</li></ul><p><a href="{root}category/games-quizzes/">🎮 {"Trắc nghiệm →" if lang=="vi" else "Quizzes →"}</a> · <a href="{root}graph/">🕸️ {"Đồ thị lớp học →" if lang=="vi" else "Classroom graph →"}</a></p></section></main>'''
 write(os.path.join(ROOT,base+'educators/index.html'),page(lang,'Educators',edu))

def preserved_player(path,aid):
 # Some pages intentionally carry another work's (private) player, e.g. a
 # biography page with the author's book player. Keep that config verbatim.
 try:s=open(path).read()
 except Exception:return ''
 m=re.search(r'<div class="bw-player" data-player="([^"]*)"></div>',s)
 if not m:return ''
 try:cfg=json.loads(html.unescape(m.group(1)))
 except Exception:return ''
 return m.group(0) if cfg.get('bookId') not in (aid,'book-'+aid) else ''
def preserved_extra(path):
 # Hand-added sections (e.g. a full-audiobook panel) survive regeneration.
 try:s=open(path).read()
 except Exception:return ''
 m=re.search(r'<section class="panel" id="full-audiobook">.*?</section>',s,flags=re.S)
 return m.group(0) if m else ''
# Enrichment article/event/lesson pages (128), timeline + educators from dataset
json.dump({'events':[{'date':x['date'],'year':x['year'],'id':x['id'],'en':x['en']['title'],'vi':x['vi']['title'],'text_en':x['en']['summary'],'text_vi':x['vi']['summary'],'threshold':THNUM.get(x['threshold'],'modern'),'url':{'en':enrich_url('today_in_history',x,'en'),'vi':enrich_url('today_in_history',x,'vi')}} for x in ENR['today_in_history']]},open(os.path.join(ROOT,'data/events.json'),'w'),ensure_ascii=False,indent=1)
for lang in ('en','vi'):
 root='/vi/' if lang=='vi' else '/';base='vi/' if lang=='vi' else ''
 for cat,x in ENRICH:
  th=THNUM.get(x.get('threshold'),'modern')
  if cat in ('pro_con','money') and x.get('threshold')==8:th='future'
  y=x[lang]
  extra=''
  if cat=='pro_con':
   args=x.get(lang+'_arguments',{})
   extra='<section class="panel"><h2>'+('Lập luận hai chiều' if lang=='vi' else 'Arguments both ways')+'</h2>'+''.join(f'<h3>{e(k)}</h3><ul>'+''.join(f'<li>{e(v)}</li>' for v in vals)+'</ul>' for k,vals in args.items() if isinstance(vals,list))+'</section>'
  if cat=='videos':
   extra=f'<section class="panel"><h2>Video</h2><p>{e(x.get("source_credit",""))}</p><p class="credit">{e(x.get("rights_status",""))}</p><p><b>{e(x.get("search_query",""))}</b></p>'+(f'<iframe class="video" loading="lazy" src="{e(x["embed_url"])}" allowfullscreen></iframe>' if x.get('embed_url') else '<p>'+('Nhúng video sẽ bật khi quyền nhúng được xác minh.' if lang=='vi' else 'Embed activates when rights are verified.')+'</p>')+'</section>'
  if cat=='educator_lesson_plans':
   extra='<section class="panel"><h2>'+('Kế hoạch bài học' if lang=='vi' else 'Lesson plan')+'</h2><p>'+e(x.get('grade_band',''))+' · '+str(x.get('duration_minutes',''))+' min</p>'+''.join(f'<h3>{e(k)}</h3><ul>'+''.join(f'<li>{e(v)}</li>' for v in y.get(k,[]))+'</ul>' for k in ('objectives','activities','assessment'))+'</section>'
  if cat=='today_in_history':extra=f'<section class="panel"><span class="eyebrow">{e(x["date"])} · {x["year"]}</span></section>'
  rel=' · '.join(e(v) for v in x.get('related_concepts',[])+x.get('related_books',[]))
  body=f'''<main class="wrap"><p><a href="{root}browse/">← Browse</a></p><p class="eyebrow">{CATM[CATMAP[cat]][1]} {e(CATM[CATMAP[cat]][3 if lang=='vi' else 2])} · {THM[th]['icon']} {e(THM[th][lang])}</p><h1 style="font-size:clamp(34px,6vw,58px)">{e(y['title'])}</h1>
  <section class="panel"><p>{e(y['summary'])}</p></section>{extra}
  <section class="panel"><h2>{"Nghe bài học" if lang=="vi" else "Listen"}</h2>{preserved_player(os.path.join(ROOT,enrich_url(cat,x,lang).strip('/'),'index.html'),x['id']) or player_block(lang,x['id'],y['title'],th,y.get('audio_script',''))}</section>
  <section class="panel"><h2>{"Trắc nghiệm" if lang=="vi" else "Quiz"}</h2><details><summary>{e(y.get('quiz',{}).get('question',''))}</summary><p>{e(y.get('quiz',{}).get('answer',''))}</p></details></section>
  {preserved_extra(os.path.join(ROOT,enrich_url(cat,x,lang).strip('/'),'index.html'))}
  <section class="panel"><h2>{"Liên quan" if lang=="vi" else "Related"}</h2><p>{rel}</p><p><a href="{root}journey/{th}/">{THM[th]['icon']} {e(THM[th][lang])} →</a> · <a href="{root}graph/">Graph</a></p><p class="cite">Bio World Encyclopedia · 2026-12-19</p></section></main>'''
  path=enrich_url(cat,x,lang).strip('/');write(os.path.join(ROOT,path,'index.html'),page(lang,y['title'],body,y['summary']))
 ev=sorted(ENR['today_in_history'],key=lambda x:(x['month'],x['day'],x['year']))
 items=''.join(f'<section class="panel"><span class="eyebrow">{e(x["date"])} · {x["year"]}</span><h2><a href="{enrich_url("today_in_history",x,lang)}">{e(x[lang]["title"])}</a></h2><p>{e(x[lang]["summary"])}</p></section>' for x in ev)
 write(os.path.join(ROOT,base+'timeline/index.html'),page(lang,'Timeline',f'<main class="wrap"><h1>⏳ {"Hôm Nay Trong Lịch Sử" if lang=="vi" else "Today in History"} · {len(ev)}</h1>{searchbox(lang)}<div class="toolbar"><input type="date" id="history-date"><span class="resultmeta" id="history-meta"></span></div>{items}</main>'))
 lessons=ENR['educator_lesson_plans']
 cards=''.join(f'<a class="card" href="{x["slug"]}/"><div class="cover" style="background:linear-gradient(150deg,#14532d,#07130c)"><span class="ic">🍎</span><b>{e(x[lang]["title"])}</b></div><p>{e(x[lang]["summary"])}</p><p class="meta">{e(x.get("grade_band",""))} · {x.get("duration_minutes","")} min</p></a>' for x in lessons)
 write(os.path.join(ROOT,base+'educators/index.html'),page(lang,'Educators',f'<main class="wrap"><h1>🍎 {"Tài Nguyên Giáo Viên" if lang=="vi" else "Educator Resources"} · {len(lessons)}</h1>{searchbox(lang)}<div class="grid">{cards}</div></main>'))

# Elaboration article pages (deep EN+VI)
ARTM={a['id']:a for a in articles}
for lang in ('en','vi'):
 root='/vi/' if lang=='vi' else '/';base='vi/' if lang=='vi' else ''
 for x in ELAB:
  y=x[lang];th=x['threshold'];cm=x['category'];sub=SUBM.get((cm,x['subcategory']),{'en':x['subcategory'],'vi':x['subcategory']})
  quiz=y.get('quiz',{});opts=''.join(f'<button class="chip" data-ok="{1 if i==quiz.get("answer_index") else 0}">{e(o)}</button>' for i,o in enumerate(quiz.get('options',[])))
  vid=''
  if x.get('video'):
   v=x['video'];vid=f'<section class="panel"><h2>🎥 Video</h2><p><a href="{e(v.get("url",""))}">{e(v.get("title",""))}</a> · {e(v.get("provider",""))}</p><p class="credit">{e(v.get("credit",""))}</p></section>'
  rel=[]
  for r in x.get('related',[]):
   a=ARTM.get(r) or ARTM.get('concept-'+r)
   if a:rel.append(f'<a href="{a["url"][lang]}">{e(a[lang]["title"])}</a>')
  body=f'''<main class="wrap"><p><a href="{root}category/{cm}/">← {e(CATM[cm][3 if lang=='vi' else 2])}</a> · <a href="{root}browse/?cat={cm}&sub={x['subcategory']}">{e(sub[lang])}</a></p>
  <p class="eyebrow">{x.get('icon','')} {e(sub[lang])} · {THM[th]['icon']} {e(THM[th][lang])}</p><h1 style="font-size:clamp(34px,6vw,58px)">{e(y['title'])}</h1>
  <section class="panel"><p>{e(y['summary'])}</p></section>
  <section class="panel">{''.join(f'<p>{e(par)}</p>' for par in y.get('body',[]))}<p><b>{'Ví dụ:' if lang=='vi' else 'Example:'}</b> {e(y.get('example',''))}</p><p><b>{'Hiểu lầm thường gặp:' if lang=='vi' else 'Common misconception:'}</b> {e(y.get('misconception',''))}</p></section>
  {vid}
  <section class="panel"><h2>{'Nghe bài học' if lang=='vi' else 'Listen'}</h2>{preserved_player(os.path.join(ROOT,base+f"articles/{x['id']}/index.html"),x['id']) or player_block(lang,x['id'],y['title'],th,y.get('audio_script',''))}</section>
  <section class="panel quizbox"><h2>{'Trắc nghiệm' if lang=='vi' else 'Quiz'}</h2><p>{e(quiz.get('q',''))}</p><div class="controls">{opts}</div><p class="quiz-msg"></p><details><summary>{'Giải thích' if lang=='vi' else 'Explanation'}</summary><p>{e(quiz.get('explain',''))}</p></details></section>
  <script>document.querySelectorAll('.quizbox button').forEach(b=>b.onclick=()=>{{b.className='chip '+(b.dataset.ok==='1'?'on':'');b.closest('.quizbox').querySelector('.quiz-msg').textContent=b.dataset.ok==='1'?'✓':'✗'}})</script>
  {preserved_extra(os.path.join(ROOT,base+f"articles/{x['id']}/index.html"))}
  <section class="panel"><h2>{'Liên quan' if lang=='vi' else 'Related'}</h2><p>{' · '.join(rel)}</p><p><a href="{root}journey/{th}/">{THM[th]['icon']} {e(THM[th][lang])} →</a> · <a href="{root}graph/">Graph</a> · <a href="{root}player/">🎧 Player</a></p>
  <h3>{'Nguồn' if lang=='vi' else 'Sources'}</h3><ul>{''.join(f'<li><a href="{e(src.get("url",""))}">{e(src.get("label",""))}</a></li>' for src in x.get('sources',[]))}</ul>
  <p class="cite">Bio World Encyclopedia · 2026-12-19</p></section></main>'''
  write(os.path.join(ROOT,base+f"articles/{x['id']}/index.html"),page(lang,y['title'],body,y['summary']))
# Sitemap additions
urls=[]
for lang,base in [('en',''),('vi','vi/')]:
 urls += [f'https://bioworld-life.github.io/{base}browse/',f'https://bioworld-life.github.io/{base}concepts/',f'https://bioworld-life.github.io/{base}graph/']
 urls += [f'https://bioworld-life.github.io/{base}category/{c[0]}/' for c in CATS]+[f'https://bioworld-life.github.io/{base}timeline/',f'https://bioworld-life.github.io/{base}educators/']
 urls += [f'https://bioworld-life.github.io/{base}concepts/{c["slug"]}/' for c in concepts]
 urls += ['https://bioworld-life.github.io'+enrich_url(cat,x,lang) for cat,x in ENRICH]
 urls += [f'https://bioworld-life.github.io/{base}articles/{x["id"]}/' for x in ELAB]
s=open(os.path.join(ROOT,'sitemap.xml')).read();old=re.findall(r'<loc>(.*?)</loc>',s)
allurls=old+[u for u in urls if u not in old]
open(os.path.join(ROOT,'sitemap.xml'),'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+'\n'.join(f'<url><loc>{u}</loc></url>' for u in allurls)+'\n</urlset>\n')
print('encyclopedia',len(articles),'articles',len(concepts),'concepts sitemap',len(allurls))
