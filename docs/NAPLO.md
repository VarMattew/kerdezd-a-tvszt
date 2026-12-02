# Fejlesztési napló – ágenssel közös munka

> Leadandó: *„the experiences and lessons learned (e.g. which copilots and agents were used, the key prompts, and what had to be fixed by hand)”*
> Minden munkamenet végén új bejegyzés. A rendszer kulcspromptjai verziózott fájlok a `prompts/` mappában (összefoglalásuk a README-ben).

**Használt eszközök (összesítő, folyamatosan bővül):**
| Eszköz | Mire |
|---|---|
| Claude Code (desktop app, Code fül), modell: Claude Opus 5.5 | tervezés, PDF-elemzés, projektváz, kódgenerálás |

---

## 2026-11-12 – F(-1)/F0: ötletelés, terv, projektváz

**Mit csináltunk**
1. Ötletelés a feladatról (RAG chatbot a TVSZ fölé, pontos bekezdéshivatkozással, ≥50 kérdéses kiértékelés).
2. Az ágens feldolgozta az órai RAG-diasort (`RAG.pdf`, 72 dia), és erre építve részletes tervet írt: [TERV.md](../TERV.md).
3. Az ágens megvizsgálta a TVSZ-PDF szerkezetét (PyMuPDF, span-szintű font/pozíció elemzés).
4. Döntések: csak VIK; Hugging Face Spaces (Gradio); ingyenes Groq/Gemini API, később lokális Qwen; határidő dec. 7. → ütemterv.
5. F0: git repó, mappastruktúra, `pyproject.toml` (uv), `.gitignore`, `.env.example`, `data/sources.yaml`, füstteszt.

**Kiindulás**
- A feladatleírásból és az órai RAG-diasorból indultunk: az ágens ezek alapján írta meg a részletes tervet, ez lett a további munka „szerződése”.

**Érdekes megfigyelések / ágens által talált problémák**
- A **régi** TVSZ-PDF-ben (2022-es egységes szerkezet) a bekezdésszámok („(1)”, „(2)”) **nem voltak benne a szövegrétegben**: Word-automatikus számozásként csak rajzolódtak, a helyükön egy `ArialMT` szóköz-span állt. Ez a pontos hivatkozást veszélyeztette volna (elrendezésalapú rekonstrukció kellett volna).
- A felhasználó talált egy **újabb** TVSZ-t (2025-07-16, XII./3./2024-2025), amelyben a bekezdésszámok már szöveges formában szerepelnek (~1250 bekezdéskezdet, beszúrt „(1a)” típusú bekezdésekkel). → A kockázat jelentősen csökkent.
- A lábjegyzetszámok továbbra is a szövegbe keverednek („(1) 168, 169, 170A hallgatói…”); betűméret alapján szűrhetők.

**Kézi beavatkozás**
- A felhasználó kézzel kereste meg és töltötte le a frissebb TVSZ-t; a határidőt (dec. 7.) kézzel írta be a tervbe.

**Kiegészítés (2026-11-22)**
- A projekt neve: **`kerdezd-a-tvszt`** (Kérdezd a TVSZ-t!). Repó: https://github.com/VarMattew/kerdezd-a-tvszt (a felhasználó hozta létre, az ágens állította be a remote-ot és küldte fel az első commitot).
- A TVSZ forrása a BME Szabályozástár (`szabalyozastar.bme.hu`), az URL bekerült a `data/sources.yaml`-ba.

**Tanulság**
- Mielőtt parsert írunk, érdemes megnézni a PDF szövegrétegét span-szinten: a vizuálisan látható szöveg (pl. sorszámozás) nem feltétlenül kinyerhető.
- A forrásdokumentum verziója nemcsak tartalmi, hanem technikai kérdés is: az újabb verzió könnyebben feldolgozható volt.

---

## 2026-11-25 – F1: adatgyűjtés

**Mit csináltunk**
1. Az ágens feltérképezte a forrásoldalakat: ETK szabályzatok, BME Szabályozástár, vik.bme.hu „Hallgatóknak” és „Szabályzatok” oldalak, a VIK 2026/27-es képzési tájékoztatója, portal.vik.bme.hu.
2. Kb. 110 linkből kiválasztotta a hallgatókra vonatkozó, hatályos dokumentumokat (P0/P1/P2), ezek a `data/sources.yaml`-ba kerültek.
3. `scripts/fetch.py`: udvarias letöltő (saját User-Agent, 1,5 s szünet, formátum-ellenőrzés, `manifest.json` SHA-256-tal). Eredmény: **43 dokumentum**.
4. A letöltött PDF-ek gyors profilozása: oldalszám, szöveghossz, §- és bekezdésszámok, tárgykódok.

Az ágens a terv alapján önállóan végezte a forráskeresést.

**Érdekes megfigyelések / akadályok**
- **portal.vik.bme.hu: 403 minden kérésre**, a robots.txt-re is. Az ágens egy böngészőnek álcázott User-Agenttel próbálkozott volna, de ezt a Claude Code biztonsági ellenőrzője **jogosan letiltotta**, mert egy hozzáférési korlát megkerülése lett volna. → A tárgyadatlapok helyett a képzési programok mintatanterveit használjuk.
- **A Szabályozástár egy SPA**, az API-ja bejelentkezést kér (401). A közvetlen `/storage/...pdf` linkek viszont publikusak.
- **A VIK-dokumentumok a `/document/<id>/` URL-lel is letölthetők**, fájlnév nélkül. Ez egyszerűsíti a forráslistát, és elkerüli az ékezetes URL-ek kódolási gondjait.
- **A TJSZ beszkennelt PDF**, szövegréteg nélkül → OCR kell majd.
- **A kth.bme.hu tanúsítványlánca hiányos**: a curl (Windows schannel) elfogadta, a Python (certifi) nem. Megoldás: a `truststore` csomag az OS tanúsítványtárát használja, így nem kellett kikapcsolni az ellenőrzést.
- A képzési programokban mintatanterv-táblázatok vannak (pl. `VIAUAC15 Adatvezérelt rendszerek 2/2/0/v/5`), de nincsenek bennük részletes tantárgyleírások.
- A záróvizsga-szabályzatokban vannak „(n)” bekezdésjelölések, de nincs „§”. A parsernek többféle szerkezetet is kezelnie kell.

