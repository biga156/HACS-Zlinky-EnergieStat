"""Sensor platform for Energy Stats."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import PERCENTAGE, UnitOfEnergy
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import slugify

from .const import DOMAIN, PERIODS
from .coordinator import EnergyStatsCoordinator


@dataclass(frozen=True, kw_only=True)
class EnergyStatsSensorDescription(SensorEntityDescription):
    """Describe Energy Stats sensor."""

    section: str
    metric: str
    period: str
    suffix: str


def _build_sensor_descriptions(
    include_export: bool, include_battery: bool
) -> list[EnergyStatsSensorDescription]:
    descriptions: list[EnergyStatsSensorDescription] = []
    period_labels = {
        "daily": "Daily",
        "weekly": "Weekly",
        "monthly": "Monthly",
        "yearly": "Yearly",
    }

    for period in PERIODS:
        label = period_labels[period]
        descriptions.extend(
            [
                EnergyStatsSensorDescription(
                    key=f"kwh_{period}_hc",
                    name=f"{label} HC",
                    native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
                    device_class=SensorDeviceClass.ENERGY,
                    state_class=SensorStateClass.MEASUREMENT,
                    section="import",
                    metric="hc",
                    period=period,
                    suffix=f"kwh_{period}_hc",
                ),
                EnergyStatsSensorDescription(
                    key=f"kwh_{period}_hp",
                    name=f"{label} HP",
                    native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
                    device_class=SensorDeviceClass.ENERGY,
                    state_class=SensorStateClass.MEASUREMENT,
                    section="import",
                    metric="hp",
                    period=period,
                    suffix=f"kwh_{period}_hp",
                ),
                EnergyStatsSensorDescription(
                    key=f"kwh_{period}_total",
                    name=f"{label} Total",
                    native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
                    device_class=SensorDeviceClass.ENERGY,
                    state_class=SensorStateClass.MEASUREMENT,
                    section="import",
                    metric="total",
                    period=period,
                    suffix=f"kwh_{period}_total",
                ),
                EnergyStatsSensorDescription(
                    key=f"kwh_{period}_total_delta_abs",
                    name=f"{label} Total Delta (abs)",
                    native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
                    state_class=SensorStateClass.MEASUREMENT,
                    section="compare_import",
                    metric="abs",
                    period=period,
                    suffix=f"kwh_{period}_total_delta_abs",
                ),
                EnergyStatsSensorDescription(
                    key=f"kwh_{period}_total_delta_pct",
                    name=f"{label} Total Delta (%)",
                    native_unit_of_measurement=PERCENTAGE,
                    state_class=SensorStateClass.MEASUREMENT,
                    section="compare_import",
                    metric="pct",
                    period=period,
                    suffix=f"kwh_{period}_total_delta_pct",
                ),
                EnergyStatsSensorDescription(
                    key=f"{period}_import_cost",
                    name=f"{label} Import Cost",
                    device_class=SensorDeviceClass.MONETARY,
                    state_class=SensorStateClass.MEASUREMENT,
                    section="cost",
                    metric="import",
                    period=period,
                    suffix=f"{period}_import_cost",
                ),
                EnergyStatsSensorDescription(
                    key=f"{period}_export_value",
                    name=f"{label} Export Value",
                    device_class=SensorDeviceClass.MONETARY,
                    state_class=SensorStateClass.MEASUREMENT,
                    section="cost",
                    metric="export",
                    period=period,
                    suffix=f"{period}_export_value",
                ),
                EnergyStatsSensorDescription(
                    key=f"{period}_net_cost",
                    name=f"{label} Net Cost",
                    device_class=SensorDeviceClass.MONETARY,
                    state_class=SensorStateClass.MEASUREMENT,
                    section="cost",
                    metric="net",
                    period=period,
                    suffix=f"{period}_net_cost",
                ),
            ]
        )

        if include_export:
            descriptions.extend(
                [
                    EnergyStatsSensorDescription(
                        key=f"kwh_{period}_export_hc",
                        name=f"{label} Export HC",
                        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
                        device_class=SensorDeviceClass.ENERGY,
                        state_class=SensorStateClass.MEASUREMENT,
                        section="export",
                        metric="hc",
                        period=period,
                        suffix=f"kwh_{period}_export_hc",
                    ),
                    EnergyStatsSensorDescription(
                        key=f"kwh_{period}_export_hp",
                        name=f"{label} Export HP",
                        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
                        device_class=SensorDeviceClass.ENERGY,
                        state_class=SensorStateClass.MEASUREMENT,
                        section="export",
                        metric="hp",
                        period=period,
                        suffix=f"kwh_{period}_export_hp",
                    ),
                    EnergyStatsSensorDescription(
                        key=f"kwh_{period}_export_total",
                        name=f"{label} Export Total",
                        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
                        device_class=SensorDeviceClass.ENERGY,
                        state_class=SensorStateClass.MEASUREMENT,
                        section="export",
                        metric="total",
                        period=period,
                        suffix=f"kwh_{period}_export_total",
                    ),
                    EnergyStatsSensorDescription(
                        key=f"kwh_{period}_export_total_delta_abs",
                        name=f"{label} Export Delta (abs)",
                        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
                        state_class=SensorStateClass.MEASUREMENT,
                        section="compare_export",
                        metric="abs",
                        period=period,
                        suffix=f"kwh_{period}_export_total_delta_abs",
                    ),
                    EnergyStatsSensorDescription(
                        key=f"kwh_{period}_export_total_delta_pct",
                        name=f"{label} Export Delta (%)",
                        native_unit_of_measurement=PERCENTAGE,
                        state_class=SensorStateClass.MEASUREMENT,
                        section="compare_export",
                        metric="pct",
                        period=period,
                        suffix=f"kwh_{period}_export_total_delta_pct",
                    ),
                ]
            )

        if include_battery:
            descriptions.extend(
                [
                    EnergyStatsSensorDescription(
                        key=f"kwh_{period}_battery_charge",
                        name=f"{label} Battery Charge",
                        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
                        device_class=SensorDeviceClass.ENERGY,
                        state_class=SensorStateClass.MEASUREMENT,
                        section="battery",
                        metric="charge",
                        period=period,
                        suffix=f"kwh_{period}_battery_charge",
                    ),
                    EnergyStatsSensorDescription(
                        key=f"kwh_{period}_battery_discharge",
                        name=f"{label} Battery Discharge",
                        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
                        device_class=SensorDeviceClass.ENERGY,
                        state_class=SensorStateClass.MEASUREMENT,
                        section="battery",
                        metric="discharge",
                        period=period,
                        suffix=f"kwh_{period}_battery_discharge",
                    ),
                ]
            )
    return descriptions


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Energy Stats sensors from a config entry."""
    coordinator: EnergyStatsCoordinator = hass.data[DOMAIN][entry.entry_id]
    descriptions = _build_sensor_descriptions(
        include_export=coordinator.has_export,
        include_battery=coordinator.has_battery,
    )

    entities: list[SensorEntity] = [
        EnergyStatsStatusSensor(coordinator, entry),
        *[EnergyStatsMetricSensor(coordinator, entry, description) for description in descriptions],
    ]
    async_add_entities(entities)


