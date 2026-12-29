# P1P2MQTT für Home Assistant

<img src="custom_components/p1p2mqtt/brand/icon.png" alt="" width="96" align="right">

Deine [P1P2MQTT-Bridge](https://github.com/Arnold-n/P1P2MQTT) als **ein Gerät** in Home Assistant.

🇬🇧 [English](README.md)

![Die Wärmepumpen-Karte](docs/card-de.png)

Die P1P2MQTT-Bridge verbindet Wärmepumpen von Daikin und Rotex mit MQTT. Ihre Firmware
gruppiert die Entitäten nach Themen, deshalb erscheinen sie in Home Assistant als rund 20
einzelne Geräte (`bridge0_DHW`, `bridge0_Meters`, `bridge0_COP`, …). Diese Integration fasst
sie zu einem Gerät zusammen.

- **Eine Wärmepumpen-Karte**, die das geöffnete Gerät mit jedem Wert am richtigen Bauteil zeigt
- **Ein Gerät**, übersichtlich getrennt nach Steuerung, Sensoren, Konfiguration und Diagnose
- **Entity-IDs bleiben gleich**, Dashboards und Automationen funktionieren weiter
- **Volle Steuerung**: Gesendet werden genau die Befehle, die die Bridge vorgibt
- **Lokal**: Alles läuft über deinen eigenen MQTT-Broker
- **Einrichtung in der Oberfläche**, auf Deutsch und Englisch; die Karte kann auch Niederländisch

> [!NOTE]
> Dies ist eine frühe Version. Sie wird automatisch gegen einen echten MQTT-Broker und eine
> *simulierte* Bridge getestet, mit Nachrichten der Firmware 0.9.58rc34 (Daikin E-Serie).
> Rückmeldungen von echten Anlagen, auch mit F-Serie und anderen Modellen, sind sehr willkommen.

## Voraussetzungen

- Home Assistant 2026.10 oder neuer
- Die [MQTT-Integration](https://www.home-assistant.io/integrations/mqtt/) mit dem üblichen
  Discovery-Prefix `homeassistant`
- Eine P1P2MQTT-Bridge am selben Broker

## Installation

### HACS (Marketplace)

1. `https://github.com/MrPareto/ha-p1p2mqtt` als benutzerdefiniertes Repository vom Typ
   *Integration* hinzufügen.
2. **P1P2MQTT** herunterladen und Home Assistant neu starten.

### Manuell

`custom_components/p1p2mqtt` nach `custom_components/p1p2mqtt` im Konfigurationsordner von
Home Assistant kopieren und Home Assistant neu starten.

## Einrichtung

Unter **Einstellungen → Geräte & Dienste → Integration hinzufügen** die Integration
**P1P2MQTT** wählen. Die Bridge wird automatisch gefunden.

### Was die Einrichtung an deiner Bridge ändert

Normalerweise meldet die Bridge ihre Entitäten an die MQTT-Integration. Damit nichts doppelt
erscheint, bekommt sie bei der Einrichtung ein eigenes Discovery-Prefix. Nach deiner Bestätigung

1. wird der Parameter `P15` (Discovery-Prefix) auf `p1p2mqtt` gestellt und auf die Bestätigung
   der Bridge gewartet. Bleibt sie aus, werden keine Entitäten entfernt;
2. werden die Einstellungen der Bridge mit `D5` gespeichert, auch andere, die du noch nicht
   gespeichert hattest;
3. werden die alten Discovery-Nachrichten entfernt. Die Geräte verschwinden aus der
   MQTT-Integration, und die Entitäten kommen mit denselben Entity-IDs am neuen Gerät zurück.

Gut zu wissen:

- **Mehrere Home Assistants am selben Broker?** Alle verlieren die MQTT-Geräte. Installiere
  die Integration überall, wo du die Werte brauchst. Eine bereits umgestellte Bridge erkennt sie.
  Selbst geänderte Entity-IDs bleiben nur dort erhalten, wo die Umstellung ausgeführt wurde.
- Bereiche, Symbole und Namen, die du den alten Entitäten gegeben hast, werden nicht übernommen.
- Die Gruppen `15_param` und `Unknown` enthalten undokumentierte Rohwerte. Ihre Entitäten sind
  anfangs deaktiviert und lassen sich auf der Geräteseite einzeln aktivieren.

## Die Wärmepumpen-Karte

Die Karte kommt mit der Integration, du musst nichts weiter installieren. Bearbeite ein Dashboard,
wähle **Karte hinzufügen** und suche nach *P1P2MQTT*. Fehlt sie noch, lade den Browser einmal neu.

Sie findet die Werte selbst, auch wenn du Entitäten umbenannt hast. Die Rohre nehmen die Farbe der
gemessenen Temperatur an und bewegen sich, wenn etwas fließt. Die Karte zeigt Heizen, Kühlen,
Warmwasser, Abtauen, den Heizstab und Fehlercodes. Tippe auf einen Wert, um den Verlauf zu sehen.
Was deine Anlage nicht meldet, zum Beispiel ein Warmwasserspeicher, wird weggelassen.

Alle Optionen sind freiwillig:

| Option | Bedeutung |
| --- | --- |
| `title` | Überschrift statt des Gerätenamens |
| `device_id` | Welche Bridge gezeigt wird, falls du mehrere hast |
| `layout` | `split` (Standard) oder `monobloc` mit dem Wärmetauscher im Außengerät |
| `hide_tank`, `hide_heater` | `true` oder `false`, falls die automatische Auswahl nicht passt |
| `entities` | Eine andere Entität für einen Wert, zum Beispiel ein besserer Raumfühler |

```yaml
type: custom:p1p2mqtt-card
layout: monobloc
entities:
  room: sensor.living_room_temperature
```

Namen für `entities`: `outside`, `outside2`, `fan`, `evap`, `speed`, `discharge`, `amps`, `liquid`, `mid`, `flowT`, `flowT1`, `returnT`, `flowSet`, `liters`, `bar`, `room`, `roomSet`, `tank`, `tankSet`, `heat`, `power`, `buhPower`, `cop`, `starts`, `hoursH`, `hoursC`, `hoursD`, `compressor`, `pump`, `defrost`, `buh1`, `buh2`, `gas`, `valveTank`, `cooling`, `quiet`, `err1`, `err2`.

Die Zeichnung ist ein vereinfachtes Schema, kein Plan eines bestimmten Modells. Alle Werte kommen so
von der Bridge. Bei `Refrigerant_2`, gezeigt am Verdampfer, dokumentiert die Firmware nicht, wo genau
gemessen wird. Die Verdichterdrehzahl wird in Hz angezeigt.

## Zurück zum alten Zustand

1. Die Integration in Home Assistant löschen.
2. Nacheinander an das Befehls-Topic der Bridge senden, normalerweise
   `P1P2/W/P1P2MQTT/bridge0`: `P15 homeassistant`, `D5`, `D3`. Danach meldet sich die Bridge
   wieder bei der MQTT-Integration.
3. Optional die übrigen Discovery-Nachrichten vom Broker entfernen (bei Bedarf mit `-h`, `-u`
   und `-P`):

   ```bash
   mosquitto_sub -t 'p1p2mqtt/#' --retained-only --remove-retained -W 5
   ```

## Hilfe bei Problemen

| Problem | Was du prüfen kannst |
| --- | --- |
| Die Karte fehlt oder ist veraltet | Home Assistant neu starten, dann den Browser ohne Zwischenspeicher neu laden. |
| Keine Bridge gefunden | Ist die Bridge online und am selben Broker? |
| Die Bridge hat die Änderung nicht bestätigt | Ist sie online? Es wurden keine Entitäten entfernt, versuche es einfach erneut. |
| Steuerelemente sind nicht verfügbar | Den Schalter *Control Function* einschalten. Erst dann gibt die Bridge die meisten Steuerungen frei. |

Etwas anderes? Bitte [ein Issue anlegen](https://github.com/MrPareto/ha-p1p2mqtt/issues),
gern auf Deutsch.

## Dank und Lizenz

Die Bridge, ihre Firmware und die Entschlüsselung des P1/P2-Busses stammen von
[Arnold Niessen](https://github.com/Arnold-n/P1P2MQTT). Dies ist ein unabhängiges, inoffizielles
Projekt. Es enthält keinen Code der Firmware und steht in keiner Verbindung zu Arnold Niessen,
Home-CliCK, Daikin oder Rotex. Produktnamen gehören ihren Inhabern.

Lizenziert unter der [MIT-Lizenz](LICENSE).
