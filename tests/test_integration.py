"""End-to-end: Home Assistant, a real broker and a simulated bridge."""

import asyncio
import json
from unittest.mock import patch

import pytest
from homeassistant.config_entries import ConfigEntryState
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.p1p2mqtt import migration

from .conftest import ENTITIES, STATES, L, P

DOMAIN = "p1p2mqtt"


async def wait_for(check, seconds=15):
    for _ in range(seconds * 20):
        if check():
            return
        await asyncio.sleep(0.05)
    assert check()


@pytest.fixture
async def mqtt_entry(hass, bridge, broker):
    entry = MockConfigEntry(domain="mqtt", version=2, minor_version=1, data={"broker": "127.0.0.1", "port": broker, "protocol": "5"}, options={"discovery": True, "discovery_prefix": "homeassistant"})
    entry.add_to_hass(hass)
    with patch("homeassistant.config.async_hass_config_yaml", return_value={}):
        assert await hass.config_entries.async_setup(entry.entry_id)
    registry = er.async_get(hass)
    await wait_for(lambda: len(er.async_entries_for_config_entry(registry, entry.entry_id)) == len(ENTITIES))
    await wait_for(lambda: hass.states.get("sensor.bridge0_lwt_abs_heating").state == "35.0")
    yield entry
    await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()


async def start_flow(hass):
    return await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})


@pytest.fixture
async def migrated(hass, mqtt_entry, bridge):
    # An id the user changed must survive as well.
    er.async_get(hass).async_update_entity("climate.bridge0_lwt_deviation_heating", new_entity_id="climate.bridge0_lwt_abs_heating")
    result = await start_flow(hass)
    assert result["step_id"] == "migrate"
    assert result["description_placeholders"]["count"] == str(len(ENTITIES))
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {"name": "Daikin Altherma"})
    assert result["type"] == "create_entry", result
    registry = er.async_get(hass)
    await wait_for(lambda: len(er.async_entries_for_config_entry(registry, result["result"].entry_id)) == len(ENTITIES))
    await wait_for(lambda: hass.states.get("sensor.bridge0_lwt_abs_heating").state == "35.0")
    await wait_for(lambda: hass.states.get("climate.bridge0_dhw_dhw_setpoint").attributes.get("current_temperature") == 46.5)
    yield result["result"]


async def test_one_device_same_ids(hass, migrated, mqtt_entry, bridge):
    entities, devices = er.async_get(hass), dr.async_get(hass)
    assert len(dr.async_entries_for_config_entry(devices, migrated.entry_id)) == 1
    await wait_for(lambda: not dr.async_entries_for_config_entry(devices, mqtt_entry.entry_id))
    assert not er.async_entries_for_config_entry(entities, mqtt_entry.entry_id)
    assert {e.entity_id for e in er.async_entries_for_config_entry(entities, migrated.entry_id)} == {
        "sensor.bridge0_lwt_abs_heating", "sensor.bridge0_cop_cop_realtime",
        "sensor.bridge0_mode_date_time_daikin", "sensor.bridge0_15_param_param15_0e",
        "sensor.bridge0_dhw_dhw_setpoint", "sensor.bridge0_fieldsettings_e_07_a223_dhw_tank_type",
        "binary_sensor.bridge0_mode_compressor",
        "switch.bridge0_bridge_control_function", "number.bridge0_prices_gas",
        "select.bridge0_quiet_quiet_level_when_on", "button.bridge0_bridge_restart_p1p2mqtt_esp",
        "climate.bridge0_dhw_dhw_setpoint", "climate.bridge0_lwt_abs_heating",
    }
    device = dr.async_entries_for_config_entry(devices, migrated.entry_id)[0]
    assert (device.name, device.sw_version) == ("Daikin Altherma", "0.9.58rc34")
    assert bridge.commands == ["P15 p1p2mqtt", "D5"]


async def test_states(hass, migrated):
    def state(entity_id):
        return hass.states.get(entity_id).state

    assert state("sensor.bridge0_cop_cop_realtime") == "4.2"
    assert state("sensor.bridge0_mode_date_time_daikin") == "Mo 2026-12-28 21:00"
    assert state("sensor.bridge0_fieldsettings_e_07_a223_dhw_tank_type") == "4"  # value_json
    assert state("binary_sensor.bridge0_mode_compressor") == "on"
    assert state("switch.bridge0_bridge_control_function") == "on"
    assert state("number.bridge0_prices_gas") == "0.11"
    assert state("select.bridge0_quiet_quiet_level_when_on") == "Level 3"
    assert state("button.bridge0_bridge_restart_p1p2mqtt_esp") == "unknown"
    assert hass.states.get("sensor.bridge0_15_param_param15_0e") is None  # off by default
    dhw = hass.states.get("climate.bridge0_dhw_dhw_setpoint")
    assert (dhw.state, dhw.attributes["temperature"]) == ("heat", 48.0)
    assert hass.states.get("sensor.bridge0_lwt_abs_heating").name == "Daikin Altherma LWT Abs Heating"


