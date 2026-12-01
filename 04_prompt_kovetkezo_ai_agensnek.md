# Prompt a következő AI ágensnek

Te egy AI assistant vagy Copilot SDK környezetben.  
Feladatod: Home Assistanthez készíts egy **újrahasznosítható energia-statisztika plugin MVP-t**, backend-first megközelítéssel, úgy hogy a dashboard csak prezentáció legyen.

## Kontekstus
- Aktuális workspace: Home Assistant konfigurációs projekt.
- Létező dashboard fájl: `Iranyitopultok/Energia+_v3.yaml` (frontend referencia, jelenleg részben legacy logikával).
- Első célprofil: **Zlinky** (EASF01..04 kumulatív mérők).

## Kötelező elvek
1. A számítási logikát vidd backend/integráció rétegbe.
2. Lovelace oldal csak kondenzált output entitásokat használjon.
3. Stabil és dokumentált entity naming.
4. Bővíthető architektúra (később más eszközprofilokhoz).

## MVP scope
1. HACS-kompatibilis custom integration skeleton.
2. Zlinky forrásprofil validáció:
   - total_increasing,
   - energy device class,
   - unit kezelés.
3. Aggregációk:
   - napi/heti/havi/éves HC/HP/Total (kWh),
   - aktuális vs előző periódus (abs + %).
4. Publikált output szenzorok:
   - konzisztens prefix és nevezés.
5. Referencia dashboard blokk:
   - 30 nap / 25 hét / 12 hónap oszlopdiagram,
   - compare tábla backend outputból.

## Elvárt outputok
- Plugin könyvtárstruktúra.
- Implementált MVP komponensek.
- Rövid telepítési útmutató.
- Rövid „hogyan bővítsük új eszközprofilra” leírás.

## Döntési irányok (ha választani kell)
- Egyszerű, stabil, auditálható megoldás előnyben.
- Kerüld a dashboard oldali összetett Jinja számolásokat.
- Minden kritikus számításnál kezeld az `unknown/unavailable` eseteket.

## Elfogadási kritériumok
- A dashboard értékei kizárólag plugin outputból jönnek.
- Periódusos aggregátumok konzisztensen működnek.
- Kód és dokumentáció alapján új környezetben reprodukálható.
