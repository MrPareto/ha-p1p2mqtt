/* P1P2MQTT heat pump card: an opened heat pump with every value at its component.
   Usage: type: custom:p1p2mqtt-card
   Options: title, device_id, layout (split | monobloc), hide_tank, hide_heater,
   entities (map of value -> entity id; works without the integration as well) */

const TEXT = {
  en: {
    outdoor: "OUTDOOR UNIT", indoor: "INDOOR UNIT", heating: "HEATING CIRCUIT", tank: "HOT WATER",
    compressor: "Compressor", exchanger: "Heat exchanger", evaporator: "Evaporator", expansion: "Expansion valve",
    fourway: "4-way valve", buh: "Backup heater", heat: "Heat", power: "Electricity", total: "TOTAL", day: "LAST 24 H", target: "Target",
    starts: "starts", off: "off", on: "on",
    m_heat: "Heating", m_cool: "Cooling", m_dhw: "Hot water", m_defrost: "Defrosting", m_idle: "Standby", m_pump: "Pump running",
    m_offline: "Bridge offline", error: "Error", quiet: "Quiet mode", gas: "Gas boiler",
    none: "No P1P2MQTT device found. Set up the P1P2MQTT integration first.",
    name: "Heat pump", desc: "Opened heat pump with live values at each component",
    t_outside: "Outside temperature", t_fan: "Fan speed", t_evap: "Refrigerant temperature (Refrigerant_2, position not documented)",
    t_comp: "Compressor speed", t_dis: "Hot gas after the compressor",
    t_liq: "Liquid refrigerant after the heat exchanger (R3T)", t_mid: "Water after the heat exchanger (R1T)",
    t_flow: "Flow temperature after the backup heater (R2T)", t_ret: "Return temperature (R4T)",
    t_perf: "Counters of the heat pump, compressor only, without the backup heater", t_lit: "Water flow", t_bar: "Water pressure", t_set: "Flow temperature target",
  },
  de: {
    outdoor: "AUSSENGERÄT", indoor: "INNENGERÄT", heating: "HEIZKREIS", tank: "WARMWASSER",
    compressor: "Verdichter", exchanger: "Wärmetauscher", evaporator: "Verdampfer", expansion: "Expansionsventil",
    fourway: "4-Wege-Ventil", buh: "Heizstab", heat: "Wärme", power: "Strom", total: "GESAMT", day: "LETZTE 24 H", target: "Soll",
    starts: "Starts", off: "aus", on: "an",
    m_heat: "Heizen", m_cool: "Kühlen", m_dhw: "Warmwasser", m_defrost: "Abtauen", m_idle: "Bereitschaft", m_pump: "Pumpe läuft",
    m_offline: "Bridge offline", error: "Fehler", quiet: "Flüstermodus", gas: "Gaskessel",
    none: "Kein P1P2MQTT-Gerät gefunden. Richte zuerst die Integration P1P2MQTT ein.",
    name: "Wärmepumpe", desc: "Aufgeschraubte Wärmepumpe mit Live-Werten an jedem Bauteil",
    t_outside: "Außentemperatur", t_fan: "Ventilatordrehzahl", t_evap: "Kältemitteltemperatur (Refrigerant_2, Messort nicht dokumentiert)",
    t_comp: "Verdichterdrehzahl", t_dis: "Heißgas nach dem Verdichter",
    t_liq: "Flüssiges Kältemittel nach dem Wärmetauscher (R3T)", t_mid: "Wasser nach dem Wärmetauscher (R1T)",
    t_flow: "Vorlauf nach dem Heizstab (R2T)", t_ret: "Rücklauf (R4T)",
    t_perf: "Zähler der Wärmepumpe, nur Verdichter, ohne Heizstab", t_lit: "Durchfluss", t_bar: "Wasserdruck", t_set: "Vorlauf-Sollwert",
  },
  nl: {
    outdoor: "BUITENUNIT", indoor: "BINNENUNIT", heating: "VERWARMING", tank: "WARM WATER",
    compressor: "Compressor", exchanger: "Warmtewisselaar", evaporator: "Verdamper", expansion: "Expansieventiel",
    fourway: "4-wegklep", buh: "Elektrisch element", heat: "Warmte", power: "Stroom", total: "TOTAAL", day: "LAATSTE 24 U", target: "Doel",
    starts: "starts", off: "uit", on: "aan",
    m_heat: "Verwarmen", m_cool: "Koelen", m_dhw: "Warm water", m_defrost: "Ontdooien", m_idle: "Stand-by", m_pump: "Pomp draait",
    m_offline: "Bridge offline", error: "Fout", quiet: "Stille modus", gas: "Gasketel",
    none: "Geen P1P2MQTT-apparaat gevonden. Stel eerst de integratie P1P2MQTT in.",
    name: "Warmtepomp", desc: "Opengewerkte warmtepomp met actuele waarden bij elk onderdeel",
    t_outside: "Buitentemperatuur", t_fan: "Ventilatorsnelheid", t_evap: "Koudemiddeltemperatuur (Refrigerant_2, meetplaats niet gedocumenteerd)",
    t_comp: "Compressorsnelheid", t_dis: "Heet gas na de compressor",
    t_liq: "Vloeibaar koudemiddel na de warmtewisselaar (R3T)", t_mid: "Water na de warmtewisselaar (R1T)",
    t_flow: "Aanvoer na het elektrische element (R2T)", t_ret: "Retour (R4T)",
    t_perf: "Tellers van de warmtepomp, alleen compressor, zonder elektrisch element", t_lit: "Doorstroming", t_bar: "Waterdruk", t_set: "Doeltemperatuur aanvoer",
  },
};

