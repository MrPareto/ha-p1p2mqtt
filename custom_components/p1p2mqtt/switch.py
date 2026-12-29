"""P1P2MQTT switch."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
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
    entry.runtime_data.register_platform("switch", P1P2Switch, async_add_entities)


class P1P2Switch(P1P2Entity, SwitchEntity):
    """A switch of the bridge."""

    def _listen(self) -> None:
        self._listen_value("state_topic", "value_template", self._set_value)

    def _set_value(self, value: str) -> None:
        if value == str(self.config.get("state_on", self.config["payload_on"])):
            self._attr_is_on = True
        elif value == str(self.config.get("state_off", self.config["payload_off"])):
            self._attr_is_on = False

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn on."""
        await self._publish(
            self.config["payload_on"], "command_topic", "command_template"
        )

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn off."""
        await self._publish(
            self.config["payload_off"], "command_topic", "command_template"
        )
