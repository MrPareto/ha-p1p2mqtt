"""Config flow for P1P2MQTT."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.components import mqtt
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_NAME
from homeassistant.helpers.service_info.mqtt import MqttServiceInfo

from .const import CONF_BRIDGE, CONF_ENTITY_IDS, DEFAULT_NAME, DOMAIN
from .discovery import parse_discovery
from .migration import (
    FoundBridge,
    MigrationError,
    async_find_bridges,
    async_migrate,
)

NAME_SCHEMA = vol.Schema({vol.Required(CONF_NAME, default=DEFAULT_NAME): str})


class P1P2ConfigFlow(ConfigFlow, domain=DOMAIN):
    """Set up a bridge."""

    VERSION = 1

    def __init__(self) -> None:
        """Initialize the flow."""
        self._bridges: dict[str, FoundBridge] = {}
        self._bridge = ""

    async def async_step_mqtt(
        self, discovery_info: MqttServiceInfo
    ) -> ConfigFlowResult:
        """Handle a bridge that already uses our discovery prefix."""
        found = parse_discovery(discovery_info.topic, str(discovery_info.payload))
        if found is None:
            return self.async_abort(reason="no_bridge_found")
        await self.async_set_unique_id(found.bridge)
        self._abort_if_unique_id_configured()
        self._bridge = found.bridge
        self.context["title_placeholders"] = {CONF_NAME: found.bridge}
        return await self.async_step_confirm()

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Look for bridges and let the user pick one."""
        if user_input is None:
            if not await mqtt.async_wait_for_mqtt_client(self.hass):
                return self.async_abort(reason="mqtt_not_available")
            configured = self._async_current_ids()
            self._bridges = {
                name: bridge
                for name, bridge in (await async_find_bridges(self.hass)).items()
                if name not in configured
            }
            if not self._bridges:
                return self.async_abort(reason="no_bridge_found")
            if len(self._bridges) > 1:
                return self.async_show_form(
                    step_id="user",
                    data_schema=vol.Schema(
                        {vol.Required(CONF_BRIDGE): vol.In(sorted(self._bridges))}
                    ),
                )
            user_input = {CONF_BRIDGE: next(iter(self._bridges))}
        self._bridge = user_input[CONF_BRIDGE]
        await self.async_set_unique_id(self._bridge, raise_on_progress=False)
        self._abort_if_unique_id_configured()
        if self._bridges[self._bridge].needs_migration:
            return await self.async_step_migrate()
        return await self.async_step_confirm()

    async def async_step_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Add a bridge that needs no changes."""
        if user_input is not None:
            return self._create(user_input[CONF_NAME], {})
        return self.async_show_form(
            step_id="confirm",
            data_schema=NAME_SCHEMA,
            description_placeholders={CONF_BRIDGE: self._bridge},
        )

    async def async_step_migrate(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Move the bridge away from the MQTT integration."""
        errors: dict[str, str] = {}
        bridge = self._bridges[self._bridge]
        if user_input is not None:
            try:
                entity_ids = await async_migrate(self.hass, bridge)
            except MigrationError as err:
                errors["base"] = err.key
            else:
                return self._create(user_input[CONF_NAME], entity_ids)
        return self.async_show_form(
            step_id="migrate",
            data_schema=NAME_SCHEMA,
            errors=errors,
            description_placeholders={
                CONF_BRIDGE: self._bridge,
                "count": str(len(bridge.messages["homeassistant"])),
            },
        )

    def _create(self, name: str, entity_ids: dict[str, str]) -> ConfigFlowResult:
        return self.async_create_entry(
            title=name,
            data={
                CONF_BRIDGE: self._bridge,
                CONF_NAME: name,
                CONF_ENTITY_IDS: entity_ids,
            },
        )
