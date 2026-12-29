"""P1P2MQTT binary_sensor."""

from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.const import EntityCategory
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
    entry.runtime_data.register_platform(
        "binary_sensor", P1P2BinarySensor, async_add_entities
    )


class P1P2BinarySensor(P1P2Entity, BinarySensorEntity):
    """A binary sensor of the bridge."""

    _service_category = EntityCategory.DIAGNOSTIC

    def _configure(self) -> None:
        self._attr_device_class = self.config.get("device_class")

    def _listen(self) -> None:
        self._listen_value("state_topic", "value_template", self._set_value)

    def _set_value(self, value: str) -> None:
        if value == str(self.config.get("payload_on", "ON")):
            self._attr_is_on = True
        elif value == str(self.config.get("payload_off", "OFF")):
            self._attr_is_on = False
