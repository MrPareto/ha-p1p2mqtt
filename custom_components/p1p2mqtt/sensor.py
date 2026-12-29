"""P1P2MQTT sensor."""

from __future__ import annotations

from homeassistant.components.sensor import SensorEntity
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
    entry.runtime_data.register_platform("sensor", P1P2Sensor, async_add_entities)


class P1P2Sensor(P1P2Entity, SensorEntity):
    """A sensor of the bridge."""

    _service_category = EntityCategory.DIAGNOSTIC

    def _configure(self) -> None:
        # The firmware uses "enum" without listing options, which is just text.
        device_class = self.config.get("device_class")
        self._attr_device_class = None if device_class == "enum" else device_class
        self._attr_state_class = self.config.get("state_class") or None
        # A single space is the firmware's way of saying "number without unit".
        unit = str(self.config.get("unit_of_measurement") or "")
        self._attr_native_unit_of_measurement = unit.strip() or None
        self._numeric = bool(unit or self._attr_state_class)
        if self._numeric:
            self._attr_suggested_display_precision = self.config.get(
                "suggested_display_precision"
            )

    def _listen(self) -> None:
        self._listen_value("state_topic", "value_template", self._set_value)

    def _set_value(self, value: str) -> None:
        if not self._numeric:
            self._attr_native_value = value
            return
        try:
            number = float(value)
        except ValueError:
            self._attr_native_value = None
            return
        self._attr_native_value = (
            int(number) if value.lstrip("+-").isdigit() else number
        )