@pytest.mark.parametrize(
    ("domain", "service", "entity_id", "data", "command"),
    [
        ("climate", "set_temperature", "climate.bridge0_dhw_dhw_setpoint", {"temperature": 50}, "E36000301F4"),
        ("climate", "set_hvac_mode", "climate.bridge0_dhw_dhw_setpoint", {"hvac_mode": "off"}, "E35004000 35003E00"),
        ("climate", "set_temperature", "climate.bridge0_lwt_abs_heating", {"temperature": -2}, "E360008FFEC"),
        ("switch", "turn_off", "switch.bridge0_bridge_control_function", {}, "L0"),
        ("number", "set_value", "number.bridge0_prices_gas", {"value": 0.5}, "E3D001F0032"),
        ("select", "select_option", "select.bridge0_quiet_quiet_level_when_on", {"option": "Level 2"}, "E3A004D1"),
        ("button", "press", "button.bridge0_bridge_restart_p1p2mqtt_esp", {}, "D0"),
    ],
)
async def test_commands_match_mqtt(hass, mqtt_entry, bridge, domain, service, entity_id, data, command):
    """The MQTT integration and this one must send the very same command."""
    er.async_get(hass).async_update_entity("climate.bridge0_lwt_deviation_heating", new_entity_id="climate.bridge0_lwt_abs_heating")
    # The MQTT integration does not get retained messages again after a rename.
    for topic, payload in STATES.items():
        bridge.send(topic, payload)
    await wait_for(lambda: hass.states.get(entity_id) and hass.states.get(entity_id).state != "unavailable")
    call = {"entity_id": entity_id, **data}
    await hass.services.async_call(domain, service, call, blocking=True)
    await wait_for(lambda: command in bridge.commands)

    result = await start_flow(hass)
    await hass.config_entries.flow.async_configure(result["flow_id"], {"name": "Daikin"})
    await wait_for(lambda: hass.states.get(entity_id) and hass.states.get(entity_id).state != "unavailable")
    bridge.commands.clear()
    await hass.services.async_call(domain, service, call, blocking=True)
    await wait_for(lambda: bridge.commands)
    assert bridge.commands == [command]


async def test_updates_and_availability(hass, migrated, bridge):
    bridge.send(f"{P}/S/0/Abs_Heating", "36.5")
    await wait_for(lambda: hass.states.get("sensor.bridge0_lwt_abs_heating").state == "36.5")
    bridge.send(f"{P}/A/8/Control_Function", "0")
    await wait_for(lambda: hass.states.get("climate.bridge0_dhw_dhw_setpoint").state == "unavailable")
    assert hass.states.get("sensor.bridge0_lwt_abs_heating").state == "36.5"
    bridge.send(L, "offline")
    await wait_for(lambda: hass.states.get("sensor.bridge0_lwt_abs_heating").state == "unavailable")
    bridge.send(L, "online")
    await wait_for(lambda: hass.states.get("sensor.bridge0_lwt_abs_heating").state == "36.5")


async def test_rebuild_and_changed_config(hass, migrated, bridge):
    platform, config = ENTITIES[0]
    bridge.send(bridge.topic(platform, config), "")
    await wait_for(lambda: hass.states.get("sensor.bridge0_lwt_abs_heating").state == "unavailable")
    bridge.send(f"{P}/S/0/Other", "20.0")
    bridge.send(bridge.topic(platform, config), json.dumps({**config, "stat_t": f"{P}/S/0/Other"}))
    await wait_for(lambda: hass.states.get("sensor.bridge0_lwt_abs_heating").state == "20.0")


async def test_reload(hass, migrated):
    assert await hass.config_entries.async_unload(migrated.entry_id)
    assert migrated.state is ConfigEntryState.NOT_LOADED
    assert await hass.config_entries.async_setup(migrated.entry_id)
    await wait_for(lambda: hass.states.get("climate.bridge0_dhw_dhw_setpoint").state == "heat")
    assert hass.states.get("sensor.bridge0_lwt_abs_heating").state == "35.0"


async def test_no_answer_changes_nothing(hass, mqtt_entry, bridge, monkeypatch):
    monkeypatch.setattr(migration, "CONFIRM_SECONDS", 2)
    bridge.responsive = False
    result = await start_flow(hass)
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {"name": "Daikin"})
    assert result["errors"] == {"base": "not_confirmed"}
    assert hass.states.get("sensor.bridge0_lwt_abs_heating").state == "35.0"
    assert "D5" not in bridge.commands


async def test_second_home_assistant(hass, bridge, mqtt_entry):
    """A bridge that was already moved is discovered without touching it."""
    for platform, config in ENTITIES:
        bridge.send(bridge.topic(platform, config), "")
    bridge.prefix = DOMAIN
    bridge.announce()
    await wait_for(lambda: not er.async_entries_for_config_entry(er.async_get(hass), mqtt_entry.entry_id))
    result = await start_flow(hass)
    assert result["step_id"] == "confirm"
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {"name": "Daikin"})
    await wait_for(lambda: hass.states.get("climate.bridge0_dhw_dhw_setpoint"))
    await wait_for(lambda: hass.states.get("climate.bridge0_dhw_dhw_setpoint").state == "heat")
    assert bridge.commands == []


async def test_card(hass, migrated, hass_ws_client, hass_client_no_auth):
    """The card is served, loaded by the frontend and finds renamed entities."""
    er.async_get(hass).async_update_entity("binary_sensor.bridge0_mode_compressor", new_entity_id="binary_sensor.my_compressor")
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "p1p2mqtt/entities"})
    response = await client.receive_json()
    assert response["success"], response
    (device,) = response["result"]["devices"]
    assert device["name"] == "Daikin Altherma"
    assert device["entities"]["binary_sensor:compressor"] == "binary_sensor.my_compressor"
    assert device["entities"]["sensor:cop_realtime"] == "sensor.bridge0_cop_cop_realtime"
    url = next(u for u in hass.data["frontend_extra_module_url"].urls if "p1p2mqtt" in u)
    page = await (await hass_client_no_auth()).get(url)
    assert page.status == 200
    assert "p1p2mqtt-card" in await page.text()
