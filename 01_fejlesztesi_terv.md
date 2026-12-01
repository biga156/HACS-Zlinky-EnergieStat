# Univerzális HA energia-statisztika plugin – fejlesztési terv

## 1) Cél
Home Assistanten belül egy újrahasznosítható, bővíthető, hosszú távon stabil energia-statisztika plugin létrehozása, ahol:
- a backend gyűjtés/számítás robusztus,
- a dashboard csak kondenzált adatokat jelenít meg,
- a modell más eszközökre is kiterjeszthető (nem csak Zlinky-re).

## 2) Fő elvek
- **Backend-first**: számítási logika nem a Lovelace YAML-ben.
- **Stabil entitás-azonosítók**: kerülni az entity-id driftet.
- **Forrás-alapú modell**: nyers mérőkből (total_increasing) periodikus delta számítás.
- **Bővíthetőség**: profil-alapú eszközmapping (Zlinky mint első profil).
- **Hibatűrés és megfigyelhetőség**: diagnosztikai szenzorok + logolható állapot.

## 3) Scope (MVP)
### Benne van
- Custom integration (HACS-kompatibilis) váz + config flow.
- Zlinky profil (EASF01..04) támogatás.
- Napi/heti/havi/éves aggregátumok (kWh).
- Period-over-period összehasonlítás (aktuális vs előző periódus).
- Kondenzált output szenzorok dashboardhoz.
- Referencia Lovelace nézet(ek) a plugin outputjára.

### Nincs benne (MVP után)
- Komplex ML predikciók.
- Több telephely/multi-tenant riporting.
- Külső BI stack kötelező bevezetése.

## 4) Cél architektúra
1. **Forrás entitások**
   - pl. `sensor.zlinky_tic_easf01..04`
2. **Validációs réteg**
   - unit, `device_class`, `state_class`, elérhetőség
3. **Számítási réteg**
   - periodikus delta + HC/HP/Total aggregáció
4. **Publikációs réteg**
   - stabil, névkonvenció szerinti output szenzorok
5. **Dashboard réteg**
   - kizárólag plugin outputokra támaszkodik

## 5) Output entitás-stratégia (javaslat)
- `sensor.energy_stats_<profile>_kwh_daily_hc`
- `sensor.energy_stats_<profile>_kwh_daily_hp`
- `sensor.energy_stats_<profile>_kwh_daily_total`
- ugyanígy `weekly`, `monthly`, `yearly`
- összehasonlító metrikák:
  - `..._delta_abs`
  - `..._delta_pct`

## 6) Minőségi követelmények
- Dokumentált fallback kezelés (`unknown`, `unavailable`, nullák).
- Egységkonverzió explicit (Wh ↔ kWh).
- Tesztelhető, reprodukálható számítási útvonal.
- Dashboard oldalon minimális sablonlogika.

## 7) Kockázatok és kezelésük
- **Entity-id változás**: profil újra-mappelés + diagnosztika.
- **Statisztika késleltetés**: dokumentált várható viselkedés.
- **Historikus hiány induláskor**: baseline/induló állapot kezelés.
- **Későbbi külső backend igény**: opcionális export interfész fenntartása.

## 8) Deliverable-ek
- plugin mappa és működő skeleton
- Zlinky profil implementáció
- számított kondenzált szenzorok
- referencia dashboard YAML szekció
- telepítési + üzemeltetési dokumentáció
