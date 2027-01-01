"""Real MQTT broker and a simulated bridge."""

import json
import shutil
import socket
import subprocess
import time

import paho.mqtt.client as paho
import pytest

W = "P1P2/W/P1P2MQTT/bridge0"
S = "P1P2/S/P1P2MQTT/bridge0"
P = "P1P2/P/P1P2MQTT/bridge0"
L = "P1P2/L/P1P2MQTT/bridge0"
CONTROL = {"topic": f"{P}/A/8/Control_Function", "pl_avail": 1, "pl_not_avail": 0}


def _config(group, name, uid, control=False, **extra):
    avty = [{"topic": L, "pl_avail": "online", "pl_not_avail": "offline"}]
    if control:
        avty.append(CONTROL)
    return {
        "name": name,
        "uniq_id": f"P1P2MQTT_bridge0_{uid}",
        "avty": avty,
        "avty_mode": "all",
        "dev": {
            "name": f"bridge0_{group}",
            "ids": [f"bridge0_{group}"],
            "mf": "Home-CliCK",
            "mdl": "P1P2MQTT_bridge",
            "sw": "0.9.58rc34",
        },
        **extra,
    }


TEMP = {"dev_cla": "temperature", "unit_of_meas": "°C", "stat_cla": "measurement"}
MODES = "{% set modes={'0':'off','1':'heat'} %}{{ modes[value] if value in modes.keys() else modes['0']}}"

# Payloads as sent by firmware 0.9.58rc34.
ENTITIES = [
    ("sensor", _config("LWT", "Abs_Heating", "S0_Abs_Heating_0", stat_t=f"{P}/S/0/Abs_Heating", sug_dsp_prc=1, **TEMP)),
    ("sensor", _config("COP", "COP_Realtime", "C9_COP_Realtime_9", stat_t=f"{P}/C/9/COP_Realtime", stat_cla="measurement", unit_of_meas=" ", sug_dsp_prc=1)),
    ("sensor", _config("Mode", "Date_Time_Daikin", "M9_Date_Time_Daikin_9", stat_t=f"{P}/M/9/Date_Time_Daikin")),
    ("sensor", _config("15_param", "Param15_0E", "M1_Param15_0E_1", stat_t=f"{P}/M/1/Param15_0E")),
    ("sensor", _config("DHW", "DHW_Setpoint", "S0_DHW_Setpoint_0", stat_t=f"{P}/S/0/DHW_Setpoint", **TEMP)),
    ("sensor", _config("FieldSettings", "E_07_A223_DHW_Tank_Type", "F_E_07", stat_t=f"{P}/F/F/E_07_A223_DHW_Tank_Type", val_tpl="{{value_json.val}}")),
    ("binary_sensor", _config("Mode", "Compressor", "S1_Compressor_1", stat_t=f"{P}/S/1/Compressor", pl_on=1, pl_off=0)),
    ("switch", _config("Bridge", "Control_Function", "A8_Control_Function_8", stat_t=f"{P}/A/8/Control_Function", cmd_t=W, pl_on="L1", pl_off="L0", stat_on=1, stat_off=0, qos=1)),
    ("number", _config("Prices", "Gas", "Gas_Number", True, stat_t=f"{P}/S/0/Gas", cmd_t=W, cmd_tpl="{{'E3D001F%04X'|format((value*100)|int)}}", min=0.01, max=990, step=0.01, mode="box", unit_of_meas="€/kWh")),
    ("select", _config("Quiet", "Quiet_Level_When_On", "C9_Quiet_Level_When_On_9", True, stat_t=f"{P}/C/9/Quiet_Level_When_On", cmd_t=W, options=["Level 1", "Level 2", "Level 3"], val_tpl="{% set modes={'0':'Level 1','1':'Level 2','2':' Level 3'} %}{{ modes[value] if (value) in modes.keys() else modes['0']}}", cmd_tpl="{% set modes={'Level 1':0,'Level 2':1,'Level 3':2}%}{{'E3A004D%i'|format(((modes[value])|int) if value in modes.keys() else 0)}}")),
    ("button", _config("Bridge", "Restart_P1P2MQTT_ESP", "A9_Restart_P1P2MQTT_ESP_9", cmd_t=W, cmd_tpl="D0", dev_cla="restart")),
    ("climate", _config("DHW", "DHW_Setpoint", "S0_DHW_Setpoint_0", True, qos=1, modes=["off", "heat"], mode_stat_t=f"{P}/S/1/DHW", mode_stat_tpl=MODES, mode_cmd_t=W, mode_cmd_tpl="{% set modes={'off':0,'heat':1} %}{{'E350040%02X 35003E%02X'|format((modes[value]|int) if value in modes.keys() else 0, (modes[value]|int) if value in modes.keys() else 0)}}", temp_stat_t=f"{P}/S/0/DHW_Setpoint", temp_cmd_t=W, temp_cmd_tpl="{{'E360003%04X'|format((value*10)|int)}}", curr_temp_t=f"{P}/T/1/Temperature_R5T_DHW_Tank", min_temp=30, max_temp=65, temp_step=1)),
    ("climate", _config("LWT", "Deviation_Heating", "LWT_Heating", True, modes=["off", "heat"], mode_stat_t=f"{P}/S/0/Altherma_On", mode_stat_tpl=MODES, mode_cmd_t=W, mode_cmd_tpl="X", temp_stat_t=f"{P}/S/0/Deviation_Heating", temp_cmd_t=W, temp_cmd_tpl="{%if(value<0)%}{{'E360008%04X'|format((65536+value*10)|int)}}{%else%}{{'E360008%04X'|format((value*10)|int)}}{%endif%}", min_temp=-10, max_temp=10, temp_step=1)),
]
STATES = {
    L: "online",
    f"{P}/F/F/E_07_A223_DHW_Tank_Type": '{"val":4, "min":0, "max":8, "stepsize":1, "bits":"00", "bitsstep":"0x00"}',
    f"{P}/A/8/Control_Function": "1",
    f"{P}/S/0/Abs_Heating": "35.0",
    f"{P}/C/9/COP_Realtime": "4.2",
    f"{P}/M/9/Date_Time_Daikin": "Mo 2026-12-28 21:00",
    f"{P}/M/1/Param15_0E": "3",
    f"{P}/S/1/Compressor": "1",
    f"{P}/S/0/Gas": "0.11",
    f"{P}/C/9/Quiet_Level_When_On": "2",
    f"{P}/S/1/DHW": "1",
    f"{P}/S/0/DHW_Setpoint": "48.0",
    f"{P}/T/1/Temperature_R5T_DHW_Tank": "46.5",
    f"{P}/S/0/Altherma_On": "1",
    f"{P}/S/0/Deviation_Heating": "0",
}