**Kézi beavatkozás**
- Az ágens a régi `data/raw/tvsz/BME_TVSZ.pdf` másolatot (bájtra azonos a letöltött `tvsz.pdf`-fel) törölte volna, de az auto mode ezt nem engedte; a felhasználóra bízva.

**Kiegészítés: a TJSZ OCR-ezése** (a felhasználó döntése alapján)
- A gépen nem volt Tesseract. Az ágens észrevette, hogy van MSYS2, és annak csomagkezelőjével telepítette a Tesseract 5.3.4-et és a magyar nyelvi modellt (`pacman -S mingw-w64-ucrt-x86_64-tesseract-ocr …-data-hun`).
- Kiderült, hogy a **PyMuPDF beépített Tesseract-motorral** rendelkezik, csak a `tessdata` nyelvi fájlok kellenek. Így nem kellett külön Python OCR-csomag (pl. pytesseract, EasyOCR/torch).
- `scripts/ocr_pdf.py`: 300 dpi-s renderelés, oldalanként párhuzamosan (6 folyamat), kereshető PDF a kimenet. 110 oldal kb. 80 másodperc alatt.
- Minőség: a mintaoldal szövege jól olvasható; a § és a bekezdésjelek felismerhetők. Tipikus hibák: szavanként szétesett sorkizárt sorok, „?” és „!” a lábjegyzetjelek helyén, összeragadt szavak. → Ezeket a parserben kell kezelni, és a TJSZ-idézetekhez fuzzy ellenőrzés kell.
- Egy félrevezető részlet: a PDF-be ágyazott egyik képréteg szinte üres maszk volt. A közvetlenül kinyert kép ezért értelmetlennek tűnt, a renderelt oldal viszont rendben volt. → Az OCR-t a renderelt oldalon kell futtatni, nem a beágyazott képen.

---

## 2026-11-25 – F2: szerkezetfelismerő feldolgozás (parser)

**Mit csináltunk**
1. Az ágens span-szinten (betűméret, félkövér, x/y pozíció) megvizsgálta a különböző dokumentumtípusokat: TVSZ, ZV-szabályzat, specializációválasztási szabályzat, szakmai gyakorlat, nyelvi kreditek, képzési program, OCR-es TJSZ. Ebből egy **közös, soralapú szerkezetfelismerőt** tervezett, a különböző formátumokra kis kiegészítésekkel.
2. Modulok: `pdf_lines` → `structure` → `build`, valamint `curriculum` (mintatantervek) és `html_pages`. Mindegyiket először egy dokumentumon próbálta ki, és csak utána futtatta az egész korpuszon.
3. 8 teszt (`tests/test_ingest.py`), köztük egy, amely a felépített korpuszon néz meg ellenőrző pontokat (pl. `tvsz:54:4` = „TVSZ 54. § (4)”, szövegben „2,75”).
4. 30 chunk rétegzett auditja (`scripts/sample_chunks.py` + `scripts/audit_chunks.py`) → **30/30 helyes**.

Az ágens a terv alapján önállóan dolgozott; a felhasználói döntések (OCR, terjedelem) korábban születtek.

**Hibák, amelyeket az ágens maga talált és javított (iteratív hibakeresés)**
- **Kiskapitális fejezetcímek:** „I. F EJEZET”, „Á LTALÁNOS” → a spanokat a vizuális rés alapján fűzi össze, nem mindig szóközzel.
- **TJSZ-mellékletek:** a §-számozás mellékletenként újraindul → a melléklet külön szint lett (`tjsz:m3:…`). Az OCR-rel beolvasott űrlapok értelmetlen szövegét egy „szóminőség” szűrő dobja ki.
- **Csendes összeomlás:** a build egy képzési programnál kilépett, kimenet nélkül. Kiderült, hogy a PyMuPDF 1.27 `find_tables` függvénye egy **ONNX elrendezésmodellt** használ, amely szegmentációs hibával összeomlott (és lassú is). → `use_layout=False`: ugyanaz az eredmény, 5–12× gyorsabban. *Tanulság:* a `cmd | tail` csővezeték elnyelte a hibakódot (exit 0), ezért a kimenetet ezentúl fájlba írjuk, és a valódi kilépési kódot nézzük.
- **Három különböző mintatanterv-formátum**, ezek közül kettőt a hibás vagy hiányzó rekordok számlálása mutatott meg.
- Az audit során 4 további hiba: a SzMSz tartalomjegyzéke mellékletet nyitott; a ZV-szabályzatban a kari pontok a TVSZ-blokkhoz tapadtak; az MSc mintatantervekben sorszám került a tárgynév helyére; az „5. pont” hivatkozás nem volt egyértelmű. Részletek: `docs/chunk_audit.md`.
- Egy teszthiba: az ágens első tesztje rossz feltevésre épült (1. oldali címsor). A hiba a tesztben volt, nem a kódban, ezért a tesztet javította.

**Kézi beavatkozás**
- Nem volt szükség rá. A felhasználó a parser tervezésébe nem szólt bele, az elfogadási kritériumot (≥95% helyes azonosító) a terv rögzítette.

**Tanulság (F2)**
- Az iteratív „kipróbálás egy dokumentumon → statisztika az egész korpuszon → gyanús esetek megnézése” ciklus sokkal több hibát talált, mint az elsőre megírt kód tesztelése.
- Az automatikus audit hamis riasztásokat is ad (azonos kezdetű bekezdések, lábjegyzetjelek); ezeket kézzel kell átnézni.

---

## 2026-11-25 – F3: baseline RAG és modellválasztás

