# Kézi pontozólap – a bíró validálása

Minden tételnél írd az **Ítélet:** után: `helyes` / `részben` / `helytelen` (vagy `c` / `p` / `i`).
Szempont ugyanaz, mint a bíróé (prompts/judge_correctness_v1.md): *helyes* = a referencia lényegi információi
(számok, határidők, feltételek) benne vannak és nincs ellentmondás; *részben* = fontos elem hiányzik vagy pontatlan;
*helytelen* = téves, ellentmond, vagy nem válaszol. Megválaszolhatatlan kérdésnél a „nem tudom” a helyes.
A hivatkozások formáját ne pontozd. A megjegyzés opcionális.

## 1.

**Kérdés:** Hányszor javíthatok ugyanabból a tárgyból újrafelvétellel, és összesen mennyi tárgyat ismételhetek javító céllal?

**Referenciaválasz:** Egy tantárgyat legfeljebb egyszer lehet javító céllal ismételten teljesíteni, és a teljes tanulmányi idő alatt összesen legfeljebb az oklevélhez szükséges kreditmennyiség (felfelé kerekített) 10%-áig.

**Rendszer válasza:** Ugyanazon tantárgyból legfeljebb egy alkalommal élhetsz a javító célú ismételt tantárgyteljesítés lehetőségével [TVSZ 100. § (7)]. A teljes tanulmányi idő alatt összesen legfeljebb a szak képzési és kimeneti követelményeiben az oklevél megszerzéséhez szükséges kreditmennyiség – felfelé kerekített – tíz százalékáig ismételhetsz tantárgyakat javító céllal [TVSZ 100. § (6)].

**Ítélet:** helyes

**Megjegyzés:** 

---

## 2.

**Kérdés:** Ha javító céllal újra felveszem a tárgyat, de rosszabb jegyet kapok, melyik számít, és elveszhet a kredit?

**Referenciaválasz:** A korábban megszerzett kredit nem vehető el, és a korábbi és az új eredmény közül a hallgató számára kedvezőbbet kell figyelembe venni; a javító ismétlés eredménye a kreditindex és a korrigált kreditindex számításánál nem vehető figyelembe.

**Rendszer válasza:** Ha javító céllal ismételted a tantárgyat, a korábbi és az új eredmény közül a neked kedvezőbbet veszik figyelembe, így ha rosszabb jegyet kapsz, a korábbi, jobb jegy számít. A korábban megszerzett kredit nem vehető el. [TVSZ 100. § (4)]

**Ítélet:** helyes

**Megjegyzés:** 

---

## 3.

**Kérdés:** Késve adom le a házit, mennyit kell fizetnem érte, és meddig lehet még leadni?

**Referenciaválasz:** Késedelmes beadás csak akkor lehetséges, ha a tantárgykövetelmény nem zárja ki; a különeljárási díj 2500 Ft, a késedelmes beadás legkésőbbi határideje a pótlási időszak utolsó napja, és a késés legfeljebb a pontszám 20%-áig vehető figyelembe.

**Rendszer válasza:** A megadott szabályzatrészletek alapján nem tudom megválaszolni a kérdést, mivel a források nem tartalmaznak információt a házi feladatok késedelmes leadásának díjáról vagy határidejéről.

**Ítélet:** helytelen

**Megjegyzés:** 

---

## 4.

**Kérdés:** Ha a KTH-hoz fellebbezek, mennyi időn belül kell kikérniük a KTB véleményét?

**Referenciaválasz:** A kérelem benyújtásától számított három munkanapon belül; a KTB az állásfoglalását a megkeresést követő öt napon belül küldi meg.

**Rendszer válasza:** Ha a jogorvoslati kérelem elbírálója a KTH, akkor a kérelem benyújtásától számított három munkanapon belül köteles kikérni a KTB állásfoglalását. [TVSZ 216/B. § (4)]

**Ítélet:** helyes

**Megjegyzés:** 

---

## 5.

**Kérdés:** Éjszaka is nyitva van a Q épület, ha tanulni szeretnék?

**Referenciaválasz:** A kérdés a szabályzatokból NEM megválaszolható.

**Rendszer válasza:** A megadott források nem tartalmazzák információt a Q épület éjszakai nyitvatartásáról vagy a tanulási lehetőségekről. A forrásokban szereplő Q épülettel kapcsolatos információ kizárólag az oktatási dékánhelyettesi iroda címére és fogadóórájára vonatkozik.

**Ítélet:** helyes

