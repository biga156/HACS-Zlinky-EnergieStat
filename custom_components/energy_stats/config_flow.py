"""Config flow for Energy Stats."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers import config_validation as cv

from .const import (
    CONF_BATTERY_CHARGE_ENTITIES,
    CONF_BATTERY_DISCHARGE_ENTITIES,
    CONF_EXPORT_HC_ENTITIES,
    CONF_EXPORT_HP_ENTITIES,
    CONF_IMPORT_HC_ENTITIES,
    CONF_IMPORT_HP_ENTITIES,
    CONF_NAME,
    CONF_PROFILE,
    DEFAULT_NAME,
    DEFAULT_PROFILE,
    DOMAIN,
    SUPPORTED_PROFILES,
)


def _parse_entity_list(raw_value: str) -> list[str]:
    """Parse comma/newline separated entity IDs and validate each one."""
    items = [
        item.strip()
        for item in raw_value.replace("\n", ",").split(",")
        if item.strip()
    ]
    for entity_id in items:
        cv.entity_id(entity_id)
    return items


class EnergyStatsConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Energy Stats."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle the initial step."""
        errors: dict[str, str] = {}

        if user_input is not None:
            try:
                import_hc_entities = _parse_entity_list(
                    user_input.get(CONF_IMPORT_HC_ENTITIES, "")
                )
                import_hp_entities = _parse_entity_list(
                    user_input.get(CONF_IMPORT_HP_ENTITIES, "")
                )
                export_hc_entities = _parse_entity_list(
                    user_input.get(CONF_EXPORT_HC_ENTITIES, "")
                )
                export_hp_entities = _parse_entity_list(
                    user_input.get(CONF_EXPORT_HP_ENTITIES, "")
                )
                battery_charge_entities = _parse_entity_list(
                    user_input.get(CONF_BATTERY_CHARGE_ENTITIES, "")
                )
                battery_discharge_entities = _parse_entity_list(
                    user_input.get(CONF_BATTERY_DISCHARGE_ENTITIES, "")
                )
            except vol.Invalid:
                errors["base"] = "invalid_entity_list"
            else:
                if not import_hc_entities and not import_hp_entities:
                    errors["base"] = "import_sources_required"
                else:
                    profile = user_input[CONF_PROFILE]
                    unique_seed = "|".join(
                        sorted(import_hc_entities + import_hp_entities)
                    )
                    await self.async_set_unique_id(f"{profile}:{unique_seed}")
                    self._abort_if_unique_id_configured()

                    title = user_input[CONF_NAME]
                    return self.async_create_entry(
                        title=title,
                        data={
                            CONF_NAME: title,
                            CONF_PROFILE: profile,
                            CONF_IMPORT_HC_ENTITIES: import_hc_entities,
                            CONF_IMPORT_HP_ENTITIES: import_hp_entities,
                            CONF_EXPORT_HC_ENTITIES: export_hc_entities,
                            CONF_EXPORT_HP_ENTITIES: export_hp_entities,
                            CONF_BATTERY_CHARGE_ENTITIES: battery_charge_entities,
                            CONF_BATTERY_DISCHARGE_ENTITIES: battery_discharge_entities,
                        },
                    )

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_NAME, default=DEFAULT_NAME): str,
                    vol.Required(CONF_PROFILE, default=DEFAULT_PROFILE): vol.In(
                        SUPPORTED_PROFILES
                    ),
                    vol.Optional(CONF_IMPORT_HC_ENTITIES, default=""): str,
                    vol.Optional(CONF_IMPORT_HP_ENTITIES, default=""): str,
                    vol.Optional(CONF_EXPORT_HC_ENTITIES, default=""): str,
                    vol.Optional(CONF_EXPORT_HP_ENTITIES, default=""): str,
                    vol.Optional(CONF_BATTERY_CHARGE_ENTITIES, default=""): str,
                    vol.Optional(CONF_BATTERY_DISCHARGE_ENTITIES, default=""): str,
                }
            ),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> config_entries.OptionsFlow:
        """Create the options flow."""
        return EnergyStatsOptionsFlow(config_entry)


class EnergyStatsOptionsFlow(config_entries.OptionsFlow):
    """Handle options for Energy Stats."""

    def __init__(self, config_entry: config_entries.ConfigEntry) -> None:
        """Initialize options flow."""
        self._config_entry = config_entry

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Manage options."""
        if user_input is not None:
            try:
                options = {
                    CONF_IMPORT_HC_ENTITIES: _parse_entity_list(
                        user_input.get(CONF_IMPORT_HC_ENTITIES, "")
                    ),
                    CONF_IMPORT_HP_ENTITIES: _parse_entity_list(
                        user_input.get(CONF_IMPORT_HP_ENTITIES, "")
                    ),
                    CONF_EXPORT_HC_ENTITIES: _parse_entity_list(
                        user_input.get(CONF_EXPORT_HC_ENTITIES, "")
                    ),
                    CONF_EXPORT_HP_ENTITIES: _parse_entity_list(
                        user_input.get(CONF_EXPORT_HP_ENTITIES, "")
                    ),
                    CONF_BATTERY_CHARGE_ENTITIES: _parse_entity_list(
                        user_input.get(CONF_BATTERY_CHARGE_ENTITIES, "")
                    ),
                    CONF_BATTERY_DISCHARGE_ENTITIES: _parse_entity_list(
                        user_input.get(CONF_BATTERY_DISCHARGE_ENTITIES, "")
                    ),
                }
            except vol.Invalid:
                return self.async_show_form(
                    step_id="init",
                    errors={"base": "invalid_entity_list"},
                    data_schema=vol.Schema(
                        {
                            vol.Optional(CONF_IMPORT_HC_ENTITIES, default=""): str,
                            vol.Optional(CONF_IMPORT_HP_ENTITIES, default=""): str,
                            vol.Optional(CONF_EXPORT_HC_ENTITIES, default=""): str,
                            vol.Optional(CONF_EXPORT_HP_ENTITIES, default=""): str,
                            vol.Optional(CONF_BATTERY_CHARGE_ENTITIES, default=""): str,
                            vol.Optional(CONF_BATTERY_DISCHARGE_ENTITIES, default=""): str,
                        }
                    ),
                )
            return self.async_create_entry(title="", data=options)

        data = self._config_entry.data
        defaults = self._config_entry.options or data
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Optional(
                        CONF_IMPORT_HC_ENTITIES,
                        default=", ".join(defaults.get(CONF_IMPORT_HC_ENTITIES, [])),
                    ): str,
                    vol.Optional(
                        CONF_IMPORT_HP_ENTITIES,
                        default=", ".join(defaults.get(CONF_IMPORT_HP_ENTITIES, [])),
                    ): str,
                    vol.Optional(
                        CONF_EXPORT_HC_ENTITIES,
                        default=", ".join(defaults.get(CONF_EXPORT_HC_ENTITIES, [])),
                    ): str,
                    vol.Optional(
                        CONF_EXPORT_HP_ENTITIES,
                        default=", ".join(defaults.get(CONF_EXPORT_HP_ENTITIES, [])),
                    ): str,
                    vol.Optional(
                        CONF_BATTERY_CHARGE_ENTITIES,
                        default=", ".join(
                            defaults.get(CONF_BATTERY_CHARGE_ENTITIES, [])
                        ),
                    ): str,
                    vol.Optional(
                        CONF_BATTERY_DISCHARGE_ENTITIES,
                        default=", ".join(
                            defaults.get(CONF_BATTERY_DISCHARGE_ENTITIES, [])
                        ),
                    ): str,
                }
            ),
        )
