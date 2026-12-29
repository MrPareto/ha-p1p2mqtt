# P1P2MQTT for Home Assistant

<img src="custom_components/p1p2mqtt/brand/icon.png" alt="" width="96" align="right">

Your [P1P2MQTT bridge](https://github.com/Arnold-n/P1P2MQTT) as **one device** in Home Assistant.

🇩🇪 [Deutsche Anleitung](README.de.md)

![The heat pump card](docs/card.png)

The P1P2MQTT bridge connects Daikin and Rotex heat pumps to MQTT. Its firmware groups the
entities by topic, so they show up in Home Assistant as about 20 separate devices
(`bridge0_DHW`, `bridge0_Meters`, `bridge0_COP`, …). This integration puts all of them on a
single device.

- **A heat pump card** that shows the opened unit with every value at its component
- **One device**, with controls, sensors, configuration and diagnostics in separate sections
- **Entity IDs are kept**, so dashboards and automations continue to work
- **Full control**: sends exactly the commands the bridge announces
- **Local**: everything runs over your own MQTT broker
- **Set up in the UI**, in English and German; the card also speaks Dutch

> [!NOTE]
> This is an early version. It is tested automatically against a real MQTT broker and a
> *simulated* bridge that uses messages from firmware 0.9.58rc34 (Daikin E-series). Reports
> from real installations, and from F-series and other models, are very welcome.

## Requirements

- Home Assistant 2026.10 or newer
- The [MQTT integration](https://www.home-assistant.io/integrations/mqtt/), using the default
  discovery prefix `homeassistant`
- A P1P2MQTT bridge that is connected to the same broker

## Installation

### HACS (Marketplace)

1. Add `https://github.com/MrPareto/ha-p1p2mqtt` as a custom repository of type *Integration*.
2. Download **P1P2MQTT** and restart Home Assistant.

### Manually

Copy `custom_components/p1p2mqtt` to `custom_components/p1p2mqtt` in your Home Assistant
configuration folder and restart Home Assistant.

## Setup

Go to **Settings → Devices & services → Add integration** and choose **P1P2MQTT**. The bridge
is found automatically.

### What setup changes on your bridge

The bridge normally announces its entities to the MQTT integration. To avoid having everything
twice, setup moves the bridge to a discovery prefix of its own. After you confirm, it

1. sets the bridge parameter `P15` (discovery prefix) to `p1p2mqtt` and waits for the bridge to
   confirm. Without a confirmation, no entities are removed;
2. saves the bridge settings with `D5`. This also saves other changes you had not saved yet;
3. removes the old discovery messages. The devices disappear from the MQTT integration and the
   entities return on the new device with the same entity IDs.

Good to know:

- **More than one Home Assistant on the same broker?** All of them lose the MQTT devices.
  Install this integration wherever you need the values. It recognizes a bridge that has already
  been moved. Entity IDs you changed yourself are only kept on the instance that did the move.
- Areas, icons and names you gave to the old entities are not carried over.
- The groups `15_param` and `Unknown` contain undocumented raw values. Their entities are
  disabled at first; enable the ones you want on the device page.

## The heat pump card

The card comes with the integration, there is nothing else to install. Edit a dashboard, choose
**Add card** and search for *P1P2MQTT*. Reload the browser once if it is not listed yet.

It finds the values by itself, even if you renamed the entities. Pipes take the color of the
measured temperature and move when something flows. The card shows heating, cooling, hot water,
defrosting, the backup heater and error codes. Tap a value to see its history. Parts your system
does not report, such as a hot water tank, are left out.

<img src="docs/card-dark.png" alt="The card in a dark theme" width="600">

All options can be left out:

| Option | Meaning |
| --- | --- |
| `title` | Heading instead of the device name |
| `device_id` | Which bridge to show, if you have several |
| `layout` | `split` (default) or `monobloc`, where the heat exchanger sits in the outdoor unit |
| `hide_tank`, `hide_heater` | `true` or `false`, if the automatic choice does not fit |
| `entities` | Use another entity for a value, for example a better room sensor |

```yaml
type: custom:p1p2mqtt-card
layout: monobloc
entities:
  room: sensor.living_room_temperature
```

Names for `entities`: `outside`, `outside2`, `fan`, `evap`, `speed`, `discharge`, `amps`, `liquid`, `mid`, `flowT`, `flowT1`, `returnT`, `flowSet`, `liters`, `bar`, `room`, `roomSet`, `tank`, `tankSet`, `heat`, `power`, `powerC`, `powerD`, `buhPower`, `starts`, `hoursH`, `hoursC`, `hoursD`, `compressor`, `pump`, `defrost`, `buh1`, `buh2`, `gas`, `valveTank`, `cooling`, `quiet`, `err1`, `err2`.

### Heat, electricity and COP

These three come from the counters inside the heat pump and cover the compressor without the
backup heater. The card shows the last 24 hours. It shows the totals instead while there is less
than a day of data or less than 10 kWh of electricity, because the counters only have whole kWh.

The card leaves out `Consumption_Heatpump` (W) and `COP_Realtime` on purpose. Without an external
electricity meter the bridge estimates them from the compressor current, 230 V and the number of
phases (parameter `P50`, 1 by default), and it ignores the power factor. On a three-phase unit we
saw less than half of the real consumption. If you have a meter for the heat pump, send its value in
watts to `P1P2/P/meter/U/9/Electricity_Power` at least once a minute; both sensors then use it.

The drawing is a simplified schematic, not a plan of a specific model. All values are what the
bridge reports. For `Refrigerant_2`, shown next to the evaporator, the firmware does not document
where exactly it is measured. Compressor speed is shown in Hz.

## Going back

1. Delete the integration in Home Assistant.
2. Send these messages one by one to the bridge's command topic, by default
   `P1P2/W/P1P2MQTT/bridge0`: `P15 homeassistant`, `D5`, `D3`. The bridge then announces
   itself to the MQTT integration again.
3. Optionally remove the leftover discovery messages from the broker (add `-h`, `-u` and `-P`
   as needed):

   ```bash
   mosquitto_sub -t 'p1p2mqtt/#' --retained-only --remove-retained -W 5
   ```

## Troubleshooting

| Problem | What to check |
| --- | --- |
| The card is missing or outdated | Restart Home Assistant, then reload the browser without its cache. |
| No bridge was found | Is the bridge online, and does it use the same broker? |
| The bridge did not confirm the change | Is it online? No entities were removed; just try again. |
| Controls are unavailable | Turn on the *Control Function* switch. The bridge offers most controls only then. |

Something else? Please [open an issue](https://github.com/MrPareto/ha-p1p2mqtt/issues).

## Development

The tests start Mosquitto and a simulated bridge, and check among other things that this
integration sends the same commands as the MQTT integration. Mosquitto must be installed.

```bash
pip install -r requirements_test.txt
pytest -n 4
```

## Credits and license

The bridge, its firmware and the work of decoding the P1/P2 bus are by
[Arnold Niessen](https://github.com/Arnold-n/P1P2MQTT). This is an independent, unofficial
project. It contains no code from the firmware and is not affiliated with Arnold Niessen,
Home-CliCK, Daikin or Rotex. Product names belong to their owners.

Licensed under the [MIT License](LICENSE).
