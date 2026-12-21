# Beadás előtti teendők

## 1. Valódi képernyőképek

Készítsetek egy klasszikus témájú asztali és egy mobil képernyőképet, mentsétek őket a `dokumentacio/abrak` mappába, majd a DOCX 3. fejezetében cseréljétek le velük a képernyőtervet (a mobilképet tegyétek mellé).

## 2. Tesztek

1. A 20 teszteset a [`teszteles/funkcionalis_tesztesetek.csv`](./teszteles/funkcionalis_tesztesetek.csv) fájlban van. Mindegyiknél hajtsátok végre az „Előfeltétel / lépések” mezőt, majd ugyanabban a sorban töltsétek ki a „Tényleges eredmény” és „Státusz” mezőt.
2. A tesztelő nevét, dátumot, böngésző/verziót, URL-t és képernyőméretet a DOCX 6. fejezetében, az automatikus teszt összefoglalója alá írjátok.
3. Sikertelenségnél a CSV „Tényleges eredmény” mezőjébe írjátok a pontos lépéseket és tapasztalt hibát; a képernyőképet `dokumentacio/abrak/teszt-TXX-hiba.png` néven mentsétek, és a fájlnevét is írjátok a CSV-be. Javítás után ismételjétek meg az adott esetet, majd frissítsétek az eredményt és státuszt.
4. Az opcionális automatikus futtatáshoz zárjátok be a DOCX-et, repo-gyökérből PowerShellben futtassátok:

   ```powershell
   py -m pip install -r dokumentacio\teszteles\requirements-automatikus.txt
   py dokumentacio\teszteles\automatikus_funkcionalis_tesztek.py
   ```

   Ez helyi mock API-t használ, nem ír az éles adatbázisba; a T20 ezért nem igazolja az éles Worker/Supabase működését. Az automatikus futtató felülírja a CSV és a DOCX tesztstátuszait, ezért kézi eredmények rögzítése után ne futtassátok újra.

## 3. Adatbázis

Supabase Dashboard → **SQL Editor** → **New query**: futtassátok le külön-külön az alábbi két lekérdezést. Mindkét eredménytáblában válasszátok az **Export/Download CSV** lehetőséget, majd csatoljátok ide a két CSV-t. Rekordadatot vagy titkos kulcsot ne exportáljatok.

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
  conrelid::regclass as table_name,
  case contype
    when 'p' then 'PRIMARY KEY'
    when 'f' then 'FOREIGN KEY'
  end as constraint_type,
  pg_get_constraintdef(oid) as definition
from pg_constraint
where conrelid in (
  'public.pet_data'::regclass,
  'public.activity_log'::regclass,
  'public.user_guild_data'::regclass,
  'public.user_global_data'::regclass
)
  and contype in ('p', 'f')
order by table_name, constraint_type;
```

## 4. Csapatadatok

A DOCX címlapján töltsétek ki a csapattagok nevét, osztályt, iskolát és beadási dátumot; a 7. fejezet csapattáblájába írjátok be mindenki valódi feladatait.
