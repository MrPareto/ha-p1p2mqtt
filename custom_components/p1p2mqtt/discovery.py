"""Parse the Home Assistant discovery messages published by the bridge."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

from homeassistant.util import slugify

from .const import BRIDGE_MODEL

# The subset of MQTT discovery abbreviations used by the P1P2MQTT firmware.
ABBREVIATIONS = {
    "avty": "availability",
    "avty_mode": "availability_mode",
    "cmd_t": "command_topic",
    "cmd_tpl": "command_template",
    "curr_temp_t": "current_temperature_topic",
    "dev": "device",
    "dev_cla": "device_class",
    "ent_cat": "entity_category",
    "fan_mode_cmd_t": "fan_mode_command_topic",
    "fan_mode_cmd_tpl": "fan_mode_command_template",
    "fan_mode_stat_t": "fan_mode_state_topic",
    "fan_mode_stat_tpl": "fan_mode_state_template",
    "ic": "icon",
    "mode_cmd_t": "mode_command_topic",
    "mode_cmd_tpl": "mode_command_template",
    "mode_stat_t": "mode_state_topic",
    "mode_stat_tpl": "mode_state_template",
    "pl_off": "payload_off",
    "pl_on": "payload_on",
    "stat_cla": "state_class",
    "stat_off": "state_off",
    "stat_on": "state_on",
    "stat_t": "state_topic",
    "sug_dsp_prc": "suggested_display_precision",
    "swing_mode_cmd_t": "swing_mode_command_topic",
    "swing_mode_cmd_tpl": "swing_mode_command_template",
    "swing_mode_stat_t": "swing_mode_state_topic",
    "swing_mode_stat_tpl": "swing_mode_state_template",
    "temp_cmd_t": "temperature_command_topic",
    "temp_cmd_tpl": "temperature_command_template",
    "temp_stat_t": "temperature_state_topic",
    "temp_stat_tpl": "temperature_state_template",
    "uniq_id": "unique_id",
    "unit_of_meas": "unit_of_measurement",
    "val_tpl": "value_template",
}
DEVICE_ABBREVIATIONS = {
    "ids": "identifiers",
    "mdl": "model",
    "mf": "manufacturer",
    "sw": "sw_version",
}
AVAILABILITY_ABBREVIATIONS = {
    "t": "topic",
    "pl_avail": "payload_available",
    "pl_not_avail": "payload_not_available",
}

# These names only make sense together with the sub-device the firmware puts them in.
NAME_PREFIXES = {"LWT": "LWT", "LWT2": "LWT", "Prices": "Price"}


def _expand(data: dict[str, Any], names: dict[str, str]) -> dict[str, Any]:
    return {names.get(key, key): value for key, value in data.items()}


@dataclass(frozen=True)
class DiscoveredEntity:
    """One entity announced by the bridge."""

    platform: str
    bridge: str
    unique_id: str
    config: dict[str, Any]

    @property
    def key(self) -> str:
        """Return the identity; the firmware reuses unique ids across platforms."""
        return f"{self.platform}:{self.unique_id}"

    @property
    def group(self) -> str:
        """Return the sub-device the firmware assigned, e.g. DHW or Meters."""
        name = str(self.config["device"].get("name", ""))
        if name.startswith(f"{self.bridge}_"):
            return name[len(self.bridge) + 1 :]
        return name.partition("_")[2]

    @property
    def name(self) -> str:
        """Return a readable name that is unambiguous on a single device."""
        name = str(self.config["name"]).replace("_", " ")
        prefix = NAME_PREFIXES.get(self.group)
        if prefix and not name.startswith(prefix):
            name = f"{prefix} {name}"
        return name

    @property
    def default_entity_id(self) -> str:
        """Return the entity id the MQTT integration would have generated."""
        device = self.config["device"].get("name", self.bridge)
        return f"{self.platform}.{slugify(f'{device} {self.config["name"]}')}"


def parse_discovery(topic: str, payload: str) -> DiscoveredEntity | None:
    """Parse <prefix>/<platform>/<bridge>/<object id>/config, None if not from a bridge."""
    parts = topic.split("/")
    if len(parts) != 5 or parts[4] != "config":
        return None
    try:
        raw = json.loads(payload)
    except ValueError:
        return None
    if not isinstance(raw, dict):
        return None
    config = _expand(raw, ABBREVIATIONS)
    device = config.get("device")
    if (
        not isinstance(device, dict)
        or not config.get("unique_id")
        or not config.get("name")
    ):
        return None
    config["device"] = _expand(device, DEVICE_ABBREVIATIONS)
    if config["device"].get("model") != BRIDGE_MODEL:
        return None
    config["availability"] = [
        _expand(item, AVAILABILITY_ABBREVIATIONS)
        for item in config.get("availability") or []
    ]
    return DiscoveredEntity(parts[1], parts[2], str(config["unique_id"]), config)
