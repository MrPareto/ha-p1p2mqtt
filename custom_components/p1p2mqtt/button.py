"""P1P2MQTT button."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity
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
    entry.runtime_data.register_platform("button", P1P2Button, async_add_entities)


class P1P2Button(P1P2Entity, ButtonEntity):
    """A button of the bridge."""

    def _configure(self) -> None:
        self._attr_device_class = self.config.get("device_class")

    async def async_press(self) -> None:
        """Press the button."""
        await self._publish("PRESS", "command_topic", "command_template")