// Platform and name as announced by the firmware, compared in lower case.
const E = {
  outside: "sensor:Temperature_Outside_Unit", outside2: "sensor:Temperature_Outside",
  fan: "sensor:Fan_RPM", evap: "sensor:Temperature_Refrigerant_2", speed: "sensor:Compressor_RPM",
  discharge: "sensor:Temperature_Refrigerant_Discharge", amps: "sensor:Inverter_Primary_Current",
  liquid: "sensor:Temperature_R3T_Refrigerant", mid: "sensor:Temperature_R1T_HP2Gas_Water",
  flowT: "sensor:Temperature_R2T_Leaving_Water", flowT1: "sensor:Temperature_R1T_Leaving_Water",
  returnT: "sensor:Temperature_R4T_Return_Water", flowSet: "sensor:LWT_Setpoint",
  liters: "sensor:Flow", bar: "sensor:Water_Pressure", room: "sensor:Temperature_Room",
  roomSet: "sensor:Room_Heating_Setpoint", tank: "sensor:Temperature_R5T_DHW_Tank", tankSet: "sensor:DHW_Setpoint",
  heat: "sensor:Energy_Produced_Compressor_Total", power: "sensor:Electricity_Consumed_Compressor_Heating",
  powerC: "sensor:Electricity_Consumed_Compressor_Cooling", powerD: "sensor:Electricity_Consumed_Compressor_DHW",
  buhPower: "sensor:Consumption_BUH", starts: "sensor:Starts_Compressor", hoursH: "sensor:Hours_Compressor_Heating",
  hoursC: "sensor:Hours_Compressor_Cooling", hoursD: "sensor:Hours_Compressor_DHW",
  compressor: "binary_sensor:Compressor", pump: "binary_sensor:Circulation_Pump", defrost: "binary_sensor:Defrost_Active",
  buh1: "binary_sensor:BUH", buh2: "binary_sensor:BUH_2", gas: "binary_sensor:Gasboiler_Active", valveTank: "binary_sensor:Valve_DHW_Tank",
  cooling: "binary_sensor:Climate_Cooling", quiet: "sensor:Quiet_Mode_Active",
  err1: "sensor:ErrorCode1", err2: "sensor:ErrorCode2",
};

// The counters only have whole kWh. Below this the COP of a day would be off by more than about 10 %.
const MIN_KWH = 10;
const POWER = ["power", "powerC", "powerD"];
const KWH = { Wh: 0.001, kWh: 1, MWh: 1000 };

const MISSING = new Set(["unavailable", "unknown", ""]);

const celsius = (value, unit) => (unit === "°F" ? ((value - 32) * 5) / 9 : value);

// 5 °C blue … 30 °C violet … 55 °C red
const color = (t) => {
  if (!Number.isFinite(t)) return "var(--disabled-text-color, #9e9e9e)";
  const share = Math.max(0, Math.min(1, (t - 5) / 50));
  return `hsl(${Math.round((215 + share * 150) % 360)} 74% 56%)`;
};

const chip = (key, x, y, tip) =>
  `<g class="chip" data-e="${key}" data-chip="${key}" data-x="${x}" data-y="${y}"><title>${tip}</title>` +
  `<rect y="${y - 15}" height="30" rx="15"/><circle cy="${y}" r="4.5"/><text x="${x}" y="${y + 5.5}"></text></g>`;

const pipe = (id, cls, d) =>
  `<g class="${cls}"><path class="pipe edge" d="${d}"/><path id="${id}" class="pipe" d="${d}"/><path class="shine" d="${d}"/></g>`;
const flow = (cls, d) => `<path class="flow ${cls}" d="${d}"/>`;

// Pipes are drawn in flow direction (refrigerant: heating mode).
const P = {
  discharge: "M370 412 V262",
  gas: "M428 230 H586",
  liquid: "M586 390 H530 V590 H256",
  cold: "M204 590 H95 V440",
  evapOut: "M95 140 V108 H322 V230 H352",
  suction: "M410 262 V340 H470 V480 H436",
  mid: "M664 230 H704",
  flow: "M796 230 H828",
  toHeat: "M872 230 H950",
  toTank: "M850 252 V450 H958",
  fromHeat: "M950 306 H920 V436 A14 14 0 0 1 920 464 V590",
  fromHeat2: "M950 306 H920 V590",
  fromTank: "M958 590 H920",
  ret: "M920 590 H690 V390 H664",
};

