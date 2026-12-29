"""Provide the heat pump card to the frontend."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import voluptuous as vol
from homeassistant.components import frontend, websocket_api
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.loader import async_get_integration

from .const import DOMAIN

CARD_URL = f"/{DOMAIN}/p1p2mqtt-card.js"
CARD_FILE = Path(__file__).parent / "frontend" / "p1p2mqtt-card.js"


async def async_setup_card(hass: HomeAssistant) -> None:
    """Serve the card and load it in every dashboard."""
    websocket_api.async_register_command(hass, ws_entities)
    await hass.http.async_register_static_paths(
        [StaticPathConfig(CARD_URL, str(CARD_FILE), True)]
    )
    integration = await async_get_integration(hass, DOMAIN)
    # The version makes browsers fetch the card again after an update.
    frontend.add_extra_js_url(hass, f"{CARD_URL}?v={integration.version}")


@callback
@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/entities"})
def ws_entities(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Tell the card which entity shows which value, even if it was renamed."""
    entities = er.async_get(hass)
    devices = dr.async_get(hass)
    result = []
    for entry in hass.config_entries.async_entries(DOMAIN):
        if entry.state is not ConfigEntryState.LOADED:
            continue
        for device in dr.async_entries_for_config_entry(devices, entry.entry_id):
            found: dict[str, str] = {}
            for discovery in entry.runtime_data.async_discoveries():
                entity_id = entities.async_get_entity_id(
                    discovery.platform, DOMAIN, discovery.unique_id
                )
                if entity_id:
                    name = str(discovery.config["name"])
                    found.setdefault(f"{discovery.platform}:{name}".lower(), entity_id)
            result.append(
                {
                    "device_id": device.id,
                    "name": device.name_by_user or device.name,
                    "entities": found,
                }
            )
    connection.send_result(msg["id"], {"devices": result})
