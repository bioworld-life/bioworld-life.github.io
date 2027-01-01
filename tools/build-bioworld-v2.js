// Plan #34 BioWorld v2 packet builder (local only)
const fs=require('fs'),crypto=require('crypto');
const core=require('./search-core.js');
const rows=JSON.parse(fs.readFileSync('bioworld/titles.json','utf8'));
// EN keyword -> VI folded alias tokens (index-time, from plan #30 map)
const ALIAS={biology:['sinh','hoc'],cell:['te','bao'],evolution:['tien','hoa'],genetics:['di','truyen'],ecology:['sinh','thai'],anatomy:['giai','phau'],physiology:['sinh','ly'],physics:['vat','ly'],chemistry:['hoa','hoc'],astronomy:['thien','van'],climate:['khi','hau'],brain:['nao'],neuroscience:['than','kinh','nao'],health:['suc','khoe'],cancer:['ung','thu'],plant:['thuc','vat'],animal:['dong','vat'],human:['con','nguoi'],history:['lich','su'],quantum:['luong','tu'],geology:['dia','chat'],ocean:['dai','duong'],microbiology:['vi','sinh'],immunology:['mien','dich'],psychology:['tam','ly'],agriculture:['nong','nghiep'],energy:['nang','luong'],photosynthesis:['quang','hop'],respiration:['ho','hap'],taxonomy:['phan','loai'],fossil:['hoa','thach'],dinosaur:['khung','long'],bacteria:['vi','khuan'],fungi:['nam'],algae:['tao'],insect:['con','trung'],bird:['chim'],fish:['ca'],tree:['cay'],flower:['hoa'],soil:['dat'],water:['nuoc'],earth:['trai','dat'],sun:['mat','troi'],moon:['mat','trang'],star:['sao'],galaxy:['thien','ha'],universe:['vu','tru'],atom:['nguyen','tu'],molecule:['phan','tu'],thermodynamics:['nhiet','dong','luc'],optics:['quang','hoc'],mechanics:['co','hoc'],calculus:['giai','tich'],statistics:['thong','ke'],economics:['kinh','te'],philosophy:['triet','hoc'],ethics:['dao','duc'],language:['ngon','ngu'],music:['am','nhac'],art:['nghe','thuat'],sports:['the','thao'],nutrition:['dinh','duong'],exercise:['tap','luyen'],sleep:['giac','ngu'],stress:['cang','thang'],memory:['tri','nho'],learning:['hoc','tap'],teaching:['giang','day'],teacher:['giao','vien'],children:['tre','em'],beginner:['nguoi','moi'],advanced:['nang','cao'],textbook:['sach','giao','khoa'],books:['sach'],book:['sach'],audio:['am','thanh','podcast'],experiment:['thi','nghiem'],microscope:['kinh','hien','vi'],telescope:['kinh','thien','van'],seniors:['nguoi','cao','tuoi'],online:['truc','tuyen'],flexibility:['linh','hoat'],strength:['suc','manh'],knee:['dau','goi'],hip:['hong'],shoulder:['vai'],back:['lung'],soft:['mem'],relax:['thu','gian'],posture:['tu','the'],guide:['huong','dan'],practice:['luyen','tap'],movement:['dong','tac'],mind:['tam','tri'],longevity:['truong','sinh'],biomechanics:['co','sinh','hoc'],meridian:['kinh','mach'],qigong:['khi','cong'],meditation:['thien'],dna:['di','truyen'],protein:['protein'],virus:['virus'],ai:['tri','tue','nhan','tao'],data:['du','lieu'],science:['khoa','hoc'],computer:['tin','hoc'],programming:['lap','trinh'],qigong:['qi','gong','khi','cong'],taichi:['tai','chi','thai','cuc','quyen'],daoist:['taoist'],taoist:['daoist'],climate:['bien','doi','khi','hau'],audio2:['podcast']};
function cleanTitle(t){return t.replace(/\s*[—-]\s*Bio World.*$/,'').replace(/\s*[—-]\s*Henry.*$/,'').trim()||t;}
function build(lang){
 const out=[];
 for(const r of rows){
  const u=new URL(r.url); const parts=u.pathname.split('/').filter(Boolean);
  const isVi=parts[0]==='vi'; if((lang==='vi')!==isVi) continue;
  const q=isVi?parts.slice(1):parts;
  let section=q[0]||'home'; if(section==='kienthuc')section='knowledge';
  const title=cleanTitle(r.title);
  const title_tokens=core.tokenize(title);
  const slug_tokens=core.slugTokens(r.url);
  const alias=new Set();
  for(const t of [...title_tokens,...slug_tokens]) if(ALIAS[t]) ALIAS[t].forEach(a=>alias.add(a));
  const type=section==='articles'?'article':section==='books'?'book':section==='concepts'?'concept':section==='timeline'?'timeline':section==='educators'?'educator':section==='category'?'category':section==='journey'?'journey':'page';
  out.push({title,title_tokens,slug_tokens,alias_tokens:[...alias].sort(),section,topic:section,type,lang,url:r.url,host:u.hostname,dedupe_key:core.fold(title).trim()});
 }
 out.sort((a,b)=>a.url<b.url?-1:1);
 return out;
}
for(const lang of ['en','vi']){
 const pkt=build(lang); const file=`bioworld/bioworld-index-${lang}-v2.json`;
 const s=JSON.stringify(pkt,null,1)+'\n'; fs.writeFileSync(file,s);
 console.log(file,pkt.length,Buffer.byteLength(s),crypto.createHash('sha256').update(s).digest('hex'));
}
