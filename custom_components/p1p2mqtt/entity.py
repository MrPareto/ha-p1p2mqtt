"""Base class for P1P2MQTT entities."""

from __future__ import annotations

from collections.abc import Callable
from contextlib import suppress
from typing import Any

from homeassistant.const import EntityCategory
from homeassistant.core import CALLBACK_TYPE, callback
from homeassistant.helpers.entity import Entity
from homeassistant.helpers.template import Template
from homeassistant.util.json import json_loads

from .discovery import DiscoveredEntity
from .hub import P1P2Hub

# Sub-devices of the firmware that are about the bridge or the installation.
SERVICE_GROUPS = {"Bridge", "Setup", "UI", "FieldSettings", "Prices"}
# Undocumented raw values.
RAW_GROUPS = {"15_param", "Unknown"}


class P1P2Entity(Entity):
    """An entity announced by the bridge."""

    _attr_has_entity_name = True
    _attr_should_poll = False
    # Read-only platforms may not use the config category.
    _service_category = EntityCategory.CONFIG

    def __init__(self, hub: P1P2Hub, discovery: DiscoveredEntity) -> None:
        """Initialize the entity."""
        self.hub = hub
        self._attr_unique_id = discovery.unique_id
        self._attr_device_info = hub.device_info
        self.entity_id = hub.entity_ids.get(discovery.key, discovery.default_entity_id)
        self._listening: list[CALLBACK_TYPE] = []
        self._available: dict[str, bool] = {}
        self._retracted = False
        self._set_discovery(discovery)

    def _set_discovery(self, discovery: DiscoveredEntity) -> None:
        self.discovery = discovery
        self.config: dict[str, Any] = discovery.config
        self._attr_name = discovery.name
        self._attr_icon = self.config.get("icon")
        if category := self.config.get("entity_category"):
            self._attr_entity_category = EntityCategory(category)
        elif discovery.group in SERVICE_GROUPS:
            self._attr_entity_category = self._service_category
        elif discovery.group in RAW_GROUPS:
            self._attr_entity_category = EntityCategory.DIAGNOSTIC
            self._attr_entity_registry_enabled_default = False
        self._configure()

    def _configure(self) -> None:
        """Apply self.config to platform attributes."""

    def _listen(self) -> None:
        """Subscribe to platform topics."""

    async def async_added_to_hass(self) -> None:
        """Start listening."""
        self._start()

    async def async_will_remove_from_hass(self) -> None:
        """Stop listening."""
        self._stop()

    @callback
    def _start(self) -> None:
        self._available = {item["topic"]: False for item in self.config["availability"]}
        for item in self.config["availability"]:
            self._listen_availability(item)
        self._listen()

    @callback
    def _stop(self) -> None:
        while self._listening:
            self._listening.pop()()

    @callback
    def _listen_availability(self, item: dict[str, Any]) -> None:
        topic = item["topic"]
        online = str(item.get("payload_available", "online"))
        offline = str(item.get("payload_not_available", "offline"))

        @callback
        def received(payload: str) -> None:
            if payload in (online, offline):
                self._available[topic] = payload == online
                self.async_refresh_state()

        self._listening.append(self.hub.async_listen(topic, received))

    @callback
    def _listen_value(
        self,
        topic_key: str,
        template_key: str | None,
        setter: Callable[[str], None],
    ) -> None:
        """Pass values of a configured topic, after templating, to setter."""
        if not (topic := self.config.get(topic_key)):
            return
        source = self.config.get(template_key) if template_key else None
        template = Template(source, self.hass) if source else None

        @callback
        def received(payload: str) -> None:
            if template:
                variables: dict[str, Any] = {"value": payload}
                # Like the MQTT integration: value_json only exists for valid JSON.
                with suppress(ValueError):
                    variables["value_json"] = json_loads(payload)
                payload = template.async_render(variables, parse_result=False).strip()
            setter(payload)
            self.async_refresh_state()

        self._listening.append(self.hub.async_listen(topic, received))

    async def _publish(self, value: Any, topic_key: str, template_key: str) -> None:
        """Render a command the way the bridge asked for it and send it."""
        if source := self.config.get(template_key):
            value = Template(source, self.hass).async_render(
                {"value": value}, parse_result=False
            )
        await self.hub.async_publish(
            self.config[topic_key], str(value), self.config.get("qos", 0)
        )

    @property
    def available(self) -> bool:
        """Return if the bridge says this entity can be used."""
        return (
            self.hub.connected and not self._retracted and all(self._available.values())
        )

    @callback
    def async_refresh_state(self) -> None:
        """Write the state, if the entity is active."""
        if self.hass and self.platform and self._listening:
            self.async_write_ha_state()

    @callback
    def async_retract(self) -> None:
        """Handle removal of the discovery message."""
        self._retracted = True
        self.async_refresh_state()

    @callback
    def async_update_discovery(self, discovery: DiscoveredEntity) -> None:
        """Handle a repeated or changed discovery message."""
        changed = discovery.config != self.config
        self._retracted = False
        if changed:
            active = bool(self._listening)
            self._stop()
            self._set_discovery(discovery)
            if active:
                self._start()
        self.async_refresh_state()
