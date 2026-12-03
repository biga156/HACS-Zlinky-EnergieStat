"""Constants for the Energy Stats integration."""

from __future__ import annotations

from homeassistant.const import Platform

DOMAIN = "energy_stats"

CONF_PROFILE = "profile"
CONF_NAME = "name"
CONF_TARIFF_RECIPE = "tariff_recipe"
CONF_CURRENCY = "currency"
CONF_IMPORT_HC_ENTITIES = "import_hc_entities"
CONF_IMPORT_HP_ENTITIES = "import_hp_entities"
CONF_EXPORT_HC_ENTITIES = "export_hc_entities"
CONF_EXPORT_HP_ENTITIES = "export_hp_entities"
CONF_BATTERY_CHARGE_ENTITIES = "battery_charge_entities"
CONF_BATTERY_DISCHARGE_ENTITIES = "battery_discharge_entities"
CONF_IMPORT_GENERAL_PRICE = "import_general_price"
CONF_IMPORT_HC_PRICE = "import_hc_price"
CONF_IMPORT_HP_PRICE = "import_hp_price"
CONF_EXPORT_HC_PRICE = "export_hc_price"
CONF_EXPORT_HP_PRICE = "export_hp_price"

DEFAULT_NAME = "Energy Statistics"
DEFAULT_PROFILE = "zlinky"
DEFAULT_TARIFF_RECIPE = "single_rate"
DEFAULT_CURRENCY = "EUR"

SUPPORTED_PROFILES = {
    "zlinky": "Zlinky",
}

TARIFF_RECIPES = {
    "single_rate": "Single rate (no HC/HP)",
    "hchp_flexible": "HC/HP flexible (1+1 minimum)",
    "hchp_2_2": "HC/HP 2+2",
    "hchp_3_3": "HC/HP 3+3",
}

SUPPORTED_CURRENCIES = ("EUR", "HUF", "USD")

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
