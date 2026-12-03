# Energy Statistics plugin – installation and configuration manual

> Living document: this file should be updated continuously during development iterations.

## 1) Goal

The integration is designed to calculate energy statistics in the Home Assistant backend, while the dashboard only displays finalized output entities.

First reference profile: **Linky/Zlinky** (for EDF and similar French contracts).

## 2) Prerequisites

- A working Home Assistant instance.
- Available energy sensors (typically Zlinky) that expose:
  - `device_class: energy`
  - `state_class: total_increasing`
  - unit: `Wh` or `kWh`

## 3) Installation (manual)

1. Copy the [custom_components/energy_stats/](./custom_components/energy_stats/) folder into your Home Assistant config under `custom_components`.
2. Restart Home Assistant.
3. Open **Settings → Devices & Services → Add Integration**.
4. Search for **Energy Statistics**.

## 3.1) Installation via HACS (custom repository)

1. In HACS, go to **Integrations**.
2. Open the menu and choose **Custom repositories**.
3. Add repository URL:
   - `https://github.com/biga156/HACS-Zlinky-EnergieStat`
4. Category: **Integration**.
5. Install **Energy Statistics** from HACS, then restart Home Assistant.

## 4) Configuration in config flow

Integration fields (recipe-first):

- **Name**: any name (for example `Energy Statistics`).
- **Profile**: currently `zlinky`.
- **Tariff recipe**: select Single rate or HC/HP recipe (flexible, 2+2, 3+3).\n- **Currency**: currency for cost sensors (default: EUR).\n- **Import HC sensors**: multi-select dropdown of entity IDs.
- **Import HP sensors**: multi-select dropdown of entity IDs.
- **Export HC/HP sensors** *(optional)*: if export/feed-in metering exists.
- **Battery charge/discharge sensors** *(optional)*: if a battery system provides cumulative charge/discharge meters.\n- **Import general price**: required for Single rate recipe (price per kWh).\n- **Import HC price / Import HP price**: required for HC/HP recipes (price per kWh).\n- **Export HC price / Export HP price** *(optional)*: used for export value calculation.

## 5) Example mappings (Zlinky)

### 5.1 Classic HC/HP (4-index example)

- Import HC: `sensor.zlinky_tic_easf01, sensor.zlinky_tic_easf02`
- Import HP: `sensor.zlinky_tic_easf03, sensor.zlinky_tic_easf04`

### 5.2 Tempo / Zen Weekend style contracts

Index allocation depends on provider and meter configuration.  
Recommended plugin model:

- **HC group**: every index billed as HC.
- **HP group**: every index billed as HP.

This keeps backend aggregation stable while only index grouping changes.

## 6) Output sensors (for dashboards)

Naming convention:

- `sensor.energy_stats_<profile>_kwh_daily_hc`
- `sensor.energy_stats_<profile>_kwh_daily_hp`
- `sensor.energy_stats_<profile>_kwh_daily_total`
- `sensor.energy_stats_<profile>_kwh_daily_total_delta_abs`
- `sensor.energy_stats_<profile>_kwh_daily_total_delta_pct`

The same exists for `weekly`, `monthly`, and `yearly` periods.

Optional branches:

- export: `..._export_hc|hp|total` + `..._export_total_delta_abs|pct`
- battery: `..._battery_charge|discharge`

## 7) Dashboard reference

Reference file:
- [Dashboards/Energy+_plugin_reference.yaml](./Dashboards/Energy+_plugin_reference.yaml)

This view demonstrates a plugin-output-only layout:
- daily bar chart (30 days)
- weekly bar chart (25 weeks)
- monthly bar chart (12 months)
- period comparison block

## 8) Error handling and diagnostics

Status sensor:
- `sensor.energy_stats_<profile>_status`

Possible states:
- `ok`: no detected data quality issue
- `degraded`: warnings exist (see `issues` attribute)

Common issue reasons:
- `missing`
- `unavailable`
- `invalid_device_class`
- `invalid_state_class`
- `invalid_unit`
- `counter_reset`

## 9) Operational notes

- Percentage delta is only available when previous period value is non-zero.
- Baselines and period state are stored locally; after reinstalling/removing the config entry, baseline build-up starts again.

## 10) Planned extension directions

- Predefined contract presets (for example Tempo variants).
- Richer import/export and battery energy flow reporting.
- Additional profiles while preserving the same output contract.

## 11) Concrete example configurations (recipes)

> Important: exact index assignment always depends on your own meter/provider setup.

### 11.1 Tempo (typical example)

- **Import HC sensors**: `sensor.zlinky_tic_easf01, sensor.zlinky_tic_easf03, sensor.zlinky_tic_easf05`
- **Import HP sensors**: `sensor.zlinky_tic_easf02, sensor.zlinky_tic_easf04, sensor.zlinky_tic_easf06`
- **Export HC sensors**: *(empty)*
- **Export HP sensors**: *(empty)*
- **Battery charge/discharge sensors**: *(empty)*

### 11.2 Zen Weekend (typical example)

- **Import HC sensors**: `sensor.zlinky_tic_easf01, sensor.zlinky_tic_easf02`
- **Import HP sensors**: `sensor.zlinky_tic_easf03, sensor.zlinky_tic_easf04`
- **Export HC sensors**: *(empty)*
- **Export HP sensors**: *(empty)*
- **Battery charge/discharge sensors**: *(empty)*

### 11.3 Full example (import + export + battery)

- **Import HC sensors**: `sensor.zlinky_tic_easf01, sensor.zlinky_tic_easf02`
- **Import HP sensors**: `sensor.zlinky_tic_easf03, sensor.zlinky_tic_easf04`
- **Export HC sensors**: `sensor.solar_export_hc_total`
- **Export HP sensors**: `sensor.solar_export_hp_total`
- **Battery charge sensors**: `sensor.battery_charge_total`
- **Battery discharge sensors**: `sensor.battery_discharge_total`

Recommended rollout sequence:
- start with import only,
- add export once stable,
- then add battery.