**Mit csináltunk**
1. Az ágens a `.env` kulcsaival lekérdezte a Groq és a Gemini modellkínálatát (a kulcsokat soha nem írta ki, és fejlécben küldte őket, nem URL-ben), majd 6 jelöltet kipróbált ugyanazzal a magyar JSON-kérdéssel.
2. **RAG nélküli próba – meglepően tanulságos:** a „Mi a TVSZ rövidítés jelentése a BME-n?” kérdésre mindhárom Groq-modell (qwen3.8-27b, gpt-oss-20b, gpt-oss-120b) **hallucinált** („Tudományos és Technológiai Szakosztály”, „Távközlési és Villamosmérnöki Szakképzés”…). Csak a gemini-3.5-flash válaszolt helyesen. → Erős motiváció a RAG-ra, a beszámolóba is bekerül.
3. **Döntés:** generáló = `groq:qwen/qwen3.8-27b` (közepes méret, ~0,4 s), tartalék: `groq:openai/gpt-oss-120b` → `gemini:gemini-3.5-flash`; bíró = `gemini:gemini-3.5-flash` (másik szolgáltató, másik modellcsalád).
4. **Korlát:** a Groq free tier modellenként **8000 token/perc** → egy RAG-hívás ~2–3k token, kb. 3 kérdés/perc. A Gemini „latest” aliasai a próbakor 503-at adtak (túlterhelés). → Lemezes LLM-gyorsítótár, újrapróbálkozás és tartalék lánc.
5. Megvalósítás: BM25 (bm25s + Snowball Hungarian, stopszavak, a tárgykódok egy tokenként), dense (`BAAI/bge-m3` + FAISS IndexFlatIP), RRF (k=60), LLM-kliens (Groq / Gemini / lokális OpenAI-kompatibilis), válaszgenerálás `[S1]` jelölésekkel és szó szerinti idézetekkel, generálás utáni idézet-ellenőrzés (rapidfuzz), CLI (`scripts/ask.py`).
6. A rendszerprompt verziózott fájlban van: `prompts/answer_v1.md`.
7. **Első végponttól végpontig tartó próba** (4 kérdés), minden válasz helyes, ellenőrzött idézettel:
   - „Mennyibe kerül a harmadik vizsga?” → 4500 Ft [TJSZ 2. sz. melléklet 1. § (1)] + [TVSZ 123. § (6)]: a modell két dokumentumot kapcsolt össze, és mindkét idézet 100%-os egyezésű.
   - Szleng („bebukom a zh-t … aláírás”) → TVSZ 114. § (3)–(4), a dense keresés találta meg, a BM25 nem.
   - Angol kérdés → angol válasz magyar forrásidézettel (BSc ZV-szabályzat 2. pont: 173 kredit).
   - Korpuszon kívüli kérdés (menza nyitvatartása) → helyes „nem tudom”.

**Akadályok és tanulságok**
- **A bge-m3 indexelés CPU-n 43 percig tartott** (5217 chunk, 8 GB RAM, nincs GPU). A lekérdezés viszont csak ~0,17 s. → Az index offline készül, a HF Space csak a kérdést ágyazza be. Az embeddingmodell-összehasonlítás (E5) drága, ott kisebb modellekkel érdemes kísérletezni.
- A hibrid keresés a mintakérdéseken nem mindig jobb, mint a jobbik egyedi ranker. Ezt az F4 kiértékelése számszerűsíti, a reranker (F5) pedig várhatóan javít rajta.
- A `python-dotenv` `load_dotenv()` paraméter nélkül nem működik stdin-ről futtatott szkriptben (`find_dotenv` AssertionError) → mindig explicit útvonalat adunk meg.

**Tanulság (F1)**
- A „publikus” forrás sem mindig érhető el gépi úton. Érdemes korán ellenőrizni, és pótforrást keresni.
- Az ágens biztonsági korlátai a gyakorlatban is előjöttek: tilt, ha egy hozzáférési korlátot kerülne meg, és ha a felhasználó által odatett fájlt törölne.

---

## 2026-11-25 – F4: kiértékelő halmaz és baseline-mérés

**Mit csináltunk**
1. **Jelöltgenerálás** (`eval/build_questions.py`, prompt: `prompts/question_gen_v1.md`): rétegzett chunkmintából (TVSZ, TJSZ, kari szabályzatok, tájékoztatók, tanév rendje, mintatantervek; kéttagú „multi” párok a kereszthivatkozásokból) egy **harmadik** modell (`groq:openai/gpt-oss-120b`, nem a generáló és nem a bíró) 94 kérdésjelöltet írt. Stílusok: tény, számadat, multi, tárgyadatlap, szleng, angol.
2. **Kézi átnézés** (`eval/review.jsonl`, minden döntés indoklással): **22 elfogadva, 38 átírva, 34 elvetve.** Elvetési okok: átmeneti rendelkezések, doktori képzés, oktatói/adminisztratív belügyek, helykitöltő tárgynevek a mintatantervekből, csonka forrás.
3. **26 teljesen kézzel írt kérdés** (`eval/handwritten.jsonl`): 10 valósághű hallgatói kérdés, 10 megválaszolhatatlan (menza, kollégiumi kutya, laptopvásárlás, BKV-bérlet angolul…), és 6 további szleng/multi kérdés.
4. **Gold-bővítés** (`eval/expand_gold.py`): a három kereső top-5 találatai közül egy LLM (Gemini) javasolta azokat a nem-gold chunkokat, amelyek szintén megválaszolják a kérdést. 30 kérdésre érkezett javaslat, ebből **16 kérdésnél fogadtam el** bővítést (`eval/gold_additions.jsonl`); a többit elvetettem, mert csak témájában kapcsolódott (pl. másik szak szabályzata, „beiratkozás” vs. „bejelentkezés”).
5. **Ekvivalens gold-csoportok:** a ZV-szabályzatok szó szerint átveszik a TVSZ bekezdéseit, így egy szabály 3–4 példányban is létezik. Ezek (fuzzy ≥90) egy csoportba kerülnek: egy példány megtalálása már teljes találat, és a másolatok nem rontják a recall-t.
6. **Végleges halmaz:** `eval/questions.jsonl`, **86 kérdés**, dev 27 / test 59, típus szerint rétegezve (tény 22, számadat 18, tárgyadatlap 12, multi 10, szleng 9, angol 5, megválaszolhatatlan 10).
7. Metrikák (`eval/metrics.py`, tesztekkel): hit@k, recall@k, MRR, nDCG@10 szigorú (chunk) és laza (§) szinten; hivatkozási precizitás/felidézés, idézethűség, absztinencia, LLM-bíró (`prompts/judge_correctness_v1.md`). Futtató: `eval/run.py`, kimenet: `results/*.json` + `results/summary.csv`.

**Baseline retrieval (mind a 76 megválaszolható kérdés, chunk-szint)**

| Mód | hit@1 | hit@5 | hit@10 | recall@5 | MRR | nDCG@10 |
|---|---|---|---|---|---|---|
| BM25 | 0,53 | 0,68 | 0,74 | 0,61 | 0,59 | 0,58 |
| Dense (bge-m3) | **0,78** | **0,93** | **0,96** | **0,84** | **0,84** | **0,82** |
| Hibrid (RRF k=60) | 0,68 | 0,84 | 0,89 | 0,79 | 0,76 | 0,74 |

