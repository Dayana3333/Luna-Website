# Luna – beadás előtti teendők

Ez a lista a dokumentáció mellé készült, hogy egyértelmű legyen, mi készült el, mit kell még a csapatnak pótolnia, és mely kódbeli eltéréseket kell tanárral egyeztetni. A dokumentáció szerkeszthető DOCX-változata az elsődleges: érdemi módosítás után exportáljátok újra a PDF-et.

## Elkészült

- [x] Magyar nyelvű, szerkeszthető projekt-dokumentáció.
- [x] A korábbi PDF-export 20 oldalas volt; a DOCX teszteredményekkel frissült, ezért a PDF-et a végleges DOCX-ből újra kell exportálni.
- [x] 20 funkcionális teszteset a `teszteles/funkcionalis_tesztesetek.csv` fájlban.
- [x] Az opcionális helyi böngészőteszt lefutott: 19 eset megfelelt, 1 (T20) részben tesztelt; az eredmény a CSV-ben és a DOCX-ben szerepel.
- [x] Magyar nyelvű webes architektúraábra, képernyőterv és outfit-galéria.
- [x] A Discord Activity-rész kimaradt; a közös Worker csak a webes mentéshez szükséges mértékben szerepel.
- [x] Az alkalmazáskódot nem módosítottuk.

## Automatikus teszt: kötelező-e, és hogyan futtatható?

A mellékelt követelmény-PDF azt kéri, hogy legalább 10–20 különböző funkcionális teszteset legyen **dokumentálva**. Nem követel automatikus tesztprogramot, így a kézzel végrehajtható 20 teszt is megfelel ennek a megfogalmazásnak.

Az opcionális [`teszteles/automatikus_funkcionalis_tesztek.py`](./teszteles/automatikus_funkcionalis_tesztek.py) Playwrighttal böngészőben kattintja végig a teszteket. A Supabase- és Worker-kéréseket helyi próbaválaszokkal helyettesíti, ezért nem módosítja az élő, közös `default_local_testing` mentést. Az eredményeket a CSV-be és a DOCX teszttábláiba írja; a T20 csak részben tesztelhető, mert az éles Worker/Supabase validációt a mock nem igazolja.

A jelenlegi futás 19 „Megfelelt” és 1 „Részben tesztelt” eredményt adott. Ez az automatizált, mockolt futás eredménye, nem a tanári követelmény szerinti kézi tesztjegyzőkönyv és nem éles integrációs teszt. A manuális környezetben végzett tesztelés továbbra is pótolandó.

Windows alatt, a repo gyökeréből:

```powershell
py -m pip install -r dokumentacio\teszteles\requirements-automatikus.txt
py dokumentacio\teszteles\automatikus_funkcionalis_tesztek.py
```

Alapértelmezésben a telepített Microsoft Edge-et használja. A futtatás előtt zárjátok be a DOCX-et Wordben, utána pedig ellenőrizzétek a CSV-t és a DOCX-et. Ha valamelyik teszt elbukik, a script rögzíti az okot, és megpróbál képernyőképet tenni a `teszteles/automatikus_hibakepek` mappába. Ez a teszt automatizálási kiegészítés, nem része a tanári PDF kötelező követelményeinek.

## Mire való a `generate_documentation.py`?

Ez dokumentum- és ábragenerátor, nem a weboldal része és nem tesztfuttató. Újra létrehozza a DOCX-et, a teszt-CSV-t és a dokumentáció ábráit; PDF-et nem exportál. Normál beadáskor nem kell futtatnotok, elég a DOCX-et Wordben szerkeszteni. Ha mégis újrageneráljátok, a kézi DOCX-módosítások elvesznek, a teszteredmények pedig újra „Nem futtatott” állapotba kerülnek. Csak akkor futtassátok, ha a generátorban módosított szöveget/ábrát szeretnétek újra előállítani; utána a PDF-et külön exportálni kell.

## Beadás előtt pótolandó

### 1. Személyes és csapatadatok