**Megjegyzés:** 

---

## 6.

**Kérdés:** Mennyibe kerül egy ebéd az egyetemi menzán?

**Referenciaválasz:** A kérdés a szabályzatokból NEM megválaszolható.

**Rendszer válasza:** A megadott szabályzatrészletek alapján nem tudom megválaszolni a kérdést, mivel a források nem tartalmaznak információt az egyetemi menza árakról.

**Ítélet:** helyes

**Megjegyzés:** 

---

## 7.

**Kérdés:** Összesen hány passzív félévem lehet alapképzésben?

**Referenciaválasz:** A szünetelés összesített időtartama a ciklusokra bontott képzésekben (pl. BSc, MSc) legfeljebb négy, osztatlan képzésben legfeljebb hat félév.

**Rendszer válasza:** A megadott szabályzatrészletek alapján nem tudom megválaszolni a kérdést, mivel a források nem tartalmazzák a konkrét maximális passzív félév számát, csak azt, hogy a hallgatói jogviszony megszűnik, ha a 60. § (4) bekezdés szerinti maximális számú passzív félévet már igénybe vette [TVSZ 69. § (1)].

**Ítélet:** helytelen

**Megjegyzés:** 

---

## 8.

**Kérdés:** Használhatok ChatGPT-t a házi feladatomhoz a VIK-en?

**Referenciaválasz:** A generatív MI etikus, segítő célú használata megengedett, de ha kétséges, hogy egy beadandónál szabad-e, ki kell kérni a tárgyfelelős vagy a témavezető véleményét; ha a tantárgyi adatlap előírja, nyilatkozni kell a használatról (szakdolgozatnál, diplomamunkánál mindig).

**Rendszer válasza:** A megadott források alapján a ChatGPT használata házi feladathoz (programkód generálására) csak akkor engedélyezett, ha a tantárgy oktatója kifejezetten engedélyezi. Ilyen esetben a generált kódokat meg kell jelölni, és a nyilatkozaton is tételesen szerepeltetni kell őket. Az asszisztív, kód-predikció alapú modellek használata hivatkozás és jelölés nélkül szabadon engedélyezett, de a ChatGPT a forrás szerint a direktív úton generáló eszközök közé tartozik, így az oktató engedélye szükséges. [MI-használati irányelvek – Programkód generálás]

**Ítélet:** részben

**Megjegyzés:** 

---

## 9.

**Kérdés:** Nyelvvizsga nélkül mi kell ahhoz, hogy BSc-n záróvizsgázhassak?

**Referenciaválasz:** Végbizonyítvány (abszolutórium) kell: a tanterv követelményeinek (a szakdolgozat kivételével) teljesítése és alapképzésben 12 nyelvi kredit; ezeknek legkésőbb a záróvizsga előtt három munkanappal teljesülniük kell.

**Rendszer válasza:** A BSc képzésen a nyelvvizsga hiányában a szaknyelvi kompetenciák megszerzését és igazolását kell teljesítened, amelyet nyelvi kreditek gyűjtésével tehetsz meg. Ez az abszolutórium kiállításának feltétele, így csak akkor záróvizsgázhatsz, ha nyelvtudásodat így igazoltad. [Nyelvi kreditek – I. Bevezetés]

**Ítélet:** helyes

**Megjegyzés:** 

---

## 10.

**Kérdés:** Mikor nem engednek zv-zni MSc-n?

**Referenciaválasz:** Ha nem fizetted ki a tartozásaidat az Egyetemnek, nem adtad vissza a kölcsönzött egyetemi eszközöket, vagy a szakdolgozatodat/diplomamunkádat nem adtad be a megadott határidőre, akkor nem jelentkezhetsz a záróvizsgára.

**Rendszer válasza:** A megadott források nem tartalmazzák a szabályokat, amelyek alapján nem engednek záróvizsgázni MSc képzésen (pl. hiányzó tantárgyak, féléves követelmények teljesítetlensége). A források csak a záróvizsga időpontját, a megbízás elfogadását, a diplomaterv javítását, a javíthatóságot és a sikeres vizsga nem javíthatóságát írják le.

**Ítélet:** helytelen

**Megjegyzés:** 

---

## 11.

**Kérdés:** Milyen szempontok alapján pontozzák a kollégiumi felvételi pályázatot?

**Referenciaválasz:** A tanulmányi teljesítmény, a szociális helyzet, a szakmai/közéleti tevékenység, a képzés munkarendje és az esetleges fegyelmi büntetés alapján.

