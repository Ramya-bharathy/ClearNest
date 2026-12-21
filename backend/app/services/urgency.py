"""Rule-based urgency detection (separate from the ML category).

Each rule = (name, risk level, list of regex groups). A rule fires when EVERY
group has at least one match in the lowercased complaint text. Rules are
intentionally readable so they can be explained to admins (see RULE_DESCRIPTIONS).
Risk levels: "critical" (life-safety) or "high" (serious but less immediate).
"""
import re

RULES = [
    ("water_near_electrics", "critical", [[r"water|leak|seep|wet|flood"], [r"electric(al)? panel|switch ?board|meter box|fuse box|wiring|socket|mcb|short circuit"]]),
    ("sparks", "critical", [[r"spark|sparking|sparks"]]),
    ("burning_smell", "critical", [[r"burning smell|smell of burning|burnt smell|smells? (like )?burn|smoke|smoking"]]),
    ("fire", "critical", [[r"\bfire\b|flames?|caught fire"]]),
    ("electric_shock", "critical", [[r"electric shock|got shocked|shock from|electrocut|live wire|exposed wire"]]),
    ("lift_entrapment", "critical", [[r"lift|elevator"], [r"stuck|trapped|entrap|stranded|locked inside|people inside|someone inside"]]),
    ("gas_leak", "critical", [[r"gas leak|smell of gas|gas smell|cylinder leak"]]),
    ("security_threat", "critical", [[r"break[- ]?in|broke into|burglar|robber|armed|weapon|knife|gun|intruder|attack|assault|kidnap|threat"]]),
    ("theft_in_progress", "high", [[r"theft|stolen|thief|trying to enter|tried to break"]]),
    ("structural_danger", "critical", [[r"ceiling (collapse|fell|falling)|wall (collapse|crack)|structural|building (is )?collaps|balcony (collapse|fell)"]]),
    ("sewage_flood", "high", [[r"sewage"], [r"overflow|flood|burst"]]),
    ("medical_or_injury", "critical", [[r"injur|bleeding|unconscious|medical emergency|heart attack|fainted"]]),
]

RULE_DESCRIPTIONS = {
    "water_near_electrics": "Water/leak mentioned together with an electrical panel, wiring or socket (shock & fire risk).",
    "sparks": "Electrical sparking reported.",
    "burning_smell": "Burning smell or smoke reported.",
    "fire": "Fire or flames reported.",
    "electric_shock": "Electric shock, live or exposed wires.",
    "lift_entrapment": "Lift/elevator mentioned together with someone being stuck or trapped.",
    "gas_leak": "Gas leak or gas smell.",
    "security_threat": "Break-in, intruder, weapon, assault or similar threat.",
    "theft_in_progress": "Theft or attempted entry (high, not life-threatening by default).",
    "structural_danger": "Collapse or structural damage that may injure people.",
    "sewage_flood": "Sewage overflow or flooding (health hazard).",
    "medical_or_injury": "Injury or medical emergency mentioned.",
}


def detect_urgency(text: str) -> dict:
    t = text.lower()
    fired = []
    for name, level, groups in RULES:
        if all(any(re.search(p, t) for p in g) for g in groups):
            fired.append((name, level))
    if not fired:
        return {"is_urgent": False, "risk_level": "none", "matched_rules": [], "reasons": []}
    level = "critical" if any(l == "critical" for _, l in fired) else "high"
    names = [n for n, _ in fired]
    return {"is_urgent": True, "risk_level": level, "matched_rules": names,
            "reasons": [RULE_DESCRIPTIONS[n] for n in names]}