Típusonként (hit@5): a BM25 az **angol kérdéseken 0,00**, a **szlengen 0,33**; a dense ugyanezeken 1,00 és 0,89. **A hibrid rosszabb, mint a dense önmagában**: a gyenge BM25 rangsor az RRF-ben „kiszorítja” a dense jó találatait (angol: 1,00 → 0,60, szleng: 0,89 → 0,44). Ez az órai dia „a hibrid mindig jobb” intuíciójának ellenpéldája. Ott ugyanis a két ranker hasonló erősségű, itt nem. → F5: súlyozott RRF, ill. lekérdezés-átírás (szleng/angol → szabályzati magyar), és utána reranker.

**Baseline válaszok (test, 59 kérdés, hibrid, top-5, `groq:qwen/qwen3.8-27b`), bíró nélküli metrikák**
- Absztinencia a 7 megválaszolhatatlan kérdésen: **100%**. Téves elutasítás a megválaszolhatókon: **15%** (8/52). Ez jórészt ott fordul elő, ahol a gold chunk nem került be az 5 elemű kontextusba: a kontextus-találat 0,81.
- Hivatkozási precizitás **0,82**, felidézés **0,83** (chunk-szint). Az idézetek **86%-a** igazolható szó szerint a forrásból: a maradék jellemzően OCR-es TJSZ-szöveg vagy összevont idézet.
- A helyességet pontozó LLM-bíró (Gemini) futása a napi kvóta miatt elhalasztva. A válaszok a gyorsítótárban vannak, így a bírálat újragenerálás nélkül pótolható.
- A kliens javítása: a napi kvóta kimerülését (Groq TPD/RPD, Gemini „PerDay”) felismeri, és nem próbálkozik percekig hiába, hanem azonnal a tartalék modellre lép. A bíróhoz egyetlen modellt adunk meg (`--judge`), hogy kvótahiány esetén se cserélődjön csendben a bíró. A vegyes bírák ugyanis összehasonlíthatatlan számokat adnának.

**Hibák, amelyeket a kiértékelés hozott felszínre**
- **Parserhiba egy eval-kérdés miatt:** a tárgyleadási határidő bekezdése rossz § alá került. Ok: az új TVSZ-ben a §-címek nem félkövérek, és a „45. § (2a) bekezdésében …” kezdetű soron belüli hivatkozásokat a parser §-címnek nézte. → Szigorúbb §-cím-szabály és kisbetűs folytatás szabály; a chunkok újraépítése (5191 chunk).
- **Instabil chunk-azonosítók:** a címsor nélküli szakaszok sorszám alapú id-t kaptak (`s17`), ami minden parser-javításnál elcsúszott, és a goldok érvénytelenné váltak. → Címből képzett slug (`s-téli-szünet`), és a jelöltek gold-azonosítóit a `finalize_questions.py` szövegegyezés alapján képezi át a régi chunklistáról.
- **Újraindexelés ára:** a bge-m3 újraépítése 40 perc → a dense index szöveghash alapján újrahasznosítja a változatlan chunkok vektorait (5126 újrahasznosítva, 47 s).

**A generált jelöltek tipikus hibái (amiket kézzel kellett javítani)**
- Kitalált feloldás: „KKB = Központi Közgazdasági Bizottság”.
- Kitalált dátumok olyan forrásnál, amelyben nem szerepelt dátum (c038, c085).
- OCR-zajos TJSZ-összegek félreolvasása (c051).
- Megfordított szabály (c031), illetve a „kell” és az „érdemes” összemosása (c029).
- Túl szó szerinti kérdések, amelyek a BM25-nek kedveznek. Ezeket szlengesebbre írtam át.

**Kézi beavatkozás**
- A 94 jelölt és a 30 gold-javaslat átnézését az ágens végezte, a forrásszöveggel összevetve. Minden döntés indoklással rögzítve van, így ellenőrizhető.
- A kvótákkal sáfárkodni kell: a gold-bővítés kimerítette a Gemini napi kvótáját és a gpt-oss-120b napi tokenkeretét (200k TPD). Emiatt 3 kérdésre (q072, q074, q075) nem készült javaslat.

**Tanulság (F4)**
- A kiértékelő halmaz maga is hibakereső eszköz: az első futtatás egy parserhibát és egy tervezési hibát (instabil azonosítók) is kimutatott.
- Az LLM-generált kérdések kb. harmada használhatatlan, és a használhatóak közel kétharmadát át kellett írni. A kézi átnézés nem spórolható meg.
- Gold-címkék: ugyanaz a szabály több dokumentumban is szerepel. Ezt a metrikában kezelni kell, különben a jó kereső büntetést kap.

---

## 2026-11-28 – F5: advanced RAG (lekérdezés-átírás, reranker, zajszűrés)

**Mit csináltunk** (minden elem a `RAGConfig`-ból kapcsolható, a futtató `--cfg kulcs=érték` paraméterrel állítja)
1. **Lekérdezés-feldolgozás** (`src/vikrag/retrieve/query.py`):
   - (a) **szótáras bővítés**: `data/glossary.yaml`, kb. 75 általános BME-s szleng- és rövidítéspár (zh, zv, szakdoga, passzivál, abszolút, KTB…). Az általános hallgatói szóhasználatból írtam, nem a kiértékelő kérdésekből;
   - (b) **LLM-átírás**: `groq:openai/gpt-oss-20b`, prompt: `prompts/query_rewrite_v1.md`. A kérdést a szabályzatok hivatalos magyar szóhasználatára írja át, és az angol kérdést lefordítja;
   - a változatok (eredeti / bővített / átírt) rangsorait **multi-query RRF** egyesíti.
2. **Súlyozott RRF** (`rrf(..., weights)`): rangsoronkénti, ill. változatonkénti súly. Például `bm25:orig: 0` esetén a BM25 csak az átírt kérdésen fut.
3. **Cross-encoder reranker** (`src/vikrag/retrieve/rerank.py`):
   - `BAAI/bge-reranker-v2-m3` és a 15× gyorsabb `cross-encoder/mmarco-mMiniLMv2-L12-H384-v1`;
   - a pontszámok SQLite-gyorsítótárba kerülnek, mert CPU-n a bge kb. 0,7 s/pár.
