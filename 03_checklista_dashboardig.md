# Checklist – dashboardig kész állapot

## A) Architektúra és setup
- [ ] Plugin könyvtárstruktúra létrehozva
- [ ] `manifest.json` és alap metadata kész
- [ ] Config flow működik
- [ ] Diagnosztikai státusz entitás elérhető

## B) Forrásmodell (Zlinky)
- [ ] EASF01..04 mapping rögzítve
- [ ] Forrás entitás validáció (`device_class`, `state_class`, unit)
- [ ] Hibaüzenetek érthetőek (invalid config, unavailable)

## C) Számítási motor
- [ ] Napi aggregátum HC/HP/Total kész
- [ ] Heti aggregátum HC/HP/Total kész
- [ ] Havi aggregátum HC/HP/Total kész
- [ ] Éves aggregátum HC/HP/Total kész
- [ ] Előző periódus összehasonlítás (abs, %) kész

## D) Output entitások
- [ ] Stabil névkonvenció implementálva
- [ ] Entitás attribútumok dokumentálva
- [ ] Unit normalizáció garantált (kWh)

## E) Dashboard (frontend)
- [ ] Frontend kizárólag plugin outputot használ
- [ ] Napi/Heti/Havi oszlopdiagramok működnek
- [ ] Összehasonlító tábla konzisztens a backend számítással
- [ ] Nincs üzleti logika Lovelace markdown sablonokban

## F) Teszt és üzemeltetés
- [ ] Alapeseti tesztek zöldek
- [ ] Edge case tesztek: `unknown/unavailable/reset`
- [ ] Telepítési leírás kész
- [ ] Verziózott release note kész
