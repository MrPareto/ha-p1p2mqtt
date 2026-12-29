"""P1P2MQTT number."""

from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .entity import P1P2Entity
from .hub import P1P2ConfigEntry


async def async_setup_entry(
    hass: HomeAssistant,
    entry: P1P2ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the platform."""
    entry.runtime_data.register_platform("number", P1P2Number, async_add_entities)


class P1P2Number(P1P2Entity, NumberEntity):
    """A number of the bridge."""

    def _configure(self) -> None:
        self._attr_device_class = self.config.get("device_class")
        self._attr_native_unit_of_measurement = self.config.get("unit_of_measurement")
        self._attr_native_min_value = self.config.get("min", 1)
        self._attr_native_max_value = self.config.get("max", 100)
        self._attr_native_step = self.config.get("step", 1)
        self._attr_mode = NumberMode(self.config.get("mode") or "auto")

    def _listen(self) -> None:
        self._listen_value("state_topic", "value_template", self._set_value)

    def _set_value(self, value: str) -> None:
        try:
            self._attr_native_value = float(value)
        except ValueError:
            self._attr_native_value = None

    async def async_set_native_value(self, value: float) -> None:
        """Set the value."""
        await self._publish(
            int(value) if value.is_integer() else value,
            "command_topic",
            "command_template",
        )
