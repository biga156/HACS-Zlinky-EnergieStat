# Energy Statistics (MVP)

Home Assistant custom integration for backend-first energy statistics, with a first profile for Zlinky/Linky style cumulative counters.

## Features (MVP)

- Config-flow based setup.
- Zlinky profile input model (HC/HP import, optional export, optional battery charge/discharge).
- Periodic aggregation from `total_increasing` energy sensors:
  - daily / weekly / monthly / yearly
  - HC / HP / Total (kWh)
- Current vs previous period comparison:
  - absolute delta (`kWh`)
  - percentage delta (`%`)
- Diagnostics status sensor with issue list.

## Installation

1. Copy [energy_stats/](/custom_components/energy_stats/) into your HA config folder under `custom_components`.
2. Restart Home Assistant.
3. Go to **Settings → Devices & Services → Add Integration**.
4. Search for **Energy Statistics**.
5. Add your source entities as comma-separated sensor entity IDs.

Detailed manuals:
- English (default): [MANUAL.md](/MANUAL.md)
- Hungarian: [MANUAL_HU.md](/MANUAL_HU.md)
- French: [MANUAL_FR.md](/MANUAL_FR.md)

HACS source repository:
- `https://github.com/biga156/HACS-Zlinky-EnergieStat.git`

## Zlinky example mapping

- Import HC: `sensor.zlinky_tic_easf01, sensor.zlinky_tic_easf02`
- Import HP: `sensor.zlinky_tic_easf03, sensor.zlinky_tic_easf04`

## Output naming convention

Entity IDs are suggested with this stable convention:

- `sensor.energy_stats_<profile>_kwh_daily_hc`
- `sensor.energy_stats_<profile>_kwh_daily_hp`
- `sensor.energy_stats_<profile>_kwh_daily_total`
- `sensor.energy_stats_<profile>_kwh_daily_total_delta_abs`
- `sensor.energy_stats_<profile>_kwh_daily_total_delta_pct`

And similarly for `weekly`, `monthly`, and `yearly`.

Optional configured branches add:

- export: `..._export_hc|hp|total` and `..._export_total_delta_abs|pct`
- battery: `..._battery_charge|discharge`

## Validation requirements for source sensors

Every configured source sensor must have:

- `device_class: energy`
- `state_class: total_increasing`
- unit `Wh` or `kWh`

Invalid or unavailable sources are surfaced in the status sensor attributes.

## How to extend to a new profile

1. Keep the same backend model: source groups (import/export/battery) and period baselines.
2. Create new contract/entity mapping presets in config guidance.
3. Add profile-level defaults for naming/mapping while preserving output sensor contracts.
4. Reuse the same dashboard cards with the same output entities.