**Rendszer válasza:** A megadott szabályzatrészletek alapján nem tudom megválaszolni a kérdést, mivel a források csak általános keretrendszerről, a szociális pontszámítás feltételeiről és a pontozás korlátairól szólnak, de nem sorolják fel a konkrét pontozási szempontokat vagy kategóriákat.

**Ítélet:** helytelen

**Megjegyzés:** 

---

## 12.

**Kérdés:** Meddig kérhetem egy tárgy utólagos leadását a félév során?

**Referenciaválasz:** Utólagos tantárgy- vagy kurzusleadást a TR-en keresztül benyújtott kérelemben lehet kérni, legkésőbb az utolsó oktatási hét első napján 23:59-ig; a kérelemről a KTB dönt.

**Rendszer válasza:** A tantárgy utólagos leadását a félév során az utolsó oktatási hét első napján 23:59-ig kérheted a TR-en keresztül benyújtott kérelemben [TVSZ 103. § (3)].

**Ítélet:** helyes

**Megjegyzés:** 

---

## 13.

**Kérdés:** Hány óra önkénteskedés ér egy kreditet, és bármilyen önkéntes munkát elismernek?

**Referenciaválasz:** 30 óra önkéntes tevékenység ér 1 kreditet; csak a közérdekű önkéntes tevékenységről szóló 2005. évi LXXXVIII. törvény szerint végzett és dokumentált, és ugyanazon a képzésen fennálló hallgatói jogviszony alatt végzett tevékenység ismerhető el.

**Rendszer válasza:** Az önkéntes tevékenység elismerése során harminc órányi tevékenység ismerhető el egy kredittel [TVSZ 129/B. § (5)]. Nem bármilyen önkéntes munkát ismernek el: kizárólag az az önkéntes tevékenység ismerhető el, amelyet a közérdekű önkéntes tevékenységről szóló 2005. évi LXXXVIII. törvény előírásai szerint végeztek és dokumentáltak, valamint azon képzésen fennálló hallgatói jogviszony keretében végeztek, amelyben azt el kívánják ismertetni [TVSZ 129/B. § (4)].

**Ítélet:** helyes

**Megjegyzés:** 

---

## 14.

**Kérdés:** Mi történik, ha elfelejtek bejelentkezni a félévre a regisztrációs időszakban?

**Referenciaválasz:** Ha a hallgató a regisztrációs időszak végéig nem jelentkezik be, a félévet passzív félévként tartják nyilván, és a hallgatói jogviszonya abban a félévben szünetel.

**Rendszer válasza:** Ha a hallgató a regisztrációs időszak végéig nem tesz eleget a bejelentkezési kötelezettségének, az adott félévet passzív félévként kell nyilvántartani, és a hallgatói jogviszonya az adott félévben szünetel [TVSZ 57. § (3)].

**Ítélet:** helyes

**Megjegyzés:** 

---

## 15.

**Kérdés:** Választhatok saját magam által kiválasztott gyakorlóhelyet és témát a BSc szakmai gyakorlatomhoz, és ha igen, milyen feltételeknek kell megfelelnie a helynek?

**Referenciaválasz:** Igen, a kar elfogadhatja a hallgató által választott gyakorlóhelyet és témát, de belföldön csak olyan helyen lehet, amellyel a kar együttműködési megállapodást kötött.

**Rendszer válasza:** Igen, választhatod a saját gyakorlóhelyedet és témádat, ha a megfelelő feltételek teljesülnek [BSc szakmai gyakorlat szabályzat – 4.2. Hallgatók által választott gyakorlóhelyek és témák]. A belföldi szakmai gyakorlat csak olyan gyakorlóhelyen végezhető, mellyel a kar együttműködési megállapodást kötött [BSc szakmai gyakorlat szabályzat – 4.2. Hallgatók által választott gyakorlóhelyek és témák].

**Ítélet:** helyes

**Megjegyzés:** 

---

## 16.

**Kérdés:** A BSc záróvizsga – MSc felvételin hány pont jár a hozott átlagért és hány a vizsgáért?

**Referenciaválasz:** 45 pont jár a korábbi alapképzés teljes tanulmányi időszakra számított halmozott súlyozott tanulmányi átlageredményért, további 45 pont a felvételi vizsgán nyújtott teljesítményért és az előzetes teljesítményért.

