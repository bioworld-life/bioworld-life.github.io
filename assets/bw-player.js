
const LANG=document.documentElement.lang.startsWith('vi')?'vi':'en';
const T={en:{play:'▶ Play',read:'🔊 Read aloud',open:'Open article',toc:'📑 Contents',similar:'Similar',queue:'＋ Queue',ask:'Ask Bio World',shuffle:'🔀 Shuffle lessons',trending:'🔥 Trending',playlists:'🎧 Curated Playlists',masters:'👤 Masters & Authors',science:'🔭 Science & Meaning',mysteries:'🌀 Mysteries of Existence',philosophy:'🧭 Philosophy & Focus',books:'📚 Book Library',concepts:'💡 Key Concepts',tools:'🛠️ Tools & Ecosystem',feeds:'📡 RSS Feeds (BioWorld only)',results:'Search results',now:'Nothing playing yet — pick a lesson',loud:'Normalize loudness ≈ −14 LUFS',speed:'Speed'},
vi:{play:'▶ Phát',read:'🔊 Đọc to',open:'Mở bài',toc:'📑 Mục lục',similar:'Tương tự',queue:'＋ Hàng đợi',ask:'Hỏi Bio World',shuffle:'🔀 Trộn bài học',trending:'🔥 Xu hướng',playlists:'🎧 Playlist tuyển chọn',masters:'👤 Bậc thầy & Tác giả',science:'🔭 Khoa học & Ý nghĩa',mysteries:'🌀 Bí ẩn tồn tại',philosophy:'🧭 Triết học & Tiêu điểm',books:'📚 Thư viện sách',concepts:'💡 Khái niệm then chốt',tools:'🛠️ Công cụ & Hệ sinh thái',feeds:'📡 RSS (chỉ BioWorld)',results:'Kết quả tìm kiếm',now:'Chưa phát — chọn một bài học',loud:'Chuẩn hóa âm lượng ≈ −14 LUFS',speed:'Tốc độ'}}[LANG];
const $=s=>document.querySelector(s), esc=s=>String(s||'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const fold=s=>String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
let P=null,A=[],queue=[],cur=null,actx=null,gain=null,analyser=null;
const audio=$('#audio');
function cover(a){const map={'biology-2e':'biology-2e','anatomy-and-physiology-2e':'anatomy-physiology-2e','sapiens':'sapiens','homo-deus':'homo-deus','21-lessons-21st-century':'21-lessons'};
 const k=map[a.id]; if(k){const ext=k.includes('sapiens')||k.includes('homo')||k.includes('21-')?'-vi-1024.jpg':`-${LANG}.webp`;
 return `<div class="cover"><img loading="lazy" alt="" src="/assets/covers/${k}${ext}" onerror="this.parentNode.textContent='${a.icon||'📘'}'"></div>`}
 return `<div class="cover" style="background:linear-gradient(135deg,${a.color||'#14532d'},#0e7490)">${a.icon||'📘'}</div>`}
function card(a){const d=a[LANG];return `<article class="card">${cover(a)}<div class="meta">${esc(a.category_label?.[LANG]||a.type)} · ${esc(a.threshold_label?.[LANG]||'')}</div>
<h3>${esc(d.title)}</h3><p>${esc(d.summary||d.definition||'')}</p><div class="meta">${esc(d.author||'')}</div>
<div class="row"><button onclick="readAloud('${a.id}')">${T.read}</button><button onclick="showTOC('${a.id}')">${T.toc}</button>
<a class="btn" href="${a.url[LANG]}">${T.open}</a><button onclick="similar('${a.id}')">${T.similar}</button></div></article>`}
function trackCard(t){return `<article class="card"><div class="cover">🎧</div><div class="meta">${esc(t.threshold)} · ${t.lang.toUpperCase()}</div>
<h3>${esc(t.title)}</h3><p>${esc(t.desc)}</p><div class="row"><button onclick="playTrack('${t.id}')">${T.play}</button>
<button onclick="enqueue('${t.id}')">${T.queue}</button></div></article>`}
function shelf(id,title,items,fn=card){if(!items.length)return '';return `<section><h2>${title}</h2><div class="rail">${items.map(fn).join('')}</div></section>`}
function render(){const tr=P.tracks.filter(t=>t.lang===LANG);
 const pls=P.playlists.map(p=>`<article class="card"><div class="cover">🎧</div><h3>${esc(p.title[LANG])}</h3>
 <p>${p.chapters.length} ${LANG==='vi'?'chương':'chapters'}</p><div class="row"><button onclick="playPlaylist('${p.id}')">${T.play}</button></div></article>`).join('');
 const authors={};A.filter(a=>a.type==='book').forEach(a=>{const k=(a[LANG].author||'').split('·')[0].trim();(authors[k]=authors[k]||[]).push(a)});
 const masters=Object.entries(authors).sort((x,y)=>y[1].length-x[1].length).slice(0,12).map(([k,v])=>
  `<article class="card"><div class="cover">👤</div><h3>${esc(k)}</h3><p>${v.length} ${LANG==='vi'?'sách':'books'}</p>
   <div class="row"><button onclick="searchFor('${esc(k.split(' ')[0])}')">${T.open}</button></div></article>`).join('');
 $('#app').innerHTML=
  shelf('trend',T.trending,A.filter(a=>a.trending).slice(0,16))+
  `<section><h2>${T.playlists}</h2><div class="rail">${pls}</div></section>`+
  shelf('articles-audio','🎙️ '+(LANG==='vi'?'Âm thanh bài viết':'Article Audio')+' ('+tr.filter(t=>t.kind==='article').length+')',tr.filter(t=>t.kind==='article'),trackCard)+
  shelf('books-audio','📚 '+(LANG==='vi'?'Sách nói':'Audio Books')+' ('+tr.filter(t=>t.kind==='book').length+')',tr.filter(t=>t.kind==='book'),trackCard)+
  `<section><h2>🔒 ${LANG==='vi'?'Thư viện riêng':'Private Library'}</h2><div class="rail">
   <article class="card"><div class="cover">📕</div><h3>${LANG==='vi'?'Bộ ba Harari':'Harari Trilogy'}</h3>
   <p>Sapiens · Homo Deus · ${LANG==='vi'?'21 Bài Học':'21 Lessons'} — ${P.private?P.private.harari_chapters_rendered:0}/52 ${LANG==='vi'?'chương':'chapters'}</p>
   <div class="row"><a class="btn" href="${LANG==='vi'?'/vi/harari/':'/harari/'}">${T.open}</a></div></article>
   <article class="card"><div class="cover">🎓</div><h3>${LANG==='vi'?'Giáo trình mở đang chờ':'Open Textbooks Queued'}</h3>
   <p>${(P.queued_books||[]).length} — Astronomy · Chemistry · Physics · Biology · Sociology</p>
   <div class="row"><a class="btn" href="${LANG==='vi'?'/vi/books/':'/books/'}">${T.open}</a></div></article></div></section>`+
  shelf('lessons','🎧 '+(LANG==='vi'?'Bài học âm thanh':'Audio Lessons'),tr.filter(t=>!t.kind),trackCard)+
  `<section><h2>${T.masters}</h2><div class="rail">${masters}</div></section>`+
  shelf('sci',T.science,A.filter(a=>a.category==='science-tech').slice(0,16))+
  shelf('mys',T.mysteries,A.filter(a=>['universe','life'].includes(a.threshold)).slice(0,16))+
  shelf('phi',T.philosophy,A.filter(a=>['history-society','procon','arts-culture'].includes(a.category)).slice(0,16))+
  shelf('books',T.books,A.filter(a=>a.type==='book'))+
  shelf('con',T.concepts,A.filter(a=>a.type==='concept').slice(0,24))+
  `<section><h2>${T.tools}</h2><nav class="eco">${P.ecosystem.map(e=>`<a href="${LANG==='vi'?e.url_vi:e.url}">${esc(e[LANG])}</a>`).join('')}
   <a href="${LANG==='vi'?'/vi/category/videos/':'/category/videos/'}">▶ YouTube / Videos</a></nav></section>`+
  `<section><h2>${T.feeds}</h2><div class="feedlist">
   ${['audio-'+LANG,'audio-all','articles-'+LANG,'books-'+LANG,'concepts-'+LANG].map(f=>`<a href="/feeds/${f}.xml">/feeds/${f}.xml</a>`).join('')}
   <p class="hint">${LANG==='vi'?'Chỉ nội dung BioWorld/Lịch Sử Vĩ Đại — không audiophile, nhạc, CD hay karaoke.':'BioWorld/Big History content only — no audiophile, music, CD or karaoke.'}</p></div></section>`;
 const h=location.hash.match(/track=([\w-]+)/); if(h) playTrack(h[1],false);
 const saved=JSON.parse(localStorage.getItem('bw-player')||'null');
 if(saved&&saved.id&&!h){cur=P.tracks.find(t=>t.id===saved.id);if(cur){audio.src=cur.url;audio.currentTime=saved.t||0;$('#now').textContent=cur.title}}}
function searchFor(q){$('#q').value=q;doSearch()}
function doSearch(){const q=fold($('#q').value.trim());if(!q){render();return}
 const words=q.split(/\s+/);const hits=A.map(a=>{const hay=fold([a.en.title,a.vi.title,a.en.summary,a.vi.summary,(a.fields||[]).join(' ')].join(' '));
  return [words.reduce((s,w)=>s+(hay.includes(w)?1:0),0),a]}).filter(x=>x[0]).sort((x,y)=>y[0]-x[0]).map(x=>x[1]);
 $('#app').innerHTML=`<section><h2>${T.results} (${hits.length})</h2><div class="grid">${hits.slice(0,60).map(card).join('')}</div></section>`}
function similar(id){const a=A.find(x=>x.id===id);const hits=A.filter(x=>x.id!==id&&(x.threshold===a.threshold||x.category===a.category)).slice(0,24);
 $('#app').innerHTML=`<section><h2>${T.similar}: ${esc(a[LANG].title)}</h2><div class="grid">${hits.map(card).join('')}</div></section>`;scrollTo(0,0)}
function showTOC(id){const a=A.find(x=>x.id===id);const rel=A.filter(x=>x.id!==id&&x.threshold===a.threshold).slice(0,8);
 const chapters=P.tracks.filter(t=>t.lang===LANG);
 $('#toc').innerHTML=`<div class="box"><button onclick="document.getElementById('toc').classList.remove('open')">✕</button>
 <h2>${esc(a[LANG].title)}</h2><p>${esc(a[LANG].summary||'')}</p><h3>${T.toc}</h3><ol>
 ${chapters.map(t=>`<li><a href="#" onclick="playTrack('${t.id}');return false">${esc(t.title)}</a></li>`).join('')}</ol>
 <h3>${T.similar}</h3><ul>${rel.map(x=>`<li><a href="${x.url[LANG]}">${esc(x[LANG].title)}</a></li>`).join('')}</ul>
 <div class="row"><button onclick="readAloud('${a.id}')">${T.read}</button><a class="btn" href="${a.url[LANG]}">${T.open}</a></div></div>`;
 $('#toc').classList.add('open')}
function readAloud(id){const a=A.find(x=>x.id===id);speechSynthesis.cancel();
 const u=new SpeechSynthesisUtterance(a[LANG].title+'. '+(a[LANG].summary||a[LANG].definition||''));
 u.lang=LANG==='vi'?'vi-VN':'en-US';u.rate=parseFloat($('#speed').value);speechSynthesis.speak(u);
 $('#now').textContent='🔊 '+a[LANG].title}
function setupLoud(){if(actx||!$('#loud').checked)return;try{actx=new(window.AudioContext||window.webkitAudioContext)();
 const src=actx.createMediaElementSource(audio);gain=actx.createGain();analyser=actx.createAnalyser();
 src.connect(gain);gain.connect(analyser);analyser.connect(actx.destination);
 const buf=new Float32Array(analyser.fftSize);setInterval(()=>{if(!$('#loud').checked){if(gain)gain.gain.value=1;return}
  analyser.getFloatTimeDomainData(buf);let s=0;for(const v of buf)s+=v*v;const rms=Math.sqrt(s/buf.length);
  if(rms>0.001){const db=20*Math.log10(rms);const want=Math.min(4,Math.max(.35,Math.pow(10,(-14-db)/20)));
   gain.gain.setTargetAtTime(want,actx.currentTime,.8)}},1200)}catch(e){}}
function playTrack(id,autoplay=true){cur=P.tracks.find(t=>t.id===id);if(!cur)return;setupLoud();
 if(audio.src!==new URL(cur.url,location.href).href)audio.src=cur.url;
 audio.playbackRate=parseFloat($('#speed').value);$('#now').textContent='🎧 '+cur.title;
 if(autoplay)audio.play()}
function enqueue(id){queue.push(id);$('#now').textContent='＋ '+queue.length}
function playPlaylist(id){const p=P.playlists.find(x=>x.id===id);
 queue=p.chapters.map(c=>c+'-'+LANG);playTrack(queue.shift())}
audio.addEventListener('ended',()=>{if(queue.length)playTrack(queue.shift())});
audio.addEventListener('timeupdate',()=>{if(cur)localStorage.setItem('bw-player',JSON.stringify({id:cur.id,t:audio.currentTime}))});
$('#q').addEventListener('input',doSearch);
$('#shuffle').onclick=()=>{const tr=P.tracks.filter(t=>t.lang===LANG);queue=tr.map(t=>t.id).sort(()=>Math.random()-.5);playTrack(queue.shift())};
$('#ask').onclick=()=>{const q=prompt(T.ask);if(q){$('#q').value=q;doSearch()}};
$('#speed').onchange=e=>{audio.playbackRate=parseFloat(e.target.value)};
$('#loud').onchange=setupLoud;
Promise.all([fetch('/data/player.json').then(r=>r.json()),fetch('/data/articles.json').then(r=>r.json())])
 .then(([p,a])=>{P=p;A=a.articles;render()})
 .catch(e=>{$('#app').innerHTML='<p>⚠️ '+esc(e.message)+'</p>'});
