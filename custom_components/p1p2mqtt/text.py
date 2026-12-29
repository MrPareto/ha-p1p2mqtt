"""P1P2MQTT text."""

from __future__ import annotations

from homeassistant.components.text import TextEntity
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
    entry.runtime_data.register_platform("text", P1P2Text, async_add_entities)


class P1P2Text(P1P2Entity, TextEntity):
    """A text of the bridge."""

    def _configure(self) -> None:
        self._attr_native_min = self.config.get("min", 0)
        self._attr_native_max = self.config.get("max", 255)
        self._attr_pattern = self.config.get("pattern")

    def _listen(self) -> None:
        self._listen_value("state_topic", "value_template", self._set_value)

    def _set_value(self, value: str) -> None:
        self._attr_native_value = value

    async def async_set_value(self, value: str) -> None:
        """Set the text."""
        await self._publish(value, "command_topic", "command_template")
