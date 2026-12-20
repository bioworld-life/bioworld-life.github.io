(function(){
const lang=document.documentElement.lang==='vi'?'vi':'en';
const root=lang==='vi'?'/vi/':'/';
document.querySelectorAll('.topnav a').forEach(a=>{const t=a.textContent.trim();if(t==='Tiếng Việt'||t==='English'){const p=location.pathname;a.href=t==='Tiếng Việt'?(p.startsWith('/vi/')?p:'/vi'+p):(p.startsWith('/vi/')?(p.slice(3)||'/'):p)}});
const fold=s=>(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
let data=null;
async function load(){if(data)return data;const r=await fetch('/data/articles.json');data=await r.json();return data}
function score(a,q){const t=fold(a[lang].title),x=fold(a[lang].title+' '+a[lang].summary+' '+a[lang].author+' '+(a.fields||[]).join(' ')+' '+a.category+' '+(a.subcategory||'')+' '+((a.subcategory_label||{})[lang]||'')+' '+a.threshold);let s=0;fold(q).split(/\W+/).filter(Boolean).forEach(w=>{if(t.includes(w))s+=8;if(x.includes(w))s+=2});return s}
function card(a){return `<a class="card" href="${a.url[lang]}"><div class="cover" style="background:linear-gradient(150deg,${a.color},#07130c)"><span class="ic">${a.icon}</span><b>${a[lang].title}</b></div><p class="org">${a[lang].author}</p><p class="meta">${a.type} · ${a.category_label[lang]}${a.subcategory_label&&a.subcategory_label[lang]?' · '+a.subcategory_label[lang]:''} · ${a.threshold_label[lang]}</p><p>${a[lang].summary}</p><span class="btn">${lang==='vi'?'Đọc bài':'Read article'} →</span></a>`}
async function searchInit(){
 const input=document.getElementById('ency-search'),box=document.getElementById('suggest'),form=document.getElementById('ency-form');if(!input)return;
 const d=await load();let active=-1;
 function render(){const q=input.value.trim();if(q.length<2){box.innerHTML='';box.hidden=true;return}
  const hits=d.articles.map(a=>[score(a,q),a]).filter(x=>x[0]>0).sort((a,b)=>b[0]-a[0]).slice(0,8);
  box.innerHTML=hits.map(x=>`<a href="${x[1].url[lang]}"><b>${x[1][lang].title}</b><small>${x[1].category_label[lang]} · ${x[1][lang].summary}</small></a>`).join('')||`<a href="${root}browse/?q=${encodeURIComponent(q)}">${lang==='vi'?'Không thấy gợi ý — tìm toàn bộ':'No suggestion — search everything'}</a>`;
  box.hidden=false;active=-1}
 input.addEventListener('input',render);input.addEventListener('focus',render);
 input.addEventListener('keydown',e=>{const links=[...box.querySelectorAll('a')];if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();active=(active+(e.key==='ArrowDown'?1:-1)+links.length)%links.length;links.forEach((a,i)=>a.classList.toggle('active',i===active))}if(e.key==='Enter'&&active>=0){e.preventDefault();location.href=links[active].href}if(e.key==='Escape')box.hidden=true});
 document.addEventListener('click',e=>{if(!form.contains(e.target))box.hidden=true});
 form.addEventListener('submit',e=>{e.preventDefault();location.href=root+'browse/?q='+encodeURIComponent(input.value.trim())});
}
async function browseInit(){
 const grid=document.getElementById('browse-grid');if(!grid)return;const d=await load();
 const q=document.getElementById('browse-q'),cat=document.getElementById('browse-cat'),sub=document.getElementById('browse-sub'),th=document.getElementById('browse-threshold'),sort=document.getElementById('browse-sort'),meta=document.getElementById('browse-meta');
 const p=new URLSearchParams(location.search);q.value=p.get('q')||'';if(p.get('cat'))cat.value=p.get('cat');th.value=p.get('threshold')||'';
 function fillSub(){if(!sub)return;const cats=cat.value?d.categories.filter(c=>c.id===cat.value):d.categories;sub.innerHTML='<option value="">'+(lang==='vi'?'Mọi tiểu mục':'All subcategories')+'</option>'+cats.flatMap(c=>(c.subcategories||[]).map(x=>`<option value="${x.id}">${c[lang]} · ${x[lang]}</option>`)).join('');sub.value=p.get('sub')||sub.value||''}
 fillSub();cat.addEventListener('input',()=>{p.set('sub','');fillSub()});
 function render(){let hits=d.articles.filter(a=>(!q.value||score(a,q.value)>0)&&(!cat.value||a.category===cat.value)&&(!sub||!sub.value||a.subcategory===sub.value)&&(!th.value||a.threshold===th.value));
  if(sort.value==='title')hits.sort((a,b)=>a[lang].title.localeCompare(b[lang].title,lang));
  else if(sort.value==='recent')hits.sort((a,b)=>(b.updated||'').localeCompare(a.updated||''));
  else if(sort.value==='path')hits.sort((a,b)=>(a.path_order||0)-(b.path_order||0));
  else if(q.value)hits.sort((a,b)=>score(b,q.value)-score(a,q.value));
  grid.innerHTML=hits.map(card).join('');meta.textContent=hits.length+' / '+d.articles.length+(lang==='vi'?' bài':' articles');
  history.replaceState(null,'','?'+new URLSearchParams({q:q.value,cat:cat.value,sub:sub?sub.value:'',threshold:th.value}).toString())}
 [q,cat,sub,th,sort].filter(Boolean).forEach(el=>el.addEventListener('input',render));render();
}
async function dailyInit(){
 const el=document.getElementById('daily-article');if(!el)return;const d=await load();
 const day=Math.floor(Date.now()/86400000),a=d.articles[day%d.articles.length];
 el.innerHTML=`<span class="eyebrow">${lang==='vi'?'Bài của ngày':'Article of the day'}</span><h2>${a[lang].title}</h2><p>${a[lang].summary}</p><b>${lang==='vi'?'Đọc ngay':'Read now'} →</b>`;el.href=a.url[lang];
 const tr=document.getElementById('trending');if(tr)tr.innerHTML=d.articles.filter(x=>x.trending).slice(0,5).map(a=>`<a href="${a.url[lang]}"><span class="eyebrow">${a.category_label[lang]}</span><b>${a[lang].title}</b><span>${a[lang].summary}</span></a>`).join('');
 const rec=document.getElementById('recent');if(rec)rec.innerHTML=[...d.articles].sort((a,b)=>(b.updated||'').localeCompare(a.updated||'')).slice(0,6).map(card).join('');
}
async function todayInit(){const t=document.getElementById('today-title');if(!t)return;const d=await (await fetch('/data/events.json')).json();const now=new Date(),key=String(now.getMonth()+1).padStart(2,'0')+'-'+String(now.getDate()).padStart(2,'0');const ev=d.events.find(x=>x.date===key)||d.events[now.getDate()%d.events.length];t.textContent=ev[lang];document.getElementById('today-text').textContent=lang==='vi'?ev.text_vi:ev.text_en}
function playerInit(){document.querySelectorAll('[data-player]').forEach(el=>{try{window.BioWorldPlayerReader&&BioWorldPlayerReader.init(el,JSON.parse(el.dataset.player))}catch(e){el.textContent=e.message}})}
async function askInit(){const btn=document.getElementById('askbtn'),q=document.getElementById('askq'),box=document.getElementById('answer');if(!btn||!q||!box)return;const d=await load();btn.onclick=()=>{const hits=d.articles.map(a=>[score(a,q.value),a]).filter(x=>x[0]>0).sort((a,b)=>b[0]-a[0]).slice(0,5);box.style.display='block';box.innerHTML='<b>'+(lang==='vi'?'Bài liên quan nhất:':'Best matches:')+'</b><br>'+(hits.map(x=>`• <a href="${x[1].url[lang]}">${x[1][lang].title}</a> — ${x[1][lang].summary}`).join('<br>')||(lang==='vi'?'Chưa thấy bài khớp.':'No match yet.'))}}
async function historyInit(){const inp=document.getElementById('history-date');if(!inp)return;const d=await (await fetch('/data/events.json')).json();inp.onchange=()=>{const key=inp.value.slice(5),ev=d.events.find(x=>x.date===key);document.getElementById('history-meta').innerHTML=ev?`<a href="${ev.url[lang]}">${ev.year} · ${ev[lang]}</a>`:(lang==='vi'?'Không có sự kiện ngày này trong 60 mục.':'No event for this date in the 60 entries.')}}

function navInit(){
 const bar=document.querySelector('.topbar'),inner=document.querySelector('.topbar-in'),nav=document.querySelector('.topnav');
 if(!bar||!inner||!nav||inner.querySelector('.nav-burger'))return;
 const quick=document.createElement('div');quick.className='nav-quick';
 quick.innerHTML=`<a href="${root}browse/" aria-label="${lang==='vi'?'Tìm kiếm':'Search'}">🔎</a><a href="${root}player/" aria-label="${lang==='vi'?'Trình phát':'Player'}">🎧</a><a href="${lang==='vi'?'/':'/vi/'}" aria-label="Language">${lang==='vi'?'EN':'VI'}</a>`;
 const btn=document.createElement('button');btn.className='nav-burger';btn.type='button';btn.textContent='☰';
 btn.setAttribute('aria-label',lang==='vi'?'Mở menu':'Open menu');btn.setAttribute('aria-expanded','false');
 inner.insertBefore(quick,nav);inner.insertBefore(btn,nav);
 const set=open=>{bar.classList.toggle('open',open);btn.textContent=open?'✕':'☰';btn.setAttribute('aria-expanded',String(open));btn.setAttribute('aria-label',open?(lang==='vi'?'Đóng menu':'Close menu'):(lang==='vi'?'Mở menu':'Open menu'))};
 btn.onclick=e=>{e.stopPropagation();set(!bar.classList.contains('open'))};
 nav.addEventListener('click',e=>{if(e.target.closest('a'))set(false)});
 document.addEventListener('click',e=>{if(bar.classList.contains('open')&&!bar.contains(e.target))set(false)});
 document.addEventListener('keydown',e=>{if(e.key==='Escape')set(false)});
}
document.addEventListener('DOMContentLoaded',()=>{navInit();searchInit();browseInit();dailyInit();todayInit();playerInit();askInit();historyInit()});
})();
