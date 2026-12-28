# Beadás előtti teendők

## Végleges PDF-export

A végleges DOCX átnézése után exportáljátok PDF-be, és ellenőrizzétek, hogy a dokumentum legfeljebb 30 oldalas, a képek pedig jól láthatók.

## Cloudflare Worker biztonságának rendezése

A Cloudflare-ben futó Worker nyilvános adatíró végpontjai jelenleg nem ellenőrzik a hívó személyazonosságát és jogosultságát. A szolgáltatási kulcs szerveroldali tárolása önmagában nem akadályozza meg a jogosulatlan adatírást. A Workerben szerveroldali hitelesítést, jogosultság-ellenőrzést és adatvalidációt kell bevezetni, majd a javított változatot telepíteni Cloudflare-re. A repóból törölt helyi forrásfájl nem módosítja a már telepített Worker működését.