const svg = (t, mono) => `
<svg viewBox="-92 24 1282 640" role="img" aria-label="${t.name}">
 <defs>
  <linearGradient id="air" x1="0" x2="1"><stop offset="0" stop-color="#38bdf8" stop-opacity="0"/><stop offset="1" stop-color="#38bdf8"/></linearGradient>
  <linearGradient id="steel" x1="0" x2="1"><stop offset="0" class="s1"/><stop offset=".35" class="s2"/><stop offset="1" class="s3"/></linearGradient>
  <linearGradient id="body" x1="0" x2="0" y1="0" y2="1"><stop offset="0" class="b1"/><stop offset="1" class="b2"/></linearGradient>
  <radialGradient id="well"><stop offset="0" class="s3"/><stop offset="1" class="b1"/></radialGradient>
  <linearGradient id="tankfill" x1="0" x2="0" y1="0" y2="1"><stop id="tk1" offset="0"/><stop id="tk2" offset="1"/></linearGradient>
  <pattern id="fins" width="7" height="10" patternUnits="userSpaceOnUse"><path d="M1 0V10" class="fin"/></pattern>
 </defs>

 <text class="ttl" x="${mono ? 354 : 265}" y="58">${t.outdoor}</text><text class="ttl" x="${mono ? 795 : 725}" y="58">${t.indoor}</text>
 <rect class="case" x="30" y="72" width="${mono ? 646 : 470}" height="568" rx="20"/>
 <rect class="case" x="${mono ? 704 : 560}" y="72" width="${mono ? 186 : 330}" height="568" rx="20"/>
 ${[48, mono ? 658 : 482, mono ? 722 : 578, 872].flatMap((x) => [[x, 90], [x, 622]]).map(([x, y]) => `<g class="screw"><circle cx="${x}" cy="${y}" r="6"/><path d="M${x - 3} ${y - 3}l6 6"/></g>`).join("")}

 <!-- refrigerant -->
 <g class="ref">${pipe("p_evapOut", "", P.evapOut)}${pipe("p_suction", "cold", P.suction)}${pipe("p_cold", "", P.cold)}
 ${pipe("p_liquid", "", P.liquid)}${pipe("p_gas", "", P.gas)}${pipe("p_discharge", "hot", P.discharge)}
 ${flow("fr rev", P.evapOut)}${flow("fr", P.suction)}${flow("fr rev", P.cold)}${flow("fr rev", P.liquid)}${flow("fr rev", P.gas)}${flow("fr", P.discharge)}</g>

 <!-- water -->
 <g class="tankonly">${pipe("p_toTank", "wt", P.toTank)}${flow("ft", P.toTank)}
 ${pipe("p_fromTank", "wt", P.fromTank)}${flow("ft", P.fromTank)}</g>
 <g class="notank">${pipe("p_direct2", "wa", "M826 230 H876")}${flow("fw", "M826 230 H876")}</g>
 <g class="tankonly">${pipe("p_fromHeat", "wh", P.fromHeat)}${flow("fh", P.fromHeat)}</g>
 <g class="notank">${pipe("p_fromHeat2", "wh", P.fromHeat2)}${flow("fh", P.fromHeat2)}</g>
 ${pipe("p_toHeat", "wh", P.toHeat)}${flow("fh", P.toHeat)}
 ${pipe("p_ret", "wa", P.ret)}${flow("fw", P.ret)}
 <g class="noheater">${pipe("p_direct", "wa", "M704 230 H796")}${flow("fw", "M704 230 H796")}</g>
 ${pipe("p_mid", "wa", P.mid)}${flow("fw", P.mid)}
 ${pipe("p_flow", "wa", P.flow)}${flow("fw", P.flow)}

 <!-- evaporator and fan -->
 <g data-e="evap"><title>${t.t_evap}</title>
  <rect class="part" x="62" y="140" width="66" height="300" rx="8"/><rect x="66" y="144" width="58" height="292" fill="url(#fins)"/>
  <path id="coil" class="coil" d="M95 140 V160 H76 V186 H114 V212 H76 V238 H114 V264 H76 V290 H114 V316 H76 V342 H114 V368 H76 V394 H114 V418 H95 V440"/>
  <g class="ice">${[[70, 170], [118, 228], [72, 300], [120, 360], [84, 420], [104, 196], [98, 330]].map(([x, y]) => `<path d="M${x - 9} ${y}h18M${x - 5} ${y - 8}l10 16M${x + 5} ${y - 8}l-10 16"/>`).join("")}</g>
 </g>
 <text class="lbl" x="140" y="146">${t.evaporator}</text>
 <g class="air">${[240, 290, 340].map((y) => `<path d="M-78 ${y}q22 -14 44 0t44 0l0 .1"/><path d="M2 ${y - 7}l9 7l-9 7"/>`).join("")}</g>
 <g data-e="fan"><title>${t.t_fan}</title><circle class="part" cx="232" cy="290" r="86" style="fill:url(#well)"/><circle class="grill" cx="232" cy="290" r="62"/><circle class="grill" cx="232" cy="290" r="40"/>
  <g id="fan" class="blades"><circle cx="232" cy="290" r="78" fill="none"/>${[0, 120, 240].map((a) => `<path transform="rotate(${a} 232 290)" d="M232 280 C206 262 202 230 228 214 C258 222 262 256 240 282Z"/>`).join("")}<circle cx="232" cy="290" r="13"/></g></g>

 <!-- 4-way valve -->
 <g><title>${t.fourway}</title><rect class="part" x="352" y="198" width="76" height="64" rx="12"/>
  <path id="v4a" class="v4" d="M370 254 C370 230 390 230 420 230 M410 254 C410 214 390 214 360 230"/>
  <path id="v4b" class="v4" d="M370 254 C370 234 368 230 360 230 M410 254 C410 234 412 230 420 230"/></g>
 <text class="lbl" x="390" y="188" text-anchor="middle">${t.fourway}</text>

 <!-- compressor -->
 <g data-e="speed" class="comp"><title>${t.t_comp}</title>
  <path class="part strong" d="M344 440 Q344 410 390 410 Q436 410 436 440 V530 Q436 552 390 552 Q344 552 344 530Z"/>
  <path class="line" d="M344 446 Q390 466 436 446 M344 522 Q390 542 436 522"/>
  <text class="big" id="x_speed" x="390" y="500"></text></g>
 <text class="lbl" x="336" y="452" text-anchor="end">${t.compressor}</text>
 <text class="sub" id="x_starts" x="336" y="472" text-anchor="end" data-e="starts"></text>
 <text class="sub" id="x_hours" x="336" y="490" text-anchor="end" data-e="hoursH"></text>
 <text class="sub" id="x_amps" x="336" y="508" text-anchor="end" data-e="amps"></text>

 <!-- expansion valve -->
 <g><title>${t.expansion}</title><path class="part strong" d="M204 572 L256 608 V572 L204 608Z"/><path class="line" d="M230 590 V566 M218 566 H242"/></g>
 <text class="lbl" x="230" y="554" text-anchor="middle">${t.expansion}</text>

 <!-- plate heat exchanger -->
 <g><title>${t.exchanger}</title><rect class="part strong" x="586" y="190" width="78" height="240" rx="8"/>
  ${[0, 1, 2, 3, 4, 5, 6].map((i) => `<path class="plate ${i % 2 ? "pw" : "pr"}" d="M${595 + i * 10} 200 V420"/>`).join("")}</g>
 <text class="lbl" x="625" y="452" text-anchor="middle">${t.exchanger}</text>

 <!-- backup heater -->
 <g data-e="buhPower" class="buh heateronly"><title>${t.buh}</title><rect class="part strong" x="704" y="198" width="92" height="64" rx="10"/>
  <path class="rod" d="M716 216 H776 a7 7 0 0 1 0 14 H724 a7 7 0 0 0 0 14 H784"/></g>
 <text class="lbl heateronly" x="750" y="282" text-anchor="middle" id="x_buh"></text>

 <!-- output, input and COP -->
 <g class="perf"><title>${t.t_perf}</title><rect class="panel" x="716" y="304" width="118" height="206" rx="14"/>
  <text class="cap" x="775" y="327" id="x_period"></text>
  <g data-e="heat"><text class="cap" x="775" y="351">${t.heat}</text><text class="num" id="x_heat" x="775" y="374"></text></g>
  <g data-e="power"><text class="cap" x="775" y="400">${t.power}</text><text class="num" id="x_power" x="775" y="423"></text></g>
  <path class="line" d="M732 436 H818"/>
  <g><text class="cap" x="775" y="458">COP</text><text class="num cop" id="x_cop" x="775" y="490"></text></g></g>

 <!-- diverter valve -->
 <g data-e="valveTank" class="tankonly"><polygon class="part strong" points="828,214 828,246 850,230"/><polygon class="part strong dv-h" points="872,214 872,246 850,230"/><polygon class="part strong dv-t" points="834,252 866,252 850,230"/></g>

 <!-- pump -->
 <g data-e="pump" class="pump"><circle class="part strong" cx="780" cy="590" r="24"/><path class="imp" d="M764 590 L792 575 V605Z"/></g>

 <!-- heating circuit -->
 <g data-e="room"><path class="part strong house" d="M950 142 L1060 66 L1170 142 V330 H950Z"/><path class="roof" d="M934 152 L1060 64 L1186 152"/>
  <text class="ttl" x="1060" y="146">${t.heating}</text>
  <path id="loop" class="loop wh" d="M950 230 H964 V262 H1152 V277 H972 V292 H1152 V306 H950"/>
  <text class="big" id="x_room" x="1060" y="180"></text></g>

 <!-- tank -->
 <g data-e="tank" class="tankonly"><rect x="958" y="396" width="204" height="238" rx="40" class="part"/><rect x="958" y="396" width="204" height="238" rx="40" fill="url(#tankfill)" class="tank"/>
  <path class="gloss" d="M1142 440 V590"/>
  <text class="ttl" x="1060" y="428">${t.tank}</text>
  <path class="loop wt" id="tcoil" d="M958 450 H980 V538 H1128 V555 H992 V572 H1128 V590 H958"/>
  <text class="big" id="x_tank" x="1066" y="470"></text></g>

 ${chip("outside", -34, 196, t.t_outside)}${chip("fan", 232, 396, t.t_fan)}${chip("evap", 95, 512, t.t_evap)}
 ${chip("discharge", 370, 336, t.t_dis)}${chip("liquid", 530, 492, t.t_liq)}
 ${chip("mid", 672, 164, t.t_mid)}${chip("flowT", 828, 164, t.t_flow)}${chip("flowSet", 828, 126, t.t_set)}
 ${chip("returnT", 662, 520, t.t_ret)}${chip("liters", 764, 546, t.t_lit)}${chip("bar", 872, 546, t.t_bar)}
 ${chip("roomSet", 1060, 212, t.target)}<g class="tankonly">${chip("tankSet", 1066, 504, t.target)}</g>
</svg>`;