**Rendszer válasza:** A BSc záróvizsga – MSc felvételin a hozott átlagért (a mesterképzéshez bementi feltételként előírt alapképzésben elért halmozott súlyozott tanulmányi átlageredmény alapján) 45 pont szerezhető, míg a felvételi vizsgán mutatott teljesítményért és a jelentkező előzetes teljesítménye alapján (szerzett pontszám) további 45 pont jár. [BSc ZV – MSc felvételi 2. pont – FELVÉTELI PONTOZÁSI RENDSZER]

**Ítélet:** helyes

**Megjegyzés:** 

---

## 17.

**Kérdés:** If I have overdue tuition payments, am I allowed to enroll in a new semester, register for courses, or sign up for exams?

**Referenciaválasz:** No, students with unpaid financial obligations cannot enroll, register for an active semester, take subjects or courses, nor register for examinations.

**Rendszer válasza:** No, if you have overdue tuition payments (payment arrears) towards the University, you are not allowed to enroll, register for an active semester, take a course, or sign up for an exam (or quiz). [TVSZ 52. § (8)]

**Ítélet:** helyes

**Megjegyzés:** 

---

## 18.

**Kérdés:** Ki dönti el, hogy egy külföldi egyetem tárgyai megfelelnek-e a mintatantervi tárgyaimnak a mobilitási ablakban?

**Referenciaválasz:** Új partnerintézménynél a kreditátviteli bizottság (KKB) a szakfelelőssel együtt határozza meg és teszi közzé az egyenértékűségeket; a kar gondoskodik ezek TR-be rögzítéséről.

**Rendszer válasza:** A kari kreditátviteli bizottság biztosít tanácsadást a kiutazás előtt a felveendő tantárgyak megtervezésére [Mérnökinformatikus MSc képzési program 4. pont – 4. Mobilitási ablak][Mérnökinformatikus BSc képzési program 4. pont – A mobilitási ablak féléve: 7. félév.]. A szabályzatok alapján a külföldön teljesített tantárgyakat akkor ismerjük el mintatantervi tantárként, ha legalább 50%-os kompetenciaegyezés áll fenn [Mérnökinformatikus MSc képzési program 4. pont – 4. Mobilitási ablak][Mérnökinformatikus BSc képzési program 4. pont – A mobilitási ablak féléve: 7. félév.]. A szakot gondozó kar gondoskodik arról, hogy a mobilitási ablak időszakára eső mintatantervi tantárgyaknak megfeleltetett (egyenértékű) külföldi tantárgyak rögzítésre kerüljenek a TR-ben [TVSZ 75/A. § (5)].

**Ítélet:** részben

**Megjegyzés:** 

---

## 19.

**Kérdés:** In the BProf cooperative programme, when does the Faculty finish assigning students to companies after the spring exam period, and when are students notified?

**Referenciaválasz:** The Faculty must finish the classification within ten working days after the last day of the spring exam period, and then inform students (as well as companies and departments) electronically within the following three working days.

**Rendszer válasza:** A megadott szabályzatrészletek alapján nem tudom megválaszolni a kérdést, mivel a források nem tartalmazzák a kar által végzett besorolás pontos határidejét a tavaszi vizsgaidőszak után, valamint a hallgatók értesítésének időpontját.

**Ítélet:** részben

**Megjegyzés:** Részben, mert angolul tette fel a kérdést. Lehet valahogy a promptban utasítanunk kéne a modellt hogy a felhasználó nyelvén válaszoljon. És lehet hogy a jobb eredmények érdekében angolul kellene kezelnünk alapvetően a modellt.

---

## 20.

**Kérdés:** Ha angolul írom a szakdogát BProf-on, kapok érte nyelvi kreditet?

**Referenciaválasz:** Igen: 6 nyelvi kredit jár, ha a dolgozat idegen nyelven készül, és beadás előtt idegen nyelvű prezentációt tartasz a kari bizottság előtt; magyar dolgozattal, de idegen nyelvű prezentációval 3 nyelvi kredit szerezhető.

**Rendszer válasza:** A megadott források alapján nem tudom megválaszolni, hogy a szakdolgozat angol nyelven történő elkészítése önmagában nyelvi kreditet ad-e. A források csak azt írják elő, hogy a szakdolgozat angol nyelven is készíthető a témavezető és a tanszékvezető hozzájárulásával [BProf ZV-szabályzat 10. pont – A SZAKDOLGOZAT][Üzemmérnök-informatikus BProf képzési program 3. pont – 2.5.5. Szakdolgozat-készítés], valamint részletesen leírják a nyelvi kreditek megszerzésének módjait (pl. tantárgyak, részleges idegennyelvi teljesítés, nyelvvizsga) [Üzemmérnök-informatikus BProf képzési program – 2.5.2. Szaknyelvi kompetenciák][Nyelvi kreditek – II. Nyelvi kreditek megszerzése], de nem említik, hogy a szakdolgozat teljesítése beszámít-e a 12 kreditbe.

