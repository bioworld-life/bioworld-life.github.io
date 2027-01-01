# BioWorld VI alias map + v2 packet design (plan #30)

Local/report only. No build/deploy until Henry review.
Basis plan #27: 1,030 URLs EN 515/VI 515, VI slugs mostly English,
knowledge/kienthuc section alias, books 91/lang, audio feeds
EN 1,120/VI 1,130 items.

## Title-source requirement (exact)
Sitemap has URLs only. Packet build requires per-URL title fetch:
GET each of 1,030 sitemap URLs, extract <title> (strip " — Bio World"),
<h1> fallback, lang from path (/vi/ = vi), cache with URL+sha256+date.
Failures/redirects logged, never guessed. Audio tracks are NOT in
sitemap: if tracks enter search, source is feeds/audio-en.xml (1,120)
+ feeds/audio-vi.xml (1,130) item title/guid/link; separate type=audio,
dedupe by guid. Books chapters likewise books-en 822/books-vi 832 feeds
only if Henry wants chapter-level search; default packet = sitemap pages.

## Packet schema (search-core v1.2 pattern)
bioworld-index-en-v2.json (515 rows), bioworld-index-vi-v2.json (515).
Row: title (display, diacritics kept), title_tokens, slug_tokens,
alias_tokens, section (articles/books/timeline/concepts/knowledge/
educators/category/journey/big-history/home/browse/graph/apps/app/harari;
VI kienthuc normalized to knowledge), category (11, when known),
journey (9 thresholds, when known), type (article/book/concept/
timeline/educator/category/journey/page; audio only if feeds added),
lang, url, host (bioworld-life.github.io), dedupe_key (folded title).
Facets only, never free-text: section/category/journey/type.
Weights title 3 / alias 2 / slug 1, token-AND any order, phrase +5,
diacritic +4, EN plural stemmer EN only, literal-first +2.

## VI alias map (query phrase -> expansion tokens; literal ranks first)
sinh hoc->biology; te bao->cell; tien hoa->evolution; di truyen->genetics dna;
sinh thai->ecology; giai phau->anatomy; sinh ly->physiology;
vat ly->physics; hoa hoc->chemistry; thien van->astronomy;
khi hau->climate; bien doi khi hau->climate change climate;
nao->brain neuroscience; suc khoe->health; ung thu->cancer;
thuc vat->plant botany; dong vat->animal; con nguoi->human;
lich su->history; lich su vi dai->big history; khoa hoc du lieu->data science;
tri tue nhan tao->artificial intelligence ai; hoc may->machine learning ai;
luong tu->quantum; dia chat->geology earth; dai duong->ocean;
vi sinh->microbiology bacteria; mien dich->immunology immune;
than kinh->neuroscience nervous; tam ly->psychology;
nong nghiep->agriculture; nang luong->energy; quang hop->photosynthesis;
ho hap->respiration breathing; phan loai->taxonomy classification;
hoa thach->fossil; khung long->dinosaur; vi khuan->bacteria;
nam->fungi; tao->algae; con trung->insect; chim->bird; ca->fish;
cay->tree plant; hoa->flower; dat->soil earth; nuoc->water;
trai dat->earth; mat troi->sun solar; mat trang->moon lunar;
sao->star stars; thien ha->galaxy; vu tru->universe cosmos;
nguyen tu->atom atomic; phan tu->molecule molecular;
nhiet dong luc->thermodynamics; quang hoc->optics; co hoc->mechanics;
giai tich->calculus; thong ke->statistics; kinh te->economics;
triet hoc->philosophy; dao duc->ethics; ngon ngu->language;
am nhac->music; nghe thuat->art; the thao->sports;
dinh duong->nutrition; tap luyen->exercise fitness; giac ngu->sleep;
cang thang->stress; tri nho->memory; hoc tap->learning;
giang day->teaching educators; giao vien->teacher educators;
tre em->children kids; nguoi moi->beginner beginners;
nang cao->advanced; sach giao khoa->textbook; sach->books book;
am thanh->audio; nghe->audio listen; thi nghiem->experiment lab;
kinh hien vi->microscope; kinh thien van->telescope;
huyet ap->blood pressure hypertension; nguoi cao tuoi->seniors elderly;
lop hoc->class classes; truc tuyen->online; linh hoat->flexibility;
suc manh->strength power; dau goi->knee knees; hong->hip hips;
vai->shoulder shoulders; lung->back; dau->pain head (homograph: literal
first, diacritic boost separates đau/đầu); mem->soft; thu gian->relax relaxation;
tu the->posture alignment; huong dan->guide introduction;
bai tap->exercises practice; luyen tap->practice training;
dong tac->movement; tam tri->mind mental; truong sinh->longevity;
co sinh hoc->biomechanics; dung tan->stance; day tay->push hands;
kinh mach->meridian; dan dien->dantian; khi cong->qigong;
thai cuc quyen->tai chi taichi; thien->meditation.
EN synonyms: qi gong->qigong; chi kung->qigong; taichi<->tai chi;
taoist<->daoist; machine learning->ai data science;
climate change->climate; beginner<->beginners; kids->children;
audio->podcast listening; textbook->books.

