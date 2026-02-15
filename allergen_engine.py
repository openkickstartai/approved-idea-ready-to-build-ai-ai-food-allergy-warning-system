"""Core allergen detection engine with strict input validation."""
import re
from typing import Dict, List, Optional

ALLERGEN_DB: Dict[str, List[str]] = {
    "milk": ["casein", "whey", "lactose", "lactalbumin", "ghee", "curds",
             "cream", "butter", "cheese", "yogurt", "galactose", "lactulose"],
    "egg": ["albumin", "lysozyme", "meringue", "ovalbumin", "ovomucin",
            "globulin", "livetin", "mayonnaise", "lecithin"],
    "peanut": ["arachis", "groundnut", "monkey nut", "earth nut",
               "beer nut", "mandelonas", "peanut butter"],
    "tree_nut": ["almond", "cashew", "walnut", "pecan", "pistachio",
                 "macadamia", "hazelnut", "filbert", "brazil nut",
                 "marzipan", "praline", "nougat", "chestnut"],
    "wheat": ["gluten", "semolina", "spelt", "kamut", "durum", "einkorn",
              "farina", "couscous", "bulgur", "seitan", "triticale"],
    "soy": ["edamame", "tofu", "miso", "tempeh", "tamari", "shoyu",
            "soya", "soybean", "textured vegetable protein"],
    "fish": ["anchovy", "cod", "haddock", "pollock", "salmon", "sardine",
             "surimi", "tilapia", "trout", "tuna", "worcestershire"],
    "shellfish": ["crab", "lobster", "shrimp", "prawn", "crayfish",
                  "krill", "clam", "mussel", "oyster", "scallop", "squid"],
    "sesame": ["tahini", "halvah", "hummus", "gingelly", "sesame oil"],
    "celery": ["celeriac", "celery salt", "celery seed"],
    "mustard": ["mustard seed", "mustard oil", "mustard flour"],
    "lupin": ["lupine", "lupini"],
    "sulfite": ["sulphite", "sulfur dioxide", "sodium bisulfite",
                "sodium metabisulfite", "potassium bisulfite"],
}

CROSS_PHRASES = [
    "may contain", "produced in a facility", "shared equipment",
    "traces of", "processed in", "manufactured in",
    "cross contact", "same line", "same facility",
]


def sanitize_input(text: str) -> str:
    if not isinstance(text, str):
        raise ValueError("Input must be a string")
    if len(text) > 5000:
        raise ValueError("Input too long (max 5000 chars)")
    text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', text)
    return text.lower().strip()


def analyze_ingredients(
    text: str, user_allergens: Optional[List[str]] = None
) -> Dict:
    clean = sanitize_input(text)
    if not clean:
        raise ValueError("Empty ingredient text")

    found: Dict[str, List[str]] = {}
    for allergen, keywords in ALLERGEN_DB.items():
        matches = []
        name = allergen.replace("_", " ")
        if name in clean:
            matches.append(name)
        for kw in keywords:
            if kw in clean:
                matches.append(kw)
        if matches:
            found[allergen] = sorted(set(matches))

    warnings = [f"Cross-contamination risk: '{p}' detected"
                for p in CROSS_PHRASES if p in clean]

    alerts: List[str] = []
    if user_allergens:
        for ua in user_allergens:
            key = ua.lower().strip().replace(" ", "_")
            if key in found:
                alerts.append(
                    f"\u26a0\ufe0f DANGER: Contains {key} \u2014 you are allergic!"
                )

    if alerts:
        risk = "HIGH"
    elif warnings:
        risk = "MEDIUM"
    elif found:
        risk = "MODERATE"
    else:
        risk = "LOW"

    return {
        "allergens_found": found,
        "cross_contamination_warnings": warnings,
        "personal_alerts": alerts,
        "risk_level": risk,
        "allergen_count": len(found),
    }
