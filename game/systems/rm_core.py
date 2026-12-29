"""Core numeric backend for Re: Memorial.

The implementation lives in pure Python so the Ren'Py wrappers can stay thin
and the formulas can be tested outside the engine.
"""

from __future__ import division

import math
import random
from copy import copy

try:
    from renpy.revertable import RevertableObject, RevertableDict, RevertableList
except ImportError:
    # Keep the numeric backend runnable outside Ren'Py.
    RevertableObject, RevertableDict, RevertableList = object, dict, list


ATTRIBUTES = ("con", "str", "dex", "int", "pow")
ATTRIBUTE_CAP = 100
INITIAL_ALLOCATION_POINTS = 30
GROWTH_THRESHOLD = 18
ALLOCATED_ATTRIBUTES = ("str", "dex", "int")
TEST_TRAINING_ATTRIBUTES = ("str", "dex")
TEST_TRAINING_SCHEDULE_ATTRIBUTES = {
    "test_strength_training": "str",
    "test_dex_training": "dex",
    "test_jogging": "con",
}
TEST_TRAINING_SCHEDULE_LABELS = {
    "test_strength_training": "负重训练",
    "test_dex_training": "协调训练",
    "test_jogging": "慢跑",
}
JOGGING_BONUS_ATTRIBUTES = ("con", "dex", "str")
JOGGING_BONUS_WEIGHTS = (("con", 60), ("dex", 20), ("str", 20))
TRAINING_LOAD_DICE = (4, 6, 8, 10, 12, 20)

ACTION_SCHEDULE = "schedule"
ACTION_INSTANT = "instant"
ACTION_FORCED_SCHEDULE = "forced_schedule"
ACTION_WAKE = "wake"
ACTION_SLEEP = "sleep"

MOOD_STABLE = "stable"
MOOD_HIGH = "mania_i"
MOOD_LOW = "depression_i"
MOOD_MANIA_II = "mania_ii"
MOOD_MANIA_III = "mania_iii"
MOOD_DEPRESSION_II = "depression_ii"
MOOD_DEPRESSION_III = "depression_iii"
DISEASE_NONE = "none"
DISEASE_MANIA = "mania"
DISEASE_DEPRESSION = "depression"

ENCHANT_LIGHT = "light"
ENCHANT_SWIFT = "swift"
ENCHANT_SEAL = "seal"
ENCHANT_SHACKLE = "shackle"
ENCHANT_HEAVY = "heavy"
ENCHANT_SLUGGISH = "sluggish"

RESULT_BIG_FAILURE = "big_failure"
RESULT_FAILURE = "failure"
RESULT_SUCCESS = "success"
RESULT_HARD_SUCCESS = "hard_success"
RESULT_BIG_SUCCESS = "big_success"
CHECK_MOOD_DELTAS = {
    RESULT_BIG_FAILURE: -15, RESULT_FAILURE: -5, RESULT_SUCCESS: 1,
    RESULT_HARD_SUCCESS: 2, RESULT_BIG_SUCCESS: 5,
}

EMOTION_JOY = "joy"
EMOTION_CALM = "calm"
EMOTION_EXCITEMENT = "excitement"
EMOTION_SADNESS = "sadness"
EMOTION_ANXIETY = "anxiety"
EMOTION_DISTRACTION = "distraction"

WEATHER_SUNNY = "sunny"
WEATHER_CLOUDY = "cloudy"
WEATHER_OVERCAST = "overcast"
WEATHER_LIGHT_RAIN = "light_rain"
WEATHER_HEAVY_RAIN = "heavy_rain"
WEATHER_STORM = "storm"
WEATHER_THUNDERSTORM = "thunderstorm"
WEATHER_FOG = "fog"
WEATHER_LIGHT_SNOW = "light_snow"
WEATHER_HEAVY_SNOW = "heavy_snow"
WEATHER_BLIZZARD = "blizzard"

STRENGTH_TRAINING_STR_BONUS_TOTAL_CHANCE = {
    1: 3.00,
    2: 2.80,
    3: 2.60,
    4: 2.40,
    5: 2.20,
    6: 2.00,
    7: 2.00,
    8: 1.80,
    9: 1.60,
    10: 1.40,
    11: 1.20,
    12: 1.00,
    13: 1.00,
    14: 0.92,
    15: 0.86,
    16: 0.80,
    17: 0.72,
    18: 0.64,
    19: 0.57,
    20: 0.50,
}


ATTRIBUTE_LABELS = {
    "con": "体质",
    "str": "力量",
    "dex": "灵巧",
    "int": "智识",
    "pow": "意志",
}

MOOD_LABELS = {
    MOOD_STABLE: "稳定",
    MOOD_HIGH: "躁狂I",
    MOOD_LOW: "抑郁I",
    MOOD_MANIA_II: "躁狂II",
    MOOD_MANIA_III: "躁狂III",
    MOOD_DEPRESSION_II: "抑郁II",
    MOOD_DEPRESSION_III: "抑郁III",
}

DISEASE_LABELS = {
    DISEASE_NONE: "无病程",
    DISEASE_MANIA: "躁狂病程",
    DISEASE_DEPRESSION: "抑郁病程",
}

ENCHANTMENT_LABELS = {
    None: "无",
    ENCHANT_LIGHT: "轻盈",
    ENCHANT_SWIFT: "奖励骰",
    ENCHANT_SEAL: "封印",
    ENCHANT_SHACKLE: "枷锁",
    ENCHANT_HEAVY: "沉重",
    ENCHANT_SLUGGISH: "迟滞",
}


def clamp(value, low, high):
    return max(low, min(high, value))


def _rng(rng):
    return rng if rng is not None else random


class RMDice(RevertableObject):
    def __init__(self, dice_id, attribute, faces, enchantment=None, temporary=False):
        self.id = dice_id
        self.attribute = attribute
        self.faces = RevertableList(faces)
        self.enchantment = enchantment
        self.temporary = temporary
        self.rest_age = 0

    def expectation(self):
        return sum(self.faces) / float(len(self.faces))

    def minimum(self):
        return min(self.faces)

    def maximum(self):
        return max(self.faces)

    def is_sealed(self):
        return self.enchantment == ENCHANT_SEAL

    def copy(self):
        copied = RMDice(self.id, self.attribute, self.faces, self.enchantment, self.temporary)
        copied.rest_age = self.rest_age
        return copied


class RMCharacterState(RevertableObject):
    def __init__(self, formal_attributes, dice_pool, mood=0, disease_state=DISEASE_NONE):
        self.formal_attributes = RevertableDict((name, int(clamp(value, 0, ATTRIBUTE_CAP)))
                                               for name, value in formal_attributes.items())
        self.health = float(health_max(self))
        self.attribute_values = RevertableDict((name, 0) for name in ATTRIBUTES)
        self.attribute_bonuses = RevertableDict((name, RevertableList()) for name in ATTRIBUTES)
        self.dice_pool = RevertableList(dice_pool)
        self.mood = float(clamp(mood, -100, 100))
        self.mood_worsening_modifier = 0.0
        self.disease_state = disease_state
        self.disease_stage = 0 if disease_state == DISEASE_NONE else 1
        self.man = 0
        self.dep = 0
        self.disease_turns = 0
        self.disease_days = 0
        self.disease_episode = 0
        self.disease_last_day = 1
        self.recovery_days_remaining = 0
        self.recovery_rounds_remaining = 0
        self.disease_mood_baseline = self.mood
        self.daily_recovery_count = 0
        self.recovery_check_snapshots = RevertableList()
        self.morning_disease_events = RevertableList()
        self.disease_event_queue = RevertableList()
        self.good_routine = False
        self.good_routine_streak = 0
        self.test_growth_progress = RevertableDict((name, 0) for name in TEST_TRAINING_ATTRIBUTES)
        self.training_fatigue = RevertableDict((name, 0) for name in TEST_TRAINING_SCHEDULE_ATTRIBUTES)
        self.training_load = 0
        self.training_compensation = RevertableDict(con=0,str=0,dex=0)
        self.training_compensation_pending = RevertableDict(con=0,str=0,dex=0)
        self.training_target_day = None
        self.training_target_cache = RevertableDict()
        self.special_training_progress = self.test_growth_progress
        self.dice_growth_progress = RevertableDict((name, 0) for name in ATTRIBUTES)
        self.growth_reward_pending = RevertableDict((name, 0) for name in ATTRIBUTES)
        self.degradation_progress = RevertableDict((name, 0) for name in ATTRIBUTES)
        self.degradation_penalty_pending = RevertableDict((name, 0) for name in ATTRIBUTES)
        self.attribute_bonus_gain_counters = RevertableDict((name, 0) for name in ATTRIBUTES)
        self.attribute_value_gain_counters = RevertableDict((name, 0) for name in ATTRIBUTES)
        self.formal_attribute_gain_counters = RevertableDict((name, 0) for name in ATTRIBUTES)
        self.day = 1
        self.last_day_settled = 0
        self.last_morning_settled = 0
        self.weekday = 1
        self.time_slot_index = 0
        self.current_time_slot = None
        self.night_actions_completed = 0
        self.night_snack_eaten = False
        self.meal_choices = RevertableDict()
        self.sleep_pending = None
        self.sleep_fatigue = RevertableList()
        self.fatigue_layers = 0
        self.fatigue_history = RevertableList()
        self.drowsiness = 0
        self.deep_fatigue = None
        self.next_day_energy_cap_bonus = 0
        self.emotions = RevertableDict()
        self.check_streak = RevertableDict(success=0, failure=0)
        self.long_emotions = RevertableDict(confidence=False, doubt=False)
        self.ember = None
        self.bipolar_ember = None
        self.ect_residual_days = 0
        self.pending_bipolar_medications = RevertableDict()
        self.medicine_counts = RevertableDict()
        self.medicine_taken_today = RevertableDict()
        self.drug_dependence = False
        self.drug_dependences = RevertableDict()
        self.psych_medication_days_by_drug = RevertableDict()
        self.drug_free_days = RevertableDict()
        self.withdrawal_ember_multipliers = RevertableDict()
        self.psychiatric_extra_doses = 0
        self.psychiatric_poisoning = False
        self.last_ember_direction = -1
        self.ordinary_medicine_taken_today = RevertableDict()
        self.ordinary_poison_risk = 0.0
        self.ordinary_poisoning = False
        self.ordinary_treatment_streak = RevertableDict(cold=0, heat=0)
        self.ordinary_treatment_today = RevertableDict()
        self.psych_medication_free_days = 0
        self.medicine_day_settled = 0
        self.initial_gameplay_statuses_applied = False
        self.current_weather = None
        self.weather_overlays = RevertableList()
        self.home_equipment = RevertableDict()
        self.home_environment_expiries = RevertableList()
        self.reading_fatigue = 0
        self.book_progress = RevertableDict()
        self.book_nodes_unlocked = RevertableDict()
        self.reading_information_queue = RevertableList()
        self.completed_school_sessions = RevertableDict()
        self.current_temperature = None
        self.weather_override = None
        self.environment_diseases = RevertableDict()
        self.environment_natural_cure_rewards = RevertableDict()
        self.injuries = RevertableDict()
        self.current_pain = 0
        self.last_hospital_day = None
        self.emergency_rescue_used = False
        self.emergency_rescue_pending = False
        self.ever_had_pain_and_scars = False
        self.exposure_rounds = RevertableDict(cold=0, heat=0)
        self.hunger_level = 0
        self.meal_satiety_progress = 0
        self.overeating_history = RevertableList()
        self.severe_hunger_history = RevertableList()
        self.digestive_disorder = None
        self.malnutrition = None
        self.palpitations = False
        self.intoxication = 0
        self.coffee_count_today = 0
        self.time_habit_history = RevertableList()
        self.time_habits = RevertableDict()
        self.daytime_sleep_pending = None
        self.energy = energy_max(self)

    def dice_for(self, attribute):
        return [die for die in self.dice_pool if die.attribute == attribute]

    def find_die(self, dice_id):
        for die in self.dice_pool:
            if die.id == dice_id:
                return die
        return None

    def current_attribute(self, attribute):
        return current_attribute(self, attribute)

    def effective_attribute(self, attribute):
        return effective_attribute(self, attribute)


class CheckSpec(object):
    def __init__(
        self,
        attribute,
        requirement,
        dice_ids=None,
        action_type=ACTION_SCHEDULE,
        max_dice=3,
        min_dice=1,
        extra_modifier=0,
        forced=False,
        is_late_night=False,
        big_failure_slack=0,
        allowed_dice_attributes=None,
        required_dice_attributes=None,
        check_context=None,
        schedule_category=None,
        location=None,
        outdoors=False,
        sport=False,
        social=False,
        rest=False,
        bonus_die_ids=None,
        additional_check=False,
        training=False,
        growth_eligible=None,
        base_threshold=None,
        threshold_multiplier=1.0,
        energy_cost_override=None,
    ):
        self.attribute = attribute
        self.requirement = requirement
        self.dice_ids = list(dice_ids or [])
        self.action_type = action_type
        self.max_dice = max_dice
        self.min_dice = min_dice
        self.extra_modifier = extra_modifier
        self.forced = forced
        self.is_late_night = is_late_night
        self.big_failure_slack = int(big_failure_slack)
        self.allowed_dice_attributes = tuple(allowed_dice_attributes or (attribute,))
        self.required_dice_attributes = tuple(required_dice_attributes or ())
        self.check_context = check_context or ("schedule" if action_type in (ACTION_SCHEDULE, ACTION_FORCED_SCHEDULE) else "internal")
        self.schedule_category = schedule_category
        self.location = location
        self.outdoors = bool(outdoors)
        self.sport = bool(sport)
        self.social = bool(social)
        self.rest = bool(rest)
        self.bonus_die_ids = tuple(bonus_die_ids or ())
        self.additional_check = bool(additional_check)
        self.training = bool(training)
        self.growth_eligible = (action_type in (ACTION_SCHEDULE, ACTION_FORCED_SCHEDULE)
                                if growth_eligible is None else bool(growth_eligible))
        self.base_threshold = base_threshold
        self.threshold_multiplier = threshold_multiplier
        self.energy_cost_override = energy_cost_override


class CheckResult(RevertableObject):
    def __init__(self, **kwargs):
        self.available = kwargs.get("available", True)
        self.reason = kwargs.get("reason", "")
        self.attribute = kwargs.get("attribute")
        self.requirement = kwargs.get("requirement", 0)
        self.base_requirement = kwargs.get("base_requirement", self.requirement)
        self.mood_state = kwargs.get("mood_state", MOOD_STABLE)
        self.attribute_modifier = kwargs.get("attribute_modifier", 0)
        self.dice_multiplier = kwargs.get("dice_multiplier", 1.0)
        self.extra_modifier = kwargs.get("extra_modifier", 0)
        self.dice_total = kwargs.get("dice_total", 0)
        self.total = kwargs.get("total", 0)
        self.rank = kwargs.get("rank", RESULT_FAILURE)
        self.success = kwargs.get("success", False)
        self.energy_cost = kwargs.get("energy_cost", 0)
        self.dice_ids = list(kwargs.get("dice_ids", []))
        self.dice_results = list(kwargs.get("dice_results", []))
        self.dice_count = kwargs.get("dice_count", len(self.dice_ids))
        self.emotion_events = list(kwargs.get("emotion_events", []))

    def as_dict(self):
        return dict(self.__dict__)


class ScheduleSpec(object):
    def __init__(self, schedule_id, name, check_spec=None, mood_delta=0):
        self.id = schedule_id
        self.name = name
        self.check_spec = check_spec
        self.mood_delta = mood_delta


def validate_initial_allocation(allocation):
    values = {name: int(allocation.get(name, 0)) for name in ALLOCATED_ATTRIBUTES}
    if sum(values.values()) != INITIAL_ALLOCATION_POINTS:
        raise ValueError("STR, DEX, and INT must total 30.")
    if any(values[name] < 1 for name in ALLOCATED_ATTRIBUTES):
        raise ValueError("STR, DEX, and INT must each be at least 1.")
    return values


def strengthen_faces(faces, points, face_cap, rng=None):
    rng = _rng(rng)
    result = list(faces)
    for _ in range(int(points)):
        candidates = [idx for idx, face in enumerate(result) if face < face_cap]
        if not candidates:
            break
        result[rng.choice(candidates)] += 1
    return result


