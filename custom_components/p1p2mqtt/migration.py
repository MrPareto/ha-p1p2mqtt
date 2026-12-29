"""Find bridges and move them from the MQTT integration to this one."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field

from homeassistant.components import mqtt
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er

from .const import HA_PREFIX, OWN_PREFIX
from .discovery import DiscoveredEntity, parse_discovery

SCAN_SECONDS = 4
CONFIRM_SECONDS = 15
RELEASE_SECONDS = 30


class MigrationError(HomeAssistantError):
    """The bridge could not be moved; key is a translation key."""

    def __init__(self, key: str) -> None:
        """Initialize the error."""
        super().__init__(key)
        self.key = key


@dataclass
class FoundBridge:
    """A bridge and the discovery messages it has published."""

    name: str
    # Discovery topic -> (payload, parsed), per prefix.
    messages: dict[str, dict[str, tuple[str, DiscoveredEntity]]] = field(
        default_factory=lambda: {HA_PREFIX: {}, OWN_PREFIX: {}}
    )

    @property
    def needs_migration(self) -> bool:
        """Return if the MQTT integration still sees this bridge."""
        return bool(self.messages[HA_PREFIX])

    @property
    def command_topic(self) -> str | None:
        """Return the topic the bridge listens on."""
        for _, entity in self.messages[HA_PREFIX].values():
            if topic := entity.config.get("command_topic"):
                return topic
        return None


async def async_find_bridges(hass: HomeAssistant) -> dict[str, FoundBridge]:
    """Collect the retained discovery messages of all bridges."""
    bridges: dict[str, FoundBridge] = {}

    @callback
    def received(msg: mqtt.ReceiveMessage) -> None:
        payload = str(msg.payload)
        if entity := parse_discovery(msg.topic, payload):
            bridge = bridges.setdefault(entity.bridge, FoundBridge(entity.bridge))
            prefix = msg.topic.split("/", 1)[0]
            bridge.messages[prefix][msg.topic] = (payload, entity)

    unsubscribe = [
        await mqtt.async_subscribe(hass, f"{prefix}/+/+/+/config", received)
        for prefix in (HA_PREFIX, OWN_PREFIX)
    ]
    try:
        await asyncio.sleep(SCAN_SECONDS)
    finally:
        for unsub in unsubscribe:
            unsub()
    return bridges


async def async_migrate(hass: HomeAssistant, bridge: FoundBridge) -> dict[str, str]:
    """Move the bridge to our own discovery prefix, return the existing entity ids.

    Nothing is deleted before the bridge has confirmed the new prefix.
    """
    command_topic = bridge.command_topic
    if command_topic is None or "/W/" not in command_topic:
        raise MigrationError("no_command_topic")

    messages = bridge.messages[HA_PREFIX]
    registry = er.async_get(hass)
    entity_ids: dict[str, str] = {}
    for _, entity in messages.values():
        if entity_id := registry.async_get_entity_id(
            entity.platform, mqtt.DOMAIN, entity.unique_id
        ):
            entity_ids[entity.key] = entity_id

    await _async_set_prefix(hass, command_topic)
    # D5: keep the new prefix across restarts of the bridge.
    await mqtt.async_publish(hass, command_topic, "D5", 1, False)

    # The bridge announces a value only when it sees it on the bus, so copy what is known.
    for topic, (payload, _) in messages.items():
        new_topic = OWN_PREFIX + topic[len(HA_PREFIX) :]
        await mqtt.async_publish(hass, new_topic, payload, 1, True)
    for topic in messages:
        await mqtt.async_publish(hass, topic, "", 1, True)

    await _async_wait_released(hass, messages)
    return entity_ids


async def _async_set_prefix(hass: HomeAssistant, command_topic: str) -> None:
    status_topic = command_topic.replace("/W/", "/S/", 1)
    subscribed = asyncio.Event()
    confirmed = asyncio.Event()

    @callback
    def received(msg: mqtt.ReceiveMessage) -> None:
        payload = str(msg.payload)
        if "P15:" in payload and payload.rstrip().endswith(f"to {OWN_PREFIX}"):
            confirmed.set()

    # Listen first, otherwise the reply can be missed.
    stop_waiting = mqtt.async_on_subscribe_done(
        hass, status_topic, mqtt.DEFAULT_QOS, subscribed.set
    )
    unsubscribe = await mqtt.async_subscribe(hass, status_topic, received)
    try:
        async with asyncio.timeout(CONFIRM_SECONDS):
            await subscribed.wait()
            await mqtt.async_publish(hass, command_topic, f"P15 {OWN_PREFIX}", 1, False)
            await confirmed.wait()
    except TimeoutError as err:
        raise MigrationError("not_confirmed") from err
    finally:
        stop_waiting()
        unsubscribe()


async def _async_wait_released(
    hass: HomeAssistant, messages: dict[str, tuple[str, DiscoveredEntity]]
) -> None:
    """Wait until the MQTT integration has dropped its entities, freeing their ids."""
    registry = er.async_get(hass)
    for _ in range(RELEASE_SECONDS * 2):
        if not any(
            registry.async_get_entity_id(entity.platform, mqtt.DOMAIN, entity.unique_id)
            for _, entity in messages.values()
        ):
            return
        await asyncio.sleep(0.5)
