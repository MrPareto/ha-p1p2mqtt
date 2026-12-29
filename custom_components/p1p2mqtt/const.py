"""Constants for the P1P2MQTT integration."""

from homeassistant.const import Platform

DOMAIN = "p1p2mqtt"

# Discovery prefix the bridge uses out of the box, read by Home Assistant's MQTT integration.
HA_PREFIX = "homeassistant"
# Discovery prefix the bridge is moved to, so that only this integration reads it.
# The firmware allows 16 characters at most.
OWN_PREFIX = "p1p2mqtt"

BRIDGE_MODEL = "P1P2MQTT_bridge"
DEFAULT_NAME = "Daikin Altherma"

CONF_BRIDGE = "bridge"
CONF_ENTITY_IDS = "entity_ids"

PLATFORMS = [
    Platform.BINARY_SENSOR,
    Platform.BUTTON,
    Platform.CLIMATE,
    Platform.NUMBER,
    Platform.SELECT,
    Platform.SENSOR,
    Platform.SWITCH,
    Platform.TEXT,
]
