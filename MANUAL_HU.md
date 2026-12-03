# Energy Statistics plugin – telepítési és beállítási manuál

> Élő dokumentum: ezt a fájlt minden fejlesztési iterációban frissítjük.

## 1) Cél

Az integráció célja, hogy a Home Assistantban a fogyasztási statisztika számítása backend oldalon történjen, és a dashboard csak a kész output szenzorokat jelenítse meg.

Első referencia-profil: **Linky/Zlinky** (EDF és hasonló francia szerződésekhez).

## 2) Előfeltételek

- Működő Home Assistant rendszer.
- Elérhető energia szenzorok (tipikusan Zlinky), amelyek:
  - `device_class: energy`
  - `state_class: total_increasing`
  - mértékegység: `Wh` vagy `kWh`

## 3) Telepítés (manuális)

1. Másold be a [custom_components/energy_stats/](./custom_components/energy_stats/) mappát a HA config könyvtárad `custom_components` almappájába.
2. Indítsd újra a Home Assistantot.
3. Nyisd meg: **Settings → Devices & Services → Add Integration**.
4. Keresd meg: **Energy Statistics**.

## 3.1) Telepítés HACS-szal (custom repository)

1. HACS-ban menj az **Integrations** részre.
2. Nyisd meg a menüt, majd válaszd: **Custom repositories**.
3. Add hozzá a repository URL-t:
   - `https://github.com/biga156/HACS-Zlinky-EnergieStat`
4. Kategória: **Integration**.
5. Telepítsd az **Energy Statistics** csomagot HACS-ból, majd indítsd újra a Home Assistantot.

## 4) Beállítás a config flow-ban

Az integráció mezői (recipe-first):

- **Name**: tetszőleges név (pl. `Energy Statistics`).
- **Profile**: jelenleg `zlinky`.
- **Tariff recipe**: Single rate vagy HC/HP recept kiválasztása (flexible, 2+2, 3+3).\n- **Currency**: költség szenzorok pénzneme (alapértelmezés: EUR).\n- **Import HC sensors**: többválasztós legördülő entity lista.
- **Import HP sensors**: többválasztós legördülő entity lista.
- **Export HC/HP sensors** *(opcionális)*: ha van visszatáplálás mérés.
- **Battery charge/discharge sensors** *(opcionális)*: ha van akkumulátor és külön kumulatív töltés/kisütés mérés.\n- **Import general price**: Single rate receptnél kötelező (kWh ár).\n- **Import HC price / Import HP price**: HC/HP recepteknél kötelező (kWh ár).\n- **Export HC price / Export HP price** *(opcionális)*: export érték számításhoz.

## 5) Példa mappingok (Zlinky)

### 5.1 Klasszikus HC/HP (4 index példa)

- Import HC: `sensor.zlinky_tic_easf01, sensor.zlinky_tic_easf02`
- Import HP: `sensor.zlinky_tic_easf03, sensor.zlinky_tic_easf04`

### 5.2 Tempo / Zen Weekend jellegű szerződés

A szerződés-típusok index-kiosztása szolgáltató- és mérőkonfiguráció-függő lehet.  
A plugin oldalán a javasolt modell:

- **HC csoport**: minden olyan index, amely HC-ként számlázódik.
- **HP csoport**: minden olyan index, amely HP-ként számlázódik.

Így a plugin backend összesítője stabilan ugyanaz marad, csak az indexek csoportosítása változik.

## 6) Output szenzorok (dashboardhoz)

Névkonvenció:

- `sensor.energy_stats_<profile>_kwh_daily_hc`
- `sensor.energy_stats_<profile>_kwh_daily_hp`
- `sensor.energy_stats_<profile>_kwh_daily_total`
- `sensor.energy_stats_<profile>_kwh_daily_total_delta_abs`
- `sensor.energy_stats_<profile>_kwh_daily_total_delta_pct`

Ugyanez elérhető `weekly`, `monthly`, `yearly` periódusokra is.

Opcionális ágak:

- export: `..._export_hc|hp|total` + `..._export_total_delta_abs|pct`
- battery: `..._battery_charge|discharge`

## 7) Dashboard referencia

Referencia fájl:
- [Dashboards/Energy+_plugin_reference.yaml](./Dashboards/Energy+_plugin_reference.yaml)

Ez a nézet plugin outputokra épülő mintát ad:
- 30 napos napi oszlopdiagram
- 25 hetes heti oszlopdiagram
- 12 hónapos havi oszlopdiagram
- periódus-összehasonlító blokk

## 8) Hibakezelés és diagnosztika

Státusz szenzor:
- `sensor.energy_stats_<profile>_status`

Lehetséges állapotok:
- `ok`: nincs észlelt adatminőségi hiba
- `degraded`: van figyelmeztetés (`issues` attribútumban)

Tipikus hibaokok:
- `missing`
- `unavailable`
- `invalid_device_class`
- `invalid_state_class`
- `invalid_unit`
- `counter_reset`

## 9) Működési megjegyzések

- A százalékos eltérés csak akkor számolható, ha az előző periódus értéke nem nulla.
- A baseline és periódusállapot lokálisan tárolódik, ezért újratelepítés/entry törlés után a perióduslogika újrakezdheti a baseline építését.

## 10) Jövőbeli bővítési irányok (tervezett)

- Előre definiált szerződés-presettek (pl. Tempo variánsok).
- Bővebb export/import és akkumulátoros energiafolyam riportok.
- Több profil támogatása azonos output szerződéssel.

## 11) Konkrét mintakonfigurációk (recept)

> Fontos: a pontos index-hozzárendelés mindig a saját mérőd/szolgáltatód szerinti.

### 11.1 Tempo (tipikus példa)

- **Import HC sensors**: `sensor.zlinky_tic_easf01, sensor.zlinky_tic_easf03, sensor.zlinky_tic_easf05`
- **Import HP sensors**: `sensor.zlinky_tic_easf02, sensor.zlinky_tic_easf04, sensor.zlinky_tic_easf06`
- **Export HC sensors**: *(üres)*
- **Export HP sensors**: *(üres)*
- **Battery charge/discharge sensors**: *(üres)*

### 11.2 Zen Weekend (tipikus példa)

- **Import HC sensors**: `sensor.zlinky_tic_easf01, sensor.zlinky_tic_easf02`
- **Import HP sensors**: `sensor.zlinky_tic_easf03, sensor.zlinky_tic_easf04`
- **Export HC sensors**: *(üres)*
- **Export HP sensors**: *(üres)*
- **Battery charge/discharge sensors**: *(üres)*

### 11.3 Teljes példa (import + export + battery)

- **Import HC sensors**: `sensor.zlinky_tic_easf01, sensor.zlinky_tic_easf02`
- **Import HP sensors**: `sensor.zlinky_tic_easf03, sensor.zlinky_tic_easf04`
- **Export HC sensors**: `sensor.solar_export_hc_total`
- **Export HP sensors**: `sensor.solar_export_hp_total`
- **Battery charge sensors**: `sensor.battery_charge_total`
- **Battery discharge sensors**: `sensor.battery_discharge_total`

Javaslat első indulásra:
- először csak importtal indítsd,
- ha stabil az adat, utána add hozzá exportot,
- végül akkumulátort.


