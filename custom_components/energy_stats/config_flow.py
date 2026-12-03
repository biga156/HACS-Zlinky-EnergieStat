"""Config flow for Energy Stats."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.components.sensor import SensorDeviceClass, SensorStateClass
from homeassistant.const import UnitOfEnergy
from homeassistant.core import HomeAssistant, callback
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import selector

from .const import (
    CONF_BATTERY_CHARGE_ENTITIES,
    CONF_BATTERY_DISCHARGE_ENTITIES,
    CONF_CURRENCY,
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
    CONF_PROFILE,
    CONF_TARIFF_RECIPE,
    DEFAULT_CURRENCY,
    DEFAULT_NAME,
    DEFAULT_PROFILE,
    DEFAULT_TARIFF_RECIPE,
    DOMAIN,
    SUPPORTED_CURRENCIES,
    SUPPORTED_PROFILES,
    TARIFF_RECIPES,
)


def _parse_entity_list(raw_value: Any) -> list[str]:
    """Parse entity selector values and validate entity IDs."""
    if isinstance(raw_value, list):
        items = [str(item).strip() for item in raw_value if str(item).strip()]
    elif isinstance(raw_value, str):
        items = [
            item.strip()
            for item in raw_value.replace("\n", ",").split(",")
            if item.strip()
        ]
    else:
        items = []

    for entity_id in items:
        cv.entity_id(entity_id)
    return items


def _parse_price(raw_value: Any) -> float | None:
    """Parse optional price value."""
    if raw_value in (None, ""):
        return None
    try:
        value = float(raw_value)
    except (TypeError, ValueError) as err:
        raise vol.Invalid("invalid_price") from err
    if value < 0:
        raise vol.Invalid("invalid_price")
    return value


def _eligible_energy_entities(hass: HomeAssistant) -> list[str]:
    """List selectable energy entities for dropdowns."""
    entity_ids: list[str] = []
    for state in hass.states.async_all("sensor"):
        if state.attributes.get("device_class") != SensorDeviceClass.ENERGY:
            continue
        if state.attributes.get("state_class") != SensorStateClass.TOTAL_INCREASING:
            continue
        if state.attributes.get("unit_of_measurement") not in (
            UnitOfEnergy.KILO_WATT_HOUR,
            UnitOfEnergy.WATT_HOUR,
        ):
            continue
        entity_ids.append(state.entity_id)
    return sorted(entity_ids)


def _multi_sensor_selector(options: list[str]) -> selector.SelectSelector:
    """Build multi-select dropdown for sensor entity IDs."""
    return selector.SelectSelector(
        selector.SelectSelectorConfig(
            options=options,
            multiple=True,
            mode=selector.SelectSelectorMode.DROPDOWN,
            custom_value=False,
            sort=True,
        )
    )


def _price_selector() -> selector.NumberSelector:
    """Build price selector."""
    return selector.NumberSelector(
        selector.NumberSelectorConfig(
            min=0,
            max=1000,
            step=0.0001,
            mode=selector.NumberSelectorMode.BOX,
        )
    )


def _build_entities_and_prices_fields(
    defaults: dict[str, Any],
    sensor_options: list[str],
) -> dict[Any, Any]:
    """Build common entity and tariff price fields."""
    return {
        vol.Optional(
            CONF_IMPORT_HC_ENTITIES,
            default=defaults.get(CONF_IMPORT_HC_ENTITIES, []),
        ): _multi_sensor_selector(sensor_options),
        vol.Optional(
            CONF_IMPORT_HP_ENTITIES,
            default=defaults.get(CONF_IMPORT_HP_ENTITIES, []),
        ): _multi_sensor_selector(sensor_options),
        vol.Optional(
            CONF_EXPORT_HC_ENTITIES,
            default=defaults.get(CONF_EXPORT_HC_ENTITIES, []),
        ): _multi_sensor_selector(sensor_options),
        vol.Optional(
            CONF_EXPORT_HP_ENTITIES,
            default=defaults.get(CONF_EXPORT_HP_ENTITIES, []),
        ): _multi_sensor_selector(sensor_options),
        vol.Optional(
            CONF_BATTERY_CHARGE_ENTITIES,
            default=defaults.get(CONF_BATTERY_CHARGE_ENTITIES, []),
        ): _multi_sensor_selector(sensor_options),
        vol.Optional(
            CONF_BATTERY_DISCHARGE_ENTITIES,
            default=defaults.get(CONF_BATTERY_DISCHARGE_ENTITIES, []),
        ): _multi_sensor_selector(sensor_options),
        vol.Optional(
            CONF_IMPORT_GENERAL_PRICE,
            default=defaults.get(CONF_IMPORT_GENERAL_PRICE, 0.0),
        ): _price_selector(),
        vol.Optional(
            CONF_IMPORT_HC_PRICE,
            default=defaults.get(CONF_IMPORT_HC_PRICE, 0.0),
        ): _price_selector(),
        vol.Optional(
            CONF_IMPORT_HP_PRICE,
            default=defaults.get(CONF_IMPORT_HP_PRICE, 0.0),
        ): _price_selector(),
        vol.Optional(
            CONF_EXPORT_HC_PRICE,
            default=defaults.get(CONF_EXPORT_HC_PRICE, 0.0),
        ): _price_selector(),
        vol.Optional(
            CONF_EXPORT_HP_PRICE,
            default=defaults.get(CONF_EXPORT_HP_PRICE, 0.0),
        ): _price_selector(),
    }


def _validate_recipe_requirements(
    recipe: str,
    import_hc_entities: list[str],
    import_hp_entities: list[str],
    import_general_price: float | None,
    import_hc_price: float | None,
    import_hp_price: float | None,
) -> str | None:
    """Validate sensor counts and required prices for selected recipe."""
    if recipe == "single_rate":
        if not import_hc_entities:
            return "single_rate_import_required"
        if import_general_price is None:
            return "single_rate_price_required"
        return None

    if recipe == "hchp_flexible":
        if not import_hc_entities or not import_hp_entities:
            return "hchp_minimum_required"
    elif recipe == "hchp_2_2":
        if len(import_hc_entities) < 2 or len(import_hp_entities) < 2:
            return "hchp_2_2_required"
    elif recipe == "hchp_3_3":
        if len(import_hc_entities) < 3 or len(import_hp_entities) < 3:
            return "hchp_3_3_required"

    if import_hc_price is None or import_hp_price is None:
        return "hchp_prices_required"
    return None


class EnergyStatsConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Energy Stats."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle the initial step."""
        errors: dict[str, str] = {}
        sensor_options = _eligible_energy_entities(self.hass)

        if user_input is not None:
            try:
                recipe = str(user_input[CONF_TARIFF_RECIPE])
                import_hc_entities = _parse_entity_list(
                    user_input.get(CONF_IMPORT_HC_ENTITIES, [])
                )
                import_hp_entities = _parse_entity_list(
                    user_input.get(CONF_IMPORT_HP_ENTITIES, [])
                )
                export_hc_entities = _parse_entity_list(
                    user_input.get(CONF_EXPORT_HC_ENTITIES, [])
                )
                export_hp_entities = _parse_entity_list(
                    user_input.get(CONF_EXPORT_HP_ENTITIES, [])
                )
                battery_charge_entities = _parse_entity_list(
                    user_input.get(CONF_BATTERY_CHARGE_ENTITIES, [])
                )
                battery_discharge_entities = _parse_entity_list(
                    user_input.get(CONF_BATTERY_DISCHARGE_ENTITIES, [])
                )
                import_general_price = _parse_price(
                    user_input.get(CONF_IMPORT_GENERAL_PRICE)
                )
                import_hc_price = _parse_price(user_input.get(CONF_IMPORT_HC_PRICE))
                import_hp_price = _parse_price(user_input.get(CONF_IMPORT_HP_PRICE))
                export_hc_price = _parse_price(user_input.get(CONF_EXPORT_HC_PRICE))
                export_hp_price = _parse_price(user_input.get(CONF_EXPORT_HP_PRICE))
            except vol.Invalid:
                errors["base"] = "invalid_input"
            else:
                recipe_error = _validate_recipe_requirements(
                    recipe=recipe,
                    import_hc_entities=import_hc_entities,
                    import_hp_entities=import_hp_entities,
                    import_general_price=import_general_price,
                    import_hc_price=import_hc_price,
                    import_hp_price=import_hp_price,
                )
                if recipe_error:
                    errors["base"] = recipe_error
                else:
                    profile = user_input[CONF_PROFILE]
                    unique_seed = "|".join(
                        sorted(import_hc_entities + import_hp_entities)
                    )
                    await self.async_set_unique_id(f"{profile}:{recipe}:{unique_seed}")
                    self._abort_if_unique_id_configured()

                    title = user_input[CONF_NAME]
                    return self.async_create_entry(
                        title=title,
                        data={
                            CONF_NAME: title,
                            CONF_PROFILE: profile,
                            CONF_TARIFF_RECIPE: recipe,
                            CONF_CURRENCY: user_input.get(CONF_CURRENCY, DEFAULT_CURRENCY),
                            CONF_IMPORT_HC_ENTITIES: import_hc_entities,
                            CONF_IMPORT_HP_ENTITIES: import_hp_entities,
                            CONF_EXPORT_HC_ENTITIES: export_hc_entities,
                            CONF_EXPORT_HP_ENTITIES: export_hp_entities,
                            CONF_BATTERY_CHARGE_ENTITIES: battery_charge_entities,
                            CONF_BATTERY_DISCHARGE_ENTITIES: battery_discharge_entities,
                            CONF_IMPORT_GENERAL_PRICE: import_general_price,
                            CONF_IMPORT_HC_PRICE: import_hc_price,
                            CONF_IMPORT_HP_PRICE: import_hp_price,
                            CONF_EXPORT_HC_PRICE: export_hc_price,
                            CONF_EXPORT_HP_PRICE: export_hp_price,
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
                    vol.Required(
                        CONF_TARIFF_RECIPE,
                        default=DEFAULT_TARIFF_RECIPE,
                    ): selector.SelectSelector(
                        selector.SelectSelectorConfig(
                            options=[
                                selector.SelectOptionDict(value=key, label=label)
                                for key, label in TARIFF_RECIPES.items()
                            ],
                            mode=selector.SelectSelectorMode.DROPDOWN,
                        )
                    ),
                    vol.Required(CONF_CURRENCY, default=DEFAULT_CURRENCY): vol.In(
                        SUPPORTED_CURRENCIES
                    ),
                    **_build_entities_and_prices_fields({}, sensor_options),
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
        data = self._config_entry.data
        defaults = self._config_entry.options or data
        sensor_options = _eligible_energy_entities(self.hass)

        if user_input is not None:
            try:
                recipe = str(user_input.get(CONF_TARIFF_RECIPE, DEFAULT_TARIFF_RECIPE))
                options = {
                    CONF_TARIFF_RECIPE: recipe,
                    CONF_CURRENCY: user_input.get(CONF_CURRENCY, DEFAULT_CURRENCY),
                    CONF_IMPORT_HC_ENTITIES: _parse_entity_list(
                        user_input.get(CONF_IMPORT_HC_ENTITIES, [])
                    ),
                    CONF_IMPORT_HP_ENTITIES: _parse_entity_list(
                        user_input.get(CONF_IMPORT_HP_ENTITIES, [])
                    ),
                    CONF_EXPORT_HC_ENTITIES: _parse_entity_list(
                        user_input.get(CONF_EXPORT_HC_ENTITIES, [])
                    ),
                    CONF_EXPORT_HP_ENTITIES: _parse_entity_list(
                        user_input.get(CONF_EXPORT_HP_ENTITIES, [])
                    ),
                    CONF_BATTERY_CHARGE_ENTITIES: _parse_entity_list(
                        user_input.get(CONF_BATTERY_CHARGE_ENTITIES, [])
                    ),
                    CONF_BATTERY_DISCHARGE_ENTITIES: _parse_entity_list(
                        user_input.get(CONF_BATTERY_DISCHARGE_ENTITIES, [])
                    ),
                    CONF_IMPORT_GENERAL_PRICE: _parse_price(
                        user_input.get(CONF_IMPORT_GENERAL_PRICE)
                    ),
                    CONF_IMPORT_HC_PRICE: _parse_price(
                        user_input.get(CONF_IMPORT_HC_PRICE)
                    ),
                    CONF_IMPORT_HP_PRICE: _parse_price(
                        user_input.get(CONF_IMPORT_HP_PRICE)
                    ),
                    CONF_EXPORT_HC_PRICE: _parse_price(
                        user_input.get(CONF_EXPORT_HC_PRICE)
                    ),
                    CONF_EXPORT_HP_PRICE: _parse_price(
                        user_input.get(CONF_EXPORT_HP_PRICE)
                    ),
                }
            except vol.Invalid:
                return self.async_show_form(
                    step_id="init",
                    errors={"base": "invalid_input"},
                    data_schema=vol.Schema(
                        {
                            vol.Required(
                                CONF_TARIFF_RECIPE,
                                default=defaults.get(
                                    CONF_TARIFF_RECIPE, DEFAULT_TARIFF_RECIPE
                                ),
                            ): selector.SelectSelector(
                                selector.SelectSelectorConfig(
                                    options=[
                                        selector.SelectOptionDict(value=key, label=label)
                                        for key, label in TARIFF_RECIPES.items()
                                    ],
                                    mode=selector.SelectSelectorMode.DROPDOWN,
                                )
                            ),
                            vol.Required(
                                CONF_CURRENCY,
                                default=defaults.get(CONF_CURRENCY, DEFAULT_CURRENCY),
                            ): vol.In(SUPPORTED_CURRENCIES),
                            **_build_entities_and_prices_fields(defaults, sensor_options),
                        }
                    ),
                )

            recipe_error = _validate_recipe_requirements(
                recipe=recipe,
                import_hc_entities=options[CONF_IMPORT_HC_ENTITIES],
                import_hp_entities=options[CONF_IMPORT_HP_ENTITIES],
                import_general_price=options[CONF_IMPORT_GENERAL_PRICE],
                import_hc_price=options[CONF_IMPORT_HC_PRICE],
                import_hp_price=options[CONF_IMPORT_HP_PRICE],
            )
            if recipe_error:
                return self.async_show_form(
                    step_id="init",
                    errors={"base": recipe_error},
                    data_schema=vol.Schema(
                        {
                            vol.Required(
                                CONF_TARIFF_RECIPE,
                                default=recipe,
                            ): selector.SelectSelector(
                                selector.SelectSelectorConfig(
                                    options=[
                                        selector.SelectOptionDict(value=key, label=label)
                                        for key, label in TARIFF_RECIPES.items()
                                    ],
                                    mode=selector.SelectSelectorMode.DROPDOWN,
                                )
                            ),
                            vol.Required(
                                CONF_CURRENCY,
                                default=options[CONF_CURRENCY],
                            ): vol.In(SUPPORTED_CURRENCIES),
                            **_build_entities_and_prices_fields(options, sensor_options),
                        }
                    ),
                )

            return self.async_create_entry(title="", data=options)

        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_TARIFF_RECIPE,
                        default=defaults.get(CONF_TARIFF_RECIPE, DEFAULT_TARIFF_RECIPE),
                    ): selector.SelectSelector(
                        selector.SelectSelectorConfig(
                            options=[
                                selector.SelectOptionDict(value=key, label=label)
                                for key, label in TARIFF_RECIPES.items()
                            ],
                            mode=selector.SelectSelectorMode.DROPDOWN,
                        )
                    ),
                    vol.Required(
                        CONF_CURRENCY,
                        default=defaults.get(CONF_CURRENCY, DEFAULT_CURRENCY),
                    ): vol.In(SUPPORTED_CURRENCIES),
                    **_build_entities_and_prices_fields(defaults, sensor_options),
                }
            ),
        )
