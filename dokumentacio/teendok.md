# Beadás előtti teendők

## 1. Valódi képernyőképek

Készítsetek egy klasszikus témájú asztali és egy mobil képernyőképet, mentsétek a `dokumentacio/abrak` mappába, majd a DOCX 3. fejezetében cseréljétek le velük a képernyőtervet (a mobilképet tegyétek mellé).

## 2. Tesztelés

1. Nyissátok meg a publikált weboldalt és a [`teszteles/funkcionalis_tesztesetek.csv`](./teszteles/funkcionalis_tesztesetek.csv) fájlt. Haladjatok végig a 20 eseten: hajtsátok végre az „Előfeltétel / lépések” mezőt, majd hasonlítsátok az eredményt az „Elvárt eredményhez”.
2. Minden CSV-sor „Tényleges eredmény” mezőjébe írjátok le, mit tapasztaltatok, a „Státusz” mezőbe pedig: „Megfelelt”, „Nem felelt meg” vagy ha nem végezhető el, „Blokkolt”. A DOCX 6.1 és 6.2 táblázataiban is frissítsétek az adott eset státuszát.
3. A DOCX 6. fejezetében, az automatikus teszt összefoglalója alá írjátok be a tesztelő nevét, a dátumot, a böngésző és verziója nevét, a weboldal URL-jét és a képernyőméretet.
4. Sikertelen esetnél a CSV-ben rögzítsétek a pontos lépéseket és a tapasztalt hibát; a képernyőképet `dokumentacio/abrak/teszt-TXX-hiba.png` néven mentsétek, és írjátok be a fájlnevét is. Javítás után ismételjétek meg a tesztet, majd frissítsétek az eredményt és státuszt.
5. Az automatikus teszt opcionális. Repo-gyökérből PowerShellben futtatható:

   ```powershell
   py -m pip install -r dokumentacio\teszteles\requirements-automatikus.txt
   py dokumentacio\teszteles\automatikus_funkcionalis_tesztek.py
   ```

   Helyi mock API-t használ, nem ír az éles adatbázisba. A T20 így nem igazolja az éles Worker/Supabase működését. Újrafuttatása felülírja a CSV és a DOCX tesztstátuszait, ezért a kézi eredmények rögzítése után ne futtassátok újra.

## 3. Adatbázis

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

Az exportált sémametaadatot be lehet tenni a dokumentációba; az adatok aktuális értékeit tartalmazó rekordexport nem szükséges.
A két exportált CSV-t csatoljátok ide.

## 4. Csapatadatok

A DOCX címlapján töltsétek ki a csapattagok nevét, az osztályt, az iskolát és a beadási dátumot; a 7. fejezet táblázatába írjátok be a valós feladatmegosztást.