## Sample queries (slug-basis now -> expected with alias+title)
VI sinh hoc 5 -> biology 22 slug rows; te bao 0 -> cell;
vat ly 0 -> physics; hoa hoc 0 -> chemistry; nao 0 -> brain/neuroscience;
suc khoe 0 -> health; lich su 0 -> history/timeline;
vu tru 0 -> universe/journey; nguoi moi 0 -> beginner (content check);
huyet ap 0 -> 0 until content exists (P1 gap, alias ready).
EN qi gong 0 -> qigong; machine learning 0 -> ai/data science;
climate change 0 -> climate 5 slug rows; audio 0 -> feeds if added.
Exact post-build counts come from acceptance tests, not this design.

## Facet labels pure EN/VI
Sections: Articles/Bài viết, Books/Sách, Timeline/Dòng thời gian,
Concepts/Khái niệm, Knowledge/Kiến thức, Educators/Giáo viên,
Categories/Danh mục, Journey/Hành trình, Big History/Lịch sử lớn,
Browse/Duyệt, Graph/Đồ thị, Apps/Ứng dụng, Home/Trang chủ.
Categories: Biographies/Tiểu sử, Animals & Nature/Động vật và thiên nhiên,
History & Society/Lịch sử và xã hội, Science & Tech/Khoa học và công nghệ,
Geography & Travel/Địa lý và du lịch, Arts & Culture/Nghệ thuật và văn hóa,
Pro/Con/Ủng hộ và phản đối, Money/Tiền bạc, Games & Quizzes/Trò chơi và câu đố,
Videos/Video, AI Revolution/Cách mạng trí tuệ nhân tạo.
Journey: Universe/Vũ trụ, Stars & Elements/Sao và nguyên tố,
Earth & Solar System/Trái Đất và Hệ Mặt Trời, Life/Sự sống,
Humans/Con người, Agriculture & Civilization/Nông nghiệp và văn minh,
Modern Revolution/Cách mạng hiện đại, Future/Tương lai,
Computer Science / AI/Khoa học máy tính / Trí tuệ nhân tạo.
Types: Article/Bài viết, Book/Sách, Concept/Khái niệm, Audio/Âm thanh,
Video/Video, Page/Trang.

## Shelves
Journey 9 thresholds (8 cards each, canonical primary, pure EN/VI names)
+ Books/Sách, Articles/Bài viết, Concepts/Khái niệm.
Browse all: 515/lang deduped display. Empty query = shelves;
facet-only = filtered catalogue; query = search (plan #18 pattern).

## Gates
Henry review of this design -> title fetch approval (1,030 GETs) ->
build packets locally -> acceptance tests (counts 515/515, sample
queries above, dedupe, facet completeness) -> QA preview -> deploy
only with verifier PASS + Henry go-ahead. No step skipped.