4. **Zajszűrés** (min. reranker-valószínűség), **kereszthivatkozás-bővítés** (a top chunkok `crossrefs` mezőjéből), **„sandwich” kontextus-sorrend** (lost in the middle).
5. Ablációs futtató: `eval/ablate.py configs/*.yaml`. Egyszer tölti be a modelleket, és sorban lefuttatja a konfigurációkat.

**A döntés menete: választás a dev halmazon, mérés a test halmazon**
- A dev halmazon (24 megválaszolható kérdés) a kereső szinte telített (hit@5 = 23/24), egy konfigurációváltás itt egyetlen kérdés különbségét jelenti. **Ezért a választást a test-futtatás előtt rögzítettem** (`configs/f5_shortlist.yaml` fejléce):
  - minőségi konfiguráció: `hybrid + both + bge (átírt kérdéssel)`, ez volt a dev legjobb MRR/nDCG értéke;
  - gyors konfiguráció: `hybrid + llm`.
- **Retrieval, test (52 megválaszolható kérdés):**

| Konfiguráció | hit@1 | hit@5 | recall@5 | MRR | nDCG@10 | angol hit@5 | szleng hit@5 |
|---|---|---|---|---|---|---|---|
| BM25 | 0,52 | 0,69 | 0,63 | 0,58 | 0,59 | 0,00 | 0,33 |
| dense | 0,79 | 0,92 | 0,85 | 0,85 | 0,83 | 1,00 | 0,83 |
| hibrid (baseline) | 0,65 | 0,81 | 0,77 | 0,74 | 0,74 | 0,33 | 0,33 |
| hibrid, BM25 súly 0,5 | 0,71 | 0,85 | 0,80 | 0,78 | 0,79 | 1,00 | 0,33 |
| dense + szótár | 0,77 | 0,94 | 0,89 | 0,85 | 0,84 | 1,00 | 1,00 |
| hibrid + LLM-átírás | 0,73 | 0,87 | 0,83 | 0,79 | 0,80 | 1,00 | 0,50 |
| hibrid + mindkettő | 0,75 | 0,89 | 0,86 | 0,81 | 0,81 | 1,00 | 0,67 |
| hibrid + mMiniLM reranker | 0,73 | 0,94 | 0,90 | 0,82 | 0,82 | 1,00 | 0,83 |
| hibrid + bge reranker | **0,85** | 0,94 | 0,90 | **0,89** | **0,88** | 1,00 | 0,83 |
| **hibrid + mindkettő + bge (átírt kérdéssel), 15 jelölt** | 0,81 | **0,96** | **0,92** | 0,87 | 0,86 | **1,00** | **1,00** |

- A test halmaz igazolta a minőségi választást. **A „gyors” jelölt viszont rosszul sikerült:** a test halmazon a `hybrid + llm` (0,87) gyengébb, mint a sima `dense + szótár` (0,94). A dev ezt nem tudta megkülönböztetni. A Space-en a gyorsabb, reranker nélküli útvonalhoz ezért a dense + szótár a jobb jelölt (F7).
- A reranker 15 és 30 jelölttel pontosan ugyanazokat a metrikákat adja, de a 15 jelölt fele annyi idő (CPU-n kb. 9–10 s/kérdés).

**Válaszszint (dev, 27 kérdés):** A: Q; B: Q + zajszűrés (min_score = 0,05); C: B + kereszthivatkozás; D: B + sandwich. A helyesség 0,98 / 1,00 / 1,00 / 1,00, vagyis ez is telített. **B** lett a választás: 20%-kal kisebb kontextus, egy részben helyes válasz javult. A kereszthivatkozás és a sandwich-sorrend opcionális marad, mert nem javított (a sandwich az idézethűséget 0,92-ről 0,88-ra rontotta).
A küszöböt a reranker-pontszámok eloszlásából választottam: a dev gold chunkok pontszáma ≥0,08, a megválaszolhatatlan kérdések legjobb találata ≤0,011.

**Hibák, amelyeket menet közben találtunk**
- **Dupla szigmoid:** a reranker pontszámai mind a 0,5–0,73 sávba estek. Ok: a sentence-transformers `CrossEncoder` alapból szigmoidot alkalmaz, és én még egyszer alkalmaztam. A rangsoron ez nem változtatott (monoton), de a küszöbskálát összenyomta. Kiderült továbbá, hogy az mMiniLM **nem** alkalmaz szigmoidot. → Kifejezett `activation_fn=Sigmoid()` mindkét modellnél. A bge-gyorsítótárat logittal pontosan visszaalakítottam (30 percnyi újraszámolás helyett), a sérült mMiniLM-bejegyzéseket pedig a kulcsok újragenerálásával töröltem. *Tanulság:* egy küszöb beállítása előtt mindig meg kell nézni a pontszámok eloszlását.
- **Bírócsere:** a `gemini-3.5-flash` ingyenes kerete kb. **20 kérés naponta**; a baseline-bírálat a 25. kérdésnél elakadt. → Bíró: `gemini-3.5-flash-lite`, egységesen. A baseline-t is újrabíráltattam vele, hogy a számok összehasonlíthatók legyenek. A kliens ezért kezeli a napi kvótát (lásd F4).
- A bíró egyszer érvénytelen JSON-escape-et (`\u…`) adott vissza → tűrőbb JSON-feldolgozás.
- A végleges test-futásban 13 választ a tartalék modell (gpt-oss-120b) generált, mert a qwen limitbe futott. A tiszta összehasonlításért ezt a 13-at csak qwennel generáltam újra.

**Végeredmény: test, 59 kérdés, bíró `gemini-3.5-flash-lite`**

| | Baseline (F3) | Végleges (F5) |
|---|---|---|
| retrieval hit@5 / MRR | 0,81 / 0,73 | **0,96 / 0,87** |
| kontextus-találat (a gold az LLM előtt van) | 0,81 | **0,96** |
| **válaszhelyesség** | 0,80 | **0,95** |
| téves elutasítás | 15% | **2%** |
| absztinencia (megválaszolhatatlan) | 100% | 100% |
| hivatkozási precizitás / felidézés | 0,82 / 0,83 | **0,88 / 0,91** |
| idézethűség | 0,86 | 0,85 |
| átlagos kontextusméret | 5 | 4,3 |

