# Fejlesztési timeline (MVP → dashboard)

## Fázis 0 – Előkészítés (0.5 nap)
- Célok, naming, scope véglegesítése.
- Forrás entitások és tarifalogika rögzítése.
- Sikerkritériumok elfogadása.

## Fázis 1 – Plugin skeleton (1 nap)
- HACS-kompatibilis custom integration váz.
- `manifest`, `config_flow`, alap diagnosztikai entitás.
- Minimális lokális futás/teszt.

## Fázis 2 – Zlinky profil és validáció (1–1.5 nap)
- EASF01..04 mapping.
- `device_class`, `state_class`, unit ellenőrzés.
- Hibaállapotok és figyelmeztetések.

## Fázis 3 – Aggregációs motor (2 nap)
- Napi/heti/havi/éves kWh aggregátum.
- HC/HP/Total bontás.
- Aktuális vs előző periódus (abs + %).

## Fázis 4 – Publikált output szenzorok (1 nap)
- Stabil output névkonvenció implementálása.
- Frissítési stratégia és state/attribútum modell.

## Fázis 5 – Dashboard referencia (1 nap)
- Statisztika fül új, backend-output alapú változata.
- 30 nap / 25 hét / 12 hónap oszlopdiagramok.
- Periodusváltás + összehasonlító blokk.

## Fázis 6 – Teszt, hardening, dokumentáció (1–1.5 nap)
- Szenáriótesztek (reset, unavailable, unit mismatch).
- Telepítési útmutató.
- Üzemeltetési checklist.

## Összesített becslés
**~7–8.5 munkanap** (egy fejlesztővel, MVP terjedelemben).

## Mérföldkövek
1. M1: skeleton fut
2. M2: Zlinky profil valid
3. M3: aggregáció és compare kész
4. M4: dashboard backend-outputról megy
5. M5: release candidate dokumentációval
