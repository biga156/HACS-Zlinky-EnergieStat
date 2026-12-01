"""Constants for the Energy Stats integration."""

from __future__ import annotations

from homeassistant.const import Platform

DOMAIN = "energy_stats"

CONF_PROFILE = "profile"
CONF_NAME = "name"
CONF_IMPORT_HC_ENTITIES = "import_hc_entities"
CONF_IMPORT_HP_ENTITIES = "import_hp_entities"
CONF_EXPORT_HC_ENTITIES = "export_hc_entities"
CONF_EXPORT_HP_ENTITIES = "export_hp_entities"
CONF_BATTERY_CHARGE_ENTITIES = "battery_charge_entities"
CONF_BATTERY_DISCHARGE_ENTITIES = "battery_discharge_entities"

DEFAULT_NAME = "Energy Statistics"
DEFAULT_PROFILE = "zlinky"

SUPPORTED_PROFILES = {
    "zlinky": "Zlinky",
}

PLATFORMS = [Platform.SENSOR]

UPDATE_INTERVAL_SECONDS = 300

PERIODS = {
    "daily": "day",
    "weekly": "week",
    "monthly": "month",
    "yearly": "year",
}

IMPORT_METRICS = ("hc", "hp", "total")
EXPORT_METRICS = ("hc", "hp", "total")
