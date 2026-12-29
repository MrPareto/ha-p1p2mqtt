"""The P1P2MQTT integration: one device for a P1P2MQTT heat pump bridge."""

from __future__ import annotations

from homeassistant.components import mqtt
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType

from .card import async_setup_card
from .const import DOMAIN, PLATFORMS
from .hub import P1P2ConfigEntry, P1P2Hub

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Set up what all bridges share."""
    await async_setup_card(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: P1P2ConfigEntry) -> bool:
    """Set up a bridge."""
    if not await mqtt.async_wait_for_mqtt_client(hass):
        raise ConfigEntryNotReady("MQTT is not available")
    entry.runtime_data = hub = P1P2Hub(hass, entry)
    entry.async_on_unload(hub.async_stop)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    await hub.async_start()
    return True


async def async_unload_entry(hass: HomeAssistant, entry: P1P2ConfigEntry) -> bool:
    """Unload a bridge."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