class Bridge:
    """Behaves like the firmware as far as Home Assistant can tell."""

    def __init__(self, port):
        self.prefix = "homeassistant"
        self.commands = []
        self.responsive = True
        self.client = paho.Client(paho.CallbackAPIVersion.VERSION2)
        self.client.on_message = self._command
        self.client.on_connect = lambda c, *_: c.subscribe(W, 1)
        self.client.connect("127.0.0.1", port)
        self.client.loop_start()
        for topic, payload in STATES.items():
            self.send(topic, payload)
        self.announce()

    def send(self, topic, payload, retain=True):
        self.client.publish(topic, payload, 1, retain).wait_for_publish(5)

    def topic(self, platform, config):
        return f"{self.prefix}/{platform}/bridge0/{config['uniq_id']}/config"

    def announce(self):
        for platform, config in ENTITIES:
            self.send(self.topic(platform, config), json.dumps(config))

    def _command(self, client, _userdata, msg):
        command = msg.payload.decode()
        self.commands.append(command)
        if command.startswith("P15 ") and self.responsive:
            old, self.prefix = self.prefix, command[4:]
            client.publish(S, f"* [ESP] P15: HAconfig prefix          changed from {old} to {self.prefix}")


@pytest.fixture
def broker(tmp_path, socket_enabled):
    """Run mosquitto."""
    binary = shutil.which("mosquitto", path="/usr/sbin:/usr/local/sbin:/usr/bin:/opt/homebrew/sbin")
    if not binary:
        pytest.skip("mosquitto is not installed")
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    # Without a configuration file mosquitto accepts anonymous local clients.
    log = tmp_path / "mosquitto.log"
    with log.open("w") as output:
        process = subprocess.Popen([binary, "-p", str(port)], stdout=output, stderr=output)
    for _ in range(100):
        try:
            socket.create_connection(("127.0.0.1", port), 1).close()
            break
        except ConnectionRefusedError:
            time.sleep(0.1)
    else:
        process.kill()
        pytest.fail(f"mosquitto did not start: {log.read_text()}")
    yield port
    process.terminate()
    process.wait()


@pytest.fixture
def bridge(broker):
    """Run the simulated bridge."""
    bridge = Bridge(broker)
    yield bridge
    bridge.client.disconnect()
    bridge.client.loop_stop()


@pytest.fixture(autouse=True)
def _custom(enable_custom_integrations):
    """Load custom_components."""


@pytest.fixture(autouse=True)
def mock_bluetooth_adapters():
    """Replace the plugin's Bluetooth mock, which is not needed here."""