**Ítélet:** helytelen

**Megjegyzés:** 

---

## 21.

**Kérdés:** BProf-on mikor kell felvenni a szakdolgozatot idén ősszel?

**Referenciaválasz:** A bejelentkezés és a végleges tárgyfelvétel (a Szakdolgozat-készítést is beleértve) a regisztrációs héten, 2026. augusztus 31. és szeptember 3. között történik.

**Rendszer válasza:** A megadott források alapján nem tudom megválaszolni a kérdést, mivel a szövegek nem tartalmazzák a konkrét felvételi határidőt vagy a félév eleji regisztrációs időszakot, csak azt, hogy a témák meghirdetési határideje a megelőző félév szorgalmi időszakának vége.

**Ítélet:** helytelen

**Megjegyzés:** 

---

## 22.

**Kérdés:** Milyen típusú díjakra számíthatok a BME-n, és melyek tartoznak a térítési díjhoz?

**Referenciaválasz:** Az egyetem önköltségi díjat és térítési díjat szed, a térítési díjba beletartozik a kollégiumi díj, a szolgáltatási díj és a különeljárási díj.

**Rendszer válasza:** A BME-n a hallgatótól az alábbi díjak szedhetők: önköltségi díj és térítési díj [TJSZ 9. § (1)]. A térítési díj magába foglalja a kollégiumi díjat, a szolgáltatási díjat és a különeljárási díjat [TJSZ 9. § (1)].

**Ítélet:** helyes

**Megjegyzés:** 

---

## 23.

**Kérdés:** In the BProf specialization ranking, what is the weighted sum of grades divided by?

**Referenciaválasz:** By 90 credits: the ranking average is the credit-weighted sum of the grades of the first three semesters' curriculum courses divided by 90, with missing courses counted as 0.

**Rendszer válasza:** A megadott források nem tartalmazzák a választ.

**Ítélet:** helytelen

**Megjegyzés:** 

---

## 24.

**Kérdés:** Mennyi kreditet kapok a Villamosmérnöki MSc 'Önálló laboratórium' tárgyért, és melyik félévre javasolt felvenni?

**Referenciaválasz:** A tantárgy 5 kredit, és az első félévre ajánlott; a teljesítést félévközi érdemjegy (f) alapján értékelik.

**Rendszer válasza:** A Villamosmérnöki MSc képzési program mintatanterve alapján az 'Önálló laboratórium' tantárgyért 5 kreditet lehet szerezni. A források két eltérő ajánlott félévet tartalmaznak: az egyik forrás szerint a 1. félévre, a másik forrás szerint a 0. félévre javasolt felvenni [Villamosmérnöki MSc képzési program – mintatanterv: Önálló laboratórium][Villamosmérnöki MSc képzési program – mintatanterv: Önálló laboratórium].

**Ítélet:** helyes

**Megjegyzés:**

---

## 25.

**Kérdés:** Ha a végbizonyítványom után több mint két évvel akarok záróvizsgázni, megtehetem a régi szakdolgozatommal?

**Referenciaválasz:** Csak akkor, ha a szakfelelős (a záróvizsgát szervező egység vezetője és a specializációfelelős véleménye alapján) a szakdolgozat témáját aktuálisnak fogadja el; korszerűtlen téma esetén új szakdolgozatot kell készíteni.

**Rendszer válasza:** A megadott források alapján a végbizonyítvány megszerzését követően a hallgatói jogviszony megszűnése után két éven belül bármelyik záróvizsga-időszakban letehető a záróvizsga [BProf ZV-szabályzat [TVSZ 149. §-hoz] (2)][MSc ZV-szabályzat [TVSZ 149. §-hoz] (2)]. A szabályzatok nem tartalmaznak kifejezett engedélyt vagy lehetőséget a záróvizsga letételére a két éves határidő letelte után, így a források alapján nem teheted meg a régi szakdolgozattal, mivel a határidő már lejárt.

**Ítélet:** helytelen

**Megjegyzés:** Ezt a "A megadott források alapján" szöveget jó lenne kiszűrni a válaszokból, mehetne a system promptba

---