const CSS = `
:host{display:block}
ha-card{padding:12px;overflow:hidden}
.head{display:flex;flex-wrap:wrap;align-items:center;gap:8px;padding:2px 4px 6px}
.head h2{margin:0 auto 0 0;font-size:20px;font-weight:500;color:var(--primary-text-color)}
.badges{display:flex;flex-wrap:wrap;gap:8px}
.badge{border-radius:14px;padding:4px 12px;font-size:14px;font-weight:600;color:var(--primary-text-color);background:color-mix(in srgb,var(--b,#9e9e9e) 22%,transparent);border:1px solid var(--b,#9e9e9e);cursor:pointer;font-family:inherit}
.scroll{overflow-x:auto}
.empty{padding:24px;color:var(--secondary-text-color)}
svg{display:block;width:100%;min-width:760px;height:auto;font-family:var(--ha-font-family-body,Roboto,sans-serif)}
svg [data-e]{cursor:pointer}
.b1{stop-color:color-mix(in srgb,var(--card-background-color,#fff) 97%,var(--primary-text-color,#212121))}.b2{stop-color:color-mix(in srgb,var(--card-background-color,#fff) 89%,var(--primary-text-color,#212121))}
.s1{stop-color:color-mix(in srgb,var(--card-background-color,#fff) 76%,var(--primary-text-color,#212121))}.s2{stop-color:color-mix(in srgb,var(--card-background-color,#fff) 98%,var(--primary-text-color,#212121))}.s3{stop-color:color-mix(in srgb,var(--card-background-color,#fff) 80%,var(--primary-text-color,#212121))}
.case{fill:url(#body);stroke:color-mix(in srgb,var(--secondary-text-color) 60%,transparent);stroke-width:2.5;filter:drop-shadow(0 3px 7px rgba(0,0,0,.16))}
.comp .part,.buh .part{fill:url(#steel)}
.house{fill:url(#body)}.roof{fill:none;stroke:var(--secondary-text-color);stroke-width:8;stroke-linecap:round;stroke-linejoin:round}
.gloss{fill:none;stroke:#fff;stroke-width:7;stroke-linecap:round;opacity:.28}
.screw circle{fill:var(--card-background-color);stroke:var(--secondary-text-color);stroke-width:1.5}.screw path{stroke:var(--secondary-text-color);stroke-width:1.5}
.part{fill:color-mix(in srgb,var(--card-background-color,#fff) 88%,var(--primary-text-color,#212121));stroke:var(--secondary-text-color);stroke-width:2}
.strong{stroke-width:3;stroke-linejoin:round}
.line{fill:none;stroke:var(--secondary-text-color);stroke-width:2;opacity:.6}
.fin{stroke:var(--secondary-text-color);opacity:.35}
.grill{fill:none;stroke:var(--secondary-text-color);opacity:.25}
.ttl{font-size:14px;font-weight:700;letter-spacing:.13em;fill:var(--secondary-text-color);text-anchor:middle}
.lbl{font-size:13.5px;fill:var(--secondary-text-color)}
.sub{font-size:13px;fill:var(--secondary-text-color)}
.big{font-size:27px;font-weight:700;fill:var(--primary-text-color);text-anchor:middle}
.comp .big{font-size:22px}
.cap{font-size:13px;fill:var(--secondary-text-color);text-anchor:middle}
.num{font-size:22px;font-weight:700;fill:var(--primary-text-color);text-anchor:middle}.cop{font-size:30px}
.panel{fill:var(--card-background-color);stroke:var(--divider-color);stroke-width:1.5}
.pipe,.coil,.loop{fill:none;stroke:var(--p,#9e9e9e);stroke-linecap:round;stroke-linejoin:round;transition:stroke .8s,opacity .5s}
.pipe{stroke-width:10}.pipe.edge{stroke:rgba(0,0,0,.28);stroke-width:12.5}.shine{fill:none;stroke:#fff;stroke-width:2;opacity:.35;transform:translate(-1.5px,-2px);stroke-linejoin:round}.coil{stroke-width:5}.loop{stroke-width:6}
.ref .pipe{stroke-width:8}.ref .pipe.edge{stroke-width:10.5}
.off-ref .ref,.off-ref .coil,.off-ref .plate{opacity:.35}
.wa,.wh,.wt{opacity:.35}.run .wa,.run.heatc .wh,.run.tankc .wt{opacity:1}
.flow{fill:none;stroke:#fff;stroke-width:3;stroke-linecap:round;stroke-dasharray:1 16;opacity:0;animation:fl 1s linear infinite}
@keyframes fl{to{stroke-dashoffset:-17}}
.on-ref .fr,.run .fw,.run.heatc .fh,.run.tankc .ft{opacity:.9}
.reverse .rev{animation-direction:reverse}
.plate{stroke-width:4;stroke-linecap:round}.pr{stroke:var(--pr,#9e9e9e)}.pw{stroke:var(--pw,#9e9e9e)}
.blades path{fill:var(--secondary-text-color);opacity:.75}.blades circle:last-child{fill:var(--primary-text-color)}
.blades{transform-box:fill-box;transform-origin:center}
.spin .blades{animation:rot var(--fan,1s) linear infinite}
@keyframes rot{to{transform:rotate(360deg)}}
.air path{fill:none;stroke:#38bdf8;stroke-width:4;stroke-linejoin:round;stroke-linecap:round;opacity:0}
.spin .air path{opacity:1;animation:air 1.6s ease-in-out infinite}
@keyframes air{50%{opacity:.35}}
.ice{opacity:0;stroke:#e0f2fe;stroke-width:2.5;stroke-linecap:round;filter:drop-shadow(0 0 2px #0284c7)}
.defrost .ice{opacity:1;animation:air 1.4s ease-in-out infinite}
.on-ref .comp .part{stroke:#16a34a}
.on-ref .comp{animation:vib .16s linear infinite alternate}
@keyframes vib{to{transform:translateX(.8px)}}
.v4{fill:none;stroke-width:5;stroke-linecap:round;stroke:var(--secondary-text-color);opacity:0}
#v4a{opacity:.8}.reverse #v4a{opacity:0}.reverse #v4b{opacity:.8}
.rod{fill:none;stroke:var(--secondary-text-color);stroke-width:5;stroke-linecap:round;opacity:.5}
.heater .rod{stroke:#f97316;opacity:1;filter:drop-shadow(0 0 5px #f97316)}.heater .buh .part{stroke:#f97316}
.imp{fill:var(--secondary-text-color)}
.run .pump .part{stroke:#16a34a}.run .imp{fill:#16a34a;animation:air 1s ease-in-out infinite}
.heatc .dv-h,.tankc .dv-t{fill:#16a34a}
.notank,.noheater,.hide-tank .tankonly,.hide-heater .heateronly,.hide-perf .perf{display:none}.hide-tank .notank,.hide-heater .noheater{display:inline}
.tank{stroke:var(--secondary-text-color);stroke-width:3}
.chip rect{fill:var(--card-background-color);stroke:var(--divider-color);stroke-width:1.5;filter:drop-shadow(0 1px 2px rgba(0,0,0,.28))}
.chip circle{display:none}.chip.temp circle{display:inline;fill:var(--p)}
.chip text{font-size:15px;font-weight:600;fill:var(--primary-text-color);text-anchor:middle;font-variant-numeric:tabular-nums}
@media (prefers-reduced-motion:reduce){.flow,.blades,.comp,.air path,.ice,.imp{animation:none!important}}
`;

