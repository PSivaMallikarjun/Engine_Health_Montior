"""Rule-based diagnosis. Thresholds are typical starting points, not manufacturer
specifications. Check your vehicle's service manual before relying on them."""

# Each rule: (reading key, test, severity, title, safe_to_drive, probable cause,
#             temporary action, permanent action)
RULES = [
    ("coolant_temp_c", lambda v: v >= 118, "critical", "Engine overheating", False,
     "Cooling system failure: low coolant, stuck thermostat, failed water pump, or a fan fault.",
     "Stop in a safe place and switch off the engine. Wait at least 30 minutes before touching the cap. Do not open a hot radiator.",
     "Pressure-test the cooling system and check the thermostat, water pump, fan, and head gasket."),
    ("coolant_temp_c", lambda v: 105 <= v < 118, "warning", "Running hot", True,
     "Early cooling problem, often low coolant or a failing fan.",
     "Turn the heater to full heat to draw heat away from the engine. Reduce speed and watch the gauge. Stop if it keeps climbing.",
     "Check coolant level and radiator fan operation."),
    ("oil_pressure_kpa", lambda v: v < 100, "critical", "Dangerously low oil pressure", False,
     "Low oil level, failed oil pump, blocked filter, or a leak.",
     "Switch off the engine immediately. Once cool, check the dipstick. Top up only with the grade in your manual.",
     "Diagnose the oil pump, filter, pressure sensor, and any leaks."),
    ("oil_pressure_kpa", lambda v: 100 <= v < 170, "warning", "Oil pressure below normal", True,
     "Low oil level, worn bearings, or a failing sensor.",
     "Check the oil level on the dipstick and avoid high revs. Drive gently to the nearest garage.",
     "Have oil pressure and oil condition tested."),
    ("battery_voltage", lambda v: v < 11.5, "critical", "Battery not charging", False,
     "Alternator or drive belt failure. The battery is draining while driving.",
     "Switch off air conditioning, lights, and audio. Stop before the battery is flat.",
     "Test the alternator output and drive belt, then check the battery."),
    ("battery_voltage", lambda v: 11.5 <= v < 12.0, "warning", "Weak charging", True,
     "Alternator starting to fail, or a weak battery.",
     "Switch off non-essential loads and drive directly to a garage.",
     "Test alternator output (should read about 13.5–14.5 V running)."),
    ("tyre_pressure_psi", lambda v: v < 20, "critical", "Flat or very low tyre", False,
     "Puncture or valve leak.",
     "Use a spare or sealant kit if fitted. Do not drive far on a flat tyre.",
     "Repair or replace the tyre and check the valve."),
    ("tyre_pressure_psi", lambda v: 20 <= v < 28, "warning", "Low tyre pressure", True,
     "Slow leak or cold weather.",
     "Inflate to the pressure on the door-jamb label at the next air station.",
     "Check for a slow leak and re-inflate regularly."),
    ("brake_fluid_pct", lambda v: v < 30, "critical", "Brake fluid very low", False,
     "Brake fluid leak or worn pads. Braking may fail.",
     "Do not drive. Call a tow truck.",
     "Find and repair the leak, then bleed the brakes."),
    ("fuel_pct", lambda v: v < 8, "warning", "Fuel very low", True,
     "Fuel level is near empty.",
     "Refuel at the next station.",
     "No repair needed."),
]

LABELS = {
    "coolant_temp_c": "Coolant temperature (°C)",
    "oil_pressure_kpa": "Oil pressure (kPa)",
    "battery_voltage": "Battery voltage (V)",
    "tyre_pressure_psi": "Lowest tyre pressure (psi)",
    "brake_fluid_pct": "Brake fluid level (%)",
    "fuel_pct": "Fuel level (%)",
}


def diagnose(readings: dict):
    issues = []
    for key, test, severity, title, safe, cause, temp, perm in RULES:
        if key not in readings or readings[key] is None:
            continue
        if test(float(readings[key])):
            issues.append({
                "reading": key, "value": readings[key], "severity": severity,
                "title": title, "safe_to_drive": safe, "probable_cause": cause,
                "temporary_action": temp, "permanent_action": perm,
            })
    order = {"critical": 0, "warning": 1}
    issues.sort(key=lambda i: (order[i["severity"]], i["safe_to_drive"]))

    if any(i["severity"] == "critical" and not i["safe_to_drive"] for i in issues):
        status, headline = "stop", "STOP. Do not drive. Arrange a tow."
    elif any(i["severity"] == "critical" for i in issues):
        status, headline = "garage_now", "Drive directly to a garage. Do not stop for long."
    elif issues:
        status, headline = "caution", "Drive carefully and book a check-up soon."
    else:
        status, headline = "ok", "All readings are within normal range."
    return {"status": status, "headline": headline, "issues": issues,
            "disclaimer": "This is a guide, not a mechanic's inspection. When in doubt, stop and call for help."}
