"""P1P2MQTT select."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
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
    entry.runtime_data.register_platform("select", P1P2Select, async_add_entities)


class P1P2Select(P1P2Entity, SelectEntity):
    """A select of the bridge."""

    def _configure(self) -> None:
        self._attr_options = list(self.config.get("options", []))

    def _listen(self) -> None:
        self._listen_value("state_topic", "value_template", self._set_value)

    def _set_value(self, value: str) -> None:
        self._attr_current_option = value if value in self.options else None

    async def async_select_option(self, option: str) -> None:
        """Select an option."""
        await self._publish(option, "command_topic", "command_template")