class P1P2MqttCard extends HTMLElement {
  static getStubConfig() {
    return {};
  }

  static getConfigForm() {
    return {
      schema: [
        { name: "title", selector: { text: {} } },
        { name: "device_id", selector: { device: { integration: "p1p2mqtt" } } },
        { name: "layout", selector: { select: { mode: "dropdown", options: ["split", "monobloc"] } } },
        { name: "hide_tank", selector: { boolean: {} } },
        { name: "hide_heater", selector: { boolean: {} } },
      ],
    };
  }

  setConfig(config) {
    if (config.layout && !["split", "monobloc"].includes(config.layout)) throw new Error("layout must be split or monobloc");
    const wrong = Object.keys(config.entities || {}).filter((key) => !(key in E));
    if (wrong.length) throw new Error(`Unknown entities: ${wrong.join(", ")}. Known: ${Object.keys(E).join(", ")}`);
    this._config = config;
    this._ids = null;
    this._built = false;
    if (this._hass) this.hass = this._hass;
  }

  getCardSize() {
    return 9;
  }

  getGridOptions() {
    return { columns: "full", min_columns: 9 };
  }

  set hass(hass) {
    const old = this._hass;
    this._hass = hass;
    if (!this._config) return;
    const now = Date.now();
    // Entities show up one by one after setup, so look again while some are missing.
    if (!this._loading && (!this._ids || (this._incomplete && now - this._loadedAt > 30000))) this._load();
    if (!this._ids) return;
    if (this._found && now - (this._dayAt || 0) > 600000) this._loadDay();
    const changed =
      !old || !this._drawn || old.language !== hass.language || Object.values(this._ids).some((id) => old.states[id] !== hass.states[id]);
    if (changed) this._draw();
  }

