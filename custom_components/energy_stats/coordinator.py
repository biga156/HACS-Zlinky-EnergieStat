"""Data update coordinator for Energy Stats."""

from __future__ import annotations

from datetime import datetime, timedelta
import logging
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfEnergy
from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .const import (
    CONF_CURRENCY,
    CONF_BATTERY_CHARGE_ENTITIES,
    CONF_BATTERY_DISCHARGE_ENTITIES,
    CONF_EXPORT_HC_ENTITIES,
    CONF_EXPORT_HC_PRICE,
    CONF_EXPORT_HP_ENTITIES,
    CONF_EXPORT_HP_PRICE,
    CONF_IMPORT_GENERAL_PRICE,
    CONF_IMPORT_HC_ENTITIES,
    CONF_IMPORT_HC_PRICE,
    CONF_IMPORT_HP_ENTITIES,
    CONF_IMPORT_HP_PRICE,
    CONF_NAME,
    CONF_TARIFF_RECIPE,
    DEFAULT_CURRENCY,
    DEFAULT_TARIFF_RECIPE,
    DOMAIN,
    PERIODS,
    UPDATE_INTERVAL_SECONDS,
)

_LOGGER = logging.getLogger(__name__)


def _parse_entity_list(value: Any) -> list[str]:
    """Parse list-based config values from options/data."""
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    if isinstance(value, str):
        return [item.strip() for item in value.replace("\n", ",").split(",") if item.strip()]
    return []


def _parse_price(value: Any) -> float | None:
    """Parse optional price value."""
    if value in (None, ""):
        return None
    try:
        parsed = float(value)
    except (TypeError, ValueError):
        return None
    if parsed < 0:
        return None
    return parsed


def _period_key(period: str, now: datetime) -> str:
    """Return a stable period key for the current timestamp."""
    if period == "day":
        return now.date().isoformat()
    if period == "week":
        iso = now.isocalendar()
        return f"{iso.year}-W{iso.week:02d}"
    if period == "month":
        return f"{now.year}-{now.month:02d}"
    if period == "year":
        return str(now.year)
    raise ValueError(f"Unsupported period: {period}")


class EnergyStatsCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Coordinate periodic updates for Energy Stats."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        """Initialize coordinator."""
        self.hass = hass
        self.entry = entry
        self._store: Store[dict[str, Any]] = Store(hass, 1, f"{DOMAIN}_{entry.entry_id}.json")
        self._state: dict[str, Any] = {"periods": {}}
        self._last_issues: list[str] = []

        config = {**entry.data, **entry.options}
        self.name = config.get(CONF_NAME, entry.title)
        self.tariff_recipe = str(config.get(CONF_TARIFF_RECIPE, DEFAULT_TARIFF_RECIPE))
        self.currency = str(config.get(CONF_CURRENCY, DEFAULT_CURRENCY))
        self.import_hc_entities = _parse_entity_list(config.get(CONF_IMPORT_HC_ENTITIES))
        self.import_hp_entities = _parse_entity_list(config.get(CONF_IMPORT_HP_ENTITIES))
        self.export_hc_entities = _parse_entity_list(config.get(CONF_EXPORT_HC_ENTITIES))
        self.export_hp_entities = _parse_entity_list(config.get(CONF_EXPORT_HP_ENTITIES))
        self.battery_charge_entities = _parse_entity_list(
            config.get(CONF_BATTERY_CHARGE_ENTITIES)
        )
        self.battery_discharge_entities = _parse_entity_list(
            config.get(CONF_BATTERY_DISCHARGE_ENTITIES)
        )
        self.import_general_price = _parse_price(config.get(CONF_IMPORT_GENERAL_PRICE))
        self.import_hc_price = _parse_price(config.get(CONF_IMPORT_HC_PRICE))
        self.import_hp_price = _parse_price(config.get(CONF_IMPORT_HP_PRICE))
        self.export_hc_price = _parse_price(config.get(CONF_EXPORT_HC_PRICE))
        self.export_hp_price = _parse_price(config.get(CONF_EXPORT_HP_PRICE))

        self.has_export = bool(self.export_hc_entities or self.export_hp_entities)
        self.has_battery = bool(
            self.battery_charge_entities or self.battery_discharge_entities
        )

        super().__init__(
            hass,
            logger=_LOGGER,
            name=f"{DOMAIN}_{entry.entry_id}",
            update_interval=timedelta(seconds=UPDATE_INTERVAL_SECONDS),
        )

    async def async_initialize(self) -> None:
        """Load persisted baseline state."""
        stored = await self._store.async_load()
        if isinstance(stored, dict):
            self._state = stored
        if "periods" not in self._state:
            self._state["periods"] = {}

    def _read_group_kwh(self, entity_ids: list[str], issues: list[str]) -> float | None:
        """Read a list of total-increasing energy entities and return kWh sum."""
        if not entity_ids:
            return 0.0

        values: list[float] = []
        for entity_id in entity_ids:
            state = self.hass.states.get(entity_id)
            if state is None:
                issues.append(f"{entity_id}:missing")
                return None
            if state.state in ("unknown", "unavailable"):
                issues.append(f"{entity_id}:unavailable")
                return None
            if state.attributes.get("device_class") != SensorDeviceClass.ENERGY:
                issues.append(f"{entity_id}:invalid_device_class")
                return None
            if state.attributes.get("state_class") != SensorStateClass.TOTAL_INCREASING:
                issues.append(f"{entity_id}:invalid_state_class")
                return None

            unit = state.attributes.get("unit_of_measurement")
            try:
                raw_value = float(state.state)
            except ValueError:
                issues.append(f"{entity_id}:non_numeric")
                return None

            if unit == UnitOfEnergy.KILO_WATT_HOUR:
                values.append(raw_value)
            elif unit == UnitOfEnergy.WATT_HOUR:
                values.append(raw_value / 1000)
            else:
                issues.append(f"{entity_id}:invalid_unit")
                return None
        return sum(values)

    @staticmethod
    def _compute_total(
        first: float | None,
        second: float | None,
        first_configured: bool,
        second_configured: bool,
    ) -> float | None:
        """Compute total while keeping unavailable configured branches strict."""
        if first_configured and first is None:
            return None
        if second_configured and second is None:
            return None
        if not first_configured and not second_configured:
            return None
        return (first or 0.0) + (second or 0.0)

    def _roll_and_compute_period(
        self,
        period_name: str,
        period_key: str,
        raw_totals: dict[str, float | None],
        issues: list[str],
    ) -> dict[str, Any]:
        """Update baseline state for one period and compute current deltas."""
        periods = self._state.setdefault("periods", {})
        period_state = periods.setdefault(period_name, {"key": None, "start": {}, "previous": {}})
        start = period_state.setdefault("start", {})
        previous = period_state.setdefault("previous", {})

        old_key = period_state.get("key")
        if old_key is None:
            period_state["key"] = period_key
            for metric, value in raw_totals.items():
                if value is not None:
                    start[metric] = value
        elif old_key != period_key:
            for metric, current_value in raw_totals.items():
                start_value = start.get(metric)
                if current_value is None or start_value is None:
                    continue
                ended = current_value - start_value
                if ended < 0:
                    ended = 0.0
                    issues.append(f"{metric}:reset_during_period_rollover")
                previous[metric] = ended
                start[metric] = current_value
            period_state["key"] = period_key

        current: dict[str, float | None] = {}
        for metric, current_value in raw_totals.items():
            start_value = start.get(metric)
            if current_value is None or start_value is None:
                current[metric] = None
                continue
            delta = current_value - start_value
            if delta < 0:
                issues.append(f"{metric}:counter_reset")
                start[metric] = current_value
                delta = 0.0
            current[metric] = delta

        return {
            "current": current,
            "previous": dict(previous),
        }

    async def _async_update_data(self) -> dict[str, Any]:
        """Fetch, validate and aggregate current energy data."""
        issues: list[str] = []
        now = dt_util.now()

        import_hc = self._read_group_kwh(self.import_hc_entities, issues)
        import_hp = self._read_group_kwh(self.import_hp_entities, issues)
        export_hc = self._read_group_kwh(self.export_hc_entities, issues)
        export_hp = self._read_group_kwh(self.export_hp_entities, issues)
        battery_charge = self._read_group_kwh(self.battery_charge_entities, issues)
        battery_discharge = self._read_group_kwh(self.battery_discharge_entities, issues)

        raw_totals: dict[str, float | None] = {
            "import_hc": import_hc,
            "import_hp": import_hp,
            "import_total": self._compute_total(
                import_hc,
                import_hp,
                bool(self.import_hc_entities),
                bool(self.import_hp_entities),
            ),
            "export_hc": export_hc,
            "export_hp": export_hp,
            "export_total": self._compute_total(
                export_hc,
                export_hp,
                bool(self.export_hc_entities),
                bool(self.export_hp_entities),
            ),
            "battery_charge": battery_charge,
            "battery_discharge": battery_discharge,
        }

        if raw_totals["import_total"] is None:
            raise UpdateFailed(
                "No valid import totals available. Check entity availability, unit, "
                "device_class=energy and state_class=total_increasing."
            )

        periods_data: dict[str, Any] = {}
        for public_period, period_kind in PERIODS.items():
            key = _period_key(period_kind, now)
            period_result = self._roll_and_compute_period(public_period, key, raw_totals, issues)
            current = period_result["current"]
            previous = period_result["previous"]

            import_total_now = current.get("import_total")
            import_total_prev = previous.get("import_total")
            export_total_now = current.get("export_total")
            export_total_prev = previous.get("export_total")

            import_abs = (
                None
                if import_total_now is None or import_total_prev is None
                else import_total_now - import_total_prev
            )
            import_pct = (
                None
                if import_abs is None or import_total_prev == 0
                else (import_abs / import_total_prev) * 100
            )
            export_abs = (
                None
                if export_total_now is None or export_total_prev is None
                else export_total_now - export_total_prev
            )
            export_pct = (
                None
                if export_abs is None or export_total_prev == 0
                else (export_abs / export_total_prev) * 100
            )

            import_cost: float | None
            if self.tariff_recipe == "single_rate":
                import_cost = (
                    None
                    if import_total_now is None or self.import_general_price is None
                    else import_total_now * self.import_general_price
                )
            else:
                import_cost = (
                    None
                    if current.get("import_hc") is None
                    or current.get("import_hp") is None
                    or self.import_hc_price is None
                    or self.import_hp_price is None
                    else (current["import_hc"] * self.import_hc_price)
                    + (current["import_hp"] * self.import_hp_price)
                )

            export_hc_value = (
                None
                if current.get("export_hc") is None or self.export_hc_price is None
                else current["export_hc"] * self.export_hc_price
            )
            export_hp_value = (
                None
                if current.get("export_hp") is None or self.export_hp_price is None
                else current["export_hp"] * self.export_hp_price
            )

            export_value = self._compute_total(
                export_hc_value,
                export_hp_value,
                bool(self.export_hc_entities),
                bool(self.export_hp_entities),
            )
            if not self.has_export:
                export_value = None

            net_cost = (
                None
                if import_cost is None
                else import_cost - (export_value or 0.0)
            )

            periods_data[public_period] = {
                "import": {
                    "hc": current.get("import_hc"),
                    "hp": current.get("import_hp"),
                    "total": import_total_now,
                },
                "export": {
                    "hc": current.get("export_hc"),
                    "hp": current.get("export_hp"),
                    "total": export_total_now,
                },
                "battery": {
                    "charge": current.get("battery_charge"),
                    "discharge": current.get("battery_discharge"),
                },
                "compare": {
                    "import_total": {"abs": import_abs, "pct": import_pct},
                    "export_total": {"abs": export_abs, "pct": export_pct},
                },
                "cost": {
                    "import": import_cost,
                    "export": export_value,
                    "net": net_cost,
                },
            }

        await self._store.async_save(self._state)
        self._last_issues = issues

        return {
            "status": "degraded" if issues else "ok",
            "issues": issues,
            "profile": self.entry.data.get("profile", "unknown"),
            "tariff_recipe": self.tariff_recipe,
            "currency": self.currency,
            "periods": periods_data,
            "raw_totals": raw_totals,
            "has_export": self.has_export,
            "has_battery": self.has_battery,
        }