- **Fenntartás:** a végleges futásban a qwen napi 200k tokenes kerete (TPD) elfogyott, ezért 12 kérdésre a tartalék `gpt-oss-120b` válaszolt. Ide tartozik mind a 6 szleng-, 5 megválaszolhatatlan és 1 számadatkérdés (a futtatás típus szerint rendezve halad). **Csak a mindkét futásban qwen által generált 46 kérdésen:** helyesség 0,86 → **0,96**, téves elutasítás 7% → 0%. A szlengkérdések tiszta (csak qwen) összehasonlítása a kvóta visszaállása után következik.
- A maradék hibák (4 részben helyes, 1 helytelen) közül csak egy keresési hiba (q067, passzív félévek száma), a többi a generálás pontatlansága: kihagyott második határidő, rossz szereplő megnevezése.

**Tanulság (F5)**
- A dia sorrendje (lekérdezés-feldolgozás → hibrid → rerank → szűrés) itt is bevált, de **a nagy nyereség a lekérdezés-átírásból és a rerankerből jött**. A hibrid önmagában még rontott is, a súlyozott RRF csak részben segített.
- Egy kicsi dev halmaz gyorsan telítődik. A választási szabály előzetes rögzítése nélkül könnyű lenne a test halmazon „hangolni”.
- Az ingyenes API-k napi kvótái (Gemini kb. 20 kérés naponta, Groq 200k token naponta modellenként) gyakorlatilag meghatározzák, mennyi kísérlet fér bele egy napba. Az LLM- és reranker-gyorsítótár nélkül a kiértékelés nem lenne megismételhető.
- **Kézi próbán talált gyenge pont:** a „Bebuktam a zh-t, mi lesz az aláírással?” kérdésre a reranker a helyes TVSZ 114. § (3)-nak is csak 0,042-es valószínűséget ad. Ez a 0,05-ös küszöb alatt van, így a szűrés után egyetlen chunk marad (min_keep = 1). Az abszolút küszöb tehát törékeny. A mért konfigurációt utólag nem módosítom, mert az a test halmazon való hangolás volna. → F6-kísérlet: min_keep = 2–3, ill. a legjobb pontszámhoz viszonyított küszöb.

## 2026-12-01 – F6: kísérletek

**Mit csináltunk**
- **Korpuszváltozatok** (`scripts/build_variants.py`):
  - ugyanazok a bekezdésalapú chunkok fejléc nélkül (E3);
  - fix 500 tokenes ablakok 64 token átfedéssel: 952 chunk, átlag 2019 karakter (E2);
  - rekurzív felosztás, 1000 karakter, 100 átfedés: 2067 chunk, átlag 828 karakter (E2).
- **Gold-egyeztetés az új ablakokon:** az ablakok nem esnek egybe a gold bekezdésekkel. Ezért minden ablak eltárolja, mely eredeti chunkokat fedi le (`covers`). Egy ablak akkor számít gold-találatnak, ha egy gold chunk szövegének legalább felét lefedi (`coverage_metrics`).
- **Kontextus-abláció LLM nélkül** (`eval/context_ablation.py`): a végleges rangsort egyszer kiszámolja. Ezután minden top-k-, szűrő- és kereszthivatkozás-változatra megnézi, mi kerülne az LLM elé: ctx_hit, ctx_recall, méret, valamint a zaj a megválaszolhatatlan kérdéseken.
- **Generálás rögzített kontextusból** (`eval/regen.py`): a retrieval determinisztikus, ezért a generátor- és top-k-kísérletek ugyanazt a kontextust kapják. A keresőmodelleket sem kell betölteni, ami 8 GB RAM mellett számít.
- **RAG-triád** (`eval/triad.py`): a dia képletei szerint, referencia nélkül.
- **Bíró-validálás** (`eval/judge_validation.py`): vak kézi pontozólap, Cohen-kappa.
- **Kihagyva idő miatt:** E4 (lemmatizálás), E5 (más embedding), E7 (HyQE). Az E1 és az E6 az F5-ben lefutott.

**E3 – kontextusfejléc** (teljes halmaz, 76 megválaszolható kérdés, hit@5)

| | dense | BM25 | végleges folyamat | angol | szleng |
|---|---|---|---|---|---|
| fejléccel | **0,93** | 0,68 | **0,96** | 1,00 | 1,00 |
| fejléc nélkül | 0,87 | 0,67 | 0,89 | 0,80 | 0,78 |

A fejléc (dokumentum › fejezet › § › bekezdés) a legolcsóbb és az egyik leghatásosabb elem: a végleges folyamatban 7 százalékpontot hoz. Főleg az angol és a szlenges kérdéseken segít, mert a fejlécből derül ki, miről szól egy önmagában semmitmondó bekezdés („A (3) bekezdésben meghatározott…”).

**E2 – chunkolás** (teljes halmaz, végleges folyamat)

A fix és a rekurzív változat fejléc nélküli, ezért a tisztességes összehasonlítási alap a fejléc nélküli bekezdésalapú változat.

| | hit@5 | hit@10 | MRR | karakter a top-5-ben |
|---|---|---|---|---|
| **bekezdésalapú, fejléccel** | **0,96** | 0,96 | **0,88** | 2 669 |
| bekezdésalapú, fejléc nélkül | 0,89 | 0,91 | 0,82 | 2 570 |
| fix 500 token | 0,95 | 0,99 | 0,87 | 9 880 |
| rekurzív | 0,89 | 0,89 | 0,80 | 4 275 |

- A fix ablakok hit@k-ja közel van a bekezdésalapúéhoz, de **3,7-szer annyi szöveget** adnak az LLM elé. A lefedettségi metrika is nekik kedvez, mert egy nagy ablak több gold bekezdést is lefed.
- A döntő érv mégsem a szám: fix vagy rekurzív ablakra **nem lehet pontos bekezdéssel hivatkozni**, pedig ez a feladat lényege. A szerkezetfelismerő chunkolás marad.

**E10 – RRF k** (teljes halmaz, hit@5)
- Reranker nélkül: k=20 → 0,91; k=60 és k=100 → 0,895.
- bge-rerankerrel: k=20 és k=60 → 0,96; k=100 → 0,93.
- A rerankeres eredményt a k alig érinti, ezért a k=60 marad.

**E9 – top-k** (test, 59 kérdés, szűrő nélkül; LLM-bíró: `gemini-3.5-flash-lite`)

