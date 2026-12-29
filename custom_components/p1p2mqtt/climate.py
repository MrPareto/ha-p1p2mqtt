"""P1P2MQTT climate."""

from __future__ import annotations

from typing import Any

from homeassistant.components.climate import (
    ATTR_HVAC_MODE,
    ClimateEntity,
    ClimateEntityFeature,
    HVACMode,
)
from homeassistant.const import ATTR_TEMPERATURE, UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .entity import P1P2Entity
from .hub import P1P2ConfigEntry

# Home Assistant 2026.11 renamed the temperature attributes.
NATIVE = (
    "_attr_native_" if hasattr(ClimateEntity, "native_target_temperature") else "_attr_"
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: P1P2ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the platform."""
    entry.runtime_data.register_platform("climate", P1P2Climate, async_add_entities)


class P1P2Climate(P1P2Entity, ClimateEntity):
    """A climate of the bridge."""

    _attr_hvac_mode: HVACMode | None = None
    _attr_fan_mode: str | None = None
    _attr_swing_mode: str | None = None

    def _configure(self) -> None:
        config = self.config
        setattr(self, f"{NATIVE}temperature_unit", UnitOfTemperature.CELSIUS)
        self._attr_min_temp = config.get("min_temp", 7)
        self._attr_max_temp = config.get("max_temp", 35)
        self._attr_target_temperature_step = config.get("temp_step")
        self._attr_hvac_modes = [HVACMode(mode) for mode in config.get("modes", [])]
        self._attr_fan_modes = config.get("fan_modes")
        self._attr_swing_modes = config.get("swing_modes")
        features = ClimateEntityFeature(0)
        if "temperature_command_topic" in config:
            features |= ClimateEntityFeature.TARGET_TEMPERATURE
        if "fan_mode_command_topic" in config:
            features |= ClimateEntityFeature.FAN_MODE
        if "swing_mode_command_topic" in config:
            features |= ClimateEntityFeature.SWING_MODE
        if HVACMode.OFF in self._attr_hvac_modes and len(self._attr_hvac_modes) > 1:
            features |= ClimateEntityFeature.TURN_ON | ClimateEntityFeature.TURN_OFF
        self._attr_supported_features = features

    def _listen(self) -> None:
        self._listen_value(
            "temperature_state_topic", "temperature_state_template", self._set_target
        )
        self._listen_value("current_temperature_topic", None, self._set_current)
        self._listen_value("mode_state_topic", "mode_state_template", self._set_mode)
        self._listen_value(
            "fan_mode_state_topic", "fan_mode_state_template", self._set_fan
        )
        self._listen_value(
            "swing_mode_state_topic", "swing_mode_state_template", self._set_swing
        )

    def _set_target(self, value: str) -> None:
        setattr(self, f"{NATIVE}target_temperature", _to_float(value))

    def _set_current(self, value: str) -> None:
        setattr(self, f"{NATIVE}current_temperature", _to_float(value))

    def _set_mode(self, value: str) -> None:
        self._attr_hvac_mode = HVACMode(value) if value in self.hvac_modes else None

    def _set_fan(self, value: str) -> None:
        self._attr_fan_mode = value

    def _set_swing(self, value: str) -> None:
        self._attr_swing_mode = value

    async def async_set_temperature(self, **kwargs: Any) -> None:
        """Set the target temperature."""
        if mode := kwargs.get(ATTR_HVAC_MODE):
            await self.async_set_hvac_mode(mode)
        if (temperature := kwargs.get(ATTR_TEMPERATURE)) is not None:
            await self._publish(
                temperature, "temperature_command_topic", "temperature_command_template"
            )

    async def async_set_hvac_mode(self, hvac_mode: HVACMode) -> None:
        """Set the operating mode."""
        await self._publish(
            hvac_mode.value, "mode_command_topic", "mode_command_template"
        )

    async def async_set_fan_mode(self, fan_mode: str) -> None:
        """Set the fan mode."""
        await self._publish(
            fan_mode, "fan_mode_command_topic", "fan_mode_command_template"
        )

    async def async_set_swing_mode(self, swing_mode: str) -> None:
        """Set the swing mode."""
        await self._publish(
            swing_mode, "swing_mode_command_topic", "swing_mode_command_template"
        )


def _to_float(value: str) -> float | None:
    try:
        return float(value)
    except ValueError:
        return None