- [ ] A címlapon cseréljétek ki a `[CSAPATTAGOK NEVE]`, `[OSZTÁLY]` és `[ISKOLA]` jelöléseket.
- [ ] A csapatmunka-fejezetben írjátok be a tényleges neveket és a valós feladatmegosztást. Ne a Trello-képből következtessetek arra, ki mit végzett; egyeztessetek a csapattal.
- [ ] Ellenőrizzétek, hogy a címlap dátuma megfelel-e a tényleges beadásnak.

### 2. A 20 funkcionális teszt végrehajtása

- [ ] A tanári PDF 10–20 funkcionális teszteset **dokumentálását** írja elő; automatikus tesztkódot nem követel. A jelenlegi CSV és DOCX ezért kézzel végrehajtható tesztterv, nem tesztfuttató program.
- [ ] Futtassátok le kézzel a CSV-ben szereplő 20 esetet a megfelelő, biztonságos környezetben, és mindegyiknél rögzítsétek a kézi „Tényleges eredményt” és „Státuszt”. Az automatikus futás eredménye önmagában nem helyettesíti ezt.
- [ ] Rögzítsétek a tesztelő nevét, dátumát, böngészőjét/verzióját, URL-t és a képernyőméretet.
- [ ] Sikertelen esetnél írjátok le a pontos lépéseket, a tapasztalt eredményt és – ha lehet – csatoljatok képernyőképet. A javítás után futtassátok le újra.
- [ ] A T20 mentési tesztet csak ellenőrzött tesztadattal végezzétek. A jelenlegi részleges eredmény csak a kliens kéréseit igazolja; a Worker és a Supabase tényleges működéséhez megfelelő teszt-hozzáférés kell. Ne módosítsatok éles adatot egyeztetés nélkül.
- [ ] A DOCX-ben és a teszttervben a kézi futtatás állapotát is rögzítsétek. Az automatikus futtató újrafuttatása felülírja a CSV és a DOCX tesztstátuszait az új mock-futás eredményeivel.
- [ ] Ha az opcionális automatikus futtatót használjátok, a helyi mock API-s eredményt ne tüntessétek fel éles adatbázis- vagy Worker-integrációs tesztként.

### 3. Valódi képernyőképek

- [ ] Készítsetek egy asztali és egy mobil képernyőképet a publikált weboldalról.
- [ ] A képek a klasszikus témát mutassák; a karácsonyi háttér ne szerepeljen rajtuk. A karácsonyi outfit-galéria maradhat.
- [ ] A képernyőképeket mentsétek a `dokumentacio/abrak` mappába, majd illesszétek be a DOCX-be a jelenlegi, „képernyőtervként” megjelölt ábra helyére vagy mellé. A képernyőterv nem valódi futási screenshot.
- [ ] Ellenőrizzétek telefonon is, hogy a panelek nem lógnak le és nem takarják egymást. A kódbeli reszponzív szabály önmagában még nem lefuttatott mobilteszt.
- [ ] A képek beillesztése után exportáljátok újra a PDF-et, és ellenőrizzétek, hogy továbbra is legfeljebb 20 oldal.

### 4. Egyeztetés a tanári követelményekről

- [ ] **Bootstrap:** a jelenlegi HTML nem tölt be Bootstrapet, a megjelenés saját CSS-sel készült. Kérdezzétek meg, hogy ez kötelező követelmény-e. Ha igen, pótoljátok a projektben, majd frissítsétek a dokumentációt és teszteljétek újra; ha nem, a dokumentációban jelzett eltérés maradhat.
- [ ] **Törlési művelet:** a webes felületen nincs rekordtörlő funkció. Egyeztessétek, hogy a weboldalnak kell-e ilyet biztosítania. Ha kötelező, tervezzetek hozzá megerősítést és megfelelő szerveroldali jogosultság-ellenőrzést; ne adjatok hozzá ellenőrizetlen, nyilvános törlő végpontot.
- [ ] Ellenőrizzétek, hogy a tanári útmutató kér-e külön prezentációt, ZIP-et vagy más beadandó mellékletet. Ezek nem részei a most elkészült dokumentációs fájloknak.

## Kódbeli eltérések és ajánlott döntések

Ezek nem mind bizonyított hibák: némelyik a projekt jelenlegi korlátja, másik csak akkor teendő, ha a weboldalt több látogatónak szánjátok, vagy a tanári kiírás előírja.