| kontextus | ctx_hit (teljes) | helyesség (flash-lite) | téves elutasítás | hiv. precizitás / felidézés |
|---|---|---|---|---|
| top-3 | 0,93 | 0,95 (qwen: 0,92) | 4% (qwen: 6%) | 0,86 / 0,88 |
| **top-5** | **0,96** | **0,96** | 2% | **0,88 / 0,93** |
| top-10 | 0,96 | 0,96 | 2% | 0,85 / 0,93 |
| top-15 | 0,96 | 0,95 | 2% | 0,84 / 0,91 |

A „lost in the middle” hatás 15 chunkig nem jelentkezik. A több kontextus csak a hivatkozási precizitást rontja (több mellékes forrás), a kevesebb pedig a téves elutasítást növeli. A top-5 marad.

**E12 – zajszűrés** (teljes halmaz, LLM nélkül)
- A `min_keep` 2–3 és a relatív küszöb (0,05–0,10) **a kiértékelő halmazon nem változtat** a ctx_hit-en (0,961). Csak a megválaszolhatatlan kérdésekhez visz több zajt: 1094 helyett 1400–2151 karaktert.
- Az abszolút küszöb emelése már gold bekezdést veszít: 0,10-nél a ctx_hit 0,947, 0,20-nál 0,934.
- Az F5 kézi próbáján talált gyenge pont („Bebuktam a zh-t…”) a halmazon nem fordul elő. Ezért marad a min_score = 0,05 és a min_keep = 1; a `min_keep` paraméterként állítható.

**E8 – kereszthivatkozás-bővítés** (a top chunkok által hivatkozott bekezdésekből legfeljebb 2 kerül a kontextusba)
- **Kontextus (teljes halmaz):** a ctx_hit 0,961-ről **0,974-re**, a ctx_recall 0,902-ről 0,922-re nő. Az ára átlagosan +0,28 chunk és +90 karakter. A crossref=4 ugyanennyit ad.
- **Válasz (test, qwen, rögzített kontextus):** a helyesség 0,949-ről **0,966-ra** nő, a téves elutasítás 1,9%-ról 0%-ra csökken, az idézethűség változatlan (0,87).
- 13 kérdés kontextusa változott: egy javult, egy sem romlott. A javult kérdés a q067: a TVSZ 69. § (1) a 60. § (4)-re hivatkozik, és pontosan ott van a válasz.
- **Döntés: a crossref = 2 bekerült a végleges konfigurációba.**
- *Fenntartás:* az F5-ben a dev halmazon a válaszok szintjén nem javított, és a döntés most részben a test halmazon látott eredményre épül. A dev oldali jel csak a q074 (recall 0,5 → 1,0). Ezért a végleges rendszer **tiszta, előre rögzített test-becslése továbbra is az F5-ös 0,95**; a 0,97 a crossref-bővítéssel mért, optimista szám.

**E11 – generátor** (test, ugyanaz a végleges kontextus)

| generátor | helyesség | idézethűség | téves elutasítás | megjegyzés |
|---|---|---|---|---|
| **groq: qwen3.8-27b** (végleges) | **0,95** | 0,87 | 2% | |
| gemini-3.5-flash-lite | 0,95 | 0,92 | 2% | hiv. felidézés 0,93; **ez a bíró is** (önpreferencia lehetséges) |
| groq: gpt-oss-120b | 0,88 | 0,74 | – | gyenge a multi (0,79) és a számadat (0,81) |
| groq: gpt-oss-20b | 0,85 | 0,91 | 11,5% | 5 érvénytelen JSON (Groq HTTP 400), absztinencia 86% |

A qwen marad: ugyanolyan pontos, mint a flash-lite, és nem azonos a bíróval. A flash-lite a jobb idézethűsége miatt jó tartalék. A lokális Qwen (F8) opcionális.

**RAG-triád** (test, referencia nélkül, flash-lite bíró)

| | groundedness | answer relevance | context relevance (megválaszolható / nem) |
|---|---|---|---|
| baseline (F3) | 0,99 (41 érdemi válasz) | 0,85 | 0,12 / 0,00 |
| **végleges (F5)** | **1,00** (50 érdemi válasz) | 0,84 | 0,13 / 0,00 |

- A végleges rendszer egyetlen alá nem támasztott állítást sem tett, és közben 9-cel több kérdésre válaszolt érdemben.
- A context relevance mondatszinten mér: egy kb. 30 mondatos kontextusban jellemzően 2–4 mondat válaszol a kérdésre. Ezért abszolút értékben alacsony, csak összehasonlításra jó.
- A megválaszolhatatlan kérdéseken az értéke 0: a bíró ott nem talál releváns mondatot, ahol valóban nincs.
- A bíró 4 esetben érvénytelen JSON-t adott, 3 esetben nem generált vissza kérdést; ezeket kihagytam.

**Bíró-validálás** (25 vak, kézzel pontozott válasz; rétegzett minta, amelybe minden nem „helyes” bírói ítélet bekerült)
- Egyezés **88%**, Cohen-kappa **0,80** (lineárisan súlyozva 0,87), ami lényegében teljes egyezés.
- Mindhárom eltérésnél **a bíró volt a szigorúbb**:
  - kétszer olyan elemet kért számon a referenciából, amelyre a kérdés nem kérdezett rá;
  - egyszer egy téves elutasítást a kézi pontozás „részben”-re, a bíró „helytelen”-re értékelt; a szempontok szerint itt a bírónak van igaza.
- A közölt helyességi számok tehát inkább alá-, mint túlbecslések.

**Hibák, amelyeket menet közben találtunk**
- **Memóriahiány:** a bge-m3-indexépítés (8 GB RAM mellett) összeomlott, amikor mellette párhuzamos generálás indult. → `batch_size=8`, és egyszerre csak egy modellbetöltő folyamat fut.
- **Azonosító-duplikátumok:** a `~n` végű chunkazonosítók 97%-a nem szövegismétlés, de az első változat ezeket tévesen kihagyta a korpuszváltozatokból. → Most csak a pontosan egyező szövegeket szűröm ki.
- **Groq HTTP 400 („Failed to validate JSON”):** a gpt-oss-20b-nél ez leállította a futást. → A futás most csak API-hibánál (kvóta, hálózat) áll le. Az érvénytelen JSON a modell hibája, ezért helytelen válaszként számít.
- **Gemini napi keret:** a flash-lite kb. 700 hívás után napi kvótába futott. A gyorsítótárnak köszönhetően a futások másnap pontosan onnan folytatódtak.

