"""Offline tasting receipts and the approved rolling risk-meal rule.

No character starting stats or unconfigured status mechanics are invented here.
The effect receipt is suitable for a host game's character-system adapter.
"""
import copy
import random


def new_journal():
    return {"day": 1, "meal_id": 1, "risk_meals": [], "receipts": [],
            "malnutrition": False}


def risk_meals(journal, rules):
    first_day = journal["day"] - rules["window_days"] + 1
    return [meal for meal in journal["risk_meals"] if first_day <= meal["day"] <= journal["day"]]


def risk_probability(count, rules):
    return min(rules["cap"], max(0, count - rules["grace_meals"]) * rules["increment"])


def is_risk_food(recipe_id, ready_food_id, items, ingredients, rules):
    if recipe_id in rules["recipe_ids"] or ready_food_id in rules["ready_food_ids"]:
        return True
    if recipe_id != rules["plain_noodle_recipe"]:
        return False
    names = [item if isinstance(item, str) else item["id"] for item in items]
    return (all(name in names for name in rules["plain_noodle_required"])
            and not any(set(ingredients[name]["categories"]) & set(rules["exempt_categories"])
                        for name in names))


def taste(journal, name, effects, risk, rules, rng=None):
    """Call once for an actually eaten portion; persist returned journal at once."""
    rng = rng or random
    journal = copy.deepcopy(journal)
    journal["risk_meals"] = risk_meals(journal, rules)
    received = {key: effects.get(key) for key in ("energy", "mood", "fullness")}
    received["positive_layers"] = dict(effects.get("positive_layers", {}))
    received["special_effects"] = list(effects.get("special_effects", []))
    received["effect_durations"] = dict(effects.get("effect_durations", {}))
    received["effect_notes"] = list(effects.get("effect_notes", []))
    received["negative_effects"] = {}
    for effect, probability in effects.get("positive_probabilities", {}).items():
        if probability >= 1 or (probability > 0 and rng.random() < probability):
            received["special_effects"].append(effect)
    for effect, rule in effects.get("probabilistic_layers", {}).items():
        if rule["probability"] >= 1 or (rule["probability"] > 0 and rng.random() < rule["probability"]):
            received["positive_layers"][effect] = received["positive_layers"].get(effect, 0) + rule["layers"]
    for effect, probability in effects.get("negative_effects", {}).items():
        if probability >= 1 or (probability > 0 and rng.random() < probability):
            received["negative_effects"][effect] = True
    for outcomes in effects.get("negative_outcome_groups", []):
        roll = rng.random()
        for effect, probability in outcomes.items():
            if roll < probability:
                received["negative_effects"][effect] = True
                break
            roll -= probability
    first_risk = risk and not any(meal["meal_id"] == journal["meal_id"] for meal in journal["risk_meals"])
    probability = None
    risk_hit = False
    if first_risk:
        journal["risk_meals"].append({"day": journal["day"], "meal_id": journal["meal_id"]})
        probability = risk_probability(len(journal["risk_meals"]), rules)
        risk_hit = probability > 0 and rng.random() < probability
        if risk_hit:
            journal["malnutrition"] = True
    receipt = {"name": name, "day": journal["day"], "meal_id": journal["meal_id"],
               "effects": received, "risk_food": risk, "risk_counted": first_risk,
               "risk_probability": probability, "risk_hit": risk_hit}
    journal["receipts"].append(receipt)
    return journal, receipt


def next_meal(journal, rules, next_day=False):
    journal = copy.deepcopy(journal)
    journal["meal_id"] += 1
    if next_day:
        journal["day"] += 1
    journal["risk_meals"] = risk_meals(journal, rules)
    return journal


def cure_malnutrition(journal):
    """Host-game cure hook; a cure does not erase the food history."""
    journal = copy.deepcopy(journal)
    journal["malnutrition"] = False
    return journal


def migrate_result(result, recipes, aliases):
    if not result or result.get("name") not in aliases:
        return result
    result = dict(result, name=aliases[result["name"]])
    recipe = next((row for row in recipes if row["id"] == result.get("recipe_id")), None)
    if recipe:
        result["spec"] = recipe["spec"]
        # The independent version has no quality/large-portion checks.
        # Refreshing effects is done by the caller with its live configuration.
        result.pop("effects", None)
    return result