def create_initial_dice(allocation, rng=None):
    rng = _rng(rng)
    dice = [
        RMDice("con_1", "con", [1, 2, 3, 4]),
        RMDice("con_2", "con", [1, 1, 2, 2]),
        RMDice("pow_1", "pow", list(range(1, 21))),
        RMDice("pow_2", "pow", [1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 9, 10, 10]),
    ]
    for attribute in ALLOCATED_ATTRIBUTES:
        faces = strengthen_faces([1, 2, 3, 4, 5, 6], (allocation[attribute] - 1) // 3, 6, rng)
        dice.append(RMDice(attribute + "_1", attribute, faces))
    return dice


def create_initial_character(allocation=None, rng=None):
    if allocation is None:
        return create_opening_draft_character(rng)
    allocation = validate_initial_allocation(allocation)
    formal = {"con": 10, "pow": 10}
    formal.update(allocation)
    return RMCharacterState(formal, create_initial_dice(allocation, rng))


def create_opening_draft_character(rng=None):
    allocation = {"str": 1, "dex": 1, "int": 1}
    formal = {"con": 10, "pow": 10}
    formal.update(allocation)
    return RMCharacterState(formal, create_initial_dice(allocation, rng))


def initial_allocation_from_character(character):
    return {name: int(character.formal_attributes.get(name, 0)) for name in ALLOCATED_ATTRIBUTES}


def initial_attribute_points_remaining(character):
    allocation = initial_allocation_from_character(character)
    return INITIAL_ALLOCATION_POINTS - sum(allocation.values())


def can_reallocate_initial_attribute(character, attribute, delta):
    if attribute not in ALLOCATED_ATTRIBUTES or delta not in (-1, 1):
        return False
    allocation = initial_allocation_from_character(character)
    next_value = allocation[attribute] + delta
    if next_value < 1:
        return False
    next_total = sum(allocation.values()) + delta
    return 3 <= next_total <= INITIAL_ALLOCATION_POINTS


def reallocate_initial_attributes(character, attribute, delta, rng=None):
    allocation = initial_allocation_from_character(character)
    if not can_reallocate_initial_attribute(character, attribute, delta):
        return character
    allocation[attribute] += delta
    formal = {"con": 10, "pow": 10}
    formal.update(allocation)
    return RMCharacterState(formal, create_initial_dice(allocation, rng))


def current_attribute(character, attribute):
    base = int(character.formal_attributes.get(attribute, 0))
    value = int(character.attribute_values.get(attribute, 0))
    bonus = sum(int(item.get("value", 0)) if isinstance(item, dict) else int(item) for item in character.attribute_bonuses.get(attribute, []))
    modifier = sleep_attribute_modifier(character, attribute)
    if attribute == "dex" and getattr(character, "digestive_disorder", None):
        modifier -= int(character.digestive_disorder.get("layers", 0))
    if attribute == "str" and getattr(character, "malnutrition", None):
        modifier -= int(character.malnutrition.get("layers", 0))
    return min(ATTRIBUTE_CAP, base + value + bonus + modifier)


def sleep_attribute_modifier(character, attribute):
    if attribute == "con":
        return -int((getattr(character, "deep_fatigue", None) or {}).get("layers", 0))
    return 0


def sleep_status_summary(state):
    ensure_second_stage_state(state)
    rows = []
    if state.fatigue_layers:
        rows.append(_status_row("sleep_fatigue", "疲劳", "×{}".format(state.fatigue_layers),
            "生理类：每层精力上限 -1；仅按时夜间睡眠清除，不自动到期。", category="physiological"))
    disease = getattr(state, "deep_fatigue", None)
    if disease:
        rows.append(_status_row("deep_fatigue", "深度疲劳", "×{}".format(disease["layers"]),
            "疾病类：体质临时 -{0}；距结算还有 {1} 晚。患病后再次熬夜，每晚加一层，不延长结算时间。{2}".format(
                disease["layers"], disease["last_night"] - state.day + 1,
                "结算时将永久减少 {} 点体质。".format(disease["layers"]) if disease["relapsed"]
                else "这七晚均按时睡觉可避免永久体质损失；康复不直接获得健康作息。"), "con", "disease"))
    if getattr(state, "good_routine", False):
        rows.append(_status_row("good_routine", "健康作息", "",
            "行动类：提供精力充沛与优质睡眠。熬夜后25%抵消新增疲劳和涣散且保留，50%抵消并消耗，25%不抵消并消耗。",
            category="schedule"))
        rows.append(_status_row("energetic", "精力充沛", "", "健康作息提供：精力上限 +1，同时增加等值精力。", category="schedule"))
        rows.append(_status_row("quality_sleep", "优质睡眠", "", "健康作息提供：加强睡眠 Mood 恢复。", category="schedule"))
    return rows


def vnext_status_summary(state):
    ensure_second_stage_state(state)
    rows = []
    if state.current_weather:
        temperature = state.current_temperature
        rows.append(_status_row("weather", WEATHER_LABELS[state.current_weather],
            "{}°".format(temperature) if temperature is not None else "",
            "天气类：{}。".format(WEATHER_LABELS[state.current_weather]) if temperature is None else
            "天气类：{}，气温{}。".format(WEATHER_LABELS[state.current_weather], temperature_band(temperature)),
            category="weather"))
    if state.ember is not None:
        rows.append(_status_row("ember", "余烬", "×{}".format(state.ember),
            "心情类：每日晨间使 Mood 向负向变化；抑郁III期间锁定。", category="mood"))
    if state.bipolar_ember is not None:
        rows.append(_status_row("bipolar_ember", "余烬·双相", "×{}".format(state.bipolar_ember),
            "心情类：每日晨间产生随机方向的 Mood 变化。", category="mood"))
    if state.ect_residual_days:
        rows.append(_status_row("ect_residual", "电残留", "{}日".format(state.ect_residual_days),
            "心情类：晨间正向 Mood 效果线性衰减。", category="mood"))
    for emotion in EMOTION_LABELS:
        layers = emotion_layers(state, emotion)
        if layers:
            rows.append(_status_row("emotion_" + emotion, EMOTION_LABELS[emotion], "×{}".format(layers),
                "情绪类：在符合条件的下一次普通行动或剧情属性检定中生效。", category="emotion"))
    if state.long_emotions.get("confidence"):
        rows.append(_status_row("confidence", "自信", "", "情绪类：任意检定获得1个奖励骰；连续3次失败解除。", category="emotion"))
    if state.long_emotions.get("doubt"):
        rows.append(_status_row("doubt", "怀疑", "", "情绪类：任意检定获得1个惩罚骰；连续3次成功解除。", category="emotion"))
    if state.palpitations:
        rows.append(_status_row("palpitations", "心悸", "", "生理类：所有检定最终值独立 ×0.85，完整睡眠后解除。", category="physiological"))
    if state.current_pain:
        rows.append(_status_row("pain", "疼痛", "×{}".format(state.current_pain),
            "伤病类：全检定1惩罚骰，普通最终值每层−5%。", category="injury"))
    if state.training_load:
        rows.append(_status_row("training_load", "训练负荷", "×{}".format(state.training_load),
            "行动类：三项训练共享，每日小休清零。", category="schedule"))
    if state.intoxication:
        label = "微醺" if state.intoxication <= 2 else "醉酒"
        layers = state.intoxication if state.intoxication <= 2 else state.intoxication - 2
        rows.append(_status_row("intoxication", label, "×{}".format(layers),
            "药物与物质类：影响普通检定与社交检定；完整睡眠后清除。", category="medication"))
    if state.hunger_level:
        rows.append(_status_row("hunger", "饥饿", "×{}".format(state.hunger_level),
            "生理类：每日小休后向无状态移动一级。", category="physiological"))
    active_drugs = [drug for drug, active in state.drug_dependences.items() if active]
    if state.legacy_drug_dependence:
        active_drugs.append("legacy")
    if active_drugs:
        details = "；".join("旧存档未记录药名：连续停药{}天".format(state.legacy_drug_free_days)
                           if drug == "legacy" else "{}：连续停药{}天".format(
                               MEDICINE_LABELS.get(drug, drug), state.drug_free_days.get(drug, 0))
                           for drug in active_drugs)
        rows.append(_status_row("drug_dependence", "药物依赖", "×{}".format(len(active_drugs)),
            "药物类：{}；每药分别按7/14建立，连续7天停药解除。".format(details), category="medication"))
    for medicine in state.pending_bipolar_medications:
        rows.append(_status_row("pending_" + medicine, medicine, "",
            "药物类：作用于下一次晨间余烬·双相结算，结算后失效。", category="medication"))
    for disease, item in state.environment_diseases.items():
        label = "感冒" if disease == "cold" else "中暑"
        suffix = "·加重" if int(item.get("stage", 1)) >= 2 else ""
        rows.append(_status_row("environment_disease_" + disease, label + suffix, "",
            "伤病类：所有检定获得1个惩罚骰；晨间先判定康复，失败后结算伤害。", category="injury"))
    for injury, item in state.injuries.items():
        labels = {"strain": "肌肉酸痛", "sprain": "扭伤", "fracture": "骨折"}
        rows.append(_status_row("injury_" + injury, labels[injury],
            "再伤{}".format(item.get("reinjury", 0)) if item.get("reinjury", 0) else "",
            "伤病类：运动/战斗类检定最终值受伤病倍率影响。", category="injury"))
    if state.digestive_disorder:
        rows.append(_status_row("digestive_disorder", "消化不良", "×{}".format(state.digestive_disorder["layers"]),
            "伤病类：每层当前灵巧-1。", "dex", "injury"))
    if state.malnutrition:
        rows.append(_status_row("malnutrition", "营养不良", "×{}".format(state.malnutrition["layers"]),
            "伤病类：每层当前力量-1。", "str", "injury"))
    return rows


def effective_attribute(character, attribute):
    return clamp(current_attribute(character, attribute), 0, ATTRIBUTE_CAP)


def health_max(character):
    """Only formal CON contributes; temporary modifiers never alter HP."""
    con = int(clamp(character.formal_attributes.get("con", 0), 0, ATTRIBUTE_CAP))
    return (4200 + 490 * con - con * con) // 300


def ensure_health(character):
    # Old saves have no wound history: initialize once, never refill on load.
    if not hasattr(character, "health"):
        character.health = float(health_max(character))


def is_dead(character):
    ensure_health(character)
    return character.health <= 0


def change_health(character, amount):
    """Signed event effect. Death is terminal; loading/rollback is not healing."""
    ensure_health(character)
    amount = float(amount)
    if not math.isfinite(amount):
        raise ValueError("Health change must be finite")
    before = character.health
    if before > 0:
        character.health = max(0.0, min(float(health_max(character)), before + amount))
        if character.health <= 0 and not getattr(character, "emergency_rescue_used", False):
            character.emergency_rescue_used = True
            character.emergency_rescue_pending = True
            character.health = health_max(character) * .30
    return character.health - before


def damage_health(character, amount):
    if amount < 0:
        raise ValueError("Damage must be nonnegative")
    return -change_health(character, -amount)


def heal_health(character, amount):
    if amount < 0:
        raise ValueError("Healing must be nonnegative")
    return change_health(character, amount)


def health_tooltip(character):
    ensure_health(character)
    return "生命值：{:g} / {:g}\n上限按正式体质曲线计算；夜间小休恢复上限的2.5%。\n首次归零触发急救，之后归零死亡。".format(character.health, health_max(character))


def sync_energy_cap(state,before_max):
    maximum=energy_max(state)
    state.energy=min(maximum,state.energy+max(0,maximum-before_max))
    return maximum


def energy_max(character):
    con_expectation = sum(die.expectation() for die in character.dice_pool if die.attribute == "con")
    cap = int(math.floor(1.5 * con_expectation))
    if getattr(character, "good_routine", False):
        cap += 1
    cap += int(getattr(character, "next_day_energy_cap_bonus", 0))
    cap -= int(getattr(character, "fatigue_layers", 0))
    return max(0, cap)


def mood_state(character):
    if character.disease_state == DISEASE_NONE:
        return MOOD_STABLE
    stage = max(1, min(3, getattr(character, 'disease_stage', 1)))
    states = (MOOD_HIGH, MOOD_MANIA_II, MOOD_MANIA_III) if character.disease_state == DISEASE_MANIA else (MOOD_LOW, MOOD_DEPRESSION_II, MOOD_DEPRESSION_III)
    return states[stage-1]


def mood_label(state):
    return MOOD_LABELS.get(state, str(state))


def disease_label(state):
    return DISEASE_LABELS.get(state, str(state))


def enchantment_label(enchantment):
    return ENCHANTMENT_LABELS.get(enchantment, str(enchantment))


def format_die_faces(faces):
    return "/".join(str(face) for face in faces)


def attribute_summary(character, attribute):
    """Return one UI-ready attribute row without embedding formulas in screens."""
    bonus = sum(int(item.get("value", 0)) if isinstance(item, dict) else int(item) for item in character.attribute_bonuses.get(attribute, []))
    return {
        "id": attribute,
        "label": ATTRIBUTE_LABELS.get(attribute, attribute),
        "formal": int(character.formal_attributes.get(attribute, 0)),
        "value": int(character.attribute_values.get(attribute, 0)),
        "bonus": bonus,
        "status_modifier": sleep_attribute_modifier(character, attribute),
        "current": current_attribute(character, attribute),
        "effective": effective_attribute(character, attribute),
    }


def _status_row(status_id, label, value_text, tooltip, attribute=None, category=None):
    return {
        "id": status_id,
        "label": label,
        "value_text": value_text,
        "tooltip": tooltip,
        "attribute": attribute,
        "category": category,
    }



def second_stage_status_summary(character):
    """Return second-stage growth/degradation rows for status panels."""
    ensure_second_stage_state(character)
    rows = []
    for attribute in ATTRIBUTES:
        label = ATTRIBUTE_LABELS.get(attribute, attribute)
        dice_progress = int(character.dice_growth_progress.get(attribute, 0))
        if dice_progress:
            rows.append(_status_row(
                "dice_growth_{}".format(attribute),
                "{}骰子成长进度".format(label),
                "{}/18".format(dice_progress),
                "骰子成长进度：累计 18 点后，在小休结算为 1 次骰子成长奖励。",
                attribute,
            ))
        reward_pending = int(character.growth_reward_pending.get(attribute, 0))
        if reward_pending:
            rows.append(_status_row(
                "growth_reward_pending_{}".format(attribute),
                "{}骰子成长奖励".format(label),
                "x{}".format(reward_pending),
                "待选择的骰子成长奖励；后续会进入成长奖励抽卡流程。",
                attribute,
            ))
        degradation = int(character.degradation_progress.get(attribute, 0))
        if degradation:
            rows.append(_status_row(
                "degradation_{}".format(attribute),
                "{}退化进度".format(label),
                "{}/6".format(degradation),
                "退化进度：累计 6 点后产生 1 次降级惩罚。",
                attribute,
            ))
        penalty_pending = int(character.degradation_penalty_pending.get(attribute, 0))
        if penalty_pending:
            rows.append(_status_row(
                "degradation_penalty_pending_{}".format(attribute),
                "{}降级惩罚".format(label),
                "x{}".format(penalty_pending),
                "待选择的骰子降级惩罚；后续会进入惩罚抽卡流程。",
                attribute,
            ))
    return rows


def status_summary(character):
    """Return compact status rows shown in the test HUD and character panel."""
    rows = sleep_status_summary(character)
    hp_ratio = character.health/health_max(character)
    if 0<hp_ratio<.30:
        extreme = hp_ratio<.10
        rows.append(_status_row('extreme_low_health' if extreme else 'low_health', '生命值极低' if extreme else '生命值低', '',
            '心境恶化修正+{}%；与同类修正加算，按事件起点决定同向放大、反向减弱。'.format(25 if extreme else 15), category='physiological'))
    rows.extend(vnext_status_summary(character))
    for attribute in ATTRIBUTES:
        label = ATTRIBUTE_LABELS.get(attribute, attribute)
        value = int(character.attribute_values.get(attribute, 0))
        if value:
            step = 1 if value > 0 else -1
            for layer in range(abs(value)):
                rows.append(_status_row(
                    "attr_value_{}_{}".format(attribute, layer + 1),
                    "{}加值{}".format(label, layer + 1),
                    "{:+d}".format(step),
                    "属性加值：中期属性变化，每层在状态栏中单独显示，大休结算时也会逐层转化。",
                    attribute,
                ))
        for item in character.attribute_bonuses.get(attribute, []):
            amount = int(item.get("value", 0)) if isinstance(item, dict) else int(item)
            source = item.get("source", "unknown") if isinstance(item, dict) else "unknown"
            if amount:
                rows.append(_status_row(
                    "attr_bonus_{}_{}".format(attribute, source),
                    "{}加成".format(label),
                    "{:+d}".format(amount),
                    "属性加成：临时或来源限定的属性层，会参与当前属性与有效属性计算。来源：{}。".format(source),
                    attribute,
                ))
    for attribute in ('con','str','dex'):
        progress=character.training_compensation[attribute]
        pending=character.training_compensation_pending[attribute]
        if progress or pending:
            rows.append(_status_row('training_compensation_'+attribute,ATTRIBUTE_LABELS[attribute]+'训练补偿',
                                    '{}/4，次晨待发{}'.format(progress,pending),'成功但未获主属性加成时累计；每4次次晨发一层。',attribute,'schedule'))
    if character.reading_fatigue:
        rows.append(_status_row('reading_fatigue','阅读疲劳',str(character.reading_fatigue),'每层使本次阅读基础Mood额外−5；每日小休清除。',category='schedule'))
    if home_environment_layers(character):
        rows.append(_status_row('home_environment','居家环境',str(home_environment_layers(character)),'每层使家中正向Mood加成增加5个百分点；独立7天。',category='schedule'))
    rows.extend(second_stage_status_summary(character))
    return rows
def character_summary(character):
    """Collect the current character status for Ren'Py panels and debug screens."""
    state = mood_state(character)
    disease = getattr(character, "disease_state", DISEASE_NONE)
    return {
        "mood": {
            "value": float(getattr(character, "mood", 0)),
            "state": state,
            "label": mood_label(state),
        },
        "disease": {
            "state": disease,
            "label": disease_label(disease),
            "turns": int(getattr(character, "disease_turns", 0)),
            "man": character.man,
            "stage": character.disease_stage,
            "days": character.disease_days,
            "wait_days": character.recovery_days_remaining,
            "wait_rounds": character.recovery_rounds_remaining,
            "dep": character.dep,
        },
        "energy": {
            "current": int(getattr(character, "energy", 0)),
            "maximum": energy_max(character),
        },
        "attributes": {attribute: attribute_summary(character, attribute) for attribute in ATTRIBUTES},
        "statuses": status_summary(character),
    }


def dice_summary(die):
    """Return one die row for UI lists without exposing object internals."""
    return {
        "id": die.id,
        "attribute": die.attribute,
        "label": ATTRIBUTE_LABELS.get(die.attribute, die.attribute),
        "faces": list(die.faces),
        "faces_text": format_die_faces(die.faces),
        "minimum": die.minimum(),
        "maximum": die.maximum(),
        "expectation": die.expectation(),
        "expectation_text": "{:.1f}".format(die.expectation()),
        "enchantment": die.enchantment,
        "enchantment_label": enchantment_label(die.enchantment),
        "temporary": bool(getattr(die, "temporary", False)),
        "sealed": die.is_sealed(),
    }


def dice_pool_summary(character):
    return [dice_summary(die) for die in character.dice_pool]


def mood_tooltip(character):
    summary = character_summary(character)
    mood = summary["mood"]
    disease = summary["disease"]
    return "Mood：{value}（{label}）；病程：{disease}".format(
        value=round(mood["value"]),
        label=mood["label"],
        disease=disease["label"],
    )


def energy_tooltip(character):
    energy = character_summary(character)["energy"]
    return "精力：{current} / {maximum}".format(**energy)


def test_strength_training_requirement(character):
    """Target for the test strength schedule, based on formal STR."""
    return test_training_requirement(character, "str")


def training_requirement_from_attribute_value(attribute_value):
    a=clamp(attribute_value,0,100)
    return a/10.0+11.25-210.0/(a+20)


def test_training_requirement(character, attribute):
    a=clamp(character.formal_attributes.get(attribute,0),0,100)
    return a/10.0+10-137.5/(a+15) if attribute=='con' else training_requirement_from_attribute_value(a)


def test_training_schedule_attribute(schedule_id):
    return TEST_TRAINING_SCHEDULE_ATTRIBUTES.get(schedule_id)


def training_fatigue_layers(character, schedule_id):
    ensure_second_stage_state(character)
    return int(character.training_load)


def training_load_dice(layers):
    """Dice added to the training target at the start of this session."""
    layers = max(0, int(layers))
    return TRAINING_LOAD_DICE[:min(layers, len(TRAINING_LOAD_DICE))] + (20,) * max(
        0, layers - len(TRAINING_LOAD_DICE))


def roll_training_fatigue_requirement_penalty(layers, rng=None):
    """After load six, every further layer adds one more d20."""
    rng = _rng(rng)
    return sum(rng.randint(1, sides) for sides in training_load_dice(layers))


def training_fatigue_requirement_penalty(character, schedule_id, rng=None):
    return roll_training_fatigue_requirement_penalty(training_fatigue_layers(character, schedule_id), rng)


def training_fatigue_big_failure_slack(character, schedule_id):
    return 0


def test_training_requirement_for_schedule(character, schedule_id, rng=None):
    ensure_second_stage_state(character)
    attribute = test_training_schedule_attribute(schedule_id)
    if attribute is None:
        raise ValueError("Unknown test training schedule: {!r}".format(schedule_id))
    slot = character.current_time_slot
    if slot in TIME_SLOTS:
        if character.training_target_day != character.day:
            character.training_target_cache.clear()
            character.training_target_day = character.day
        key = (slot, schedule_id)
        if key in character.training_target_cache:
            return character.training_target_cache[key]
    requirement = test_training_requirement(character, attribute) + training_fatigue_requirement_penalty(
        character, schedule_id, rng)
    if slot in TIME_SLOTS:
        character.training_target_cache[key] = requirement
    return requirement


def training_schedule_legal(state, schedule_id, location, slot=None):
    ensure_second_stage_state(state)
    if schedule_id not in TEST_TRAINING_SCHEDULE_ATTRIBUTES:
        return False, "unknown_training"
    slot = slot or state.current_time_slot
    if location == "gym":
        return (False, "gym_closed") if slot in TIME_SLOTS[6:] else (True, None)
    if location == "park":
        if schedule_id != "test_jogging":
            return False, "training_not_available_in_park"
        if state.current_weather in (WEATHER_STORM, WEATHER_BLIZZARD):
            return False, "severe_weather_blocks_outdoors"
        return True, None
    if location == "home":
        equipment = {"test_jogging": "treadmill", "test_strength_training": "dumbbell_level",
                     "test_dex_training": "balance_level"}[schedule_id]
        return (True, None) if state.home_equipment.get(equipment) else (False, "equipment_required")
    return False, "training_location_required"


def add_training_fatigue(character, schedule_id, amount=1):
    ensure_second_stage_state(character)
    if schedule_id not in TEST_TRAINING_SCHEDULE_ATTRIBUTES:
        return 0
    character.training_load = max(0, int(character.training_load) + int(amount))
    return character.training_load




def clear_training_fatigue_on_sleep(character):
    """Nightly small rest clears the shared load."""
    ensure_second_stage_state(character)
    if not character.training_load:
        return []
    character.training_load = 0
    return ["training_load_cleared"]


def test_strength_training_progress_delta(rank):
    return test_training_progress_delta(rank)


def test_training_progress_delta(rank):
    return {RESULT_BIG_FAILURE:0,RESULT_FAILURE:3,RESULT_SUCCESS:6,RESULT_HARD_SUCCESS:12,RESULT_BIG_SUCCESS:0}.get(rank,0)


def training_bonus_band(value):
    return int(clamp(math.ceil(value/5.0),1,20))


def normalize_strength_training_str(str_value):
    return clamp(str_value,0,100)


def strength_training_bonus_slot_count(str_value):
    band=training_bonus_band(str_value)
    return 3 if band<=6 else 2 if band<=12 else 1


def _strength_training_result_level(result_level):
    if hasattr(result_level, "rank"):
        return getattr(result_level, "rank")
    if hasattr(result_level, "result_level"):
        return getattr(result_level, "result_level")
    return result_level


def _bonus_probability(value):
    return float(clamp(float(value), 0.0, 1.0))


def build_strength_training_bonus_rolls(str_value,result_level):
    band=training_bonus_band(str_value)
    rank=_strength_training_result_level(result_level)
    if rank in (RESULT_BIG_FAILURE,RESULT_FAILURE): return []
    if rank in (RESULT_HARD_SUCCESS,RESULT_BIG_SUCCESS,'critical_success'):
        return [1.0]*strength_training_bonus_slot_count(str_value)
    total=STRENGTH_TRAINING_STR_BONUS_TOTAL_CHANCE[band]
    chances=[1,(total-1)/2,(total-1)/2] if band<=6 else [1,total-1] if band<=12 else [total]
    return [p for p in chances if p>0]


def calculate_strength_training_bonus_plan(str_value, result_level):
    """Return debug-friendly data for the strength-training STR bonus rule."""
    str_value = normalize_strength_training_str(str_value)
    return {
        "str_value": str_value,
        "result_level": _strength_training_result_level(result_level),
        "total_chance": STRENGTH_TRAINING_STR_BONUS_TOTAL_CHANCE[training_bonus_band(str_value)],
        "roll_plan": build_strength_training_bonus_rolls(str_value, result_level),
        "max_layers": strength_training_bonus_slot_count(str_value),
    }


def strength_training_existing_bonus_decay(character):
    """Existing STR bonus layers reduce strength-training bonus chances multiplicatively."""
    return (2.0 / 3.0) ** _count_attribute_bonuses(character, "str")


def apply_strength_training_str_bonus(character, check_result, rng=None):
    return apply_specialized_training_bonus(character, "str", check_result, rng)


def apply_specialized_training_bonus(character, attribute, check_result, rng=None):
    """Resolve mirrored STR/DEX opportunities with live layer decay."""
    result_level = _strength_training_result_level(check_result)
    location = getattr(getattr(check_result, "spec", None), "location", None)
    value = normalize_strength_training_str(current_attribute(character, attribute))
    plan = calculate_strength_training_bonus_plan(value, result_level)
    plan["base_roll_plan"] = list(plan["roll_plan"])
    plan["existing_bonus_layers"] = _count_attribute_bonuses(character, attribute)
    plan["decay_multiplier"] = (2.0 / 3.0) ** plan["existing_bonus_layers"] if result_level == RESULT_SUCCESS else 1.0
    rolls = []
    success_count = 0
    adjusted_plan = []
    for chance in plan["base_roll_plan"]:
        if result_level == RESULT_SUCCESS:
            decay = (2.0 / 3.0) ** _count_attribute_bonuses(character, attribute)
            chance = _bonus_probability(chance * decay)
        adjusted_plan.append(round(chance, 4))
        success = roll_probability(chance, rng)
        rolls.append({"chance": round(chance, 4), "success": success})
        if success:
            success_count += 1
            other = "dex" if attribute == "str" else "str"
            mutation = _rng(rng).random()
            granted = attribute if mutation < .95 else "con" if mutation < .975 else other
            source = "test_strength_training" if attribute == "str" else "test_dex_training"
            for _ in range(training_unit_copies(location, rng, character, attribute)):
                _grant_attribute_bonus_with_source(character, granted, source)
            rolls[-1]["granted"] = granted
    plan["roll_plan"] = adjusted_plan
    plan["rolls"] = rolls
    plan["success_count"] = int(success_count)
    return plan


def exercise_existing_bonus_decay(character):
    """Jogging bonus chances are reduced by CON/DEX/STR bonus layers at 1/6 each."""
    layers = sum(_count_attribute_bonuses(character, attr) for attr in JOGGING_BONUS_ATTRIBUTES)
    return (5.0 / 6.0) ** layers


def _grant_attribute_bonus_with_source(character, attribute, source):
    before = len(character.attribute_bonuses[attribute])
    add_attribute_bonus(character, attribute, 1)
    if len(character.attribute_bonuses[attribute]) > before:
        character.attribute_bonuses[attribute][-1]["source"] = source
        return True
    return False


def _jogging_bonus_attributes_for_opportunity(rng=None):
    rng = _rng(rng)
    granted = []
    if roll_probability(0.60, rng):
        granted.append("con")
    if roll_probability(0.20, rng):
        granted.append("dex")
    if roll_probability(0.20, rng):
        granted.append("str")
    if not granted:
        granted.append(_weighted_choice(JOGGING_BONUS_WEIGHTS, rng))
    return granted


def apply_exercise_jogging_bonus(character, check_result, rng=None):
    """Apply the jogging multi-attribute bonus rule after a successful check."""
    rng = _rng(rng)
    result_level = _strength_training_result_level(check_result)
    location = getattr(getattr(check_result, "spec", None), "location", None)
    con_value = normalize_strength_training_str(current_attribute(character, "con"))
    plan = calculate_strength_training_bonus_plan(con_value, result_level)
    plan["base_roll_plan"] = list(plan["roll_plan"])
    plan["affected_bonus_layers"] = sum(_count_attribute_bonuses(character, attr) for attr in JOGGING_BONUS_ATTRIBUTES)
    rolls = []
    success_count = 0
    adjusted_plan = []
    granted_attributes = []
    for chance in plan["base_roll_plan"]:
        if result_level == RESULT_SUCCESS:
            chance = _bonus_probability(chance * exercise_existing_bonus_decay(character))
        adjusted_plan.append(round(chance, 4))
        success = roll_probability(chance, rng)
        grant = []
        if success:
            success_count += 1
            grant = _jogging_bonus_attributes_for_opportunity(rng)
            for attribute in grant:
                for _ in range(training_unit_copies(location, rng, character, "con")):
                    if _grant_attribute_bonus_with_source(character, attribute, "test_jogging"):
                        granted_attributes.append(attribute)
        rolls.append({"chance": round(chance, 4), "success": success, "granted": list(grant)})
    plan["roll_plan"] = adjusted_plan
    plan["rolls"] = rolls
    plan["success_count"] = int(success_count)
    plan["granted_attributes"] = granted_attributes
    return plan


def apply_test_strength_training_result(character, result, rng=None):
    """Apply strength-training STR growth and accumulate test reward progress."""
    return apply_test_training_result(character, "str", result, rng)


def apply_test_training_result(character,attribute,result,rng=None):
    if result is None or not result.available: return dict(progress_delta=0,bonus=None)
    before=len(character.attribute_bonuses[attribute])
    bonus=apply_specialized_training_bonus(character,attribute,result,rng) if result.success else None
    delta=test_training_progress_delta(result.rank)
    location=getattr(getattr(result,'spec',None),'location',None)
    for _ in range(delta):
        add_dice_growth_progress(character,attribute,training_unit_copies(location,rng,character,attribute))
    if result.rank==RESULT_BIG_SUCCESS:
        add_growth_reward_pending(character,attribute,training_unit_copies(location,rng,character,attribute))
    record_training_compensation(character,attribute,result.success,len(character.attribute_bonuses[attribute])-before)
    return dict(progress_delta=delta,bonus=bonus)


def apply_test_training_schedule_result(character, schedule_id, result, rng=None):
    """Apply one completed test training schedule, including its fatigue stack."""
    attribute = test_training_schedule_attribute(schedule_id)
    if attribute is None:
        raise ValueError("Unknown test training schedule: {!r}".format(schedule_id))
    load = training_fatigue_layers(character, schedule_id)
    applied = apply_test_training_result(character, attribute, result, rng)
    if result is not None and getattr(result, "available", False):
        applied["injury_events"] = resolve_training_injury(character, result.rank, load, rng)
        applied["fatigue_layers"] = add_training_fatigue(character, schedule_id, 1)
    else:
        applied["fatigue_layers"] = training_fatigue_layers(character, schedule_id)
    return applied


def apply_test_exercise_schedule_result(character, schedule_id, result, rng=None):
    """Apply one completed test exercise schedule, including fatigue."""
    if schedule_id != "test_jogging":
        raise ValueError("Unknown test exercise schedule: {!r}".format(schedule_id))
    if result is None or not getattr(result, "available", False):
        bonus = None
    else:
        before=len(character.attribute_bonuses["con"])
        load = training_fatigue_layers(character, schedule_id)
        bonus = apply_exercise_jogging_bonus(character, result, rng) if getattr(result, "success", False) else None
        delta = test_training_progress_delta(result.rank)
        for _ in range(delta):
            attr = _weighted_choice(JOGGING_BONUS_WEIGHTS, rng)
            add_dice_growth_progress(character, attr, training_unit_copies(getattr(getattr(result, "spec", None), "location", None), rng, character, "con"))
        if result.rank == RESULT_BIG_SUCCESS:
            add_growth_reward_pending(character, _weighted_choice(JOGGING_BONUS_WEIGHTS, rng),
                                      training_unit_copies(getattr(getattr(result, "spec", None), "location", None), rng, character, "con"))
        injury_events = resolve_training_injury(character, result.rank, load, rng)
        add_training_fatigue(character, schedule_id, 1)
        record_training_compensation(character,'con',result.success,len(character.attribute_bonuses['con'])-before)
    return {"bonus": bonus, "injury_events": injury_events if result is not None and getattr(result, "available", False) else [],
            "fatigue_layers": training_fatigue_layers(character, schedule_id)}


def record_training_compensation(state,attribute,success,actual_main_layers):
    if not success or actual_main_layers>0: return
    progress=state.training_compensation[attribute]+1
    state.training_compensation[attribute]=progress%4
    state.training_compensation_pending[attribute]+=progress//4


def grant_morning_training_compensation(state):
    events=[]
    for attr,count in state.training_compensation_pending.items():
        if count:
            add_attribute_bonus(state,attr,count)
            state.training_compensation_pending[attr]=0
            events.append('training_compensation:{}:{}'.format(attr,count))
    return events


def resolve_test_day_rest(character,rng=None,location=None,outdoors=False):
    weather=weather_check_effects(character,CheckSpec('con',0,location=location,outdoors=outdoors,rest=True))
    if not weather['available']:
        return dict(available=False,reason=weather['reason'],events=[])
    dice=usable_dice(character,'con')
    if not dice: return dict(available=False,reason='no_usable_con_die',events=[])
    die=_rng(rng).choice(dice)
    roll=roll_die(die,rng)
    if character.current_weather in (WEATHER_LIGHT_RAIN,WEATHER_HEAVY_RAIN,WEATHER_STORM):
        value=roll_single_face(die,rng)
        roll['rolls'].append(value)
        roll['value']=max(roll['value'],value)
        roll['mode']='bonus'
    before=character.energy
    cap=energy_max(character)
    bonus=cap//6
    factor={MOOD_HIGH:.85,MOOD_MANIA_II:.75,MOOD_MANIA_III:.5}.get(mood_state(character),1)
    amount=math.floor((roll['value']+bonus)*factor)
    character.energy=min(cap,before+amount)
    events=['day_rest','energy_restored:{}'.format(character.energy-before)]
    if reduce_drowsiness(character,1): events.append('distraction_reduced:1')
    return dict(available=True,attribute='con',die_id=die.id,roll=roll,rolled_value=roll['value'],
                cap_bonus=bonus,restored=character.energy-before,energy_before=before,energy_after=character.energy,
                location=location,outdoors=outdoors,mood_delta_base=rest_environment_mood(character,location,outdoors),events=events)


def rest_environment_mood(state,location=None,outdoors=False,night=False):
    if not night and location is None:
        return 0
    spec=CheckSpec('con',0,location=location,outdoors=outdoors,rest=True,action_type=ACTION_SLEEP if night else ACTION_INSTANT)
    delta=weather_check_effects(state,spec)['mood_delta_base']
    return delta*space_mood_multiplier(location,state=state) if delta>0 else delta


def resolve_test_sleep(character, rng=None, bonus_die_ids=None):
    """Test UI and ordinary sleep share one settlement entry point."""
    if character.current_time_slot is None:
        start_turn(character, "sleep_decision")
    return begin_sleep(character, rng, bonus_die_ids=bonus_die_ids)


def _reset_disease_values(character):
    character.disease_state=DISEASE_NONE
    character.disease_stage=0
    character.man=character.dep=0.0
    character.disease_days=character.disease_turns=0
    character.recovery_days_remaining=character.recovery_rounds_remaining=0
    character.recovery_check_snapshots.clear()


def test_console_adjust_mood(character,delta):
    character.mood=float(clamp(character.mood+delta,-100,100))
    update_man_dep_after_mood_delta(character,0)
    return character.mood


def test_console_set_mood_state(character,state):
    state={'high':MOOD_HIGH,'low':MOOD_LOW,'mania':MOOD_MANIA_II,'depression':MOOD_DEPRESSION_II}.get(state,state)
    if state not in MOOD_LABELS: raise ValueError('Unknown mood state: '+state)
    _reset_disease_values(character)
    if state==MOOD_STABLE:
        character.mood=0.0
    else:
        character.disease_state=DISEASE_MANIA if state.startswith('mania') else DISEASE_DEPRESSION
        values=(MOOD_HIGH,MOOD_MANIA_II,MOOD_MANIA_III) if character.disease_state==DISEASE_MANIA else (MOOD_LOW,MOOD_DEPRESSION_II,MOOD_DEPRESSION_III)
        character.disease_stage=values.index(state)+1
        character.mood=80.0 if character.disease_state==DISEASE_MANIA else -80.0
        character.disease_mood_baseline=character.mood
        character.recovery_days_remaining,character.recovery_rounds_remaining=7,50
    return character.mood


def test_console_adjust_formal_attribute(character, attribute, delta):
    ensure_second_stage_state(character)
    before_max = health_max(character)
    before = int(character.formal_attributes.get(attribute, 0))
    accepted = min(int(delta), attribute_gain_capacity(character, attribute)) if delta > 0 else int(delta)
    character.formal_attributes[attribute] = int(clamp(before + accepted, 0, ATTRIBUTE_CAP))
    if attribute == "con":
        change_health(character, health_max(character) - before_max)
    return character.formal_attributes[attribute]


def test_console_adjust_attribute_value(character, attribute, delta):
    ensure_second_stage_state(character)
    character.attribute_values[attribute] = int(character.attribute_values.get(attribute, 0)) + int(delta)
    return character.attribute_values[attribute]


def _console_bonus_entry(character, attribute):
    ensure_second_stage_state(character)
    for item in character.attribute_bonuses[attribute]:
        if isinstance(item, dict) and item.get("source") == "console":
            return item
    item = RevertableDict(value=0, source="console")
    character.attribute_bonuses[attribute].append(item)
    return item


def test_console_adjust_attribute_bonus(character, attribute, delta):
    ensure_second_stage_state(character)
    item = _console_bonus_entry(character, attribute)
    item["value"] = int(item.get("value", 0)) + int(delta)
    if item["value"] == 0:
        character.attribute_bonuses[attribute] = RevertableList(
            bonus for bonus in character.attribute_bonuses[attribute]
            if not (isinstance(bonus, dict) and bonus.get("source") == "console")
        )
    return item["value"]


def mood_check_profile(state):
    profile = dict(attribute_factor=.5, dice_multiplier=1.0, requirement_factor=1.0,
                   max_dice_delta=0, third_die_discount=0, min_dice=1, mania_stage=0)
    depression = {MOOD_LOW: (.55,.85), MOOD_DEPRESSION_II: (.6,.75), MOOD_DEPRESSION_III: (.65,.5)}
    if state in depression:
        profile['attribute_factor'], profile['dice_multiplier'] = depression[state]
        profile['max_dice_delta'] = -1 if state == MOOD_DEPRESSION_III else 0
    mania = {MOOD_HIGH: 1, MOOD_MANIA_II: 2, MOOD_MANIA_III: 3}
    if state in mania:
        stage = mania[state]
        profile.update(requirement_factor=(1.15,1.25,1.5)[stage-1], third_die_discount=1,
                       min_dice=2 if stage >= 2 else 1, mania_stage=stage)
    return profile


def adjusted_requirement(base_requirement, profile):
    return base_requirement * profile['requirement_factor']


def attribute_modifier(character, attribute, profile):
    return effective_attribute(character, attribute) / 5.0 * profile['attribute_factor']


def max_dice_for_check(spec, profile):
    return max(1, int(spec.max_dice) + int(profile["max_dice_delta"]))


def usable_dice(character, attribute):
    return [die for die in character.dice_for(attribute) if not die.is_sealed()]


def usable_dice_for_attributes(character, attributes):
    allowed = set(attributes or ATTRIBUTES)
    return [die for die in character.dice_pool if die.attribute in allowed and not die.is_sealed()]


def shackled_dice(dice):
    return [die for die in dice if die.enchantment == ENCHANT_SHACKLE]


def absorb_shackled_dice(dice, max_count, rng=None):
    rng = _rng(rng)
    shackled = shackled_dice(dice)
    if len(shackled) <= max_count:
        return list(shackled)
    return rng.sample(shackled, max_count)


def selected_dice(character, spec, max_count, rng=None):
    allowed_attributes = tuple(getattr(spec, "allowed_dice_attributes", (spec.attribute,)))
    legal = usable_dice_for_attributes(character, allowed_attributes)
    if not legal:
        return []
    forced = absorb_shackled_dice(legal, max_count, rng)
    selected = list(forced)
    forced_ids = set(die.id for die in forced)
    for dice_id in spec.dice_ids:
        if len(selected) >= max_count:
            break
        die = character.find_die(dice_id)
        if die and die.attribute in allowed_attributes and not die.is_sealed() and die.id not in forced_ids:
            selected.append(die)
            forced_ids.add(die.id)
    if not selected and legal:
        selected.append(legal[0])
    return selected


def missing_required_dice_attribute(dice, required_attributes):
    selected_attributes = set(die.attribute for die in dice)
    for attribute in required_attributes or ():
        if attribute not in selected_attributes:
            return attribute
    return None


def base_energy_cost(dice_count, action_type, third_die_discount=0):
    if dice_count <= 0:
        return 0
    if action_type == ACTION_INSTANT:
        costs = {1: 0, 2: 1, 3: 3}
    else:
        costs = {1: 1, 2: 2, 3: 4}
    cost = costs.get(dice_count, costs[3] + (dice_count - 3) * 2)
    if dice_count >= 3:
        cost -= int(third_die_discount)
    return max(0, cost)


def enchantment_energy_cost(dice):
    cost = 0
    for die in dice:
        if die.enchantment == ENCHANT_LIGHT:
            cost -= 1
        elif die.enchantment == ENCHANT_HEAVY:
            cost += 1
    return cost


def total_energy_cost(dice, spec, profile):
    # Waking is entirely free, including additional dice and heavy enchantments.
    if spec.action_type == ACTION_WAKE:
        return 0
    cost = base_energy_cost(len(dice), spec.action_type, profile["third_die_discount"])
    cost += enchantment_energy_cost(dice)
    if spec.is_late_night and spec.action_type in (ACTION_SCHEDULE, ACTION_FORCED_SCHEDULE) and cost > 0:
        cost += 1
    return max(0, cost)


def roll_single_face(die, rng=None):
    rng = _rng(rng)
    faces = list(die.faces)
    if hasattr(rng, "choice"):
        return rng.choice(faces)
    return faces[min(len(faces) - 1, int(rng.random() * len(faces)))]


def die_roll_mode(die, force_mode=None):
    if force_mode == "normal":
        return "normal"
    bonus = die.enchantment == ENCHANT_SWIFT
    penalty = die.enchantment == ENCHANT_SLUGGISH
    if force_mode == "bonus":
        bonus = True
    elif force_mode == "penalty":
        penalty = True
    if bonus and penalty:
        bonus = False
        penalty = False
    return "bonus" if bonus else "penalty" if penalty else "normal"


def roll_die(die, rng=None, force_mode=None):
    rng = _rng(rng)
    mode = die_roll_mode(die, force_mode)
    # The result owns this throw's faces, including duplicates and slot order.
    # Later upgrades must not rewrite a saved or still-animating throw.
    faces = tuple(die.faces)
    if mode != "normal":
        rolls = [roll_single_face(die, rng), roll_single_face(die, rng)]
        value = max(rolls) if mode == "bonus" else min(rolls)
        return {"die_id": die.id, "attribute": die.attribute, "faces": faces, "rolls": rolls, "value": value, "mode": mode, "enchantment": die.enchantment}
    value = roll_single_face(die, rng)
    return {"die_id": die.id, "attribute": die.attribute, "faces": faces, "rolls": [value], "value": value, "mode": "normal", "enchantment": die.enchantment}




def dice_min_total(dice):
    return sum(die.minimum() for die in dice)


def dice_max_total(dice):
    return sum(die.maximum() for die in dice)


def check_thresholds(character, spec, dice, weather=None):
    profile = mood_check_profile(mood_state(character))
    fixed = attribute_modifier(character, spec.attribute, profile) + spec.extra_modifier
    factor = check_final_multiplier(character, spec, len(dice), weather)
    multiplier = profile['dice_multiplier'] * factor
    base = spec.base_threshold
    if base is None:
        base = profile['requirement_factor'] * (spec.requirement-fixed) / multiplier
    raw = base * spec.threshold_multiplier
    limits = dict(raw=raw, normal=math.floor(raw), hard=math.floor(2*raw),
                  big=math.floor(raw/5), impossible=math.floor(raw/2), fixed=fixed,
                  multiplier=multiplier, final_multiplier=factor)
    if profile['mania_stage'] >= 2:
        limits['mania'] = math.floor(raw/(4 if profile['mania_stage']==2 else 3))
    return limits


def check_score_weights(spec, dice):
    return [2 if spec.training and d.attribute=='con' else 1 for d in dice]


def mania_retry_limit(result):
    if not result.available or result.rank not in (RESULT_FAILURE, RESULT_BIG_FAILURE):
        return 0
    stage = mood_check_profile(result.mood_state)['mania_stage']
    return 1 if stage == 1 else 2 if stage >= 2 else 0


def perform_mania_retry(character, result, rng=None, bonus_die_ids=()):
    """One optional paid attempt; action outputs are still settled only once."""
    index = getattr(result, 'retry_count', 0)
    limit = mania_retry_limit(result)
    if index >= limit:
        return None
    spec = copy(result.spec)
    spec.additional_check = True
    spec.base_threshold = result.raw_threshold
    spec.threshold_multiplier = 1.25 if limit == 1 else (1.35,1.50)[index]
    spec.energy_cost_override = int(math.ceil(result.energy_cost*.5))
    spec.bonus_die_ids = tuple(bonus_die_ids)
    attempt = perform_check(character, spec, rng)
    if not attempt.available:
        return attempt
    result.original_rank = getattr(result, 'original_rank', result.rank)
    result.retry_count = index+1
    if attempt.rank == RESULT_BIG_FAILURE:
        apply_big_failure_degradation(character, attempt)
    if attempt.success:
        result.rank = RESULT_FAILURE if result.rank == RESULT_BIG_FAILURE else RESULT_SUCCESS
        result.success = result.rank == RESULT_SUCCESS
    result.retry_attempts = getattr(result, 'retry_attempts', ()) + (attempt,)
    return attempt


def min_dice_for_check(spec, profile):
    return max(spec.min_dice, profile['min_dice'])


def result_rank(total, requirement, dice_total, dice, big_failure_slack=0, thresholds=None, weights=None):
    limits = thresholds or dict(normal=math.floor(requirement), hard=math.floor(2*requirement),
                                big=math.floor(requirement/5), impossible=math.floor(requirement/2))
    weights = weights or [1]*len(dice)
    maximum = sum(w*d.maximum() for w,d in zip(weights,dice))
    if total >= limits['hard']:
        return RESULT_BIG_SUCCESS if len(dice)>=2 and dice_total == dice_max_total(dice) else RESULT_HARD_SUCCESS
    if total >= limits['normal']:
        return RESULT_SUCCESS
    all_min = len(dice)>=2 and all(d.minimum()<d.maximum() for d in dice) and dice_total == dice_min_total(dice)
    if total < limits['big'] or maximum < limits['impossible'] or all_min or total < limits.get('mania',0):
        return RESULT_BIG_FAILURE
    return RESULT_FAILURE




def unavailable_result(spec, reason):
    return CheckResult(available=False, reason=reason, attribute=spec.attribute, requirement=spec.requirement, base_requirement=spec.requirement)


def forced_energy_failure(character, spec, dice, cost, state, profile):
    limits = check_thresholds(character, spec, dice)
    character.energy = 0
    result = CheckResult(
        available=True,
        reason="forced_energy_shortage",
        attribute=spec.attribute,
        requirement=limits['normal'],
        base_requirement=spec.requirement,
        mood_state=state,
        attribute_modifier=limits['fixed'],
        dice_multiplier=profile["dice_multiplier"],
        extra_modifier=spec.extra_modifier,
        total=0,
        rank=RESULT_FAILURE,
        success=False,
        energy_cost=cost,
        dice_ids=[die.id for die in dice],
        dice_count=len(dice),
    )
    result.spec = spec
    result.thresholds = limits
    result.raw_threshold = limits['raw']
    result.hard_requirement = limits['hard']
    result.score_weights = tuple(check_score_weights(spec, dice))
    result.final_multiplier = limits['final_multiplier']
    result.space_mood_factor = space_mood_multiplier(spec.location, spec.social, character)
    result.weather_mood_delta_base = int(weather_check_effects(character, spec)['mood_delta_base'])
    return result


def check_final_multiplier(character, spec, dice_count, weather=None):
    """Shared read-only total factor for selection preview and settlement."""
    weather = weather if weather is not None else weather_check_effects(character, spec)
    normal = float(weather["final_multiplier"]) - 1.0
    emotions = getattr(character, "emotions", {})
    participating = check_generates_emotion(spec)
    if participating and int(emotions.get(EMOTION_CALM, 0)):
        normal += .15
    if participating and int(emotions.get(EMOTION_ANXIETY, 0)):
        normal -= .15
    if participating and dice_count >= 2 and int(emotions.get(EMOTION_EXCITEMENT, 0)):
        normal += .25
    if participating and dice_count >= 2 and int(emotions.get(EMOTION_DISTRACTION, 0)):
        normal -= .25
    normal -= .05 * int(character.current_pain)
    if getattr(spec, "social", False):
        normal += (0, .15, .30, .45, .45, .45)[min(int(character.intoxication), 5)]
    return max(.50, 1.0 + normal) * (.85 if character.palpitations else 1.0) * injury_check_multiplier(character, spec) * alcohol_check_multiplier(character, spec)


def check_advantage_counts(character, spec, weather=None, dice=None):
    """Read-only sources shared by settlement and the probability preview."""
    weather = weather if weather is not None else weather_check_effects(character, spec)
    advantage = int(weather["advantage_count"])
    disadvantage = int(weather["disadvantage_count"])
    if check_generates_emotion(spec):
        emotions = getattr(character, "emotions", {})
        advantage += 1 if int(emotions.get(EMOTION_JOY, 0)) else 0
        disadvantage += 1 if int(emotions.get(EMOTION_SADNESS, 0)) else 0
    advantage += 1 if character.long_emotions.get("confidence") else 0
    disadvantage += 1 if character.long_emotions.get("doubt") else 0
    disadvantage += len(character.environment_diseases)
    disadvantage += 1 if character.current_pain > 0 else 0
    if dice is None:
        dice = [character.find_die(die_id) for die_id in spec.dice_ids]
    advantage += sum(die.enchantment == ENCHANT_SWIFT for die in dice if die is not None)
    disadvantage += sum(die.enchantment == ENCHANT_SLUGGISH for die in dice if die is not None)
    return advantage, disadvantage


def perform_check(character, spec, rng=None):
    ensure_second_stage_state(character)
    rng = _rng(rng)
    state = mood_state(character)
    profile = mood_check_profile(state)
    dice = selected_dice(character, spec, max_dice_for_check(spec, profile), rng)
    if not dice:
        return unavailable_result(spec, "no_usable_dice")
    if len(dice) < min_dice_for_check(spec, profile):
        return unavailable_result(spec, 'not_enough_dice')
    missing_attribute = missing_required_dice_attribute(dice, getattr(spec, "required_dice_attributes", ()))
    if missing_attribute:
        return unavailable_result(spec, "missing_required_die:{}".format(missing_attribute))
    weather = weather_check_effects(character, spec)
    if not weather["available"]:
        return unavailable_result(spec, weather.get("reason", "weather_blocked"))
    cost = total_energy_cost(dice, spec, profile)
    if spec.energy_cost_override is not None:
        cost = spec.energy_cost_override
    if cost > 0 and spec.energy_cost_override is None:
        cost = max(1, cost - time_habit_energy_discount(character, spec))
    if cost > character.energy and spec.forced:
        return forced_energy_failure(character, spec, dice, cost, state, profile)
    if cost > character.energy:
        return unavailable_result(spec, "energy_shortage")
    advantage_count, disadvantage_count = check_advantage_counts(character, spec, weather, dice)
    net_advantage = advantage_count - disadvantage_count
    if net_advantage > len(spec.bonus_die_ids):
        return unavailable_result(spec, "bonus_choice_required")
    rolls = [roll_die(die, rng, force_mode="normal") for die in dice]
    for index in range(abs(net_advantage)):
        if net_advantage > 0:
            chosen_id = spec.bonus_die_ids[index]
            die_index = next((i for i, die in enumerate(dice) if die.id == chosen_id), None)
            if die_index is None:
                raise ValueError("Bonus reroll die was not invested: {}".format(chosen_id))
        else:
            die_index = rng.randint(0, len(dice) - 1)
        rerolled = roll_single_face(dice[die_index], rng)
        previous = rolls[die_index]["value"]
        rolls[die_index]["value"] = max(previous, rerolled) if net_advantage > 0 else min(previous, rerolled)
        rolls[die_index]["rolls"].append(rerolled)
        rolls[die_index]["mode"] = "bonus" if net_advantage > 0 else "penalty"
    dice_total = sum(item["value"] for item in rolls)
    limits = check_thresholds(character, spec, dice, weather)
    weights = check_score_weights(spec, dice)
    score = sum(w*roll['value'] for w,roll in zip(weights,rolls))
    requirement = limits['normal']
    modifier = limits['fixed']
    extra = spec.extra_modifier
    total = score
    final_multiplier = limits['final_multiplier']
    participating = check_generates_emotion(spec)
    rank = result_rank(score, limits['raw'], dice_total, dice, thresholds=limits, weights=weights)
    character.energy = max(0, character.energy - cost)
    result = CheckResult(
        available=True,
        attribute=spec.attribute,
        requirement=requirement,
        base_requirement=spec.requirement,
        mood_state=state,
        attribute_modifier=modifier,
        dice_multiplier=profile["dice_multiplier"],
        extra_modifier=extra,
        dice_total=dice_total,
        total=total,
        rank=rank,
        success=rank in (RESULT_SUCCESS, RESULT_HARD_SUCCESS, RESULT_BIG_SUCCESS),
        energy_cost=cost,
        dice_ids=[die.id for die in dice],
        dice_results=rolls,
        dice_count=len(dice),
    )
    result.thresholds = limits
    result.raw_threshold = limits['raw']
    result.hard_requirement = limits['hard']
    result.score_weights = tuple(weights)
    result.advantage_count = advantage_count
    result.disadvantage_count = disadvantage_count
    result.final_multiplier = final_multiplier
    result.spec = spec
    result.space_mood_factor = space_mood_multiplier(spec.location,spec.social,character)
    result.weather_mood_delta_base = int(weather["mood_delta_base"])
    if participating:
        if emotion_layers(character, EMOTION_JOY):
            remove_emotion(character, EMOTION_JOY, 1)
        if emotion_layers(character, EMOTION_CALM):
            remove_emotion(character, EMOTION_CALM, 1)
        if emotion_layers(character, EMOTION_SADNESS) and result.success:
            remove_emotion(character, EMOTION_SADNESS)
        if emotion_layers(character, EMOTION_ANXIETY) and result.success:
            remove_emotion(character, EMOTION_ANXIETY)
        if len(dice) >= 2 and emotion_layers(character, EMOTION_EXCITEMENT):
            remove_emotion(character, EMOTION_EXCITEMENT, 1)
        if len(dice) >= 2 and emotion_layers(character, EMOTION_DISTRACTION) and result.success:
            remove_emotion(character, EMOTION_DISTRACTION, 1)
    return result


def pow_effective(character):
    return effective_attribute(character, "pow")


def pow_k(character):
    q = min(pow_effective(character), 95)
    return .76 + .0095*q - .00005*q*q


def mood_delta_ratio(current_mood, base_delta, k_pow):
    if not current_mood or not base_delta:
        return 1.0
    strength = min(abs(current_mood)/30.0, 1.0)
    return 1+(k_pow-1)*strength if current_mood*base_delta<0 else 1+(1/k_pow-1)*strength


def adjusted_mood_delta(character, base_delta):
    k = mood_worsening_modifier(character)
    direction = 1 if character.mood*base_delta>0 else -1 if character.mood*base_delta<0 else 0
    return base_delta * (1+direction*k) * mood_delta_ratio(character.mood, base_delta, pow_k(character))


def mood_worsening_modifier(character):
    ratio = character.health / health_max(character)
    health_modifier = .25 if 0<ratio<.10 else .15 if .10<=ratio<.30 else 0
    return getattr(character, 'mood_worsening_modifier', 0.0) + health_modifier


def disease_enter_base_probability(abs_mood):
    x = abs_mood
    if x < 60: return 0.0
    if x >= 100: return 1.0
    if x <= 90: return .007300831979014655 + .00003662617581364744*(x-60)**2
    return .04026439021129735 + .0021975705488188465*(x-90) + .009377599043005141*(x-90)**2


def disease_enter_probability(character):
    base = disease_enter_base_probability(abs(character.mood))
    return 1 - ((1 - base) ** (1 / pow_k(character)))


def stable_base_probability(directional_mood):
    r = directional_mood
    if abs(r) >= 60: return 0.0
    if r < 0: return .04026439021129735
    return .04026439021129735 - .0006049300877081073*r + .0000009256241750565941*r*r


def stable_probability(character, mood=None):
    mood = character.mood if mood is None else mood
    direction = 1 if character.disease_state == DISEASE_MANIA else -1
    base = stable_base_probability(direction*mood)
    return 1-(1-base)**pow_k(character)


def switch_base_probability(days):
    t = max(0,days)
    if t >= 21: return 1.0
    if t <= 14: return .00008518250387322203*t*t + .0004466984698895393*t
    v = t-14
    return .02294954933760507 + .002831808578339756*v + .019535261032939115*v*v


def switch_probability(character):
    base = switch_base_probability(character.disease_days)
    return 1-(1-base)**(1/pow_k(character))


def try_enter_disease(character, rng=None):
    return apply_disease_entry(character) if roll_enter_disease(character,rng) else None


def try_return_stable(character, rng=None):
    return apply_stable_return(character) if roll_stabilize(character,rng) else None


def try_switch_disease(character, rng=None):
    return apply_disease_switch(character) if roll_switch_disease(character,rng) else None


def settle_action_round(state,mood_delta_base=0,rng=None,exact_mood_delta=False,check=None,outdoors=False):
    if check is not None and not check.available:
        return RevertableDict(available=False,mood_delta=0,mood=state.mood,events=RevertableList())
    if check is not None and getattr(check,'action_settlement',None) is not None:
        return check.action_settlement
    events=[]
    spec=getattr(check,'spec',None) if check is not None and check.available else None
    if check is not None and check.available:
        mood_delta_base += CHECK_MOOD_DELTAS[check.rank] + getattr(check,'weather_mood_delta_base',0)
        apply_big_failure_degradation(state,check)
    if spec is not None:
        mood_delta_base += getattr(spec,'schedule_mood',0)
        if getattr(spec,'activity',None)=='television':
            mood_delta_base += {RESULT_BIG_FAILURE:0,RESULT_FAILURE:0,RESULT_SUCCESS:5,RESULT_HARD_SUCCESS:10,RESULT_BIG_SUCCESS:15}[check.rank]
    if spec is not None and mood_delta_base>0:
        mood_delta_base *= getattr(check,'space_mood_factor',space_mood_multiplier(spec.location,spec.social,state))
    before=state.mood
    if exact_mood_delta and check is None:
        state.mood=float(clamp(state.mood+mood_delta_base,-100,100))
        update_man_dep_after_mood_delta(state,mood_delta_base)
    else:
        apply_mood_delta(state,mood_delta_base)
    if spec is not None:
        if spec.sport and check.success: apply_exercise_mood_return(state,check.rank)
        events.extend(settle_check_emotions(state,spec,check,rng))
    if outdoors or spec is not None and spec.outdoors:
        events.extend(process_environment_exposure(state,rng))
    if spec is not None:
        events.extend(record_time_habit_action(state,spec.schedule_category))
        if spec.training:
            schedule_id=next(key for key,attr in TEST_TRAINING_SCHEDULE_ATTRIBUTES.items() if attr==check.attribute)
            applied=(apply_test_exercise_schedule_result(state,schedule_id,check,rng) if check.attribute=='con'
                     else apply_test_training_schedule_result(state,schedule_id,check,rng))
            check.schedule_output=RevertableDict(applied)
            events.extend(applied.get('injury_events',()))
        else:
            activity=getattr(spec,'activity',None)
            if activity:
                check.schedule_output=RevertableDict(settle_activity_output(state,check,rng))
            if spec.growth_eligible:
                award_action_growth(state,check,rng=rng)
    events.extend(process_disease_end_turn_checks(state,rng))
    event=maybe_trigger_disease_random_event(state,rng)
    if event: events.append(event)
    outcome=RevertableDict(mood_delta=state.mood-before,mood=state.mood,disease_state=state.disease_state,
                          disease_stage=state.disease_stage,events=RevertableList(events))
    if check is not None: check.action_settlement=outcome
    return outcome


def award_action_growth(state,result,multiplier=1,rng=None):
    spec = getattr(result, 'spec', None)
    location = getattr(spec, 'location', None)
    tag = 'study' if getattr(spec, 'schedule_category', None) == 'study' else 'social' if getattr(spec, 'social', False) else 'growth'
    factor = space_reward_multiplier(location, tag, state=state)
    def copies():
        if factor<1: return int(not roll_probability(1-factor,rng))
        return math.floor(factor) + int(roll_probability(factor % 1, rng)) if factor % 1 else int(factor)
    if result.rank==RESULT_BIG_SUCCESS:
        add_growth_reward_pending(state,result.attribute,copies())
    else:
        amount={RESULT_BIG_FAILURE:0,RESULT_FAILURE:1,RESULT_SUCCESS:2,RESULT_HARD_SUCCESS:4}[result.rank]*multiplier
        add_dice_growth_progress(state,result.attribute,sum(copies() for _ in range(amount)))


def end_action_round(character, mood_delta_base=0, rng=None, exact_mood_delta=False, check=None, outdoors=False):
    return settle_action_round(character,mood_delta_base,rng,exact_mood_delta,check,outdoors)


def settle_instant_check(state, result, rng=None):
    """Story results settle once, without advancing time or awarding schedule growth."""
    if not result.available:
        return RevertableDict(available=False, events=RevertableList())
    if getattr(result, 'action_settlement', None) is not None:
        return result.action_settlement
    before = state.mood
    apply_mood_delta(state, CHECK_MOOD_DELTAS[result.rank])
    apply_big_failure_degradation(state, result)
    events = settle_check_emotions(state, result.spec, result, rng)
    result.action_settlement = RevertableDict(mood_delta=state.mood-before, events=RevertableList(events))
    return result.action_settlement


def pass_check_requirement(attribute_value):
    a=clamp(attribute_value,0,100)
    return a/10.0+8.5-97.5/(a+20)


def reading_requirement(attribute_value):
    a=clamp(attribute_value,0,100)
    return a/10.0+9.75-210.0/(a+20)


def home_environment_layers(state):
    return min(2,sum(expiry>state.day for expiry in state.home_environment_expiries))


def grant_home_environment(state,layers):
    active=RevertableList(x for x in state.home_environment_expiries if x>state.day)
    for _ in range(layers):
        if len(active)<2: active.append(state.day+7)
        else: active[min(range(len(active)),key=lambda i:active[i])]=state.day+7
    state.home_environment_expiries=active
    return len(active)


def make_activity_spec(state,activity,dice_ids=(),material=None,location='home',bonus_die_ids=()):
    if activity not in ('reading','television','housework'): raise ValueError('Unknown activity')
    if activity=='reading' and (material is None or not material.get('id')):
        raise ValueError('Reading requires a configured material id')
    if activity=='reading' and material.get('kind') not in ('small','short','long','deep','review'):
        raise ValueError('Reading requires a configured material kind')
    attribute='dex' if activity=='housework' else 'int'
    modifier=(material or {}).get('target_modifier',0)
    target=reading_requirement(state.formal_attributes[attribute])+modifier
    spec=CheckSpec(attribute,target,dice_ids,location=location,schedule_category='study' if activity=='reading' else activity,
                   bonus_die_ids=bonus_die_ids,is_late_night=state.current_time_slot in TIME_SLOTS[6:])
    spec.activity=activity
    spec.material=material
    spec.schedule_mood=((material or {}).get('mood_base',-5)-5*state.reading_fatigue if activity=='reading'
                        else -5 if activity=='housework' else 0)
    return spec


def reading_int_chances(value):
    totals=(150,145,140,135,130,125,120,115,110,105,95,90,85,80,75,70,65,60,55,50)
    total=totals[training_bonus_band(value)-1]
    return [1.0,(total-100)/100.0] if total>100 else [total/100.0]


def apply_reading_int_bonus(state,result,rng=None):
    if not result.success: return 0
    chances=reading_int_chances(current_attribute(state,'int'))
    chances+=list((result.spec.material or {}).get('extra_int_chances',()))
    granted=0
    for base in chances:
        chance=base*((2/3.0)**_count_attribute_bonuses(state,'int') if result.rank==RESULT_SUCCESS else 1)
        if roll_probability(chance,rng):
            factor=space_reward_multiplier(result.spec.location,'study')
            copies=int(factor)+int(roll_probability(factor-int(factor),rng))
            for _ in range(copies):
                granted+=int(_grant_attribute_bonus_with_source(state,'int','reading'))
    return granted


def apply_reading_progress(state,material,rank):
    book=material['id']
    amount={RESULT_BIG_FAILURE:0,RESULT_FAILURE:1,RESULT_SUCCESS:2,RESULT_HARD_SUCCESS:4,RESULT_BIG_SUCCESS:6}[rank]
    before=state.book_progress.get(book,0)
    step,count={'small':(2,1),'short':(3,2),'long':(3,4),'deep':(4,6),'review':(None,None)}[material['kind']]
    after=before+amount if step is None else min(step*count,before+amount)
    state.book_progress[book]=after
    nodes=[]
    if step is not None:
        unlocked=state.book_nodes_unlocked.get(book,0)
        for index in range(unlocked,after//step):
            entry=RevertableDict(book_id=book,node=index+1)
            texts=material.get('node_texts',())
            entry['text']=texts[index] if index<len(texts) else None
            state.reading_information_queue.append(entry)
            nodes.append(entry)
        state.book_nodes_unlocked[book]=after//step
    return dict(before=before,after=after,progress_gain=after-before,nodes=nodes,completed=step is not None and after==step*count)


def settle_activity_output(state,result,rng=None):
    spec=result.spec
    if spec.activity=='reading':
        output=apply_reading_progress(state,spec.material,result.rank)
        output['int_layers']=apply_reading_int_bonus(state,result,rng)
        state.reading_fatigue+=1
        return output
    if spec.activity=='housework':
        layers=2 if result.rank in (RESULT_HARD_SUCCESS,RESULT_BIG_SUCCESS) else 1 if result.success else 0
        if layers: grant_home_environment(state,layers)
        return dict(home_layers=home_environment_layers(state),granted=layers)
    return dict(content_id=(spec.material or {}).get('id','default_television'),show_content=True)


def complete_school_session(state,session_id,on_time=True):
    key=(state.day,session_id)
    if key in state.completed_school_sessions: return dict(granted=0,already_completed=True)
    state.completed_school_sessions[key]=True
    if on_time: add_formal_attribute(state,'int',1)
    return dict(granted=int(on_time),already_completed=False)


def mock_schedule_specs():
    return [
        ScheduleSpec("mock_dex_check", "Mock DEX Check", CheckSpec("dex", 5, action_type=ACTION_SCHEDULE), mood_delta=2),
        ScheduleSpec("mock_pow_instant", "Mock POW Instant", CheckSpec("pow", 8, action_type=ACTION_INSTANT), mood_delta=-2),
    ]


# Second-stage backend helpers. These functions intentionally stay UI-agnostic
# and keep formal schedule/event pools as mock-only placeholders.

TIME_SLOTS = ("morning_1", "morning_2", "afternoon_1", "afternoon_2", "evening_1", "evening_2",
              "late_night_1", "late_night_2", "late_night_3")
MEAL_SLOTS = ("breakfast", "lunch", "dinner")
SLEEP_DECISIONS = ("sleep_decision", "night_break_1", "night_break_2")
TIME_SLOT_LABELS = dict(zip(TIME_SLOTS, ("上午1", "上午2", "下午1", "下午2", "晚上1", "晚上2",
                                      "深夜1", "深夜2", "深夜3")))
TIME_SLOT_LABELS.update(breakfast="早餐", lunch="午饭", dinner="晚饭", sleep_decision="就寝时间",
                        night_break_1="深夜1之后", night_break_2="深夜2之后",
                        forced_sleep="昏迷", wake_check="起床")
NEXT_TIME_SLOT = {
    "breakfast": "morning_1", "morning_1": "morning_2", "morning_2": "lunch",
    "lunch": "afternoon_1", "afternoon_1": "afternoon_2", "afternoon_2": "dinner",
    "dinner": "evening_1", "evening_1": "evening_2", "evening_2": "sleep_decision",
    "late_night_1": "night_break_1", "late_night_2": "night_break_2", "late_night_3": "forced_sleep",
}
STATUS_CATEGORIES = {"weather": "天气类", "mood": "心情类", "emotion": "情绪类",
                     "physiological": "生理类", "medication": "药物类",
                     "injury": "伤病类", "disease": "疾病类", "schedule": "行动类"}
WAKE_REQUIREMENT = 13  # POW 10, stable mood: both starting dice pass at 72.5%.
SLEEP_QUALITY_POOR = "poor"
SLEEP_QUALITY_GOOD = "good"
SLEEP_QUALITY_EXCELLENT = "excellent"
SEASONS = ("spring", "summer", "autumn", "winter")
WEATHERS = (WEATHER_SUNNY, WEATHER_CLOUDY, WEATHER_LIGHT_RAIN, WEATHER_HEAVY_RAIN,
            WEATHER_STORM, WEATHER_THUNDERSTORM, WEATHER_FOG, WEATHER_LIGHT_SNOW, WEATHER_HEAVY_SNOW,
            WEATHER_OVERCAST, WEATHER_BLIZZARD)
WEATHER_LABELS = {
    WEATHER_SUNNY: "晴天", WEATHER_CLOUDY: "多云", WEATHER_LIGHT_RAIN: "小雨",
    WEATHER_HEAVY_RAIN: "大雨", WEATHER_STORM: "暴雨", WEATHER_THUNDERSTORM: "雷雨",
    WEATHER_FOG: "雾天", WEATHER_LIGHT_SNOW: "小雪", WEATHER_HEAVY_SNOW: "大雪",
    WEATHER_OVERCAST: "阴", WEATHER_BLIZZARD: "暴雪",
}
WEATHER_WEIGHTS = {
    "spring": (30, 30, 20, 10, 0, 5, 5, 0, 0),
    "summer": (35, 20, 10, 10, 5, 15, 5, 0, 0),
    "autumn": (35, 35, 10, 5, 0, 5, 10, 0, 0),
    "winter": (25, 40, 5, 3, 1, 1, 10, 10, 5),
}
SEASON_TEMPERATURE_OFFSETS = {"spring": 0, "summer": 15, "autumn": 0, "winter": -15}
WEATHER_TEMPERATURE_OFFSETS = {
    WEATHER_SUNNY: 15, WEATHER_CLOUDY: 5, WEATHER_OVERCAST: 0,
    WEATHER_LIGHT_RAIN: -5, WEATHER_HEAVY_RAIN: -10, WEATHER_STORM: -15,
    WEATHER_THUNDERSTORM: -10, WEATHER_FOG: 0,
    WEATHER_LIGHT_SNOW: -10, WEATHER_HEAVY_SNOW: -20, WEATHER_BLIZZARD: -30,
}
PSYCHIATRIC_MEDICINES = ("lithium", "aripiprazole", "lamotrigine", "venlafaxine", "trazodone", "alprazolam")
MEDICINE_LABELS = {"lithium": "碳酸锂", "aripiprazole": "阿立哌唑", "lamotrigine": "拉莫三嗪",
                   "venlafaxine": "文拉法辛", "trazodone": "曲唑酮", "alprazolam": "阿普唑仑"}
BIPOLAR_MEDICINE_MULTIPLIERS = {
    "lithium": (0.85, 0.85),
    "aripiprazole": (0.75, 1.15),
    "lamotrigine": (1.15, 0.75),
}
POSITIVE_ENCHANTMENTS = (ENCHANT_LIGHT, ENCHANT_SWIFT)
NEGATIVE_ENCHANTMENTS = (ENCHANT_SEAL, ENCHANT_SHACKLE, ENCHANT_HEAVY, ENCHANT_SLUGGISH)
GROWTH_REWARD_TYPES = (
    "add_new_die",
    "upgrade_random_die_type",
    "upgrade_chosen_die_type",
    "replace_random_face_random_die",
    "replace_random_face_chosen_die",
    "replace_chosen_face_chosen_die",
    "increase_random_face_random_die",
    "increase_random_face_chosen_die",
    "increase_chosen_face",
    "add_light_enchant",
    "add_swift_enchant",
    "clear_negative_enchant",
    "convert_negative_enchant",
)

GROWTH_REWARD_WEIGHTS = {
    "add_new_die": 10,
    "upgrade_random_die_type": 5,
    "upgrade_chosen_die_type": 5,
    "replace_random_face_random_die": 12,
    "replace_random_face_chosen_die": 12,
    "replace_chosen_face_chosen_die": 12,
    "increase_random_face_random_die": 18,
    "increase_random_face_chosen_die": 18,
    "increase_chosen_face": 18,
    "add_light_enchant": 10,
    "add_swift_enchant": 10,
    "clear_negative_enchant": 15,
    "convert_negative_enchant": 5,
}

NEW_DIE_SPECS = {
    "str": ((6, 12, 30, 6), (8, 20, 44, 3), (10, 30, 60, 1)),
    "dex": ((6, 12, 30, 6), (8, 20, 44, 3), (10, 30, 60, 1)),
    "int": ((6, 12, 30, 6), (8, 20, 44, 3), (10, 30, 60, 1)),
    "con": ((4, 4, 4, 1),),
    "pow": ((20, 20, 20, 1),),
}
DICE_POOL_LIMITS = {"con": 3, "pow": 3, "str": 5, "dex": 5, "int": 5}

REPLACEMENT_FACE_BAND_WEIGHTS = {
    "replace_random_face_random_die": {"high": 3, "mid": 2, "low": 1},
    "replace_random_face_chosen_die": {"high": 2, "mid": 2, "low": 2},
    "replace_chosen_face_chosen_die": {"high": 1, "mid": 2, "low": 3},
}

INCREASE_FACE_AMOUNT_WEIGHTS = {
    "increase_random_face_random_die": {2: 8, 1: 4},
    "increase_random_face_chosen_die": {2: 6, 1: 6},
    "increase_chosen_face": {2: 4, 1: 8},
}
DEGRADATION_PENALTY_TYPES = (
    "seal_die",
    "shackle_die",
    "add_heavy_enchant",
    "add_sluggish_enchant",
    "downgrade_die_type",
    "decrease_random_face",
    "decrease_random_face_chosen_die",
    "decrease_chosen_face",
)
DEGRADATION_PENALTY_WEIGHTS = dict(seal_die=10, shackle_die=10, add_heavy_enchant=10,
    add_sluggish_enchant=10, downgrade_die_type=10, decrease_random_face=20,
    decrease_random_face_chosen_die=30, decrease_chosen_face=20)
DECREASE_FACE_AMOUNT_WEIGHTS = {'decrease_random_face': {1:15, 2:5},
    'decrease_random_face_chosen_die': {1:15, 2:15}, 'decrease_chosen_face': {1:5, 2:15}}

CARD_TYPE_LABELS = {
    "add_new_die": "新增骰子",
    "upgrade_random_die_type": "随机提升骰型",
    "upgrade_chosen_die_type": "指定提升骰型",
    "replace_random_face_random_die": "随机骰子替换随机面值",
    "replace_random_face_chosen_die": "指定骰子替换随机面值",
    "replace_chosen_face_chosen_die": "指定骰子替换指定面值",
    "increase_random_face_random_die": "随机骰子提升随机面值",
    "increase_random_face_chosen_die": "指定骰子提升随机面值",
    "increase_chosen_face": "提升指定面值",
    "add_light_enchant": "添加轻盈",
    "add_swift_enchant": "添加轻捷",
    "clear_negative_enchant": "清除负面附魔",
    "convert_negative_enchant": "转化负面附魔",
    "seal_die": "封印骰子",
    "shackle_die": "枷锁骰子",
    "add_heavy_enchant": "添加沉重",
    "add_sluggish_enchant": "添加迟滞",
    "downgrade_die_type": "降低骰型",
    "decrease_random_face": "降低随机面值",
    "decrease_random_face_chosen_die": "指定骰子降低随机面值",
    "decrease_chosen_face": "降低指定面值",
}


def ensure_second_stage_state(character):
    ensure_health(character)
    legacy_dependence = (not hasattr(character, "drug_dependences")
                         and bool(getattr(character, "drug_dependence", False)))
    if not isinstance(character.formal_attributes, RevertableDict):
        character.formal_attributes = RevertableDict(character.formal_attributes)
    if not isinstance(character.attribute_values, RevertableDict):
        character.attribute_values = RevertableDict(character.attribute_values)
    if not isinstance(character.attribute_bonuses, RevertableDict):
        character.attribute_bonuses = RevertableDict(character.attribute_bonuses)
    for name in ATTRIBUTES:
        bonuses = character.attribute_bonuses.get(name)
        if bonuses is None:
            character.attribute_bonuses[name] = RevertableList()
            continue
        if not isinstance(bonuses, RevertableList):
            bonuses = RevertableList(bonuses)
            character.attribute_bonuses[name] = bonuses
        for index, item in enumerate(bonuses):
            if isinstance(item, dict) and not isinstance(item, RevertableDict):
                bonuses[index] = RevertableDict(item)
    if not isinstance(character.dice_pool, RevertableList):
        character.dice_pool = RevertableList(character.dice_pool)
    for die in character.dice_pool:
        if not isinstance(die.faces, RevertableList):
            die.faces = RevertableList(die.faces)
    defaults = {
        "disease_stage": 0,
        "disease_days": 0,
        "disease_episode": 0,
        "disease_last_day": character.day,
        "recovery_days_remaining": 0,
        "recovery_rounds_remaining": 0,
        "disease_mood_baseline": character.mood,
        "daily_recovery_count": 0,
        "good_routine_streak": 0,
        "day": 1,
        "last_day_settled": 0,
        "last_morning_settled": 0,
        "weekday": 1,
        "time_slot_index": 0,
        "current_time_slot": None,
        "night_actions_completed": 0,
        "night_snack_eaten": False,
        "sleep_pending": None,
        "deep_fatigue": None,
        "next_day_energy_cap_bonus": 0,
        "ember": None,
        "bipolar_ember": None,
        "ect_residual_days": 0,
        "drug_dependence": False,
        "legacy_drug_dependence": legacy_dependence,
        "legacy_drug_free_days": int(getattr(character, "psych_medication_free_days", 0)),
        "psych_medication_free_days": 0,
        "medicine_day_settled": 0,
        "initial_gameplay_statuses_applied": False,
        "ever_had_pain_and_scars": False,
        "current_weather": None,
        "current_temperature": None,
        "weather_override": None,
        "hunger_level": 0,
        "meal_satiety_progress": 0,
        "digestive_disorder": None,
        "malnutrition": None,
        "palpitations": False,
        "intoxication": 0,
        "coffee_count_today": 0,
        "daytime_sleep_pending": None,
        "reading_fatigue": 0,
        "training_load": None,
        "training_target_day": None,
        "current_pain": None,
        "last_hospital_day": None,
        "emergency_rescue_used": False,
        "emergency_rescue_pending": False,
        "psychiatric_extra_doses": 0,
        "psychiatric_poisoning": False,
        "last_ember_direction": -1,
        "trazodone_withdrawal_day": None,
        "ordinary_poison_risk": 0.0,
        "ordinary_poisoning": False,
    }
    for key, value in defaults.items():
        if not hasattr(character, key):
            setattr(character, key, value)
    if not hasattr(character, "meal_choices"):
        character.meal_choices = RevertableDict()
    elif not isinstance(character.meal_choices, RevertableDict):
        character.meal_choices = RevertableDict(character.meal_choices)
    if not hasattr(character, "sleep_fatigue"):
        character.sleep_fatigue = RevertableList()
    elif not isinstance(character.sleep_fatigue, RevertableList):
        character.sleep_fatigue = RevertableList(character.sleep_fatigue)
    if not hasattr(character, "fatigue_history"):
        # Old saves recorded missing-sleep POW penalties, not nightly fatigue receipts.
        legacy_drowsiness = sum(expiry > character.day for expiry in character.sleep_fatigue)
        character.sleep_fatigue = RevertableList()
        character.fatigue_layers = 0
        character.fatigue_history = RevertableList()
        if character.deep_fatigue is not None:
            character.good_routine = False
            character.good_routine_streak = 0
    elif not isinstance(character.fatigue_history, RevertableList):
        character.fatigue_history = RevertableList(character.fatigue_history)
        legacy_drowsiness = int(getattr(character, "drowsiness", 0))
    else:
        legacy_drowsiness = int(getattr(character, "drowsiness", 0))
    mapping_defaults = {
        "emotions": {},
        "check_streak": {"success": 0, "failure": 0},
        "long_emotions": {"confidence": False, "doubt": False},
        "pending_bipolar_medications": {},
        "medicine_counts": {},
        "medicine_taken_today": {},
        "environment_diseases": {},
        "environment_natural_cure_rewards": {},
        "injuries": {},
        "exposure_rounds": {"cold": 0, "heat": 0},
        "time_habits": {},
        "special_training_progress": {},
        "drug_dependences": {},
        "psych_medication_days_by_drug": {},
        "drug_free_days": {},
        "withdrawal_ember_multipliers": {},
        "home_equipment": {},
        "book_progress": {},
        "book_nodes_unlocked": {},
        "completed_school_sessions": {},
        "training_target_cache": {},
        "training_compensation": {"con":0,"str":0,"dex":0},
        "training_compensation_pending": {"con":0,"str":0,"dex":0},
        "ordinary_medicine_taken_today": {},
        "ordinary_treatment_streak": {"cold": 0, "heat": 0},
        "ordinary_treatment_today": {},
    }
    for key, value in mapping_defaults.items():
        current = getattr(character, key, value)
        if not isinstance(current, RevertableDict):
            current = RevertableDict(current)
        setattr(character, key, current)
    if legacy_drowsiness:
        character.emotions[EMOTION_DISTRACTION] = int(character.emotions.get(EMOTION_DISTRACTION, 0)) + legacy_drowsiness
    character.drowsiness = 0  # Compatibility field only; vNext uses the emotion pool.
    for key, default in (("success", 0), ("failure", 0)):
        if key not in character.check_streak:
            character.check_streak[key] = default
    for key in ("confidence", "doubt"):
        if key not in character.long_emotions:
            character.long_emotions[key] = False
    for key in ("cold", "heat"):
        if key not in character.exposure_rounds:
            character.exposure_rounds[key] = 0
    for key in ("time_habit_history", "overeating_history", "severe_hunger_history", "weather_overlays", "recovery_check_snapshots", "morning_disease_events", "disease_event_queue", "home_environment_expiries", "reading_information_queue"):
        current = getattr(character, key, RevertableList())
        if not isinstance(current, RevertableList):
            current = RevertableList(current)
        setattr(character, key, current)
    if character.current_weather == WEATHER_FOG:
        character.current_weather = WEATHER_CLOUDY
        if "fog" not in character.weather_overlays:
            character.weather_overlays.append("fog")
    elif character.current_weather == WEATHER_THUNDERSTORM:
        character.current_weather = WEATHER_HEAVY_RAIN
        if "thunder" not in character.weather_overlays:
            character.weather_overlays.append("thunder")
    if character.sleep_pending is not None and not isinstance(character.sleep_pending, RevertableDict):
        character.sleep_pending = RevertableDict(character.sleep_pending)
    if character.deep_fatigue is not None and not isinstance(character.deep_fatigue, RevertableDict):
        character.deep_fatigue = RevertableDict(character.deep_fatigue)
    # The old single deep-night action becomes the first of three, not a new day.
    if character.current_time_slot == "late_night":
        character.current_time_slot = "late_night_1"
    dict_defaults = (
        "dice_growth_progress",
        "growth_reward_pending",
        "degradation_progress",
        "degradation_penalty_pending",
        "attribute_bonus_gain_counters",
        "attribute_value_gain_counters",
        "formal_attribute_gain_counters",
    )
    for key in dict_defaults:
        if not hasattr(character, key):
            setattr(character, key, RevertableDict((name, 0) for name in ATTRIBUTES))
        else:
            if not isinstance(getattr(character, key), RevertableDict):
                setattr(character, key, RevertableDict(getattr(character, key)))
            mapping = getattr(character, key)
            for name in ATTRIBUTES:
                if name not in mapping:
                    mapping[name] = 0
    if not hasattr(character, "test_growth_progress"):
        character.test_growth_progress = RevertableDict((name, 0) for name in TEST_TRAINING_ATTRIBUTES)
    else:
        if not isinstance(character.test_growth_progress, RevertableDict):
            character.test_growth_progress = RevertableDict(character.test_growth_progress)
        for name in TEST_TRAINING_ATTRIBUTES:
            if name not in character.test_growth_progress:
                character.test_growth_progress[name] = 0
    if not hasattr(character, "training_fatigue"):
        character.training_fatigue = RevertableDict((name, 0) for name in TEST_TRAINING_SCHEDULE_ATTRIBUTES)
    else:
        if not isinstance(character.training_fatigue, RevertableDict):
            character.training_fatigue = RevertableDict(character.training_fatigue)
        for name in TEST_TRAINING_SCHEDULE_ATTRIBUTES:
            if name not in character.training_fatigue:
                character.training_fatigue[name] = 0
    if character.training_load is None:
        character.training_load = sum(int(value) for value in character.training_fatigue.values())
    for attr in ("str", "dex"):
        if attr not in character.special_training_progress:
            character.special_training_progress[attr] = int(character.test_growth_progress.get(attr, 0))
    character.test_growth_progress = character.special_training_progress
    for drug, days in list(character.psych_medication_days_by_drug.items()):
        if not isinstance(days, RevertableList):
            character.psych_medication_days_by_drug[drug] = RevertableList(days)
    for injury, episode in list(character.injuries.items()):
        if not isinstance(episode, RevertableDict):
            episode = RevertableDict(episode)
            character.injuries[injury] = episode
        if "pain_source_cap" not in episode:
            episode["pain_source_cap"] = {"strain": 1, "sprain": 2, "fracture": 3}.get(injury, 0) * (1 + int(episode.get("reinjury", 0)))
    if character.current_pain is None:
        character.current_pain = sum(int(item.get("pain_source_cap", 0)) for item in character.injuries.values())
    return character


EMOTION_LABELS = {
    EMOTION_JOY: "喜悦", EMOTION_CALM: "镇定", EMOTION_EXCITEMENT: "兴奋",
    EMOTION_SADNESS: "悲伤", EMOTION_ANXIETY: "焦虑", EMOTION_DISTRACTION: "涣散",
}
EMOTION_OPPOSITES = {
    EMOTION_JOY: EMOTION_SADNESS, EMOTION_SADNESS: EMOTION_JOY,
    EMOTION_CALM: EMOTION_ANXIETY, EMOTION_ANXIETY: EMOTION_CALM,
    EMOTION_EXCITEMENT: EMOTION_DISTRACTION, EMOTION_DISTRACTION: EMOTION_EXCITEMENT,
}
STACKABLE_EMOTIONS = (EMOTION_JOY, EMOTION_CALM, EMOTION_EXCITEMENT, EMOTION_DISTRACTION)


def emotion_layers(state, emotion):
    ensure_second_stage_state(state)
    return int(state.emotions.get(emotion, 0))


def add_emotion(state, emotion, layers=1, force=False):
    """Add emotion layers after 1:1 opposite cancellation."""
    ensure_second_stage_state(state)
    if emotion not in EMOTION_LABELS:
        raise ValueError("Unknown emotion: {}".format(emotion))
    added = 0
    for _ in range(max(0, int(layers))):
        opposite = EMOTION_OPPOSITES[emotion]
        if not force and emotion_layers(state, opposite):
            state.emotions[opposite] -= 1
            if state.emotions[opposite] <= 0:
                state.emotions.pop(opposite, None)
            continue
        if emotion in STACKABLE_EMOTIONS:
            state.emotions[emotion] = emotion_layers(state, emotion) + 1
            added += 1
        elif not emotion_layers(state, emotion):
            state.emotions[emotion] = 1
            added += 1
    return added


def remove_emotion(state, emotion, layers=None):
    ensure_second_stage_state(state)
    current = emotion_layers(state, emotion)
    removed = current if layers is None else min(current, max(0, int(layers)))
    if removed:
        remaining = current - removed
        if remaining:
            state.emotions[emotion] = remaining
        else:
            state.emotions.pop(emotion, None)
    return removed


def clear_sleep_emotions(state, night_main=False):
    events = []
    emotions = tuple(EMOTION_LABELS) if night_main else (EMOTION_EXCITEMENT, EMOTION_DISTRACTION)
    for emotion in emotions:
        if remove_emotion(state, emotion):
            events.append("emotion_cleared:{}".format(emotion))
    if state.palpitations:
        state.palpitations = False
        events.append("palpitations_cleared")
    if state.intoxication:
        state.intoxication = 0
        events.append("intoxication_cleared")
    return events


def _draw_emotion(state, positive, rng=None):
    weighted = ((EMOTION_JOY, 2), (EMOTION_CALM, 2), (EMOTION_EXCITEMENT, 1)) if positive else (
        (EMOTION_SADNESS, 2), (EMOTION_ANXIETY, 2), (EMOTION_DISTRACTION, 1))
    emotion = _weighted_choice(weighted, rng)
    return emotion, add_emotion(state, emotion, 1)


def check_generates_emotion(spec):
    return getattr(spec, "check_context", None) in ("schedule", "story") and spec.action_type not in (ACTION_WAKE, ACTION_SLEEP)


def settle_check_emotions(state, spec, result, rng=None):
    """One final action result settles emotions once; retries must not call this."""
    if not check_generates_emotion(spec) or result is None or not result.available:
        return []
    rng = _rng(rng)
    events = settle_check_streak(state, result.success, rng)
    if result.rank == RESULT_BIG_SUCCESS:
        attempts = (True, True, True)
        guaranteed = 1
    elif result.rank == RESULT_HARD_SUCCESS:
        attempts = (True, True)
        guaranteed = 0
    elif result.rank == RESULT_SUCCESS:
        attempts = (True,)
        guaranteed = 0
    elif result.rank == RESULT_BIG_FAILURE:
        attempts = (False,)
        guaranteed = 1
    else:
        attempts = (False,)
        guaranteed = 0
    for index, positive in enumerate(attempts):
        chance = (1.0 / 3.0) if result.rank == RESULT_FAILURE else .5
        if index < guaranteed or rng.random() < chance:
            emotion, added = _draw_emotion(state, positive, rng)
            events.append("emotion:{}:{}".format(emotion, added))
    return events


def settle_check_streak(state, success, rng=None):
    """Sleep and ordinary checks share long-emotion streaks without sharing draws."""
    rng = _rng(rng)
    events = []
    if success:
        state.check_streak["success"] += 1
        state.check_streak["failure"] = 0
    else:
        state.check_streak["failure"] += 1
        state.check_streak["success"] = 0
    removed_opposite = False
    if state.long_emotions.get("confidence") and state.check_streak["failure"] >= 3:
        state.long_emotions["confidence"] = False
        state.check_streak["failure"] = 0
        removed_opposite = True
        events.append("confidence_cleared")
    elif state.long_emotions.get("doubt") and state.check_streak["success"] >= 3:
        state.long_emotions["doubt"] = False
        state.check_streak["success"] = 0
        removed_opposite = True
        events.append("doubt_cleared")
    if not removed_opposite and success and state.check_streak["success"] >= 3:
        state.check_streak["success"] = 0
        if not state.long_emotions.get("confidence") and rng.random() < .15:
            state.long_emotions["confidence"] = True
            state.long_emotions["doubt"] = False
            events.append("confidence_gained")
    elif not removed_opposite and not success and state.check_streak["failure"] >= 3:
        state.check_streak["failure"] = 0
        if not state.long_emotions.get("doubt") and rng.random() < .15:
            state.long_emotions["doubt"] = True
            state.long_emotions["confidence"] = False
            events.append("doubt_gained")
    return events


def apply_initial_gameplay_statuses(state, rng=None):
    """Explicit story hook for Flo's first controllable HUD appearance."""
    ensure_second_stage_state(state)
    if state.initial_gameplay_statuses_applied:
        return []
    state.ember = 180
    state.ect_residual_days = 30
    state.initial_gameplay_statuses_applied = True
    if state.current_weather is None:
        generate_weather(state, rng=rng or daily_weather_rng(state))
    return ["ember:180", "ect_residual:30"]


def diagnose_bipolar(state):
    ensure_second_stage_state(state)
    state.ember = None
    state.bipolar_ember = 180
    return ["bipolar_ember:180"]


def bipolar_ember_delta(state, rng=None):
    ensure_second_stage_state(state)
    if state.bipolar_ember is None:
        return 0
    rng = _rng(rng)
    layer = int(clamp(state.bipolar_ember, 0, 180))
    magnitude_factor = .5 + layer / 360.0
    magnitude = rng.uniform(15 * magnitude_factor, 45 * magnitude_factor)
    if state.mood > 0:
        sign = 1 if rng.random() < .75 else -1
    elif state.mood < 0:
        sign = -1 if rng.random() < .75 else 1
    else:
        sign = 1 if rng.random() < .5 else -1
    pairs = [BIPOLAR_MEDICINE_MULTIPLIERS[medicine] for medicine in state.pending_bipolar_medications]
    pairs.extend(state.withdrawal_ember_multipliers.values())
    direction = 0 if sign > 0 else 1
    magnitude *= 1.0 + sum(pair[direction]-1.0 for pair in pairs)
    state.pending_bipolar_medications.clear()
    state.withdrawal_ember_multipliers.clear()
    state.last_ember_direction = sign
    return magnitude * sign


def settle_morning_mood(state, rng=None):
    """Morning order: ember, ECT residual, then pending bipolar medicine is consumed."""
    ensure_second_stage_state(state)
    events = []
    if state.ember is not None:
        delta = apply_mood_delta(state, -(15 + state.ember / 12.0))
        events.append("ember_mood:{:+g}".format(delta))
    if state.bipolar_ember is not None:
        delta = apply_mood_delta(state, bipolar_ember_delta(state, rng))
        events.append("bipolar_ember_mood:{:+g}".format(delta))
    if state.ect_residual_days > 0:
        age = 30 - state.ect_residual_days
        base = 15 * max(0.0, 1 - age / 30.0)
        delta = apply_mood_delta(state, base)
        state.ect_residual_days -= 1
        events.append("ect_residual_mood:{:+g}".format(delta))
    return events


def add_medicine_stock(state, medicine, amount):
    ensure_second_stage_state(state)
    state.medicine_counts[medicine] = max(0, int(state.medicine_counts.get(medicine, 0)) + int(amount))
    return state.medicine_counts[medicine]


def _record_psychiatric_medication_day(state, medicine):
    days = sorted(set(int(day) for day in state.psych_medication_days_by_drug.get(medicine, ()) if int(day) >= state.day - 13) | {state.day})
    state.psych_medication_days_by_drug[medicine] = RevertableList(days)
    state.drug_free_days[medicine] = 0
    if len(days) >= 7:
        state.drug_dependences[medicine] = True
    state.drug_dependence = any(state.drug_dependences.values())


def take_medicine(state, medicine, rng=None, confirm_repeat=False):
    ensure_second_stage_state(state)
    rng = _rng(rng)
    if medicine not in PSYCHIATRIC_MEDICINES:
        raise ValueError("Unknown medicine: {}".format(medicine))
    dose = DRUG_DEFINITIONS[medicine]["dose"]
    if int(state.medicine_counts.get(medicine, 0)) < dose:
        return {"available": False, "reason": "out_of_stock", "events": []}
    today_key = "medicine_taken_today"
    taken_today = getattr(state, today_key, RevertableDict())
    if not isinstance(taken_today, RevertableDict):
        taken_today = RevertableDict(taken_today)
    setattr(state, today_key, taken_today)
    repeat = int(taken_today.get(medicine, 0))
    if repeat and not confirm_repeat:
        return {"available": False, "reason": "repeat_confirmation_required", "repeat": True, "events": []}
    state.medicine_counts[medicine] -= dose
    taken_today[medicine] = repeat + 1
    _record_psychiatric_medication_day(state, medicine)
    events = ["medicine:{}".format(medicine)]
    if repeat:
        events.append("repeat_medicine_event_hook:{}".format(medicine))
        state.psychiatric_extra_doses += 1
        chance = min(1.0, .25 * state.psychiatric_extra_doses)
        if not state.psychiatric_poisoning and roll_probability(chance, rng):
            state.psychiatric_poisoning = True
            events.append("psychiatric_poisoning")
    poison_delta = 0
    if state.psychiatric_poisoning:
        direction = (-1 if state.bipolar_ember is None else
                     1 if state.mood > 0 else -1 if state.mood < 0 else state.last_ember_direction)
        poison_delta = 5 * direction
        events.append("psychiatric_poisoning_mood")
    if medicine in BIPOLAR_MEDICINE_MULTIPLIERS:
        if poison_delta: apply_mood_delta(state,poison_delta)
        if not repeat:
            state.pending_bipolar_medications[medicine] = True
            if medicine == "aripiprazole" and rng.random() < .5:
                add_emotion(state, EMOTION_EXCITEMENT)
                events.append("emotion:excitement")
            if medicine == "lamotrigine" and rng.random() < .5:
                add_emotion(state, EMOTION_DISTRACTION)
                events.append("emotion:distraction")
        return {"available": True, "repeat": bool(repeat), "events": events}
    bases = {"venlafaxine": 10, "trazodone": 5, "alprazolam": 15}
    base = bases[medicine] * (0.5 ** repeat)
    delta = apply_mood_delta(state, base+poison_delta)
    events.append("medicine_mood:{:+g}".format(delta))
    if medicine == "trazodone":
        state.trazodone_sleep_bonus_day = state.day
    elif medicine == "alprazolam":
        if remove_emotion(state, EMOTION_ANXIETY):
            events.append("anxiety_cleared")
    return {"available": True, "repeat": bool(repeat), "mood_delta": delta, "events": events}


def close_medicine_node(state, took_psychiatric_medicine):
    # Closing a session cannot determine whether the whole day was medication-free.
    return []


def settle_medication_day(state):
    ensure_second_stage_state(state)
    if state.medicine_day_settled == state.day:
        return []
    state.medicine_day_settled = state.day
    events = []
    mood_inputs = []
    if state.legacy_drug_dependence:
        if any(state.medicine_taken_today.get(medicine, 0) for medicine in PSYCHIATRIC_MEDICINES):
            state.legacy_drug_free_days = 0
        else:
            state.legacy_drug_free_days += 1
            events.append("legacy_withdrawal_pending")
            if state.legacy_drug_free_days >= 7:
                state.legacy_drug_dependence = False
                events.append("legacy_drug_dependence_cleared")
    for medicine, active in list(state.drug_dependences.items()):
        if not active:
            continue
        if state.medicine_taken_today.get(medicine, 0):
            state.drug_free_days[medicine] = 0
            continue
        events.extend(apply_withdrawal(state, medicine, mood_inputs))
        state.drug_free_days[medicine] = int(state.drug_free_days.get(medicine, 0)) + 1
        if state.drug_free_days[medicine] >= 7:
            state.drug_dependences[medicine] = False
            events.append("drug_dependence_cleared:{}".format(medicine))
    if mood_inputs:
        events.append('withdrawal_mood_total:{:g}'.format(apply_mood_delta(state,sum(mood_inputs))))
    events.extend(update_drug_dependence_day(state))
    return events


def update_drug_dependence_day(state):
    ensure_second_stage_state(state)
    for medicine, days in list(state.psych_medication_days_by_drug.items()):
        state.psych_medication_days_by_drug[medicine] = RevertableList(day for day in days if day >= state.day - 13)
    state.drug_dependence = state.legacy_drug_dependence or any(state.drug_dependences.values())
    return []


def apply_withdrawal(state, medicine, mood_inputs=None):
    events = ["withdrawal:{}".format(medicine)]
    mood = {"venlafaxine": -5, "trazodone": -5, "alprazolam": -7.5}.get(medicine)
    if mood is not None:
        if mood_inputs is None:
            events.append("withdrawal_mood:{}:{:g}".format(medicine, apply_mood_delta(state, mood)))
        else:
            mood_inputs.append(mood)
    if medicine == "trazodone":
        state.trazodone_withdrawal_day = state.day
    elif medicine == "alprazolam":
        add_emotion(state, EMOTION_ANXIETY)
    elif medicine in ("lithium", "aripiprazole", "lamotrigine"):
        state.withdrawal_ember_multipliers[medicine] = {
            "lithium": (1.075, 1.075), "aripiprazole": (1.125, 1.0),
            "lamotrigine": (1.0, 1.125)}[medicine]
    return events


ORDINARY_MEDICINES = ("cold_medicine", "electrolyte", "painkiller", "digestive_tablet", "nutrition_supplement")


def take_ordinary_medicine(state, medicine, rng=None):
    ensure_second_stage_state(state)
    if medicine not in ORDINARY_MEDICINES:
        raise ValueError("Unknown ordinary medicine: {}".format(medicine))
    if state.medicine_counts.get(medicine, 0) <= 0:
        return {"available": False, "reason": "out_of_stock", "events": []}
    state.medicine_counts[medicine] -= 1
    taken = state.ordinary_medicine_taken_today
    events = ["medicine:{}".format(medicine)]
    was_poisoned = state.ordinary_poisoning
    if taken:
        state.ordinary_poison_risk = min(1.0, state.ordinary_poison_risk + (.25 if medicine in taken else .15))
        if not state.ordinary_poisoning and roll_probability(state.ordinary_poison_risk, rng):
            state.ordinary_poisoning = True
            events.append("ordinary_poisoning")
    if was_poisoned or state.ordinary_poisoning:
        damage = _roll_damage((4,), rng)
        damage_health(state, damage)
        events.append("health_damage:{}".format(damage))
    taken[medicine] = int(taken.get(medicine, 0)) + 1
    if medicine == "painkiller":
        events.append("pain_reduced:{}".format(use_painkiller(state)))
    elif medicine in ("digestive_tablet", "nutrition_supplement"):
        disease = "digestive" if medicine == "digestive_tablet" else "malnutrition"
        events.extend(treat_nutrition_disease(state, disease, "medicine"))
    elif medicine in ("cold_medicine", "electrolyte"):
        disease = "cold" if medicine == "cold_medicine" else "heat"
        state.ordinary_treatment_today[disease] = True
        if disease in state.environment_diseases and roll_probability(.01, rng):
            state.environment_diseases.pop(disease)
            events.append("medicine_cured:{}".format(disease))
    return {"available": True, "events": events, "poison_risk": state.ordinary_poison_risk}


def settle_ordinary_medicine_morning(state, rng=None):
    ensure_second_stage_state(state)
    events = []
    for disease in ("cold", "heat"):
        if state.ordinary_treatment_today.get(disease):
            state.ordinary_treatment_streak[disease] = int(state.ordinary_treatment_streak.get(disease, 0)) + 1
        else:
            state.ordinary_treatment_streak[disease] = 0
        streak = state.ordinary_treatment_streak[disease]
        if disease in state.environment_diseases and streak:
            attempts = min(streak, 3)
            if sum(roll_probability(.5, rng) for _ in range(attempts)) or streak >= 4:
                state.environment_diseases.pop(disease)
                events.append("medicine_cured:{}".format(disease))
    state.ordinary_treatment_today = RevertableDict()
    if state.ordinary_poisoning:
        age = int(getattr(state, "ordinary_poisoning_days", 0)) + 1
        state.ordinary_poisoning_days = age
        if age >= 7 or roll_probability(environment_recovery_probability(state), rng):
            state.ordinary_poisoning = False
            state.ordinary_poisoning_days = 0
            events.append("ordinary_poisoning_cured")
    if state.psychiatric_poisoning:
        age = int(getattr(state, "psychiatric_poisoning_days", 0)) + 1
        state.psychiatric_poisoning_days = age
        if age >= 7 or roll_probability(environment_recovery_probability(state), rng):
            state.psychiatric_poisoning = False
            state.psychiatric_poisoning_days = 0
            events.append("psychiatric_poisoning_cured")
    state.ordinary_medicine_taken_today = RevertableDict()
    state.ordinary_poison_risk = 0.0
    return events


DRUG_DEFINITIONS = {
    drug: dict(id=drug, display_name=MEDICINE_LABELS[drug],
               dose=(2 if drug == "venlafaxine" else 1),
               sprite="gui/pills/{}.png".format(drug),
               description=description, recommended_periods=periods,
               effect_handler=take_medicine, repeat_handler=take_medicine,
               prn=(drug == "alprazolam"), enabled=True)
    for drug, periods, description in (
        ("venlafaxine", ("morning",), "提升心境。"),
        ("trazodone", ("evening",), "提升心境，并辅助当晚睡眠。"),
        ("alprazolam", (), "需要时服用，提升心境并清除焦虑。"),
        ("lithium", (), "影响下一次余烬·双相晨间结算。"),
        ("aripiprazole", (), "影响下一次余烬·双相结算，首次服用可能获得兴奋。"),
        ("lamotrigine", (), "影响下一次余烬·双相结算，首次服用可能获得涣散。"),
    )
}


def season_for_day(day):
    return SEASONS[((max(1, int(day)) - 1) // 90) % 4]


def daily_weather_rng(state):
    """A day-stable stream keeps weather rollback-safe without consuming action RNG."""
    return random.Random(20260922 + int(state.day) * 7919)


def generate_weather(state, season=None, override=None, rng=None):
    ensure_second_stage_state(state)
    rng = _rng(rng)
    season = season or season_for_day(state.day)
    if season not in SEASONS:
        raise ValueError("Unknown season: {}".format(season))
    weather = override or state.weather_override
    overlays = ()
    if isinstance(weather, dict):
        overlays = tuple(weather.get("overlays", ()))
        weather = weather.get("base_weather")
    if weather is None:
        precipitation = {"spring": .50, "summer": .30, "autumn": .25, "winter": .20}[season]
        if rng.random() < precipitation:
            intensities = {"spring": (80, 15, 5), "summer": (40, 30, 30),
                           "autumn": (60, 30, 10), "winter": (80, 15, 5)}[season]
            level = _weighted_choice(tuple(zip((0, 1, 2), intensities)), rng)
            snow = season == "winter" and rng.random() < .30
            weather = ((WEATHER_LIGHT_SNOW, WEATHER_HEAVY_SNOW, WEATHER_BLIZZARD) if snow else
                       (WEATHER_LIGHT_RAIN, WEATHER_HEAVY_RAIN, WEATHER_STORM))[level]
        else:
            dry = {"spring": ((WEATHER_CLOUDY, 40), (WEATHER_OVERCAST, 40), (WEATHER_SUNNY, 20)),
                   "summer": ((WEATHER_SUNNY, 50), (WEATHER_CLOUDY, 30), (WEATHER_OVERCAST, 20)),
                   "autumn": ((WEATHER_CLOUDY, 50), (WEATHER_OVERCAST, 25), (WEATHER_SUNNY, 25)),
                   "winter": ((WEATHER_OVERCAST, 50), (WEATHER_CLOUDY, 30), (WEATHER_SUNNY, 20))}[season]
            weather = _weighted_choice(dry, rng)
        fog_rate, thunder_rate, wind_rate = {
            "spring": (.30, .20, .20), "summer": (.10, .50, .50),
            "autumn": (.25, .25, .25), "winter": (.25, .15, .30),
        }[season]
        if weather in (WEATHER_OVERCAST, WEATHER_LIGHT_RAIN, WEATHER_LIGHT_SNOW):
            if rng.random() < fog_rate:
                overlays += ("fog",)
        if season == "winter" and weather in (WEATHER_LIGHT_SNOW, WEATHER_HEAVY_SNOW, WEATHER_BLIZZARD):
            if rng.random() < .15:
                overlays += ("wind",)
        elif (weather in (WEATHER_HEAVY_RAIN, WEATHER_STORM)
              or season == "spring" and weather == WEATHER_LIGHT_RAIN):
            thunder = rng.random() < thunder_rate
            wind = rng.random() < wind_rate
            if thunder:
                overlays += ("thunder",)
            elif wind:
                overlays += ("wind",)
    if weather not in WEATHERS:
        raise ValueError("Unknown weather: {}".format(weather))
    if weather == WEATHER_FOG:
        weather, overlays = WEATHER_CLOUDY, overlays + ("fog",)
    elif weather == WEATHER_THUNDERSTORM:
        weather, overlays = WEATHER_HEAVY_RAIN, overlays + ("thunder",)
    temperature = int(clamp(round(50 + 15 * rng.gauss(0, 1) + SEASON_TEMPERATURE_OFFSETS[season]
                                  + WEATHER_TEMPERATURE_OFFSETS[weather]), 0, 100))
    state.current_weather = weather
    state.weather_overlays = RevertableList(overlays)
    state.current_temperature = temperature
    return {"weather": weather, "overlays": tuple(overlays), "temperature": temperature,
            "band": temperature_band(temperature)}


def temperature_band(temperature):
    value = int(temperature)
    if value <= 9:
        return "extreme_cold"
    if value <= 29:
        return "cold"
    if value <= 69:
        return "temperate"
    if value <= 89:
        return "hot"
    return "extreme_hot"


def environment_disease_probability(state):
    c=effective_attribute(state,'con')
    return 1-.85**(30.0/(c+20))


def environment_recovery_probability(state):
    c=effective_attribute(state,'con')
    return 1-.5**((c+5)/65.0)


def _roll_damage(dice, rng=None):
    rng = _rng(rng)
    return sum(rng.randint(1, sides) for sides in dice)


def trigger_environment_disease(state, disease, rng=None):
    ensure_second_stage_state(state)
    current = state.environment_diseases.get(disease)
    if current is None:
        damage = _roll_damage((4,), rng)
        state.environment_diseases[disease] = RevertableDict(stage=1, acquired_day=state.day,
            stage_day=state.day)
        damage_health(state, damage)
        return ["environment_disease:{}:1".format(disease), "health_damage:{}".format(damage)]
    if int(current.get("stage", 1)) == 1:
        current["stage"] = 2
        current["stage_day"] = state.day
        return ["environment_disease_aggravated:{}".format(disease)]
    return ["hospital_required_hook:{}".format(disease)]


def process_environment_exposure(state, rng=None):
    ensure_second_stage_state(state)
    band = temperature_band(state.current_temperature if state.current_temperature is not None else 50)
    disease = "cold" if band in ("extreme_cold", "cold") else "heat" if band in ("hot", "extreme_hot") else None
    if disease is None:
        return []
    rolls = 2 if band in ("extreme_cold", "extreme_hot") else 1
    state.exposure_rounds[disease] += 1
    triggered = state.exposure_rounds[disease] >= 30
    for _ in range(rolls):
        if triggered or roll_probability(environment_disease_probability(state), rng):
            triggered = True
            break
    if not triggered:
        return ["environment_exposure:{}:{}".format(disease, state.exposure_rounds[disease])]
    state.exposure_rounds[disease] = 0
    return trigger_environment_disease(state, disease, rng)


def settle_environment_diseases_morning(state, rng=None):
    ensure_second_stage_state(state)
    events = []
    for disease in list(state.environment_diseases):
        item = state.environment_diseases[disease]
        if state.day <= int(item.get("acquired_day", state.day)):
            continue
        age = state.day - int(item.get("stage_day", state.day)) + 1
        cured = age >= 7 or roll_probability(environment_recovery_probability(state), rng)
        if cured:
            reward = not bool(state.environment_natural_cure_rewards.get(disease, False))
            state.environment_diseases.pop(disease, None)
            if reward:
                state.environment_natural_cure_rewards[disease] = True
                add_formal_attribute(state, "con", 1)
                events.append("environment_disease_first_natural_cure:{}".format(disease))
            events.append("environment_disease_cured:{}".format(disease))
            continue
        damage = _roll_damage((2, 3) if int(item.get("stage", 1)) >= 2 else (2,), rng)
        damage_health(state, damage)
        events.append("environment_disease_damage:{}:{}".format(disease, damage))
    return events


def weather_check_effects(state, spec):
    """Weather contribution to the normal modifier pool and reroll counts."""
    weather = getattr(state, "current_weather", None)
    overlays = getattr(state, "weather_overlays", ())
    effects = {"available": True, "advantage_count": 0, "disadvantage_count": 0,
               "final_multiplier": 1.0, "mood_delta_base": 0}
    if weather in (WEATHER_STORM, WEATHER_BLIZZARD) and spec.outdoors:
        effects.update(available=False, reason="severe_weather_blocks_outdoors")
        return effects
    if weather in (WEATHER_LIGHT_RAIN, WEATHER_HEAVY_RAIN, WEATHER_STORM):
        if spec.rest or spec.action_type == ACTION_SLEEP:
            effects["advantage_count"] += 1
        effects["mood_delta_base"] += -5 if spec.outdoors else 5
    if spec.outdoors and spec.sport:
        effects["final_multiplier"] -= {WEATHER_LIGHT_RAIN: .15, WEATHER_HEAVY_RAIN: .25}.get(weather, 0)
    if "fog" in overlays and spec.outdoors:
        effects["final_multiplier"] -= .15
    if weather in (WEATHER_LIGHT_SNOW, WEATHER_HEAVY_SNOW, WEATHER_BLIZZARD) and spec.social:
        effects["final_multiplier"] += .15
    return effects


def space_reward_multiplier(location, reward_tag, positive=True, rest=False, state=None):
    """Apply one most-specific rule to a positive output; never change costs/failures."""
    if not positive:
        return 1.0
    if location == "gym" and reward_tag == "training":
        return 1.25
    if location in ("school", "library") and reward_tag == "study":
        return 1.25
    if location == "park" and reward_tag == "mood":
        return 1.25
    if location == "home":
        if reward_tag == "mood":
            return space_mood_multiplier(location,state=state)
        return 1.0 if rest or reward_tag == "energy" else .85
    if location == "cafe" and reward_tag in ("study", "social"):
        return 1.15
    if location == "bar" and reward_tag == "social":
        return 1.25
    return 1.0


def space_mood_multiplier(location,social=False,state=None):
    if location=='home': return 1.05+.05*home_environment_layers(state) if state is not None else 1.05
    return {'park':1.25}.get(location,1.15 if social and location=='cafe' else 1.25 if social and location=='bar' else 1.0)


def training_unit_copies(location, rng=None, state=None, attribute=None):
    level = 0
    if location == "home" and state is not None and attribute in ("str", "dex"):
        level = int(state.home_equipment.get("dumbbell_level" if attribute == "str" else "balance_level", 0))
    if location == "gym" or level >= 3:
        return 1 + int(roll_probability(.25, rng))
    if location == "home":
        if level >= 2:
            return 1
        return int(not roll_probability(.15, rng))
    return 1


def broad_time_period(slot):
    if slot in ("morning_1", "morning_2"):
        return "morning"
    if slot in ("afternoon_1", "afternoon_2"):
        return "afternoon"
    if slot in ("evening_1", "evening_2", "late_night_1", "late_night_2", "late_night_3"):
        return "evening"
    return None


def record_time_habit_action(state, category, slot=None):
    ensure_second_stage_state(state)
    period = broad_time_period(slot or state.current_time_slot)
    if not period or not category:
        return []
    if not any(int(item["day"]) == state.day and item["period"] == period
               and item["category"] == category for item in state.time_habit_history):
        state.time_habit_history.append(RevertableDict(day=state.day, period=period, category=category))
    return refresh_time_habits(state)


def refresh_time_habits(state):
    ensure_second_stage_state(state)
    state.time_habit_history = RevertableList(item for item in state.time_habit_history if int(item["day"]) >= state.day - 6)
    counts = {}
    seen = set()
    for item in state.time_habit_history:
        key = "{}:{}".format(item["period"], item["category"])
        occurrence = (item["day"], key)
        if occurrence in seen:
            continue
        seen.add(occurrence)
        counts[key] = counts.get(key, 0) + 1
    events = []
    for key in list(state.time_habits):
        if counts.get(key, 0) < 5:
            state.time_habits.pop(key, None)
            events.append("time_habit_lost:{}".format(key))
    for key, count in sorted(counts.items()):
        if count >= 5 and key not in state.time_habits and len(state.time_habits) < 3:
            state.time_habits[key] = True
            events.append("time_habit_gained:{}".format(key))
    return events


def time_habit_energy_discount(state, spec):
    category = getattr(spec, "schedule_category", None)
    period = broad_time_period(getattr(state, "current_time_slot", None))
    return 1 if period and category and state.time_habits.get("{}:{}".format(period, category)) else 0


FOOD_SATIETY = {"盛宴": 5, "简餐": 3, "甜品": 2, "饮料": 1,
                "meal": 5, "appetizer": 3, "dessert": 2, "drink": 1}


def add_hunger(state, amount=1, rng=None):
    """Severe hunger is recorded after a formal meal, not at an intermediate value."""
    ensure_second_stage_state(state)
    state.hunger_level += amount
    return state.hunger_level


def begin_meal_node(state):
    ensure_second_stage_state(state)
    state.meal_satiety_progress = 0
    if state.hunger_level < 0:
        state.hunger_level = 0
    else:
        add_hunger(state)
    return state.hunger_level


def consume_food(state, food_type, rng=None, satiety=None):
    ensure_second_stage_state(state)
    if food_type not in FOOD_SATIETY:
        raise ValueError("Unknown food type: {}".format(food_type))
    events = []
    if state.hunger_level < 0:
        if state.digestive_disorder is not None:
            state.digestive_disorder["layers"] += 1
            state.digestive_disorder["last_trigger_day"] = state.day
            damage = _roll_damage((4,), rng)
            damage_health(state, damage)
            events.extend(("digestive_disorder_aggravated", "health_damage:{}".format(damage)))
        else:
            state.overeating_history.append(state.day)
            events.append("overeating_record")
    elif state.hunger_level > 0:
        state.hunger_level -= 1
        events.append("hunger_reduced")
    else:
        state.meal_satiety_progress += FOOD_SATIETY[food_type] if satiety is None else satiety
        if state.meal_satiety_progress >= 5:
            state.hunger_level = -1
            events.append("full")
    return events


def finish_meal_node(state, rng=None):
    ensure_second_stage_state(state)
    events = []
    state.overeating_history = RevertableList(day for day in state.overeating_history if day >= state.day - 6)
    state.severe_hunger_history = RevertableList(day for day in state.severe_hunger_history if day >= state.day - 6)
    if state.hunger_level >= 3:
        state.severe_hunger_history.append(state.day)
        events.append('severe_hunger_record')
        if state.malnutrition is not None:
            state.malnutrition['layers'] += 1
            state.malnutrition['last_trigger_day'] = state.day
            damage = _roll_damage((4,), rng)
            damage_health(state, damage)
            events.extend(('malnutrition_aggravated', 'health_damage:{}'.format(damage)))
        elif len(state.severe_hunger_history) >= 3:
            state.malnutrition = RevertableDict(layers=1, last_trigger_day=state.day)
            state.severe_hunger_history.clear()
            damage = _roll_damage((4,), rng)
            damage_health(state, damage)
            events.extend(('malnutrition', 'health_damage:{}'.format(damage)))
    if len(state.overeating_history) >= 3 and state.digestive_disorder is None:
        state.digestive_disorder = RevertableDict(layers=1, last_trigger_day=state.day)
        state.overeating_history = RevertableList()
        damage = _roll_damage((4,), rng)
        damage_health(state, damage)
        events.extend(("digestive_disorder", "health_damage:{}".format(damage)))
    return events


def settle_nutrition_diseases(state):
    ensure_second_stage_state(state)
    events = []
    if state.digestive_disorder is not None and state.day - int(state.digestive_disorder["last_trigger_day"]) >= 7:
        state.digestive_disorder = None
        events.append("digestive_disorder_natural_cure")
    if state.malnutrition is not None and state.day - int(state.malnutrition["last_trigger_day"]) >= 7:
        state.malnutrition = None
        events.append("malnutrition_natural_cure")
    return events


def treat_nutrition_disease(state, disease, method):
    ensure_second_stage_state(state)
    field = "digestive_disorder" if disease == "digestive" else "malnutrition" if disease == "malnutrition" else None
    if field is None:
        raise ValueError("Unknown nutrition disease: {}".format(disease))
    item = getattr(state, field)
    if item is None:
        return []
    layers = int(item["layers"])
    if method == "medicine":
        add_formal_attribute(state, "dex" if disease == "digestive" else "str", -layers)
    elif method != "hospital":
        raise ValueError("Unknown treatment method: {}".format(method))
    setattr(state, field, None)
    return ["{}_cured:{}".format(disease, method)]


INJURY_RULES = {
    "strain": {"dice": ((4,), (4, 6), (4, 6, 8)), "multiplier": .95, "q6": .50, "forced_day": 3, "pain": 1},
    "sprain": {"dice": ((6,), (6, 8), (6, 8, 10)), "multiplier": .85, "q6": .308, "forced_day": 7, "pain": 2},
    "fracture": {"dice": ((4, 6), (4, 6, 8), (4, 6, 8, 10)), "multiplier": .75, "q6": .10, "forced_day": 21, "pain": 3},
}


def acquire_injury(state, injury, rng=None):
    ensure_second_stage_state(state)
    if injury not in INJURY_RULES:
        raise ValueError("Unknown injury: {}".format(injury))
    current = state.injuries.get(injury)
    reinjury = min(2, int(current.get("reinjury", 0)) + 1) if current else 0
    damage = _roll_damage(INJURY_RULES[injury]["dice"][reinjury], rng)
    damage_health(state, damage)
    pain = INJURY_RULES[injury]["pain"]
    state.current_pain += pain
    source_cap = int(current.get("pain_source_cap", 0)) + pain if current else pain
    state.injuries[injury] = RevertableDict(reinjury=reinjury, acquired_day=state.day,
        stage_day=state.day, remaining_days=INJURY_RULES[injury]["forced_day"], pain_source_cap=source_cap)
    events = ["injury:{}:{}".format(injury, reinjury), "health_damage:{}".format(damage)]
    return events


def resolve_training_injury(state, rank, load, rng=None):
    """Use the load at the start of this completed training check."""
    if rank not in (RESULT_FAILURE, RESULT_BIG_FAILURE):
        return []
    load = max(0, int(load))
    if rank == RESULT_BIG_FAILURE:
        injury = ("fracture" if roll_probability(min(1.0, .01 * load), rng) else
                  "sprain" if roll_probability(min(1.0, .05 * load), rng) else "strain")
    else:
        sore = roll_probability(min(1.0, .25 * load), rng)
        sprain = roll_probability(min(1.0, .05 * load), rng)
        fracture = roll_probability(min(1.0, .01 * load), rng)
        injury = "fracture" if fracture else "sprain" if sprain else "strain" if sore else None
    return acquire_injury(state, injury, rng) if injury else []


def clear_injury(state, injury):
    episode = state.injuries.pop(injury, None)
    if episode is None:
        return False
    cap = sum(int(item.get("pain_source_cap", 0)) for item in state.injuries.values())
    state.current_pain = min(state.current_pain, cap)
    return True


def use_painkiller(state):
    ensure_second_stage_state(state)
    before = int(state.current_pain)
    state.current_pain = before // 2
    return before - state.current_pain


def visit_hospital(state, treatments=()):
    """One daily visit; price and emergency presentation belong to other systems."""
    ensure_second_stage_state(state)
    if is_dead(state):
        return {"available": False, "reason": "dead", "events": []}
    if state.last_hospital_day == state.day:
        return {"available": False, "reason": "already_visited_today", "events": []}
    allowed = {"cold", "heat", "digestive", "malnutrition", "strain", "sprain",
               "fracture", "ordinary_poisoning", "psychiatric_poisoning"}
    requested = set(treatments)
    if requested - allowed:
        raise ValueError("Unknown hospital treatment: {}".format(sorted(requested - allowed)))
    state.last_hospital_day = state.day
    events = []
    for treatment in requested:
        if treatment in ("cold", "heat") and treatment in state.environment_diseases:
            state.environment_diseases.pop(treatment)
            events.append("hospital_cured:{}".format(treatment))
        elif treatment in ("digestive", "malnutrition"):
            events.extend(treat_nutrition_disease(state, treatment, "hospital"))
        elif treatment in ("strain", "sprain") and clear_injury(state, treatment):
            events.append("hospital_cured:{}".format(treatment))
        elif treatment == "fracture" and "fracture" in state.injuries:
            episode = state.injuries["fracture"]
            episode["remaining_days"] = max(1, int(episode.get("remaining_days", 21)) // 3)
            events.append("fracture_remaining:{}".format(episode["remaining_days"]))
        elif treatment in ("ordinary_poisoning", "psychiatric_poisoning"):
            field = treatment
            if getattr(state, field, False):
                setattr(state, field, False)
                setattr(state, field + "_days", 0)
                events.append("hospital_cured:{}".format(treatment))
    state.health = max(state.health, .60 * health_max(state))
    use_painkiller(state)
    return {"available": True, "events": events, "health": state.health,
            "pain": state.current_pain, "cost_quote": None}


def injury_check_multiplier(state, spec):
    if not (getattr(spec, "sport", False) or getattr(spec, "check_context", None) in ("combat", "attack", "flee")):
        return 1.0
    multiplier = 1.0
    for injury in state.injuries:
        multiplier *= INJURY_RULES[injury]["multiplier"]
    return multiplier


def settle_injuries_morning(state, rng=None):
    ensure_second_stage_state(state)
    events = []
    con = effective_attribute(state, "con")
    for injury in list(state.injuries):
        item = state.injuries[injury]
        if state.day <= int(item.get("acquired_day", state.day)):
            continue
        rules = INJURY_RULES[injury]
        age = state.day - int(item.get("stage_day", state.day)) + 1
        chance = 1 - ((1 - rules["q6"]) ** ((con+50)/60.0))
        item["remaining_days"] = max(0, int(item.get("remaining_days", rules["forced_day"])) - 1)
        if age >= rules["forced_day"] or item["remaining_days"] <= 0 or roll_probability(chance, rng):
            clear_injury(state, injury)
            events.append("injury_cured:{}".format(injury))
    return events


def get_mood_state(state):
    return mood_state(state)


def calculate_k_pow(state):
    return pow_k(state)


def update_man_dep_after_mood_delta(state, final_delta):
    if state.disease_state == DISEASE_NONE: return
    if state.disease_state == DISEASE_MANIA:
        state.man = min(300, state.man+max(0,final_delta))
        state.dep = min(300,max(0,state.disease_mood_baseline-state.mood))
    else:
        state.dep = min(300, state.dep+max(0,-final_delta))
        state.man = min(300,max(0,state.mood-state.disease_mood_baseline))


def apply_mood_delta(state, delta_base):
    ensure_second_stage_state(state)
    delta = adjusted_mood_delta(state, delta_base)
    before = state.mood
    state.mood = float(clamp(before+delta,-100,100))
    update_man_dep_after_mood_delta(state,delta)
    return state.mood-before


def calculate_enter_disease_probability(state):
    return disease_enter_probability(state)


def roll_probability(probability,rng=None):
    sample=_rng(rng).random()
    return probability>=1 or (probability>0 and sample<probability)


def roll_enter_disease(state, rng=None):
    return abs(state.mood)>=60 and roll_probability(calculate_enter_disease_probability(state),rng)


def calculate_stable_probability(state):
    return stable_probability(state)


def roll_stabilize(state, rng=None):
    return recovery_eligible(state) and roll_probability(stable_probability(state),rng)


def calculate_switch_probability(state):
    return switch_probability(state)


def roll_switch_disease(state, rng=None):
    return state.disease_state!=DISEASE_NONE and abs(state.mood)>=60 and roll_probability(switch_probability(state),rng)


def change_disease_pow(state, amount):
    before = state.formal_attributes['pow']
    accepted = min(amount,attribute_gain_capacity(state,'pow')) if amount>0 else amount
    state.formal_attributes['pow'] = int(clamp(before+accepted,0,100))
    pending = state.growth_reward_pending if amount>0 else state.degradation_penalty_pending
    pending['pow'] += 1


def recovery_wait_complete(state):
    return state.recovery_days_remaining<=0 or state.recovery_rounds_remaining<=0


def recovery_eligible(state):
    return state.disease_state!=DISEASE_NONE and recovery_wait_complete(state) and abs(state.mood)<60


def extend_recovery_wait(state):
    state.recovery_days_remaining = min(7,state.recovery_days_remaining+3)
    state.recovery_rounds_remaining = min(50,state.recovery_rounds_remaining+20)


def reset_disease_baseline(state):
    state.disease_mood_baseline = state.mood
    update_man_dep_after_mood_delta(state,0)


def record_disease_change(state,event,random_event=False):
    if state.disease_stage==3:
        if state.bipolar_ember is not None: state.bipolar_ember=180
        if state.ember is not None and state.disease_state==DISEASE_DEPRESSION: state.ember=180
    if random_event:
        state.disease_event_queue.append(RevertableDict(type='disease_change_event',change=event,
                                                       direction=state.disease_state,stage=state.disease_stage))
    return event


def settle_deferred_recovery(state,rng=None):
    snapshots=list(state.recovery_check_snapshots)
    state.recovery_check_snapshots.clear()
    if state.daily_recovery_count!=1: return []
    for shot in snapshots:
        if state.disease_state==DISEASE_NONE: break
        if shot['direction']!=state.disease_state or shot['episode']!=state.disease_episode: continue
        if roll_probability(shot['probability'],rng):
            event=apply_stable_return(state)
            state.morning_disease_events.append(event)
            return ['deferred_recovery']
    return []


def advance_disease_day(state):
    if state.disease_state!=DISEASE_NONE:
        elapsed=max(0,state.day-state.disease_last_day)
        state.disease_days += elapsed
        state.recovery_days_remaining=max(0,state.recovery_days_remaining-elapsed)
    state.disease_last_day=state.day
    state.daily_recovery_count=0
    state.recovery_check_snapshots.clear()


def apply_disease_entry(state):
    if state.disease_state != DISEASE_NONE or abs(state.mood)<60: return None
    state.disease_state = DISEASE_MANIA if state.mood>0 else DISEASE_DEPRESSION
    state.disease_stage = 1
    state.disease_episode += 1
    state.disease_days = state.disease_turns = 0
    state.disease_last_day = state.day
    state.recovery_days_remaining, state.recovery_rounds_remaining = 7,50
    state.man = state.dep = 0.0
    state.disease_mood_baseline = state.mood
    state.recovery_check_snapshots.clear()
    change_disease_pow(state,-5)
    return record_disease_change(state,'enter_'+mood_state(state),random_event=True)


def apply_stable_return(state):
    if state.disease_state == DISEASE_NONE: return None
    old = mood_state(state)
    state.mood = (state.man-state.dep)/4.0
    state.man /= 2.0
    state.dep /= 2.0
    state.disease_stage = max(0,state.disease_stage-1)
    state.daily_recovery_count += 1
    if not state.disease_stage:
        state.disease_state = DISEASE_NONE
        state.man = state.dep = 0.0
        state.recovery_days_remaining = state.recovery_rounds_remaining = 0
        state.recovery_check_snapshots.clear()
        change_disease_pow(state,5)
    state.disease_mood_baseline = state.mood
    update_man_dep_after_mood_delta(state,0)
    return 'recover_'+old+'_to_'+mood_state(state)


def apply_disease_switch(state):
    if state.disease_state == DISEASE_NONE: return None
    state.recovery_check_snapshots.clear()
    state.disease_state = DISEASE_DEPRESSION if state.disease_state == DISEASE_MANIA else DISEASE_MANIA
    state.disease_stage = min(3,state.disease_stage+1)
    state.mood = abs(state.mood)/4.0 * (1 if state.disease_state==DISEASE_MANIA else -1)
    state.man /= 2.0
    state.dep /= 2.0
    reset_disease_baseline(state)
    extend_recovery_wait(state)
    change_disease_pow(state,-5)
    return record_disease_change(state,'switch_to_'+mood_state(state),random_event=True)


def sleep_factor(state, quality=SLEEP_QUALITY_GOOD):
    factor = pow_sleep_factor(state)
    if getattr(state, "good_routine", False):
        factor -= 0.025
    if quality == SLEEP_QUALITY_POOR:
        factor += .025
    elif quality == SLEEP_QUALITY_EXCELLENT:
        factor -= .025
    if emotion_layers(state, EMOTION_DISTRACTION):
        factor = 1 - (1 - factor) * 1.25
    if emotion_layers(state, EMOTION_EXCITEMENT):
        factor = 1 - (1 - factor) * .75
    return max(.85, factor)


def pow_sleep_factor(state):
    p=effective_attribute(state,'pow')
    return 1-(1+.153711*p-.000131982*p*p)/100.0


def apply_exercise_mood_return(state, rank):
    offset = {RESULT_SUCCESS: 0, RESULT_HARD_SUCCESS: .025,
              RESULT_BIG_SUCCESS: .05}.get(rank)
    if offset is None:
        return 0
    before = state.mood
    state.mood = state.mood * (pow_sleep_factor(state) - offset)
    update_man_dep_after_mood_delta(state,0)
    return state.mood - before


def apply_sleep_recovery(state, quality=SLEEP_QUALITY_GOOD):
    before=state.mood
    factor=sleep_factor(state,quality)
    state.mood *= factor
    update_man_dep_after_mood_delta(state,0)
    return dict(before=before,after=state.mood,factor=factor)


def process_disease_end_turn_checks(state, rng=None):
    if state.disease_state == DISEASE_NONE:
        return [apply_disease_entry(state)] if roll_enter_disease(state,rng) else []
    state.disease_turns += 1
    amount = 2 if abs(state.mood)<=30 else 1 if abs(state.mood)<60 else 0
    state.recovery_rounds_remaining = max(0,state.recovery_rounds_remaining-amount)
    direction = 1 if state.disease_state==DISEASE_MANIA else -1
    if recovery_eligible(state):
        if state.daily_recovery_count == 0:
            if roll_probability(stable_probability(state),rng):
                return [apply_stable_return(state)]
        else:
            state.recovery_check_snapshots.append(RevertableDict(mood=state.mood, probability=stable_probability(state), direction=state.disease_state,
                                                               episode=state.disease_episode))
    reverse = direction*state.mood<=-60
    if reverse and (abs(state.mood)>=100 or recovery_wait_complete(state)):
        return [apply_disease_switch(state)]
    if direction*state.mood>=60 and state.disease_stage<3 and roll_enter_disease(state,rng):
        state.recovery_check_snapshots.clear()
        state.disease_stage += 1
        state.mood /= 4.0
        if state.disease_state==DISEASE_MANIA: state.man /= 2.0
        else: state.dep /= 2.0
        reset_disease_baseline(state)
        extend_recovery_wait(state)
        change_disease_pow(state,-5)
        return [record_disease_change(state,'deepen_'+mood_state(state),random_event=True)]
    if roll_switch_disease(state,rng): return [apply_disease_switch(state)]
    return []


def maybe_trigger_disease_random_event(state, rng=None):
    return state.disease_event_queue.pop(0) if state.disease_event_queue else None


def _counter_step(counter_dict, attr, threshold):
    rewards = counter_dict[attr] // threshold
    counter_dict[attr] = counter_dict[attr] % threshold
    return rewards


def add_dice_growth_progress(state, attr, amount):
    ensure_second_stage_state(state)
    state.dice_growth_progress[attr] += int(amount)
    return state.dice_growth_progress[attr]


def add_growth_reward_pending(state, attr, count=1):
    ensure_second_stage_state(state)
    state.growth_reward_pending[attr] += int(count)
    return state.growth_reward_pending[attr]


def add_degradation_progress(state, attr, amount):
    ensure_second_stage_state(state)
    state.degradation_progress[attr] += int(amount)
    return process_degradation_threshold(state, attr)


def process_degradation_threshold(state, attr):
    ensure_second_stage_state(state)
    gained = state.degradation_progress[attr] // 6
    state.degradation_progress[attr] %= 6
    state.degradation_penalty_pending[attr] += gained
    return gained


def _count_attribute_bonuses(state,attr):
    return sum(1 for item in state.attribute_bonuses[attr] if (item.get('value',0) if isinstance(item,dict) else item)!=0)


def attribute_gain_capacity(state, attr):
    """Negative or temporary effects cannot create banked positive overflow."""
    positive = max(0, state.formal_attributes.get(attr, 0)) + max(0, state.attribute_values.get(attr, 0))
    for item in state.attribute_bonuses.get(attr, ()):
        positive += max(0, item.get("value", 0) if isinstance(item, dict) else item)
    return max(0, ATTRIBUTE_CAP - positive)


def add_attribute_bonus(state, attr, amount):
    ensure_second_stage_state(state)
    amount = int(amount)
    accepted = min(amount, attribute_gain_capacity(state, attr)) if amount > 0 else amount
    for _ in range(abs(accepted)):
        state.attribute_bonuses[attr].append(RevertableDict(value=1 if amount >= 0 else -1, source="second_stage"))
    if amount > 0:
        state.attribute_bonus_gain_counters[attr] += amount
        rewards = _counter_step(state.attribute_bonus_gain_counters, attr, 12)
        if rewards:
            add_growth_reward_pending(state, attr, rewards)
    return current_attribute(state, attr)


def gain_attribute_bonus(state, attr, base_probability, rng=None):
    probability = base_probability * (0.5 ** _count_attribute_bonuses(state, attr))
    if roll_probability(probability, rng):
        add_attribute_bonus(state, attr, 1)
        return True
    return False


def add_attribute_value(state, attr, amount):
    ensure_second_stage_state(state)
    accepted = min(int(amount), attribute_gain_capacity(state, attr)) if amount > 0 else int(amount)
    state.attribute_values[attr] += accepted
    if amount > 0:
        state.attribute_value_gain_counters[attr] += int(amount)
        rewards = _counter_step(state.attribute_value_gain_counters, attr, 6)
        if rewards:
            add_growth_reward_pending(state, attr, rewards)
    return current_attribute(state, attr)


def add_formal_attribute(state, attr, amount):
    ensure_second_stage_state(state)
    before = int(state.formal_attributes.get(attr, 0))
    before_max = health_max(state)
    accepted = min(int(amount), attribute_gain_capacity(state, attr)) if amount > 0 else int(amount)
    state.formal_attributes[attr] = int(clamp(before + accepted, 0, ATTRIBUTE_CAP))
    if attr == "con":
        change_health(state, health_max(state) - before_max)
    if amount > 0:
        state.formal_attribute_gain_counters[attr] += int(amount)
        rewards = _counter_step(state.formal_attribute_gain_counters, attr, 3)
        if rewards:
            add_growth_reward_pending(state, attr, rewards)
    elif amount < 0:
        lost = before - state.formal_attributes[attr]
        if lost:
            state.degradation_penalty_pending[attr] += lost
    return current_attribute(state, attr)


def process_small_rest(state, rng=None):
    rng = _rng(rng)
    ensure_second_stage_state(state)
    events = []
    for attr in ATTRIBUTES:
        bonuses = list(state.attribute_bonuses[attr])
        remaining = RevertableList()
        state.attribute_bonuses[attr] = remaining
        for bonus in bonuses:
            roll = rng.random()
            if roll < 0.25:
                events.append("bonus_lost:{}".format(attr))
            elif roll < 0.75:
                remaining.append(bonus)
            else:
                add_attribute_value(state, attr, bonus.get("value", 1) if isinstance(bonus, dict) else bonus)
                events.append("bonus_to_value:{}".format(attr))
        state.attribute_bonuses[attr] = RevertableList(remaining)
    events.extend(process_dice_growth_progress_on_small_rest(state))
    events.extend(clear_training_fatigue_on_sleep(state))
    return events


def process_large_rest(state, rng=None):
    rng = _rng(rng)
    ensure_second_stage_state(state)
    events = []
    for attr in ATTRIBUTES:
        values = int(state.attribute_values[attr])
        if values <= 0:
            continue
        state.attribute_values[attr] = 0
        kept = 0
        for _ in range(values):
            roll = rng.random()
            if roll < (1.0 / 3.0):
                add_formal_attribute(state, attr, 1)
                events.append("value_to_formal:{}".format(attr))
            elif roll < (5.0 / 6.0):
                kept += 1
                state.attribute_values[attr] = kept
            else:
                add_degradation_progress(state, attr, 1)
                events.append("value_lost:{}".format(attr))
        state.attribute_values[attr] = kept
    events.extend(process_temporary_enchant_decay(state, rng))
    return events


def process_dice_growth_progress_on_small_rest(state):
    ensure_second_stage_state(state)
    events = []
    for attr in ATTRIBUTES:
        gained = state.dice_growth_progress[attr] // GROWTH_THRESHOLD
        state.dice_growth_progress[attr] %= GROWTH_THRESHOLD
        if gained:
            add_growth_reward_pending(state, attr, gained)
            events.append("growth_reward_pending:{}".format(attr))
    return events


def _weighted_choice(weighted_items, rng=None):
    rng = _rng(rng)
    total = sum(weight for _, weight in weighted_items)
    if total <= 0:
        return weighted_items[0][0] if weighted_items else None
    roll = rng.uniform(0, total)
    running = 0
    for item, weight in weighted_items:
        running += weight
        if roll <= running:
            return item
    return weighted_items[-1][0]


def _random_new_die_spec(attr, rng=None):
    specs = NEW_DIE_SPECS.get(attr, NEW_DIE_SPECS["str"])
    sides, low, high, _weight = _weighted_choice([(spec, spec[3]) for spec in specs], rng)
    return sides, _rng(rng).randint(low, high)


def _face_value_for_band(cap, band, rng=None):
    rng = _rng(rng)
    cap = max(1, int(cap))
    if band == "high":
        low = int(math.ceil(cap * 0.7))
        high = cap
    elif band == "mid":
        low = int(math.ceil(cap * 0.4))
        high = int(math.floor(cap * 0.7))
    else:
        low = int(math.ceil(cap * 0.1))
        high = int(math.floor(cap * 0.4))
    low = int(clamp(low, 1, cap))
    high = int(clamp(high, low, cap))
    return rng.randint(low, high)


def _replacement_face_value(card_type, sides, rng=None):
    weights = REPLACEMENT_FACE_BAND_WEIGHTS[card_type]
    band = _weighted_choice(list(weights.items()), rng)
    return _face_value_for_band(sides, band, rng)


def replacement_face_value(card, die):
    """Read the fixed value; retain already-revealed legacy cards from saves."""
    if "new_face_value" in card:
        return card["new_face_value"]
    values = card.get("new_face_values")
    return values[str(len(die.faces))]


def _increase_face_amount(card_type, rng=None):
    weights = INCREASE_FACE_AMOUNT_WEIGHTS[card_type]
    return _weighted_choice(list(weights.items()), rng)


def _card_parameter(card_type, rng=None, attr=None, state=None):
    rng = _rng(rng)
    if card_type == "add_new_die":
        sides, face_total = _random_new_die_spec(attr or "str", rng)
        return {"die_sides": sides, "face_total": face_total}
    if card_type in ("replace_random_face_random_die", "replace_random_face_chosen_die", "replace_chosen_face_chosen_die"):
        sides = max(len(die.faces) for die in state.dice_for(attr))
        return {"new_face_value": _replacement_face_value(card_type, sides, rng)}
    if card_type in ("increase_random_face_random_die", "increase_random_face_chosen_die", "increase_chosen_face"):
        return {"increase_amount": _increase_face_amount(card_type, rng)}
    if card_type in DECREASE_FACE_AMOUNT_WEIGHTS:
        return {'decrease_amount': _weighted_choice(list(DECREASE_FACE_AMOUNT_WEIGHTS[card_type].items()), rng)}
    return {}


def _card(card_type, rng=None, attr=None, state=None):
    card = {"type": card_type}
    card.update(_card_parameter(card_type, rng, attr, state))
    return card


def legal_growth_reward_types(state, attr):
    return [card_type for card_type in GROWTH_REWARD_TYPES if is_growth_reward_legal(state, attr, {"type": card_type})]


def legal_degradation_penalty_types(state, attr):
    return [card_type for card_type in DEGRADATION_PENALTY_TYPES if is_degradation_penalty_legal(state, attr, {"type": card_type})]


def build_growth_reward_card(state, attr, card_type, rng=None):
    return _card(card_type, rng, attr, state)


def build_degradation_penalty_card(state, attr, card_type, rng=None):
    return _card(card_type, rng, attr, state)


def draw_cards_from_types(types, draw_count, rng=None, weights=None, state=None, attr=None):
    rng = _rng(rng)
    if not types:
        return []
    if weights:
        weighted = [(card_type, int(weights.get(card_type, 0))) for card_type in types if int(weights.get(card_type, 0)) > 0]
        if weighted:
            return [_card(_weighted_choice(weighted, rng), rng, attr, state) for _ in range(draw_count)]
    return [_card(rng.choice(types), rng, attr, state) for _ in range(draw_count)]


def draw_growth_reward_cards(state, attr, draw_count=3, rng=None):
    return draw_cards_from_types(legal_growth_reward_types(state, attr), draw_count, rng, GROWTH_REWARD_WEIGHTS, state, attr)


def draw_degradation_penalty_cards(state, attr, draw_count=3, rng=None):
    return draw_cards_from_types(legal_degradation_penalty_types(state, attr), draw_count, rng, DEGRADATION_PENALTY_WEIGHTS, state, attr)


def card_label(card):
    return CARD_TYPE_LABELS.get(card.get("type"), str(card.get("type", "")))



def card_description(card):
    card_type = card.get("type")
    if card_type == "add_new_die":
        sides = int(card.get("die_sides", 0))
        face_total = int(card.get("face_total", 0))
        if sides and face_total:
            return "获得一个骰面总和为{}的{}面骰。".format(face_total, sides)
        return "获得一颗新的属性骰；奖励结算时会确定骰型和骰面总和。"
    if card_type == "upgrade_random_die_type":
        return "随机一颗可升级的属性骰提升至下一骰型，新增两面分别取原骰的最小值和最大值。"
    if card_type == "upgrade_chosen_die_type":
        return "选择一颗可升级的属性骰提升至下一骰型，新增两面分别取原骰的最小值和最大值。"
    if card_type in ("replace_random_face_random_die", "replace_random_face_chosen_die", "replace_chosen_face_chosen_die"):
        values = card.get("new_face_values", {})
        if "new_face_value" in card:
            preview = "数值为{}".format(card["new_face_value"])
        elif len(values) > 1:
            preview = "；".join("d{}：{}".format(sides, values[sides]) for sides in sorted(values, key=int))
        else:
            preview = "数值为{}".format(next(iter(values.values())) if values else card.get("new_face_value", 1))
        if card_type == "replace_random_face_random_die":
            target = "一颗随机骰子的随机骰面"
        if card_type == "replace_random_face_chosen_die":
            target = "一个选定骰子的随机骰面"
        if card_type == "replace_chosen_face_chosen_die":
            target = "一个选定骰子的选定骰面"
        return "新骰面（{}），替换{}。".format(preview, target)
    if card_type in ("increase_random_face_random_die", "increase_random_face_chosen_die", "increase_chosen_face"):
        amount = int(card.get("increase_amount", 1))
        if card_type == "increase_random_face_random_die":
            target = "随机骰子的随机骰面"
        elif card_type == "increase_random_face_chosen_die":
            target = "选定骰子的随机骰面"
        else:
            target = "选定骰子的选定骰面"
        return "使{} +{}。".format(target, amount)
    if card_type == "add_light_enchant":
        return "随机为一颗可用骰子添加轻盈。"
    if card_type == "add_swift_enchant":
        return "随机为一颗可用骰子添加奖励骰状态。"
    if card_type == "clear_negative_enchant":
        return "清除一颗选定骰子的负面状态。"
    if card_type == "convert_negative_enchant":
        return "将一颗选定骰子的负面状态转化为正面状态。"
    if card_type == "seal_die":
        return "封印一颗骰子，使其暂时不可用于检定。"
    if card_type == "shackle_die":
        return "为一颗骰子添加枷锁；检定时会优先被吸入骰组。"
    if card_type == "add_heavy_enchant":
        return "为一颗骰子添加沉重，提高使用成本。"
    if card_type == "add_sluggish_enchant":
        return "为一颗骰子添加迟滞，投掷时取较低结果。"
    if card_type == "downgrade_die_type":
        return "随机一颗可降级的STR／DEX／INT骰降低至下一骰型，最低d4；移除两个最低骰面，其余面值不超过新骰型上限。"
    if card_type in DECREASE_FACE_AMOUNT_WEIGHTS:
        target = {'decrease_random_face':'随机骰子的随机骰面', 'decrease_random_face_chosen_die':'选定骰子的随机骰面', 'decrease_chosen_face':'选定骰子的选定骰面'}[card_type]
        return "使{} -{}，最低不低于 1。".format(target, card.get('decrease_amount',1))
    return card_label(card)


def card_needs_die_choice(card):
    return card.get("type") in (
        "upgrade_chosen_die_type",
        "replace_random_face_chosen_die",
        "replace_chosen_face_chosen_die",
        "increase_random_face_chosen_die",
        "increase_chosen_face",
        "clear_negative_enchant",
        "convert_negative_enchant",
        "decrease_chosen_face",
        "decrease_random_face_chosen_die",
    )


def card_needs_face_choice(card):
    return card.get("type") in ("replace_chosen_face_chosen_die", "increase_chosen_face", "decrease_chosen_face")


def pending_growth_reward_attrs(state):
    ensure_second_stage_state(state)
    return [
        attr
        for attr in ATTRIBUTES
        if int(state.growth_reward_pending.get(attr, 0)) > 0 and legal_growth_reward_types(state, attr)
    ]


def pending_degradation_penalty_attrs(state):
    ensure_second_stage_state(state)
    return [
        attr
        for attr in ATTRIBUTES
        if int(state.degradation_penalty_pending.get(attr, 0)) > 0 and legal_degradation_penalty_types(state, attr)
    ]


def draw_pending_growth_reward_cards(state, attr, draw_count=3, rng=None):
    """Draw choices for one pending dice growth reward without consuming it."""
    if int(state.growth_reward_pending.get(attr, 0)) <= 0:
        return []
    return draw_growth_reward_cards(state, attr, draw_count, rng)


def draw_pending_degradation_penalty_cards(state, attr, draw_count=3, rng=None):
    """Draw choices for one pending degradation penalty without consuming it."""
    if int(state.degradation_penalty_pending.get(attr, 0)) <= 0:
        return []
    return draw_degradation_penalty_cards(state, attr, draw_count, rng)


def dice_type_change_candidates(state, attr, upgrade=True):
    """CON/POW have fixed types; only documented STR/DEX/INT steps apply."""
    if attr not in ALLOCATED_ATTRIBUTES:
        return []
    sides = (4, 6, 8, 10) if upgrade else (6, 8, 10, 12)
    return [die for die in state.dice_for(attr) if len(die.faces) in sides]


def growth_reward_face_indices(die, card):
    if card.get('type') in DECREASE_FACE_AMOUNT_WEIGHTS:
        return [i for i, value in enumerate(die.faces) if value>1]
    if card.get("type") in INCREASE_FACE_AMOUNT_WEIGHTS:
        return [i for i, value in enumerate(die.faces) if value < len(die.faces)]
    return list(range(len(die.faces)))


def growth_reward_dice_candidates(state, attr, card):
    kind = card.get("type")
    if kind in ("upgrade_random_die_type", "upgrade_chosen_die_type"):
        return dice_type_change_candidates(state, attr)
    dice = state.dice_for(attr)
    if kind in INCREASE_FACE_AMOUNT_WEIGHTS:
        return [die for die in dice if growth_reward_face_indices(die, card)]
    if kind in DECREASE_FACE_AMOUNT_WEIGHTS:
        return [die for die in dice if growth_reward_face_indices(die, card)]
    if kind in ("clear_negative_enchant", "convert_negative_enchant"):
        return [die for die in dice if die.enchantment in NEGATIVE_ENCHANTMENTS]
    return dice


def is_growth_reward_legal(state, attr, reward_card):
    dice = state.dice_for(attr)
    card_type = reward_card.get("type")
    if card_type == "add_new_die":
        if len(dice) >= DICE_POOL_LIMITS.get(attr, 0):
            return False
        if "die_sides" in reward_card and "face_total" in reward_card:
            return any(reward_card["die_sides"] == sides and low <= reward_card["face_total"] <= high
                       for sides, low, high, weight in NEW_DIE_SPECS[attr])
        return True
    if card_type in ("upgrade_random_die_type", "upgrade_chosen_die_type"):
        candidates = dice_type_change_candidates(state, attr)
        if card_type == "upgrade_chosen_die_type" and reward_card.get("die_id"):
            return _chosen_die(state, attr, reward_card) in candidates
        return bool(candidates)
    if card_type in INCREASE_FACE_AMOUNT_WEIGHTS:
        candidates = growth_reward_dice_candidates(state, attr, reward_card)
        if card_needs_die_choice(reward_card) and reward_card.get("die_id"):
            die = _chosen_die(state, attr, reward_card)
            if die not in candidates:
                return False
            if "face_index" in reward_card:
                return reward_card["face_index"] in growth_reward_face_indices(die, reward_card)
        return bool(candidates)
    if card_type in ("replace_random_face_random_die", "replace_random_face_chosen_die", "replace_chosen_face_chosen_die"):
        return bool(dice)
    if card_type in ("add_light_enchant", "add_swift_enchant"):
        return bool(dice)
    if card_type in ("clear_negative_enchant", "convert_negative_enchant"):
        chosen = _chosen_die(state, attr, reward_card)
        if reward_card.get("die_id"):
            return chosen is not None and chosen.enchantment in NEGATIVE_ENCHANTMENTS
        return any(die.enchantment in NEGATIVE_ENCHANTMENTS for die in dice)
    return False


def is_degradation_penalty_legal(state, attr, penalty_card):
    dice = state.dice_for(attr)
    card_type = penalty_card.get("type")
    if card_type in ("seal_die", "shackle_die", "add_heavy_enchant", "add_sluggish_enchant"):
        return bool(dice)
    if card_type == "downgrade_die_type":
        return bool(dice_type_change_candidates(state, attr, upgrade=False))
    if card_type in DECREASE_FACE_AMOUNT_WEIGHTS:
        candidates=growth_reward_dice_candidates(state,attr,penalty_card)
        if penalty_card.get('die_id'):
            die=_chosen_die(state,attr,penalty_card)
            if die not in candidates: return False
            if 'face_index' in penalty_card:
                return penalty_card['face_index'] in growth_reward_face_indices(die,penalty_card)
        return bool(candidates)
    return False


def _random_die(state, attr, rng=None):
    dice = state.dice_for(attr)
    return _rng(rng).choice(dice) if dice else None




def _chosen_die(state, attr, card):
    die_id = card.get("die_id")
    if not die_id:
        return None
    die = state.find_die(die_id)
    if die is not None and die.attribute == attr:
        return die
    return None


def _chosen_or_random_die(state, attr, card, rng=None):
    die = _chosen_die(state, attr, card)
    if die is not None:
        return die
    return _random_die(state, attr, rng)


def _chosen_or_random_face_index(die, card, rng=None):
    if die is None or not die.faces:
        return None
    if "face_index" in card:
        index = int(card.get("face_index"))
        if 0 <= index < len(die.faces):
            return index
    return _rng(rng).randrange(len(die.faces))


def _next_die_id(state, attr):
    return "{}_{}".format(attr, len(state.dice_for(attr)) + 1)


def generate_die_faces_with_total(sides, face_total, rng=None):
    rng = _rng(rng)
    sides = int(sides)
    cap = sides
    face_total = int(clamp(int(face_total), sides, sides * cap))
    faces = [1 for _ in range(sides)]
    remaining = face_total - sides
    while remaining > 0:
        candidates = [index for index, value in enumerate(faces) if value < cap]
        if not candidates:
            break
        index = rng.choice(candidates)
        faces[index] += 1
        remaining -= 1
    return faces


def new_die_faces_for_attribute(attr, reward_card=None, rng=None):
    reward_card = reward_card or {}
    if "die_sides" in reward_card and "face_total" in reward_card:
        return generate_die_faces_with_total(reward_card["die_sides"], reward_card["face_total"], rng)
    sides, face_total = _random_new_die_spec(attr, rng)
    return generate_die_faces_with_total(sides, face_total, rng)


def apply_growth_reward(state, attr, reward_card, rng=None):
    ensure_second_stage_state(state)
    before_cap=energy_max(state)
    rng = _rng(rng)
    card_type = reward_card.get("type")
    if not is_growth_reward_legal(state, attr, reward_card):
        return {"applied": False, "type": card_type}
    if card_type == "add_new_die":
        state.dice_pool.append(RMDice(_next_die_id(state, attr), attr, new_die_faces_for_attribute(attr, reward_card, rng)))
    elif card_type in ("upgrade_random_die_type", "upgrade_chosen_die_type"):
        die = (rng.choice(dice_type_change_candidates(state, attr))
               if card_type == "upgrade_random_die_type" else _chosen_die(state, attr, reward_card))
        if die is None:
            return {"applied": False, "type": card_type, "reason": "missing_die_choice"}
        die.faces.extend((min(die.faces), max(die.faces)))
    elif card_type in ("replace_random_face_random_die", "replace_random_face_chosen_die", "replace_chosen_face_chosen_die"):
        if card_type == "replace_random_face_random_die":
            die = _random_die(state, attr, rng)
        else:
            die = _chosen_die(state, attr, reward_card)
            if die is None:
                return {"applied": False, "type": card_type, "reason": "missing_die_choice"}
        idx = _chosen_or_random_face_index(die, reward_card, rng)
        if idx is None:
            return {"applied": False, "type": card_type}
        die.faces[idx] = int(clamp(int(replacement_face_value(reward_card, die)), 1, len(die.faces)))
    elif card_type in ("increase_random_face_random_die", "increase_random_face_chosen_die", "increase_chosen_face"):
        if card_type == "increase_random_face_random_die":
            die = rng.choice(growth_reward_dice_candidates(state, attr, reward_card))
        else:
            die = _chosen_die(state, attr, reward_card)
            if die is None:
                return {"applied": False, "type": card_type, "reason": "missing_die_choice"}
        indices = growth_reward_face_indices(die, reward_card)
        idx = reward_card.get("face_index")
        if idx is None and card_type != "increase_chosen_face":
            idx = rng.choice(indices)
        if idx not in indices:
            return {"applied": False, "type": card_type}
        die.faces[idx] = int(clamp(die.faces[idx] + int(reward_card.get("increase_amount", 1)), 1, len(die.faces)))
    elif card_type == "add_light_enchant":
        die = _random_die(state, attr, rng)
        if die is None:
            return {"applied": False, "type": card_type}
        set_die_enchantment(die, ENCHANT_LIGHT, replace=True)
    elif card_type == "add_swift_enchant":
        die = _random_die(state, attr, rng)
        if die is None:
            return {"applied": False, "type": card_type}
        set_die_enchantment(die, ENCHANT_SWIFT, replace=True)
    elif card_type == "clear_negative_enchant":
        die = _chosen_die(state, attr, reward_card)
        if die is None or die.enchantment not in NEGATIVE_ENCHANTMENTS:
            return {"applied": False, "type": card_type, "reason": "missing_die_choice"}
        clear_die_enchantment(die)
    elif card_type == "convert_negative_enchant":
        die = _chosen_die(state, attr, reward_card)
        if die is None or die.enchantment not in NEGATIVE_ENCHANTMENTS:
            return {"applied": False, "type": card_type, "reason": "missing_die_choice"}
        set_die_enchantment(die, rng.choice(POSITIVE_ENCHANTMENTS), replace=True)
    if attr == "con": sync_energy_cap(state,before_cap)
    return {"applied": True, "type": card_type}


def apply_pending_growth_reward(state, attr, reward_card, rng=None):
    """Apply one selected pending growth reward card and consume one pending count."""
    ensure_second_stage_state(state)
    if int(state.growth_reward_pending.get(attr, 0)) <= 0:
        return {"applied": False, "type": reward_card.get("type"), "attr": attr, "reason": "no_pending_reward"}
    result = apply_growth_reward(state, attr, reward_card, rng)
    result["attr"] = attr
    if result.get("applied"):
        state.growth_reward_pending[attr] = max(0, int(state.growth_reward_pending[attr]) - 1)
    return result


def apply_degradation_penalty(state, attr, penalty_card, rng=None):
    ensure_second_stage_state(state)
    before_cap=energy_max(state)
    rng = _rng(rng)
    card_type = penalty_card.get("type")
    if not is_degradation_penalty_legal(state, attr, penalty_card):
        return {"applied": False, "type": card_type}
    die = None
    if card_type in ("seal_die", "shackle_die", "add_heavy_enchant", "add_sluggish_enchant"):
        die = _random_die(state, attr, rng)
    elif card_type == "downgrade_die_type":
        die = rng.choice(dice_type_change_candidates(state, attr, upgrade=False))
    elif card_type == "decrease_random_face":
        die = rng.choice(growth_reward_dice_candidates(state,attr,penalty_card))
    elif card_type in ("decrease_chosen_face", "decrease_random_face_chosen_die"):
        die = _chosen_die(state, attr, penalty_card)
        if die is None:
            return {"applied": False, "type": card_type, "reason": "missing_die_choice"}
    if die is None:
        return {"applied": False, "type": card_type}
    if card_type == "seal_die":
        set_die_enchantment(die, ENCHANT_SEAL, replace=True)
    elif card_type == "shackle_die":
        set_die_enchantment(die, ENCHANT_SHACKLE, replace=True)
    elif card_type == "add_heavy_enchant":
        set_die_enchantment(die, ENCHANT_HEAVY, replace=True)
    elif card_type == "add_sluggish_enchant":
        set_die_enchantment(die, ENCHANT_SLUGGISH, replace=True)
    elif card_type == "downgrade_die_type":
        for _ in range(2):
            die.faces.remove(min(die.faces))
        die.faces = RevertableList(min(value, len(die.faces)) for value in die.faces)
    elif card_type in DECREASE_FACE_AMOUNT_WEIGHTS:
        indices = growth_reward_face_indices(die,penalty_card)
        idx = penalty_card.get('face_index') if card_type=='decrease_chosen_face' else rng.choice(indices)
        if idx not in indices:
            return {"applied": False, "type": card_type}
        die.faces[idx] = max(1, die.faces[idx] - int(penalty_card.get('decrease_amount',1)))
    if attr == "con": sync_energy_cap(state,before_cap)
    return {"applied": True, "type": card_type}


def apply_pending_degradation_penalty(state, attr, penalty_card, rng=None):
    """Apply one selected pending degradation penalty card and consume one pending count."""
    ensure_second_stage_state(state)
    if int(state.degradation_penalty_pending.get(attr, 0)) <= 0:
        return {"applied": False, "type": penalty_card.get("type"), "attr": attr, "reason": "no_pending_penalty"}
    result = apply_degradation_penalty(state, attr, penalty_card, rng)
    result["attr"] = attr
    if result.get("applied"):
        state.degradation_penalty_pending[attr] = max(0, int(state.degradation_penalty_pending[attr]) - 1)
    return result


def set_die_enchantment(die, enchantment, temporary=False, replace=False):
    if die is None:
        return None
    if die.enchantment is not None and not replace:
        return None
    die.enchantment = enchantment
    die.temporary = bool(temporary)
    die.rest_age = 0
    return die


def clear_die_enchantment(die):
    die.enchantment = None
    die.temporary = False
    die.rest_age = 0
    return die


def process_temporary_enchant_decay(state, rng=None):
    ensure_second_stage_state(state)
    rng = _rng(rng)
    removed = []
    chances = {0: 0.30, 1: 0.60, 2: 0.90}
    for die in state.dice_pool:
        if not getattr(die, "temporary", False) or die.enchantment is None:
            continue
        chance = chances.get(getattr(die, "rest_age", 0), 1.0)
        if rng.random() < chance:
            removed.append(die.id)
            clear_die_enchantment(die)
        else:
            die.rest_age += 1
    return removed


def apply_big_failure_degradation(state, result):
    if getattr(result,'original_rank',result.rank)!=RESULT_BIG_FAILURE or not result.attribute: return 0
    name=result.mood_state
    amount=1+int(name in (MOOD_MANIA_III,MOOD_DEPRESSION_III))
    if getattr(getattr(result,'spec',None),'additional_check',False): amount+=1
    return add_degradation_progress(state,result.attribute,amount)


def fog_probability(hidden_count):
    if hidden_count <= 0:
        return 0.30
    if hidden_count == 1:
        return 0.25
    return 0.20


def apply_fog_to_cards(cards, rng=None):
    rng = _rng(rng)
    result = []
    hidden = 0
    for card in cards:
        copied = dict(card)
        copied["fogged"] = rng.random() < fog_probability(hidden)
        if copied["fogged"]:
            hidden += 1
        result.append(copied)
    return ensure_at_least_one_visible(result, rng)


def ensure_at_least_one_visible(cards, rng=None):
    if cards and all(card.get("fogged") for card in cards):
        _rng(rng).choice(cards)["fogged"] = False
    return cards


def draw_visible_or_fogged_cards(pool, draw_count, rng=None):
    rng = _rng(rng)
    source = list(pool)
    if not source:
        return []
    drawn = [dict(rng.choice(source)) for _ in range(draw_count)]
    return apply_fog_to_cards(drawn, rng)


def fog_result_mode(growth, rng=None):
    roll = _rng(rng).random()
    limits = ((.55,'normal'),(.85,'double'),(.95,'null'),(1,'to_penalty')) if growth else ((.40,'normal'),(.70,'null'),(.90,'to_reward'),(1,'double'))
    return next(mode for limit, mode in limits if roll<limit)


def apply_random_card(state, attr, growth, rng=None):
    rng = _rng(rng)
    cards = (draw_growth_reward_cards if growth else draw_degradation_penalty_cards)(state,attr,1,rng)
    if not cards: return None
    card = cards[0]
    if card_needs_die_choice(card):
        die = rng.choice(growth_reward_dice_candidates(state,attr,card))
        card['die_id'] = die.id
        if card_needs_face_choice(card):
            card['face_index'] = rng.choice(growth_reward_face_indices(die,card))
    return (apply_growth_reward if growth else apply_degradation_penalty)(state,attr,card,rng)


def resolve_fog_reward(state, attr, reward_card, rng=None, mode=None):
    rng = _rng(rng)
    mode = mode or fog_result_mode(True,rng)
    if mode == 'normal':
        return {"mode": "normal", "result": apply_growth_reward(state, attr, reward_card, rng)}
    if mode == 'double':
        first = apply_growth_reward(state, attr, reward_card, rng)
        extra = apply_random_card(state,attr,True,rng) if first.get('applied') else None
        return {"mode": "double", "result": first, "extra": extra}
    if mode == 'null':
        return {"mode": "null", "result": None}
    penalty = apply_random_card(state,attr,False,rng)
    return {"mode": "to_penalty", "result": penalty}


def resolve_fog_penalty(state, attr, penalty_card, rng=None, mode=None):
    rng = _rng(rng)
    mode = mode or fog_result_mode(False,rng)
    if mode == 'normal':
        return {"mode": "normal", "result": apply_degradation_penalty(state, attr, penalty_card, rng)}
    if mode == 'null':
        return {"mode": "null", "result": None}
    if mode == 'to_reward':
        reward = apply_random_card(state,attr,True,rng)
        return {"mode": "to_reward", "result": reward}
    first = apply_degradation_penalty(state, attr, penalty_card, rng)
    extra = apply_random_card(state,attr,False,rng) if first.get('applied') else None
    return {"mode": "double", "result": first, "extra": extra}


def pending_card_request(state, growth, attr, rng=None):
    draw = draw_pending_growth_reward_cards if growth else draw_pending_degradation_penalty_cards
    cards = apply_fog_to_cards(draw(state,attr,3,rng),rng)
    for index, card in enumerate(cards): card['choice_index'] = index
    return RevertableDict(mode='growth' if growth else 'degradation',attr=attr,
        remaining=1 if growth else 2,cards=RevertableList(RevertableDict(card) for card in cards))


def reveal_pending_card(request, card, rng=None):
    if card.get('fogged'):
        card['fog_mode'] = fog_result_mode(request['mode']=='growth',rng)
        card['fogged'] = False
    return card


def apply_pending_card_choice(state, request, card, rng=None):
    growth = request['mode']=='growth'
    attr = request['attr']
    pending = state.growth_reward_pending if growth else state.degradation_penalty_pending
    if request['remaining']<=0 or pending[attr]<=0:
        return dict(applied=False,reason='no_pending_choice')
    if not any(item['choice_index']==card['choice_index'] for item in request['cards']):
        return dict(applied=False,reason='choice_already_consumed')
    if card.get('fog_mode'):
        resolve = resolve_fog_reward if growth else resolve_fog_penalty
        outcome = resolve(state,attr,card,rng,mode=card['fog_mode'])
        applied = outcome['mode'] in ('null','to_reward','to_penalty') or bool(outcome['result'] and outcome['result'].get('applied'))
    else:
        outcome = (apply_growth_reward if growth else apply_degradation_penalty)(state,attr,card,rng)
        applied = outcome.get('applied',False)
    if not applied: return dict(applied=False,outcome=outcome)
    request['cards'][:] = [item for item in request['cards'] if item['choice_index']!=card['choice_index']]
    request['remaining'] -= 1
    if not request['remaining']:
        pending[attr] -= 1
    else:
        legal = is_growth_reward_legal if growth else is_degradation_penalty_legal
        draw = draw_growth_reward_cards if growth else draw_degradation_penalty_cards
        for index, item in enumerate(request['cards']):
            if not legal(state,attr,item):
                replacement = draw(state,attr,1,rng)
                if replacement:
                    replacement[0].update(choice_index=item['choice_index'],fogged=item.get('fogged',False))
                    request['cards'][index] = RevertableDict(replacement[0])
    return dict(applied=True,outcome=outcome)


def start_turn(state, time_slot):
    ensure_second_stage_state(state)
    if time_slot == "late_night":
        time_slot = "late_night_1"
    if time_slot not in TIME_SLOT_LABELS:
        raise ValueError("Unknown time slot: {}".format(time_slot))
    state.current_time_slot = time_slot
    if time_slot in TIME_SLOTS:
        state.time_slot_index = TIME_SLOTS.index(time_slot)
    return {"time_slot": time_slot}


def resolve_action(state, schedule_spec):
    if state.current_time_slot not in TIME_SLOTS:
        return {"available": False, "reason": "not_action_round", "events": []}
    result = RevertableDict(schedule=schedule_spec,mood_delta=getattr(schedule_spec,"mood_delta",0),events=RevertableList())
    if getattr(schedule_spec, "check_spec", None) is not None:
        result["check"] = perform_check(state, schedule_spec.check_spec)
    return result


def end_turn(state, turn_result, rng=None):
    check=turn_result.get('check')
    if turn_result.get('time_advanced') or (check is not None and getattr(check,'time_advanced',False)):
        return check.action_settlement if check is not None else turn_result.get('settlement',dict(events=[]))
    if state.current_time_slot not in TIME_SLOTS or turn_result.get('available') is False:
        return dict(available=False,events=[])
    check=turn_result.get('check')
    if check is not None and not check.available: return dict(available=False,events=[])
    result=settle_action_round(state,turn_result.get('mood_delta',0),rng,check=check)
    result['events'] = list(turn_result.get('events',())) + list(result['events'])
    turn_result['time_advanced']=True
    turn_result['settlement']=result
    if check is not None: check.time_advanced=True
    advance_time_slot(state)
    return result


def advance_time_slot(state):
    """Finish one action; meals and sleep decisions require explicit choices."""
    ensure_second_stage_state(state)
    if state.current_time_slot not in TIME_SLOTS:
        raise ValueError("Only an action round can be advanced.")
    if state.current_time_slot.startswith("late_night_"):
        state.night_actions_completed = int(state.current_time_slot.rsplit("_", 1)[1])
    state.time_slot_index = TIME_SLOTS.index(state.current_time_slot) + 1
    start_turn(state, NEXT_TIME_SLOT[state.current_time_slot])
    return state.current_time_slot


def start_day(state):
    """Start the first day. Subsequent days must pass through sleep settlement."""
    ensure_second_stage_state(state)
    if state.current_time_slot is not None:
        raise ValueError("A day is already in progress.")
    state.time_slot_index = 0
    return start_turn(state, "breakfast")


def action_clock_progress(state):
    """Six regular holes; reveal optional night rounds only when entered."""
    ensure_second_stage_state(state)
    night_rounds = state.night_actions_completed
    if state.current_time_slot in TIME_SLOTS[6:]:
        night_rounds = max(night_rounds, TIME_SLOTS.index(state.current_time_slot) - 5)
    return (6 + night_rounds, state.time_slot_index)


def choose_meal(state, eat, special_event=None, *, food_type="盛宴", satiety=None, rng=None):
    """A meal has only eat/skip choices; authored events may hook into either."""
    ensure_second_stage_state(state)
    slot = state.current_time_slot
    if slot not in MEAL_SLOTS or not isinstance(eat, bool):
        raise ValueError("A meal requires an eat/skip choice at a meal node.")
    begin_meal_node(state)
    state.meal_choices[slot] = eat
    events = ["meal:{}:{}".format(slot, "eat" if eat else "skip")]
    if eat:
        events.extend(consume_food(state, food_type, rng=rng, satiety=satiety))
    events.extend(finish_meal_node(state, rng=rng))
    if special_event is not None:
        events.extend(special_event(state, slot, eat) or [])
    start_turn(state, NEXT_TIME_SLOT[slot])
    return {"events": events, "time_slot": state.current_time_slot}


def choose_night_snack(state, special_event=None):
    ensure_second_stage_state(state)
    if state.current_time_slot not in SLEEP_DECISIONS:
        return {"available": False, "reason": "snack_unavailable", "events": []}
    consumed_round = state.night_actions_completed + 1
    state.night_actions_completed = consumed_round
    state.meal_choices["night_snack_{}".format(consumed_round)] = True
    events = ["meal:night_snack:eat"]
    state.meal_satiety_progress = 0
    events.extend(consume_food(state, "盛宴"))
    state.meal_satiety_progress = 0
    if special_event is not None:
        events.extend(special_event(state, "night_snack", True) or [])
    next_slot = "forced_sleep" if consumed_round >= 3 else "night_break_{}".format(consumed_round)
    start_turn(state, next_slot)
    return {"available": True, "events": events, "time_slot": next_slot}


def continue_night(state):
    ensure_second_stage_state(state)
    if state.current_time_slot not in SLEEP_DECISIONS:
        raise ValueError("Continuing the night requires a sleep decision.")
    state.daytime_sleep_pending = None
    slot = "late_night_{}".format(state.night_actions_completed + 1)
    return start_turn(state, slot)


def start_deep_fatigue(state):
    ensure_second_stage_state(state)
    if state.deep_fatigue is None:
        state.fatigue_history = RevertableList()
        state.good_routine = False
        state.good_routine_streak = 0
        # Acquired day's night is night one; settle after its seventh night's sleep.
        state.deep_fatigue = RevertableDict(layers=1, first_day=state.day, last_night=state.day + 6,
                                            last_late_day=None, relapsed=False)
        return ["deep_fatigue_started"]
    return []


def wake_outcome(rank, forced_coma=False):
    """Determine skipped rounds and early waking before rolling new sleep effects."""
    if rank not in (RESULT_BIG_FAILURE, RESULT_FAILURE, RESULT_SUCCESS, RESULT_HARD_SUCCESS, RESULT_BIG_SUCCESS):
        raise ValueError("A wake check result is required.")
    if forced_coma:
        if rank == RESULT_BIG_SUCCESS:
            return {"skip_morning": 0, "early": True}
        if rank == RESULT_HARD_SUCCESS:
            return {"skip_morning": 1, "early": True}
        return {"skip_morning": 2, "early": False}
    if rank in (RESULT_SUCCESS, RESULT_HARD_SUCCESS, RESULT_BIG_SUCCESS):
        return {"skip_morning": 0, "early": True}
    return {"skip_morning": 1, "early": False}


def wake_requirement(state):
    a=clamp(state.formal_attributes['pow'],0,100)
    return a/10.0+17-250.0/(a+40)


def perform_wake_check(state, requirement=None, dice_ids=None, rng=None, bonus_die_ids=None):
    if requirement is None:
        requirement = wake_requirement(state)
    return perform_check(state, CheckSpec("pow", requirement, dice_ids, action_type=ACTION_WAKE, bonus_die_ids=bonus_die_ids), rng)


def reduce_drowsiness(state, layers=1):
    return remove_emotion(state, EMOTION_DISTRACTION, layers)


def consume_coffee(state, rng=None):
    """Coffee grants excitement after 1:1 emotion cancellation; it restores no energy."""
    ensure_second_stage_state(state)
    state.coffee_count_today = int(getattr(state, "coffee_count_today", 0)) + 1
    added = add_emotion(state, EMOTION_EXCITEMENT, 1)
    risks = (0.0, .25, .50, 1.0)
    risk = risks[min(state.coffee_count_today - 1, 3)]
    events = ["coffee", "emotion:excitement:{}".format(added)]
    if not state.palpitations and roll_probability(risk, rng):
        state.palpitations = True
        events.append("palpitations")
        if roll_probability(.5, rng):
            add_emotion(state, EMOTION_ANXIETY)
            events.append("emotion:anxiety")
    return events


def consume_alcohol(state, rng=None):
    ensure_second_stage_state(state)
    rng = _rng(rng)
    state.intoxication = min(5, int(state.intoxication) + 1)
    count = state.intoxication
    if count <= 3:
        add_emotion(state, EMOTION_CALM, 1)
    events = ["alcohol:{}".format(count)]
    if count >= 3 and rng.random() < .5:
        add_emotion(state, EMOTION_DISTRACTION, 1)
        events.append("emotion:distraction")
    factor = 1.05 if count <= 3 else 1.10
    apply_mood_delta(state, state.mood * (factor - 1.0))
    if count == 5:
        events.extend(("forced_drunk_sleep", "drunk_hospital_event_hook"))
    return events


def alcohol_check_multiplier(state, spec):
    count = int(getattr(state, "intoxication", 0))
    if count <= 0:
        return 1.0
    return (1.0, .95, .90, .85, .70, .55)[min(count, 5)]


def gain_sleep_fatigue(state):
    """Record one actual nightly receipt, after healthy-routine protection."""
    ensure_second_stage_state(state)
    state.fatigue_layers += 1
    state.fatigue_history = RevertableList(expiry for expiry in state.fatigue_history if expiry > state.day)
    events = ["sleep_fatigue_added:1"]
    if state.deep_fatigue is not None:
        state.deep_fatigue["layers"] += 1
        state.deep_fatigue["relapsed"] = True
        state.deep_fatigue["last_late_day"] = state.day - 1
        events.append("deep_fatigue_added:{}".format(state.deep_fatigue["layers"]))
    else:
        state.fatigue_history.append(state.day + 7)
        if len(state.fatigue_history) >= 3:
            events.extend(start_deep_fatigue(state))
    state.energy = min(state.energy, energy_max(state))
    return events


def settle_deep_fatigue(state, slept_day):
    disease = state.deep_fatigue
    if disease is None or slept_day < disease["last_night"]:
        return []
    state.deep_fatigue = None
    if disease["relapsed"]:
        before = state.formal_attributes["con"]
        add_formal_attribute(state, "con", -disease["layers"])
        return ["deep_fatigue_permanent_loss:{}".format(before - state.formal_attributes["con"])]
    return ["deep_fatigue_recovered"]


def settle_morning(state,rng=None):
    if state.last_morning_settled==state.day: return []
    state.last_morning_settled=state.day
    advance_disease_day(state)
    events=list(state.morning_disease_events)
    state.morning_disease_events.clear()
    events.extend(grant_morning_training_compensation(state))
    events.extend(settle_morning_mood(state,rng))
    events.extend(settle_ordinary_medicine_morning(state,rng))
    events.extend(settle_environment_diseases_morning(state,rng))
    events.extend(settle_injuries_morning(state,rng))
    events.extend(update_drug_dependence_day(state))
    generate_weather(state,rng=daily_weather_rng(state))
    return events


def finish_wake(state, result, rng=None):
    """Settle the pending wake once; ordinary action/rest counters do not advance."""
    ensure_second_stage_state(state)
    if state.current_time_slot != "wake_check" or state.sleep_pending is None:
        raise ValueError("No wake settlement is pending.")
    if isinstance(result, CheckResult):
        if not result.available:
            raise ValueError("An unavailable check cannot settle waking.")
        rank = result.rank
    else:
        rank = result
    rng = _rng(rng)
    pending = state.sleep_pending
    outcome = wake_outcome(rank, pending["forced_coma"])
    # Older saves at the waking node did not preserve the voluntary night count.
    nights = pending.get("night_actions", 3 if pending["forced_coma"] else 1)
    distraction = sum(rng.random() < .5 for _ in range(nights)) if outcome["early"] else 0
    if outcome["early"] and nights == 3:
        distraction = max(1, distraction)
    outcome.update(fatigue=1, distraction=distraction, events=[])
    if state.good_routine:
        shield = rng.random()
        if shield < .75:
            outcome.update(fatigue=0, distraction=0)
            outcome["events"].append("healthy_routine_blocked")
        if shield >= .25:
            state.good_routine = False
            state.good_routine_streak = 0
            outcome["events"].append("good_routine_spent")
    if outcome["fatigue"]:
        outcome["events"].extend(gain_sleep_fatigue(state))
    if outcome["distraction"]:
        add_emotion(state, EMOTION_DISTRACTION, outcome["distraction"])
        outcome["events"].append("emotion:distraction:{}".format(outcome["distraction"]))
    # The final late night belongs to the existing disease before it expires.
    outcome["events"].extend(settle_deep_fatigue(state, pending.get("slept_day", state.day - 1)))
    if is_dead(state):
        state.sleep_pending = None
        outcome["events"].append("death")
        return outcome
    state.energy = min(state.energy, energy_max(state))
    if isinstance(result, CheckResult) and result.rank == RESULT_BIG_FAILURE:
        apply_big_failure_degradation(state, result)
        outcome["events"].append("wake_big_failure")
    state.sleep_pending = None
    skip = outcome["skip_morning"]
    if skip:
        state.meal_choices["breakfast"] = False
    state.time_slot_index = skip
    outcome["events"].extend(settle_morning(state,rng))
    start_turn(state, ("breakfast", "morning_2", "lunch")[skip])
    return outcome


def sleep_advantage_counts(state, dice):
    rainy = state.current_weather in (WEATHER_LIGHT_RAIN, WEATHER_HEAVY_RAIN, WEATHER_STORM)
    advantage = int(rainy) + int(bool(emotion_layers(state, EMOTION_JOY))) + int(bool(state.long_emotions.get("confidence")))
    disadvantage = len(state.environment_diseases) + int(bool(emotion_layers(state, EMOTION_SADNESS)))
    disadvantage += int(bool(state.long_emotions.get("doubt"))) + int(state.current_pain > 0)
    advantage += sum(die.enchantment == ENCHANT_SWIFT for die in dice)
    disadvantage += sum(die.enchantment == ENCHANT_SLUGGISH for die in dice)
    return advantage, disadvantage


def perform_sleep_quality_check(state, rng=None, bonus_die_ids=None):
    """Special CON check: all usable dice, no attribute modifier and no energy cost."""
    ensure_second_stage_state(state)
    dice = usable_dice(state, "con")
    if not dice:
        return CheckResult(available=False, reason="no_usable_con_die", attribute="con")
    rng = _rng(rng)
    advantage_count, disadvantage_count = sleep_advantage_counts(state, dice)
    net = advantage_count - disadvantage_count
    if net > len(bonus_die_ids or ()):
        return CheckResult(available=False, reason="bonus_choice_required", attribute="con")
    rolls = [roll_die(die, rng, force_mode="normal") for die in dice]
    for step in range(abs(net)):
        if net > 0:
            chosen = bonus_die_ids[step]
            index = next((i for i, die in enumerate(dice) if die.id == chosen), None)
            if index is None:
                raise ValueError("Sleep bonus reroll die was not invested: {}".format(chosen))
        else:
            index = rng.randint(0, len(dice) - 1)
        previous = rolls[index]["value"]
        rerolled = roll_single_face(dice[index], rng)
        rolls[index]["value"] = max(previous, rerolled) if net > 0 else min(previous, rerolled)
        rolls[index]["rolls"].append(rerolled)
    dice_total = sum(item["value"] for item in rolls)
    multiplier = 1.0 + .15 * emotion_layers(state, EMOTION_DISTRACTION) - .15 * emotion_layers(state, EMOTION_EXCITEMENT)
    multiplier += .15 * int(bool(emotion_layers(state, EMOTION_CALM))) - .15 * int(bool(emotion_layers(state, EMOTION_ANXIETY)))
    multiplier -= .05 * state.current_pain
    if int(getattr(state, "trazodone_sleep_bonus_day", -1)) == state.day:
        multiplier += .15
    if getattr(state, "trazodone_withdrawal_day", None) == state.day:
        multiplier -= .075
    if state.current_weather in (WEATHER_STORM, WEATHER_BLIZZARD):
        multiplier -= .15
    if "thunder" in state.weather_overlays:
        multiplier -= .25
    elif "wind" in state.weather_overlays:
        multiplier -= .15
    combined = max(.50, multiplier) * (.85 if state.palpitations else 1.0) * alcohol_check_multiplier(state, None)
    total = dice_total
    requirement = int(math.floor(dice_max_total(dice) / 2.0))
    sleep_limits = dict(normal=math.floor(requirement/combined), hard=math.floor(2*requirement/combined), big=0, impossible=0)
    rank = result_rank(total, requirement, dice_total, dice, thresholds=sleep_limits)
    if rank in (RESULT_BIG_FAILURE, RESULT_FAILURE):
        quality = SLEEP_QUALITY_POOR
    elif rank == RESULT_SUCCESS:
        quality = SLEEP_QUALITY_GOOD
    else:
        quality = SLEEP_QUALITY_EXCELLENT
    normalized_rank = RESULT_FAILURE if rank == RESULT_BIG_FAILURE else RESULT_HARD_SUCCESS if rank == RESULT_BIG_SUCCESS else rank
    result = CheckResult(available=True, attribute="con", requirement=sleep_limits['normal'],
        base_requirement=requirement, attribute_modifier=0, dice_multiplier=combined,
        dice_total=dice_total, total=total, rank=normalized_rank, success=quality != SLEEP_QUALITY_POOR,
        energy_cost=0, dice_ids=[die.id for die in dice], dice_results=rolls, dice_count=len(dice))
    result.quality = quality
    result.thresholds = RevertableDict(sleep_limits)
    result.raw_threshold = requirement/combined
    result.raw_rank = rank
    result.advantage_count = advantage_count
    result.disadvantage_count = disadvantage_count
    result.streak_events = settle_check_streak(state, result.success, rng)
    return result


def restore_sleep_energy(state,quality,night_main,dice_total):
    before=state.energy
    if night_main:
        old=energy_max(state)
        state.next_day_energy_cap_bonus=0
        sync_energy_cap(state,old)
    maximum=energy_max(state)
    if quality==SLEEP_QUALITY_EXCELLENT:
        state.energy=maximum
    else:
        part=maximum//3 if quality==SLEEP_QUALITY_POOR else (2*maximum)//3
        state.energy=min(maximum,state.energy+dice_total+part)
    if night_main and quality==SLEEP_QUALITY_EXCELLENT:
        state.next_day_energy_cap_bonus=1
        sync_energy_cap(state,maximum)
    return dict(before=before,after=state.energy,maximum=energy_max(state))


def _downgrade_sleep_quality(quality):
    if quality == SLEEP_QUALITY_EXCELLENT:
        return SLEEP_QUALITY_GOOD
    return SLEEP_QUALITY_POOR


def begin_daytime_drunk_sleep(state, rng=None, bonus_die_ids=None):
    """Complete daytime sleep; night-only settlement is deliberately excluded."""
    ensure_second_stage_state(state)
    if state.intoxication < 3 or state.current_time_slot not in TIME_SLOTS[:6]:
        return {"available": False, "reason": "daytime_drunk_sleep_unavailable", "events": []}
    result = perform_sleep_quality_check(state, rng, bonus_die_ids)
    if not result.available:
        return {"available": False, "reason": result.reason, "events": []}
    apply_mood_delta(state, CHECK_MOOD_DELTAS[result.rank])
    quality = _downgrade_sleep_quality(result.quality)
    recovery = restore_sleep_energy(state, quality, night_main=False, dice_total=result.dice_total)
    events = ["daytime_drunk_sleep", "sleep_quality:{}".format(quality)]
    events.extend(result.streak_events)
    events.extend(clear_sleep_emotions(state))
    remaining = 3
    while remaining > 0 and state.current_time_slot in TIME_SLOTS[:6]:
        remaining -= 1
        next_slot = NEXT_TIME_SLOT[state.current_time_slot]
        while next_slot in MEAL_SLOTS:
            state.current_time_slot = next_slot
            begin_meal_node(state)
            state.meal_choices[next_slot] = False
            events.append("meal:{}:skip".format(next_slot))
            events.extend(finish_meal_node(state))
            next_slot = NEXT_TIME_SLOT[next_slot]
        start_turn(state, next_slot)
    state.daytime_sleep_pending = RevertableDict(restored=recovery['after']-recovery['before']) if state.current_time_slot in SLEEP_DECISIONS + ("forced_sleep",) else None
    return {"available": True, "sleep_quality": quality, "quality_check": result,
            "energy_before": recovery["before"], "energy_after": recovery["after"],
            "can_continue_to_next_day": state.daytime_sleep_pending is not None, "events": events}


def continue_daytime_sleep_to_next_day(state, rng=None, bonus_die_ids=None):
    """Continuing at night is a new voluntary sleep, using the normal sleep flow."""
    ensure_second_stage_state(state)
    if state.daytime_sleep_pending is None:
        return {"available": False, "reason": "no_daytime_sleep_pending", "events": []}
    return begin_sleep(state, rng, bonus_die_ids)


def begin_sleep(state, rng=None, bonus_die_ids=None):
    """Settle the old night's rest once, then wait for a free wake check if late."""
    ensure_second_stage_state(state)
    if is_dead(state):
        return {"available": False, "reason": "dead", "events": ["death"]}
    if state.current_time_slot not in SLEEP_DECISIONS + ("forced_sleep",):
        return {"available": False, "reason": "not_sleep_time", "events": []}
    on_time = state.current_time_slot == "sleep_decision"
    forced_coma = state.current_time_slot == "forced_sleep"
    night_actions = state.night_actions_completed
    slept_day = state.day
    dice = usable_dice(state, 'con')
    if not dice:
        return dict(available=False, reason='no_usable_con_die', events=[])
    advantage, disadvantage = sleep_advantage_counts(state, dice)
    if advantage-disadvantage > len(bonus_die_ids or ()):
        return dict(available=False, reason='bonus_choice_required', events=[])
    bedtime_events = settle_medication_day(state)
    quality_result = perform_sleep_quality_check(state, rng, bonus_die_ids)
    if not quality_result.available:
        return {"available": False, "reason": quality_result.reason, "events": []}
    if state.daytime_sleep_pending is not None:
        state.energy = max(0,state.energy-state.daytime_sleep_pending['restored'])
        state.daytime_sleep_pending = None
    quality = quality_result.quality
    events = bedtime_events + ["sleep", "sleep_quality:{}".format(quality)] + quality_result.streak_events
    apply_mood_delta(state, CHECK_MOOD_DELTAS[quality_result.rank] + rest_environment_mood(state,night=True))
    events.extend(process_disease_end_turn_checks(state,rng))
    event=maybe_trigger_disease_random_event(state,rng)
    if event: events.append(event)
    events.extend(end_day(state, rng, on_time=on_time, quality=quality)["events"])
    recovery = restore_sleep_energy(state, quality, night_main=True, dice_total=quality_result.dice_total)
    events.extend(clear_sleep_emotions(state, night_main=True))
    if is_dead(state):
        return {"available": True, "needs_wake_check": False, "events": events + ["death"]}
    events.extend(clear_training_fatigue_on_sleep(state))
    state.day += 1
    state.weekday = 1 + (state.weekday % 7)
    state.fatigue_history = RevertableList(expiry for expiry in state.fatigue_history if expiry > state.day)
    state.meal_choices = RevertableDict()
    state.medicine_taken_today = RevertableDict()
    state.psychiatric_extra_doses = 0
    state.coffee_count_today = 0
    state.night_actions_completed = 0
    state.night_snack_eaten = False
    state.time_slot_index = 0
    if on_time:
        events.extend(settle_morning(state,rng))
        start_turn(state, "breakfast")
    else:
        state.sleep_pending = RevertableDict(forced_coma=forced_coma, night_actions=night_actions, slept_day=slept_day)
        start_turn(state, "wake_check")
    events.append("energy_restored:{}:{}".format(recovery["before"], recovery["after"]))
    return {"available": True, "needs_wake_check": not on_time,
            "sleep_quality": quality, "quality_check": quality_result,
            "energy_before": recovery["before"], "energy_after": state.energy, "events": events}


def end_day(state, rng=None, on_time=None, quality=SLEEP_QUALITY_GOOD):
    ensure_second_stage_state(state)
    if is_dead(state):
        return {"events": ["death"]}
    if state.last_day_settled==state.day: return dict(events=[])
    state.last_day_settled=state.day
    before_cap=energy_max(state)
    events = ["sleep_recovery", "small_rest"]
    events.extend(settle_medication_day(state))
    apply_sleep_recovery(state, quality)
    # Night-only recovery: daytime rest and standalone growth settlement do not heal.
    restored = heal_health(state, health_max(state) / 40.0)
    if restored:
        events.append("health_restored:{:g}".format(restored))
    events.extend(process_small_rest(state,rng))
    events.extend(settle_deferred_recovery(state,rng))
    if state.disease_state==DISEASE_NONE:
        add_formal_attribute(state,'pow',1)
        events.append('stable_daily_pow:1')
    if hasattr(state,'reading_fatigue'): state.reading_fatigue=0
    if on_time is None:
        on_time = state.current_time_slot == "sleep_decision"
    recovering = state.deep_fatigue is not None
    if on_time:
        if state.fatigue_layers:
            events.append("sleep_fatigue_cleared")
        state.fatigue_layers = 0
        state.good_routine_streak = 0 if recovering else state.good_routine_streak + 1
    else:
        state.good_routine_streak = 0
    if state.ember is not None and not (state.disease_state == DISEASE_DEPRESSION and state.disease_stage == 3):
        state.ember = max(0, state.ember - 1)
        events.append("ember_decay:{}".format(state.ember))
    if state.bipolar_ember is not None:
        if state.disease_state in (DISEASE_MANIA, DISEASE_DEPRESSION) and state.disease_stage == 3:
            state.bipolar_ember = 180
        else:
            state.bipolar_ember = max(0, state.bipolar_ember - 1)
        events.append("bipolar_ember_decay:{}".format(state.bipolar_ember))
    if state.hunger_level > 0:
        state.hunger_level -= 1
    elif state.hunger_level < 0:
        state.hunger_level = 0
    events.extend(refresh_time_habits(state))
    events.extend(settle_nutrition_diseases(state))
    # Sunday large rest follows the complete daily small rest.
    events.extend(end_week_if_needed(state, rng)["events"])
    if on_time:
        events.extend(settle_deep_fatigue(state, state.day))
    # Late-night disease expiry waits for fatigue/protection at the waking node.
    if state.good_routine_streak >= 7:
        state.good_routine = True
    sync_energy_cap(state,before_cap)
    return {"events": events}


def end_week_if_needed(state, rng=None):
    ensure_second_stage_state(state)
    events = []
    if state.day % 7 == 0 or state.weekday == 7:
        events.append("large_rest")
        events.extend(process_large_rest(state, rng))
    return {"events": events}