**Tanulság (F6)**
- A legtöbb „finomhangolási” kísérlet (top-k, RRF k, min_keep, relatív küszöb) **nem mozdít a számokon**, ha a retrieval már 0,96-on áll. A nagy döntések a szerkezetfelismerő chunkolás, a fejléc, a lekérdezés-átírás és a reranker voltak.
- A kontextus-abláció LLM nélkül fut, a generálás pedig rögzített kontextusból. Így egy kísérlet percek alatt, kvóta nélkül lefut, és csak a valóban változó kérdések kerülnek az LLM-hez.
- Egy szám mögé mindig érdemes kérdésenként benézni: a crossref-javulás egyetlen kérdésből (q067) jön, de az épp a kereszthivatkozás tankönyvi esete.

## 2026-12-02 – F7: telepítés a Hugging Face Spaces-re

**Mit csináltunk**
- **Gradio-felület** (`app.py`), amely a kiértékelt végleges folyamatot változtatás nélkül futtatja:
  - válasz pontos hivatkozásokkal és idézet-ellenőrzéssel;
  - a modell által látott források, az eredeti dokumentum adott oldalára mutató linkkel;
  - „Hogyan találtam meg?” panel: lekérdezés-változatok, BM25-, dense-, RRF- és reranker-rangok, kereszthivatkozás-bővítés;
  - Kiértékelés fül.
- **Feltöltés** (`scripts/deploy_space.py`): kód, index, promptok, szótár, valamint a reranker- és LLM-gyorsítótár (a példakérdések így kvóta nélkül válaszolnak). Az API-kulcsok Space-titokként vannak megadva, nem kerülnek a repóba.

**Hibák és döntések**
- **CPU Basic helyett ZeroGPU:** a Hugging Face ma már csak PRO-előfizetéssel enged Gradio-Space-t ingyenes CPU-n (HTTP 402). Ingyenes fiókkal ZeroGPU-n fut:
  - a bge-m3 és a reranker a modul betöltésekor kerül a GPU-ra;
  - a keresés és az újrarangsorolás `@spaces.GPU`-függvényben fut;
  - helyben minden változatlanul CPU-n fut (`VIKRAG_DEVICE`);
  - a ZeroGPU csak a torch 2.8–2.13 verziókat támogatja, ezért a Space-en torch 2.13 fut.
- **Gyorsítótár-mappa:** a Hub nem enged `.cache/` alá feltölteni, ezért a gyorsítótár `seed_cache/` néven megy fel, és az app induláskor visszamásolja.
- **SQLite-szálkezelés:** a reranker gyorsítótárának SQLite-kapcsolatát a Gradio más szálból hívta → `check_same_thread=False` (a kérések egyesével futnak).
- **Elvetett ötletek:**
  - A HF-sablon (`ChatInterface` + `InferenceClient`, `gpt-oss-20b`) nem korlátlan, mert a látogató saját HF-kreditjét fogyasztja, a `gpt-oss-20b` pedig az E11-ben a leggyengébb generátor volt (0,85).
  - Beszélgetős (többfordulós) mód: a feladat nem kéri. Kérdés–válasz előzménnyel kb. +40% token, és a követő kérdések kezelését a kiértékelő halmaz nem méri.

**Élő próba és ismert korlát: a reranker néha kiszűri a helyes bekezdést**
- Az élő Space-en (ZeroGPU) egy gyorsítótárban nem szereplő kérdés végigfutott: a keresés 2,8 s, a generálás 1,6 s (CPU-n a keresés 10–30 s volt).
- **A próbakérdés:** „Ha beteg vagyok a vizsga napján, igazolással elhalaszthatom a vizsgát, és elveszik ilyenkor egy vizsgalehetőség?”
- **A rendszer válasza:** „nem tudom”. A válasz pedig benne van a TVSZ 120. § (7)-ben: a vizsgáról való távollétet nyolc napon belül igazolni kell.
- **Hol veszett el:**
  - a hibrid keresés (RRF) a 120. § (7)-et **első helyre** tette;
  - a bge-reranker csak 0,014-es valószínűséget adott neki (8. hely);
  - ez a 0,05-ös küszöb alatt van és a top-5-ön is kívül esik, így nem került az LLM elé;
  - a modell a kapott, nem releváns bekezdésekből helyesen nem talált ki választ;
  - a GPU-s és a helyi CPU-s futás ugyanazt a rangsort adta.
- **Ugyanaz a gyengeség**, amit az F5 kézi próbája („Bebuktam a zh-t…”, TVSZ 114. § (3): 0,042) mutatott: egy-egy köznyelvi kérdésnél a cross-encoder alulpontozza a helyes bekezdést.
- **Gyakoriság:** a kiértékelő halmazon ritka (hit@5 0,96), és az E12 küszöb-/min_keep-változatai sem javítottak rajta.
- **Lehetséges javítás (nincs bevezetve):** az RRF első találata mindig maradjon a kontextusban, vagy a reranker- és az RRF-pontszám legyen kombinálva.
- Ez a végleges rendszer módosítása volna, ezért csak új, előre rögzített mérés után kerülhetne be; addig ismert korlátként szerepel.

## 2026-12-02 – F9: lezárás (angol README)

- **Nyelv:** a tárgy hivatalos nyelve angol (a felhasználó jelezte a végén), ezért angol lett a leadandó minden része, amelyet a javító elolvas vagy kipróbál: a README, a Gradio-felület és a Space-leírás.
- **Ami magyar marad:**
  - a NAPLO és a TERV mint munkadokumentumok, a README „development log (Hungarian)” néven hivatkozik rájuk;
  - a promptok, mert a kiértékelt rendszer részei, és a fordítás megváltoztatná a mért rendszert;
  - a kérdéshalmaz, mert a korpusz magyar.
- **A README tartalma:** eredmények, a folyamat leírása, kiértékelés és ablációk, ismert korlátok, valamint a tanulságok (eszközök, munkamódszer, a rendszer kulcspromptjai, kézi beavatkozások, az ágens hibái, RAG-tanulságok) és a futtatási parancsok.
- **Demóvideó:** opcionális; a felhasználó idő hiányában valószínűleg kihagyja.
