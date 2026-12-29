"""Connection between one P1P2MQTT bridge and its entities."""

from __future__ import annotations

import logging
from collections.abc import Callable
from typing import TYPE_CHECKING

from homeassistant.components import mqtt
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_NAME
from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import CONF_BRIDGE, CONF_ENTITY_IDS, DOMAIN, OWN_PREFIX
from .discovery import DiscoveredEntity, parse_discovery

if TYPE_CHECKING:
    from .entity import P1P2Entity

_LOGGER = logging.getLogger(__name__)

type P1P2ConfigEntry = ConfigEntry[P1P2Hub]


class P1P2Hub:
    """Receive discovery and state messages and hand them to the entities."""

    def __init__(self, hass: HomeAssistant, entry: P1P2ConfigEntry) -> None:
        """Initialize the hub."""
        self.hass = hass
        self.entry = entry
        self.bridge: str = entry.data[CONF_BRIDGE]
        self.entity_ids: dict[str, str] = entry.data.get(CONF_ENTITY_IDS, {})
        self.connected = mqtt.is_connected(hass)
        self._sw_version: str | None = None
        self._factories: dict[
            str, tuple[type[P1P2Entity], AddConfigEntryEntitiesCallback]
        ] = {}
        self._entities: dict[str, P1P2Entity] = {}
        self._topic_keys: dict[str, str] = {}
        self._listeners: dict[str, list[Callable[[str], None]]] = {}
        self._payloads: dict[str, str] = {}
        self._unsubscribe: list[CALLBACK_TYPE] = []

    @property
    def device_info(self) -> DeviceInfo:
        """Return the one device all entities belong to."""
        return DeviceInfo(
            identifiers={(DOMAIN, self.bridge)},
            name=self.entry.data[CONF_NAME],
            manufacturer="Home-CliCK",
            model="P1P2MQTT bridge",
            sw_version=self._sw_version,
        )

    @callback
    def register_platform(
        self,
        platform: str,
        factory: type[P1P2Entity],
        async_add_entities: AddConfigEntryEntitiesCallback,
    ) -> None:
        """Register how entities of a platform are created."""
        self._factories[platform] = (factory, async_add_entities)

    async def async_start(self) -> None:
        """Start listening; call after all platforms are registered."""
        self._unsubscribe.append(
            mqtt.async_subscribe_connection_status(self.hass, self._connection_changed)
        )
        self._unsubscribe.append(
            await mqtt.async_subscribe(
                self.hass,
                f"{OWN_PREFIX}/+/{self.bridge}/+/config",
                self._discovery_received,
            )
        )

    @callback
    def async_stop(self) -> None:
        """Stop listening."""
        while self._unsubscribe:
            self._unsubscribe.pop()()

    @callback
    def _connection_changed(self, connected: bool) -> None:
        self.connected = connected
        for entity in self._entities.values():
            entity.async_refresh_state()

    @callback
    def _discovery_received(self, msg: mqtt.ReceiveMessage) -> None:
        if not msg.payload:
            # The bridge clears its topics before a rebuild. Keep the entity, with all
            # its customizations, as unavailable until it is announced again.
            if entity := self._entities.get(self._topic_keys.get(msg.topic, "")):
                entity.async_retract()
            return
        if (found := parse_discovery(msg.topic, str(msg.payload))) is None:
            _LOGGER.debug("Ignoring discovery message on %s", msg.topic)
            return
        self._topic_keys[msg.topic] = found.key
        self._update_version(found)
        if entity := self._entities.get(found.key):
            entity.async_update_discovery(found)
            return
        if found.platform not in self._factories:
            _LOGGER.warning("Unsupported entity type %s", found.platform)
            return
        factory, async_add_entities = self._factories[found.platform]
        entity = factory(self, found)
        self._entities[found.key] = entity
        async_add_entities([entity])

    @callback
    def async_discoveries(self) -> list[DiscoveredEntity]:
        """Return what the bridge has announced so far."""
        return [entity.discovery for entity in self._entities.values()]

    @callback
    def _update_version(self, found: DiscoveredEntity) -> None:
        version = found.config["device"].get("sw_version")
        if not version or version == self._sw_version:
            return
        self._sw_version = version
        registry = dr.async_get(self.hass)
        if device := registry.async_get_device_by_identifier(
            (DOMAIN, self.bridge), self.entry.entry_id
        ):
            registry.async_update_device(device.id, sw_version=version)

    @callback
    def async_listen(
        self, topic: str, listener: Callable[[str], None]
    ) -> CALLBACK_TYPE:
        """Call listener with every payload of a topic, starting with the last one."""
        listeners = self._listeners.setdefault(topic, [])
        first = not listeners
        listeners.append(listener)
        if topic in self._payloads:
            listener(self._payloads[topic])
        elif first:
            self.entry.async_create_task(
                self.hass, self._async_subscribe_topic(topic), f"p1p2mqtt {topic}"
            )

        @callback
        def remove() -> None:
            listeners.remove(listener)

        return remove

    async def _async_subscribe_topic(self, topic: str) -> None:
        @callback
        def received(msg: mqtt.ReceiveMessage) -> None:
            payload = str(msg.payload)
            if not payload:
                return
            self._payloads[topic] = payload
            for listener in list(self._listeners[topic]):
                listener(payload)

        self._unsubscribe.append(await mqtt.async_subscribe(self.hass, topic, received))

    async def async_publish(self, topic: str, payload: str, qos: int) -> None:
        """Send a command to the bridge."""
        await mqtt.async_publish(self.hass, topic, payload, qos, retain=False)