  async _load() {
    this._loading = true;
    const before = JSON.stringify([this._ids, this._deviceName]);
    try {
      const { devices } = await this._hass.callWS({ type: "p1p2mqtt/entities" });
      const wanted = this._config.device_id;
      const device = devices.find((d) => !wanted || d.device_id === wanted);
      this._ids = {};
      for (const [key, name] of Object.entries(E)) {
        const id = device?.entities[name.toLowerCase()];
        if (id) this._ids[key] = id;
      }
      this._deviceName = device?.name;
    } catch (err) {
      // The integration is not set up; the card then relies on configured entities.
      this._ids = {};
    }
    Object.assign(this._ids, this._config.entities);
    this._found = Object.keys(this._ids).length > 0;
    this._incomplete = !this._found || Object.keys(this._ids).length < Object.keys(E).length;
    this._loadedAt = Date.now();
    this._loading = false;
    // Rebuilding restarts the animations, so only do it for something new.
    if (before === JSON.stringify([this._ids, this._deviceName])) return;
    this._built = false;
    this._day = undefined;
    this._draw();
    if (this._found) this._loadDay();
  }

  _state(key) {
    const state = this._hass.states[this._ids[key]];
    return state && !MISSING.has(state.state) ? state : undefined;
  }

  _num(key) {
    const state = this._state(key);
    return state ? Number.parseFloat(state.state) : Number.NaN;
  }

  _on(key) {
    const value = this._state(key)?.state;
    return value !== undefined && (value === "on" || Number.parseFloat(value) > 0);
  }

  _unit(key, fallback = "") {
    return this._state(key)?.attributes.unit_of_measurement || fallback;
  }

  _celsius(key) {
    return celsius(this._num(key), this._unit(key));
  }

  _kwh(key) {
    return this._num(key) * (KWH[this._unit(key, "kWh")] ?? Number.NaN);
  }

  // Heat and electricity from the heat pump's own counters, and the COP of the two.
  // The bridge also has values in watts, but without an external meter it only estimates them.
  _performance() {
    const powers = POWER.map((key) => this._kwh(key)).filter(Number.isFinite);
    const total = { heat: this._kwh("heat"), power: powers.length ? powers.reduce((a, b) => a + b, 0) : Number.NaN };
    return this._day?.power >= MIN_KWH ? { ...this._day, day: true } : total;
  }