| Megfigyelés | Miért fontos? | Javasolt teendő |
|---|---|---|
| A webes vendégmód a `default_local_testing` mentési kulcsot használja. | Emiatt minden látogató ugyanazt a Luna-állapotot látja. | Ez szándékos projektviselkedés; nem javítandó hiba. A dokumentációban közös vendégmentésként szerepel. |
| A ruhaállapot jelenleg `localStorage`-ban tárolódik. | A ruhatár nem szinkronizálódik másik böngészőre vagy eszközre. | Ez jelenlegi, ideiglenes megoldás. Jövőbeli terv az adatbázisba mentés; nem beadás előtti kötelező javítás. |
| A Supabase-leírás táblánként az oszlopneveket tartalmazza. | Ezek megmutatják az elérhető mezőket, de nem írják le az adattípusokat vagy a kulcskapcsolatokat. | A jelenlegi adatmodell-áttekintéshez elegendő. Részletesebb séma csak akkor kell, ha a tanár kéri; az alábbi SQL-lekérdezésekkel exportálható. |
| A karácsonyi háttér telefonos megjelenítése hibás. | Ismert, elfogadott szezonális hiba. | Nem javítandó. A dokumentáció és a képernyőképek a klasszikus háttérre vonatkozzanak. |
| A Bootstrap nincs betöltve, és a webes felületen nincs törlési funkció. | Ezek eltérhetnek a tanári kiírás elvárásaitól. | Csak azt pótoljátok, amelyet a tanár valóban kötelezőnek erősít meg; a dokumentáció jelenleg nyíltan jelzi az eltéréseket. |

### Opcionális Supabase-sémainformáció

A mostani oszlopnévlista a mezők áttekintéséhez megfelelő; az egyes sorok aktuális értékeit (például az egyenlegeket) nem szükséges elküldeni. Ha a tanár adattípusokat, nullázhatóságot vagy kulcsokat is kér, a Supabase Dashboard **SQL Editor** felületén futtassátok le az alábbi lekérdezéseket, majd a Results táblát exportáljátok CSV-be vagy másoljátok ki. Titkos kulcsot és valódi felhasználói rekordokat ne exportáljatok.

Oszlopok és adattípusok:

```sql
select
  table_name,
  column_name,
  data_type,
  is_nullable,
  column_default,
  ordinal_position
from information_schema.columns
where table_schema = 'public'
  and table_name in (
    'pet_data',
    'activity_log',
    'user_guild_data',
    'user_global_data'
  )
order by table_name, ordinal_position;
```

Elsődleges és idegen kulcsok:

```sql
select
  tc.table_name,
  tc.constraint_type,
  kcu.column_name,
  ccu.table_name as referenced_table,
  ccu.column_name as referenced_column
from information_schema.table_constraints tc
left join information_schema.key_column_usage kcu
  on tc.constraint_name = kcu.constraint_name
  and tc.table_schema = kcu.table_schema
left join information_schema.constraint_column_usage ccu
  on tc.constraint_name = ccu.constraint_name
  and tc.table_schema = ccu.table_schema
where tc.table_schema = 'public'
  and tc.table_name in (
    'pet_data',
    'activity_log',
    'user_guild_data',
    'user_global_data'
  )
  and tc.constraint_type in ('PRIMARY KEY', 'FOREIGN KEY')
order by tc.table_name, tc.constraint_type, kcu.column_name;
```

Ha elkülditek az exportált **sémametaadatot**, be lehet tenni a dokumentációba. Az adatok értékeit tartalmazó táblarekord-export nem szükséges.

## Végső ellenőrzés

- [ ] A DOCX-ben nincsenek kitöltetlen szögletes zárójeles jelölések, kivéve ha azokat szándékosan nyitva hagyjátok.
- [ ] A tesztek státuszai a tényleges futtatást tükrözik; nem maradt „Megfelelt” olyan eseten, amelyet nem ellenőriztetek.
- [ ] A PDF a végleges DOCX-ből készült, legfeljebb 20 oldalas, és a képek/szövegek nem lógnak le.
- [ ] A Bootstrap- és törléskövetelményről született döntés, és a dokumentáció ennek megfelelő.
- [ ] A prezentációt, ZIP-et és feltöltést a tanári kiírás szerint intéztétek.
