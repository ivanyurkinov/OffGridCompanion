import os
from core_db import DB_PATH, init_db, get_connection

INITIAL_GUIDES = [
    {
        "module": "Module C: Infrastructure & Repair",
        "category": "Water Systems",
        "title": "Submersible & Jet Well Pump — No Water / Won't Start Troubleshooting",
        "symptoms": "No water pressure, pump humming, breaker tripping, pressure switch not clicking",
        "tools_required": "Multimeter (AC Volts & Ohms), insulated screwdriver, emery cloth",
        "safety_warnings": "DANGER: 240V AC lethal voltage at pressure switch. Shut off double-pole breaker and verify 0V AC across L1/L2 before touching contacts.",
        "procedure": (
            "1. CHECK BREAKER & VOLTAGE: With breaker ON, measure AC voltage across Line 1 (L1) and Line 2 (L2) at pressure switch. Must read ~240V AC (or ~120V AC on 120V pumps).\n"
            "2. INSPECT PRESSURE SWITCH CONTACTS: If voltage is present on Line side but 0V on Load side, shut off power. Check for pitted/burnt contacts or spider/ant debris blocking the points. Clean lightly with emery cloth.\n"
            "3. CHECK SENSING TUBE: Remove 1/4-inch tube under pressure switch and clear sediment/rust blockage preventing water pressure from reaching the diaphragm.\n"
            "4. OHM OUT MOTOR WINDINGS (POWER OFF): Disconnect Load wires going down the well. Measure resistance between Black-Yellow (Main) and Red-Yellow (Start).\n"
            "   - Open circuit (OL) = broken wire or burned winding.\n"
            "   - Continuity to ground wire (Green) = shorted motor/cable in well.\n"
            "5. CHECK CONTROL BOX (3-WIRE PUMPS): Test start capacitor (look for bulging/leaking) and start relay contacts."
        ),
        "diagram": (
            "  [240V Breaker] ---> L1 / L2 (Line In)\n"
            "                       |    |\n"
            "               [Pressure Switch Contacts]\n"
            "                       |    |\n"
            "                      T1 / T2 (Load Out) ---> [Control Box] ---> [Well Pump]"
        ),
        "source": "Standard NEC / Franklin Electric AIM Field Manual"
    },
    {
        "module": "Module C: Infrastructure & Repair",
        "category": "Power Generation",
        "title": "Portable / Standby Generator — Engine Runs But Zero Electrical Output",
        "symptoms": "Engine starts and runs at 3600 RPM, outlets dead, 0V AC output, lost residual magnetism",
        "tools_required": "Multimeter (AC/DC Volts & Ohms), 12V battery or cordless drill, insulated jumper wires",
        "safety_warnings": "Disconnect all loads before testing. Keep hands and loose clothing clear of spinning rotor/fan.",
        "procedure": (
            "1. VERIFY ENGINE RPM: Output voltage and frequency depend on speed. Engine must run near 3600 RPM (60 Hz) or 3000 RPM (50 Hz).\n"
            "2. CHECK GENERATOR BREAKER & GFCI: Reset main breaker on generator head and any GFCI outlets.\n"
            "3. INSPECT BRUSHES & SLIP RINGS (BRUSHED UNITS): Remove end bell cover. Ensure carbon brushes move freely in holders and contact copper slip rings cleanly. Ohm across slip rings (typically 15-60 ohms).\n"
            "4. FIELD FLASHING (RESTORE RESIDUAL MAGNETISM): If generator sat unused for months, rotor may lose residual magnetism.\n"
            "   - Method A (Drill): Plug a corded electric drill into outlet, hold trigger ON, and spin drill chuck backwards by hand while generator runs.\n"
            "   - Method B (12V Battery): With engine OFF, disconnect AVR/brush leads. Touch 12V (+) to F1/brush(+) and 12V (-) to F2/brush(-) for 2-3 seconds ONLY. Reconnect and start."
        ),
        "diagram": (
            "  12V Battery (+) ---[2 sec flash]---> Brush (+) / F1\n"
            "  12V Battery (-) ---[2 sec flash]---> Brush (-) / F2  (Engine OFF, AVR disconnected)"
        ),
        "source": "Standard Synchronous Alternator Field Service Procedure"
    },
    {
        "module": "Module C: Infrastructure & Repair",
        "category": "Off-Grid Solar",
        "title": "12V/24V/48V Off-Grid Solar Charge Controller — Not Charging Battery Bank",
        "symptoms": "Solar panels in full sun, battery voltage dropping, charge controller screen blank or showing 0A",
        "tools_required": "Multimeter (DC Volts), fuse puller",
        "safety_warnings": "ALWAYS connect Battery to Charge Controller FIRST, and Solar Panels SECOND. Disconnecting battery while panels are live in full sun can destroy the controller.",
        "procedure": (
            "1. MEASURE BATTERY TERMINALS AT CONTROLLER: Must read >9V DC for controller brain to boot. If 0V, check main battery inline fuse/breaker.\n"
            "2. MEASURE SOLAR ARRAY OPEN-CIRCUIT VOLTAGE (Voc): Disconnect PV wires at controller and measure DC volts across PV+ and PV-. In sunlight, a '12V' panel should read 18V-22V DC.\n"
            "3. CHECK POLARITY: Confirm PV+ is positive and PV- is negative. Reversed solar polarity triggers internal protection or blows input fuse.\n"
            "4. CHECK SHADING & CONNECTIONS: Even 10% shade across one corner of a series panel string drops current dramatically. Inspect MC4 connectors for heat discoloration or corrosion."
        ),
        "diagram": (
            "  [Solar Array] ---> (PV+ / PV-) ---> [Charge Controller] ---> (BAT+ / BAT-) ---> [Fuse] ---> [Battery]\n"
            "                                      *Connect Battery FIRST, Solar SECOND*"
        ),
        "source": "ABYC E-11 / Off-Grid Solar Commissioning Standard"
    },
    {
        "module": "Module A: Field Triage & Primary Care",
        "category": "Dehydration & Shock",
        "title": "WHO Emergency Oral Rehydration Salts (ORS) — Homemade Formula",
        "symptoms": "Severe diarrhea, vomiting, heat exhaustion, sunken eyes, dry mouth, skin tenting",
        "tools_required": "Clean 1-liter container, clean water (boiled & cooled or filtered), salt, sugar",
        "safety_warnings": "CRITICAL: Never add extra salt—too much salt causes dangerous hypernatremia/seizures. Solution should taste no saltier than tears.",
        "procedure": (

"1. SANITIZE WATER: Use 1 Liter (approx. 4.2 cups or 33.8 fl oz) of safe drinking water (boiled for 1 minute at rolling boil and cooled, or properly filtered/chlorinated).\n"
"2. MEASURE EXACT INGREDIENTS:\n"
"   - Table Salt (Sodium Chloride): 1/2 level teaspoon (2.6 grams)\n"
"   - Sugar (Glucose/Sucrose): 6 level teaspoons (27 grams)\n"
"3. DISSOLVE COMPLETELY: Stir until salt and sugar are completely dissolved. Taste test before giving—it must NOT taste saltier than tears.\n"
"4. ADMINISTER IN SMALL SIPS: Give frequent small sips every few minutes (even if vomiting occurs, wait 10 minutes and resume slowly). Discard unused mix after 24 hours."
),
"diagram": (
"  1 Liter Clean Water + 1/2 tsp Salt + 6 tsp Sugar  ==>  Taste <= Tears (Discard after 24h)"
),
"source": "WHO / UNICEF Oral Rehydration Therapy Protocol"
},
{
"module": "Module B: Agriculture & Water",
"category": "Water Purification",
"title": "Emergency Household Bleach Water Disinfection (Unscented Sodium Hypochlorite)",
"symptoms": "Contaminated well water, boil-water advisory, storm runoff, uncertain water source",
"tools_required": "Clean container, medicine dropper or teaspoon, unscented liquid chlorine bleach (5% to 8.25%)",
"safety_warnings": "Use ONLY plain, unscented household bleach. NEVER use scented, color-safe, splash-less, or gel bleach containing soaps/additives.",
"procedure": (
"1. FILTER CLOUDY WATER FIRST: If water is muddy or cloudy, let silt settle and pour through a clean cloth, coffee filter, or sand filter before chlorinating.\n"
"2. DOSE CLEAR WATER (Standard 6% to 8.25% Unscented Bleach):\n"
"   - 1 Quart / 1 Liter: Add 2 drops (4 drops if water is cloudy/cold)\n"
"   - 1 Gallon (3.8 Liters): Add 8 drops / ~1/8 teaspoon (16 drops if cloudy/cold)\n"
"   - 5 Gallons (19 Liters): Add 1/2 teaspoon (1 teaspoon if cloudy/cold)\n"
"3. MIX & WAIT 30 MINUTES: Stir thoroughly and let stand covered for 30 minutes.\n"
"4. SMELL TEST: Water must have a faint chlorine odor after 30 minutes. If no chlorine smell is present, repeat the dose once and wait another 15 minutes."
),
"diagram": (
"  Cloudy Water -> [Cloth Filter] -> [Add Unscented Bleach] -> [Wait 30 Min] -> Faint Chlorine Smell = Safe"
),
"source": "US EPA / CDC Emergency Water Disinfection Guidelines"
}
]
def seed():
if os.path.exists(DB_PATH):
os.remove(DB_PATH)
init_db()
conn = get_connection()
cur = conn.cursor()
for g in INITIAL_GUIDES:
cur.execute("""
INSERT INTO guides (module, category, title, symptoms, tools_required, safety_warnings, procedure, diagram, source)
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
""", (
g["module"], g["category"], g["title"], g["symptoms"],
g["tools_required"], g["safety_warnings"], g["procedure"],
g["diagram"], g["source"]
))
conn.commit()
conn.close()
print(f"[OK] Built offline database at {DB_PATH} with {len(INITIAL_GUIDES)} verified field guides.")
if name == "main":
seed()
