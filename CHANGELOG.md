# Changelog

## 0.1.2

- Field settings show their values again. Their templates read `value_json`, which was missing, so
  the entities stayed unknown and every message logged an error.

## 0.1.1

- The card shows heat, electricity and COP from the heat pump's own kWh counters. The values in
  watts are gone: without an external meter the bridge only estimates the electricity, and on a
  three-phase unit the result was far too low.

## 0.1.0

First version.

- All entities of a P1P2MQTT bridge on one device
- Heat pump card: the opened unit with live values at each component
- Guided move from the MQTT integration that keeps the entity IDs
- English and German translations