class EnergyStatsBaseEntity(CoordinatorEntity[EnergyStatsCoordinator]):
    """Base entity for Energy Stats sensors."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: EnergyStatsCoordinator, entry: ConfigEntry) -> None:
        """Initialize the entity."""
        super().__init__(coordinator)
        self._entry = entry
        self._profile_slug = slugify(entry.data.get("profile", "profile"))
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.title,
            manufacturer="Custom",
            model="Energy Statistics",
        )


class EnergyStatsStatusSensor(EnergyStatsBaseEntity, SensorEntity):
    """Diagnostics/status sensor."""

    def __init__(self, coordinator: EnergyStatsCoordinator, entry: ConfigEntry) -> None:
        """Initialize status sensor."""
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_status"
        self._attr_name = "Status"
        self._attr_suggested_object_id = f"energy_stats_{self._profile_slug}_status"
        self.entity_id = f"sensor.energy_stats_{self._profile_slug}_status"
        self._attr_icon = "mdi:heart-pulse"

    @property
    def native_value(self) -> str:
        """Return sensor state."""
        return self.coordinator.data.get("status", "unknown")

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return additional attributes."""
        return {"issues": self.coordinator.data.get("issues", [])}


class EnergyStatsMetricSensor(EnergyStatsBaseEntity, SensorEntity):
    """Numerical metric sensor."""

    entity_description: EnergyStatsSensorDescription

    def __init__(
        self,
        coordinator: EnergyStatsCoordinator,
        entry: ConfigEntry,
        description: EnergyStatsSensorDescription,
    ) -> None:
        """Initialize metric sensor."""
        super().__init__(coordinator, entry)
        self.entity_description = description
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"
        self._attr_name = description.name
        self._attr_suggested_object_id = (
            f"energy_stats_{self._profile_slug}_{description.suffix}"
        )
        self.entity_id = f"sensor.energy_stats_{self._profile_slug}_{description.suffix}"

    @property
    def native_value(self) -> float | None:
        """Return value from coordinator payload."""
        period_data = self.coordinator.data.get("periods", {}).get(self.entity_description.period, {})

        if self.entity_description.section == "import":
            value = period_data.get("import", {}).get(self.entity_description.metric)
        elif self.entity_description.section == "export":
            value = period_data.get("export", {}).get(self.entity_description.metric)
        elif self.entity_description.section == "battery":
            value = period_data.get("battery", {}).get(self.entity_description.metric)
        elif self.entity_description.section == "compare_import":
            value = (
                period_data.get("compare", {})
                .get("import_total", {})
                .get(self.entity_description.metric)
            )
        elif self.entity_description.section == "cost":
            value = period_data.get("cost", {}).get(self.entity_description.metric)
        else:
            value = (
                period_data.get("compare", {})
                .get("export_total", {})
                .get(self.entity_description.metric)
            )

        if value is None:
            return None
        return round(float(value), 3)

    @property
    def native_unit_of_measurement(self) -> str | None:
        """Return native unit for the sensor."""
        if self.entity_description.section == "cost":
            return self.coordinator.data.get("currency")
        return self.entity_description.native_unit_of_measurement