  async _loadDay() {
    this._dayAt = Date.now();
    const ids = ["heat", ...POWER].map((key) => this._ids[key]).filter(Boolean);
    if (!this._ids.heat || !this._ids.power) return;
    let day;
    try {
      const stats = await this._hass.callWS({
        type: "recorder/statistics_during_period",
        start_time: new Date(Date.now() - 24 * 3600000).toISOString(),
        statistic_ids: ids, period: "hour", types: ["change"], units: { energy: "kWh" },
      });
      const sum = (keys) =>
        keys.flatMap((key) => stats[this._ids[key]] || []).reduce((total, row) => total + (row.change || 0), 0);
      // Without a full day of data the label would be wrong.
      if ((stats[this._ids.heat] || []).length >= 23) day = { heat: sum(["heat"]), power: sum(POWER) };
    } catch (err) {
      // No recorder: the totals are shown instead.
    }
    this._day = day;
    this._draw();
  }

  _format(value, digits, unit = "") {
    if (!Number.isFinite(value)) return "";
    const lang = this._hass.locale?.language || this._hass.language || "en";
    const text = value.toLocaleString(lang, { minimumFractionDigits: digits, maximumFractionDigits: digits });
    return unit ? `${text}\u202f${unit}` : text;
  }

  _temp(key, digits = 1) {
    return this._format(this._num(key), digits, this._unit(key, "°C"));
  }

  _build() {
    const lang = (this._hass.language || "en").split("-")[0];
    this._t = TEXT[lang] || TEXT.en;
    this._lang = this._hass.language;
    const root = this.shadowRoot || this.attachShadow({ mode: "open" });
    root.innerHTML = `<style>${CSS}</style><ha-card>${
      this._found
        ? `<div class="head"><h2></h2><div id="badges" class="badges"></div></div><div class="scroll">${svg(this._t, this._config.layout === "monobloc")}</div>`
        : `<div class="empty"></div>`
    }</ha-card>`;
    if (!this._found) {
      root.querySelector(".empty").textContent = this._t.none;
    } else {
      root.querySelector("h2").textContent = this._config.title || this._deviceName || this._t.name;
      root.querySelector("ha-card").onclick = (ev) => {
        const key = ev.target.closest("[data-e]")?.dataset.e;
        const entityId = this._ids[key === "outside" && !this._ids.outside ? "outside2" : key];
        if (entityId)
          this.dispatchEvent(new CustomEvent("hass-more-info", { bubbles: true, composed: true, detail: { entityId } }));
      };
    }
    this._built = true;
  }

  _text(id, text) {
    this.shadowRoot.getElementById(id).textContent = text;
  }

  _pipe(ids, value) {
    for (const id of ids) this.shadowRoot.getElementById(id).style.setProperty("--p", value);
  }

  _chip(key, text, tone) {
    const group = this.shadowRoot.querySelector(`[data-chip="${key}"]`);
    group.classList.toggle("temp", Boolean(tone));
    if (tone) group.style.setProperty("--p", tone);
    group.style.display = text ? "" : "none";
    if (!text) return;
    const label = group.querySelector("text");
    if (label.textContent === text) return;
    label.textContent = text;
    // getComputedTextLength is 0 while the card is hidden, so estimate then.
    const width = (label.getComputedTextLength() || text.length * 8.2) + 22;
    const dot = group.classList.contains("temp") ? 14 : 0;
    const left = group.dataset.x - (width + dot) / 2;
    const rect = group.querySelector("rect");
    rect.setAttribute("width", width + dot);
    rect.setAttribute("x", left);
    group.querySelector("circle").setAttribute("cx", left + 14);
    label.setAttribute("x", Number(group.dataset.x) + dot / 2);
  }

  _draw() {
    if (!this._built || this._lang !== this._hass.language) this._build();
    this._drawn = true;
    if (!this._found) return;
    const t = this._t;
    const n = (key) => this._num(key);

    const c = (key) => this._celsius(key);

    const hideTank = this._config.hide_tank ?? !(this._ids.tank || this._ids.valveTank);
    const hideHeater = this._config.hide_heater ?? !(this._ids.buh1 || this._ids.buhPower || this._ids.gas);
    // Not every model reports every state, so fall back to what implies it.
    const compressor = this._state("compressor") ? this._on("compressor") : n("speed") > 0;
    const pump = this._state("pump") ? this._on("pump") : n("liters") > 0;
    const tankMode = !hideTank && this._on("valveTank");
    const defrost = this._on("defrost");
    const cooling = this._on("cooling") && !tankMode;
    const reverse = defrost || cooling;
    const gas = this._on("gas");
    const heater = gas || this._on("buh1") || this._on("buh2") || n("buhPower") > 0;
    const flowKey = this._state("flowT") ? "flowT" : "flowT1";
    const fan = n("fan");
    const spinning = Number.isFinite(fan) ? fan > 0 : compressor && !defrost;
    const offline = !Object.keys(this._ids).some((key) => this._state(key));

    const root = this.shadowRoot.querySelector("svg");
    const set = (name, on) => root.classList.toggle(name, Boolean(on));
    set("on-ref", compressor); set("off-ref", !compressor); set("reverse", reverse); set("defrost", defrost);
    set("run", pump); set("tankc", tankMode); set("heatc", !tankMode); set("heater", heater); set("spin", spinning);
    set("hide-tank", hideTank); set("hide-heater", hideHeater);
    set("hide-perf", !this._state("heat") || !this._state("power"));
    root.style.setProperty("--fan", `${Math.max(0.35, Math.min(4, 700 / (fan || 700)))}s`);

    // Refrigerant: with the 4-way valve reversed, hot gas goes to the outdoor coil.
    const hot = color(Number.isFinite(c("discharge")) ? c("discharge") : 55);
    const cold = color(Number.isFinite(c("evap")) && !reverse ? c("evap") : 5);
    const liquid = color(Number.isFinite(c("liquid")) ? c("liquid") : 25);
    this._pipe(["p_discharge"], hot);
    this._pipe(["p_suction"], cold);
    this._pipe(["p_gas"], reverse ? cold : hot);
    this._pipe(["p_evapOut", "coil"], reverse ? hot : cold);
    this._pipe(["p_cold"], reverse ? liquid : cold);
    this._pipe(["p_liquid"], reverse ? cold : liquid);
    root.style.setProperty("--pr", reverse ? cold : hot);

    const flowColor = color(c(flowKey));
    const returnColor = color(c("returnT"));
    const midColor = color(Number.isFinite(c("mid")) ? c("mid") : c(flowKey));
    root.style.setProperty("--pw", midColor);
    this._pipe(["p_mid"], midColor);
    this._pipe(["p_direct"], midColor);
    this._pipe(["p_flow", "p_direct2", "p_toHeat", "p_toTank", "loop", "tcoil"], flowColor);
    this._pipe(["p_ret", "p_fromHeat", "p_fromHeat2", "p_fromTank"], returnColor);
    const tank = c("tank");
    this.shadowRoot.getElementById("tk1").style.cssText = `stop-color:${color(tank)};stop-opacity:.5`;
    this.shadowRoot.getElementById("tk2").style.cssText = `stop-color:${color(tank - 8)};stop-opacity:.25`;

    this._text("x_speed", compressor || n("speed") > 0 ? this._format(n("speed"), 0, this._unit("speed", "Hz")) || t.on : t.off);
    this._text("x_starts", this._state("starts") ? `${this._format(n("starts"), 0)} ${t.starts}` : "");
    const hours = ["hoursH", "hoursC", "hoursD"].map(n).filter(Number.isFinite);
    this._text("x_hours", hours.length ? this._format(hours.reduce((a, b) => a + b, 0), 0, "h") : "");
    const perf = this._performance();
    this._text("x_period", perf.day ? t.day : t.total);
    for (const key of ["heat", "power"]) {
      const text = this._format(perf[key], 0, "kWh") || "–";
      this._text(`x_${key}`, text);
      this.shadowRoot.getElementById(`x_${key}`).style.fontSize = text.length > 8 ? "18px" : "";
    }
    this._text("x_cop", perf.power >= MIN_KWH ? this._format(perf.heat / perf.power, 1) : "–");
    this._text("x_buh", `${gas ? t.gas : t.buh} ${heater ? t.on : t.off}`);
    this._text("x_amps", this._format(n("amps"), 1, "A"));
    let line = 472;
    for (const id of ["x_starts", "x_hours", "x_amps"]) {
      const label = this.shadowRoot.getElementById(id);
      label.setAttribute("y", line);
      if (label.textContent) line += 18;
    }
    this._text("x_room", this._temp("room") || "");
    this._text("x_tank", this._temp("tank") || "–");

    const outside = this._state("outside") ? "outside" : "outside2";
    this._chip("outside", this._temp(outside), color(c(outside)));
    this._chip("fan", this._format(fan, 0, this._unit("fan", "rpm")));
    this._chip("evap", this._temp("evap"), color(c("evap")));
    this._chip("discharge", this._temp("discharge", 0), hot);
    this._chip("liquid", this._temp("liquid"), color(c("liquid")));
    this._chip("mid", this._temp("mid"), color(c("mid")));
    this._chip("flowT", this._temp(flowKey), flowColor);
    this._chip("returnT", this._temp("returnT"), color(c("returnT")));
    this._chip("liters", this._format(n("liters"), 1, this._unit("liters", "L/min")));
    this._chip("bar", this._format(n("bar"), 1, this._unit("bar", "bar")));
    for (const key of ["flowSet", "roomSet", "tankSet"]) {
      const value = this._temp(key, 0);
      this._chip(key, value && `${t.target} ${value}`);
    }

    const mode = offline ? ["m_offline", "#9e9e9e"]
      : defrost ? ["m_defrost", "#38bdf8"]
      : tankMode && (compressor || heater) ? ["m_dhw", "#ec4899"]
      : compressor && cooling ? ["m_cool", "#3b82f6"]
      : compressor || heater ? ["m_heat", "#f97316"]
      : pump ? ["m_pump", "#16a34a"] : ["m_idle", "#9e9e9e"];
    const badges = [[t[mode[0]], mode[1], "compressor"]];
    if (n("quiet") > 0) badges.push([t.quiet, "#8b5cf6", "quiet"]);
    for (const key of ["err1", "err2"]) {
      const code = this._state(key)?.state;
      if (code && !/^(0x)?0+$/i.test(code)) badges.push([`${t.error} ${code}`, "#dc2626", key]);
    }
    const holder = this.shadowRoot.getElementById("badges");
    holder.replaceChildren(
      ...badges.map(([text, tone, key]) => {
        const badge = document.createElement("button");
        badge.className = "badge";
        badge.style.setProperty("--b", tone);
        badge.dataset.e = key;
        badge.textContent = text;
        return badge;
      }),
    );
  }
}

if (!customElements.get("p1p2mqtt-card")) {
  customElements.define("p1p2mqtt-card", P1P2MqttCard);
  const t = TEXT[(navigator.language || "en").split("-")[0]] || TEXT.en;
  window.customCards = window.customCards || [];
  window.customCards.push({ type: "p1p2mqtt-card", name: `P1P2MQTT ${t.name}`, description: t.desc, preview: true });
}
