import random
import unittest

from game.systems import rm_core as rm


class FixedRandom:
    def __init__(self, randoms=None, choices=None, gauss=0.0, integers=None):
        self.randoms = iter(randoms or [])
        self.choices = iter(choices or [])
        self.gauss_value = gauss
        self.integers = iter(integers or [])

    def random(self):
        return next(self.randoms, 0.99)

    def choice(self, values):
        value = next(self.choices, None)
        return values[0] if value is None else value

    def uniform(self, low, high):
        return low + (high - low) * self.random()

    def gauss(self, mean, sigma):
        return mean + sigma * self.gauss_value

    def randint(self, low, high):
        return next(self.integers, low)


class VNextRuleTests(unittest.TestCase):
    def make_player(self):
        return rm.create_initial_character({"str": 10, "dex": 10, "int": 10}, rng=random.Random(1))

    def test_seasonal_weather_overlay_eligibility_and_rates(self):
        dry_samples = {"spring": (.9, .2, .6), "summer": (.2, .6, .9),
                       "autumn": (.9, .2, .6), "winter": (.9, .6, .2)}
        rain_samples = {"spring": (.4, .875, .975), "summer": (.2, .55, .85),
                        "autumn": (.3, .75, .95), "winter": (.4, .875, .975)}
        for season, rates in (("spring", (.30, .20, .20)), ("summer", (.10, .50, .50)),
                              ("autumn", (.25, .25, .25)), ("winter", (.25, .15, .30))):
            bases = [(weather, [.99, sample]) for weather, sample in
                     zip((rm.WEATHER_SUNNY, rm.WEATHER_CLOUDY, rm.WEATHER_OVERCAST), dry_samples[season])]
            for level, weather in enumerate((rm.WEATHER_LIGHT_RAIN, rm.WEATHER_HEAVY_RAIN, rm.WEATHER_STORM)):
                bases.append((weather, [0, rain_samples[season][level]] + ([.9] if season == "winter" else [])))
            if season == "winter":
                bases.extend((weather, [0, rain_samples[season][level], .1]) for level, weather in
                             enumerate((rm.WEATHER_LIGHT_SNOW, rm.WEATHER_HEAVY_SNOW, rm.WEATHER_BLIZZARD)))
            for weather, prefix in bases:
                fog = weather in (rm.WEATHER_OVERCAST, rm.WEATHER_LIGHT_RAIN, rm.WEATHER_LIGHT_SNOW)
                snow = weather in (rm.WEATHER_LIGHT_SNOW, rm.WEATHER_HEAVY_SNOW, rm.WEATHER_BLIZZARD)
                thunder = weather in (rm.WEATHER_HEAVY_RAIN, rm.WEATHER_STORM) or season == "spring" and weather == rm.WEATHER_LIGHT_RAIN
                rolls = ([('fog', rates[0])] if fog else [])
                rolls += [('wind', .15)] if snow else ([('thunder', rates[1]), ('wind', rates[2])] if thunder else [])
                for hit in (False, True):
                    with self.subTest(season=season, weather=weather, hit=hit):
                        rng = FixedRandom(randoms=prefix + [rate - .000001 if hit else rate for _, rate in rolls])
                        result = rm.generate_weather(self.make_player(), season=season, rng=rng)
                        expected = [name for name, _ in rolls] if hit else []
                        if 'thunder' in expected: expected.remove('wind')
                        self.assertEqual((result['weather'], result['overlays']), (weather, tuple(expected)))
                        self.assertEqual(list(rng.randoms), [])

    def test_thunder_and_wind_roll_independently_before_thunder_covers_wind(self):
        for season, intensity, thunder_rate, wind_rate in (("spring", .875, .20, .20),
                ("summer", .55, .50, .50), ("autumn", .75, .25, .25), ("winter", .875, .15, .30)):
            probabilities = {'thunder': 0, 'wind': 0, 'none': 0}
            for thunder_hit in (False, True):
                for wind_hit in (False, True):
                    prefix = [0, intensity] + ([.9] if season == 'winter' else [])
                    rng = FixedRandom(randoms=prefix + [0 if thunder_hit else .99, 0 if wind_hit else .99])
                    result = rm.generate_weather(self.make_player(), season=season, rng=rng)
                    expected = 'thunder' if thunder_hit else 'wind' if wind_hit else 'none'
                    self.assertEqual(result['overlays'], () if expected == 'none' else (expected,))
                    self.assertEqual(list(rng.randoms), [])
                    probabilities[expected] += (thunder_rate if thunder_hit else 1-thunder_rate) * (wind_rate if wind_hit else 1-wind_rate)
            self.assertAlmostEqual(probabilities['thunder'], thunder_rate)
            self.assertAlmostEqual(probabilities['wind'], (1-thunder_rate)*wind_rate)
            self.assertAlmostEqual(probabilities['none'], (1-thunder_rate)*(1-wind_rate))

    def test_weather_override_stays_explicit_and_daily_stream_stays_repeatable(self):
        for override, expected in ((rm.WEATHER_LIGHT_RAIN, ()),
                ({'base_weather': rm.WEATHER_LIGHT_RAIN, 'overlays': ['fog', 'thunder']}, ('fog', 'thunder'))):
            rng = FixedRandom(randoms=[.123])
            result = rm.generate_weather(self.make_player(), season='spring', override=override, rng=rng)
            self.assertEqual(result['overlays'], expected)
            self.assertEqual(list(rng.randoms), [.123])
        player = self.make_player()
        for day in (1, 91, 181, 271):
            player.day = day
            first = rm.generate_weather(player, rng=rm.daily_weather_rng(player))
            self.assertEqual(first, rm.generate_weather(player, rng=rm.daily_weather_rng(player)))

    def test_initial_story_statuses_are_explicit_and_idempotent(self):
        player = self.make_player()
        self.assertIsNone(player.ember)
        first = rm.apply_initial_gameplay_statuses(player, FixedRandom(randoms=[0.1]))
        second = rm.apply_initial_gameplay_statuses(player, FixedRandom(randoms=[0.9]))
        self.assertEqual((player.ember, player.ect_residual_days, player.drug_dependence), (180, 30, False))
        self.assertTrue(player.current_weather)
        self.assertTrue(first)
        self.assertEqual(second, [])

    def test_emotion_opposites_and_two_die_threshold(self):
        player = self.make_player()
        rm.add_emotion(player, rm.EMOTION_DISTRACTION, 2)
        rm.add_emotion(player, rm.EMOTION_EXCITEMENT, 1)
        self.assertEqual(rm.emotion_layers(player, rm.EMOTION_DISTRACTION), 1)
        one = rm.perform_check(player, rm.CheckSpec("str", 1, ["str_1"], check_context="story"), FixedRandom(choices=[6]))
        self.assertEqual(one.final_multiplier, 1.0)
        self.assertEqual(rm.emotion_layers(player, rm.EMOTION_DISTRACTION), 1)
        player.energy = 99
        two = rm.perform_check(player, rm.CheckSpec("str", 1, ["str_1", "dex_1"],
            allowed_dice_attributes=("str", "dex"), check_context="story"), FixedRandom(choices=[6, 6]))
        self.assertAlmostEqual(two.final_multiplier, .75)
        self.assertEqual(rm.emotion_layers(player, rm.EMOTION_DISTRACTION), 0)

    def test_bipolar_medicine_pending_duplicate_and_additive_modifiers(self):
        player = self.make_player()
        player.bipolar_ember = 180
        for medicine in ("lithium", "aripiprazole"):
            rm.add_medicine_stock(player, medicine, 2)
            self.assertTrue(rm.take_medicine(player, medicine, FixedRandom(randoms=[.9]))["available"])
        duplicate = rm.take_medicine(player, "lithium", confirm_repeat=False)
        self.assertEqual(duplicate["reason"], "repeat_confirmation_required")
        self.assertEqual(player.medicine_counts["lithium"], 1)
        base = rm.bipolar_ember_delta(player, FixedRandom(randoms=[0.0, 0.0]))
        self.assertAlmostEqual(base, 15 * .60)
        self.assertEqual(dict(player.pending_bipolar_medications), {})

    def test_immediate_medicines_use_pow_mood_path(self):
        player = self.make_player()
        for medicine in ("venlafaxine", "trazodone", "alprazolam"):
            rm.add_medicine_stock(player, medicine, rm.DRUG_DEFINITIONS[medicine]["dose"])
        player.mood = 0
        self.assertGreater(rm.take_medicine(player, "venlafaxine")["mood_delta"], 0)
        rm.add_emotion(player, rm.EMOTION_ANXIETY)
        rm.take_medicine(player, "alprazolam")
        self.assertEqual(rm.emotion_layers(player, rm.EMOTION_ANXIETY), 0)
        rm.take_medicine(player, "trazodone")
        self.assertEqual(player.trazodone_sleep_bonus_day, player.day)

    def test_weather_generation_uses_season_and_weather_offsets(self):
        player = self.make_player()
        generated = rm.generate_weather(player, season="winter", override=rm.WEATHER_HEAVY_SNOW,
            rng=FixedRandom(gauss=0.0))
        self.assertEqual(generated, {"weather": rm.WEATHER_HEAVY_SNOW, "overlays": (), "temperature": 15, "band": "cold"})
        for season in rm.SEASONS:
            self.assertEqual(sum(rm.WEATHER_WEIGHTS[season]), 100)

    def test_environment_disease_has_first_day_damage_then_recovery_before_damage(self):
        player = self.make_player()
        player.current_temperature = 0
        events = rm.trigger_environment_disease(player, "cold", FixedRandom(integers=[4]))
        health_after_acquisition = player.health
        self.assertIn("health_damage:4", events)
        self.assertEqual(rm.settle_environment_diseases_morning(player, FixedRandom(randoms=[0.0])), [])
        player.day += 1
        events = rm.settle_environment_diseases_morning(player, FixedRandom(randoms=[0.0]))
        self.assertIn("environment_disease_cured:cold", events)
        self.assertEqual(player.health, health_after_acquisition + 1)

    def test_sleep_quality_poor_adds_half_cap_and_never_sets_to_half(self):
        player = self.make_player()
        player.energy = 2
        check = rm.perform_sleep_quality_check(player, FixedRandom(choices=[1, 1]))
        self.assertEqual(check.quality, rm.SLEEP_QUALITY_POOR)
        maximum = rm.energy_max(player)
        recovery = rm.restore_sleep_energy(player, check.quality, dice_total=check.dice_total, night_main=True)
        self.assertEqual(recovery["after"], min(maximum, 2 + check.dice_total + maximum // 3))

    def test_excellent_night_sleep_adds_fixed_cap_after_percent_bonus(self):
        player = self.make_player()
        player.good_routine = True
        player.energy = 0
        base = int(1.5 * sum(d.expectation() for d in player.dice_for("con")))
        rm.restore_sleep_energy(player, rm.SLEEP_QUALITY_EXCELLENT, dice_total=8, night_main=True)
        self.assertEqual(rm.energy_max(player), base + 2)
        self.assertEqual(player.energy, rm.energy_max(player))

    def test_night_snack_consumes_a_late_night_round_without_daily_cap(self):
        player = self.make_player()
        rm.start_turn(player, "sleep_decision")
        first = rm.choose_night_snack(player)
        second = rm.choose_night_snack(player)
        third = rm.choose_night_snack(player)
        self.assertEqual((first["time_slot"], second["time_slot"], third["time_slot"]),
            ("night_break_1", "night_break_2", "forced_sleep"))
        self.assertEqual(player.night_actions_completed, 3)

    def test_time_habit_is_rolling_five_of_seven_and_limited_to_three(self):
        player = self.make_player()
        for day in range(1, 6):
            player.day = day
            rm.record_time_habit_action(player, "study", "morning_1")
        self.assertTrue(player.time_habits["morning:study"])
        spec = rm.CheckSpec("int", 1, schedule_category="study")
        player.current_time_slot = "morning_2"
        self.assertEqual(rm.time_habit_energy_discount(player, spec), 1)
        player.day = 12
        rm.refresh_time_habits(player)
        self.assertFalse(player.time_habits)

    def test_library_and_home_growth_resolve_each_unit_separately(self):
        for location,expected in (("library",3),("home",1)):
            with self.subTest(location=location):
                player=self.make_player()
                result=rm.CheckResult(attribute='int',rank=rm.RESULT_SUCCESS)
                result.spec=rm.CheckSpec('int',0,location=location,schedule_category='study')
                rm.award_action_growth(player,result,rng=FixedRandom(randoms=[.1,.9]))
                self.assertEqual(player.dice_growth_progress['int'],expected)

    def test_nutrition_disease_aggravates_and_medicine_costs_formal_attribute(self):
        player = self.make_player()
        player.digestive_disorder = rm.RevertableDict(layers=1, last_trigger_day=1)
        player.hunger_level = -1
        events = rm.consume_food(player, "dessert", FixedRandom(integers=[3]))
        self.assertIn("digestive_disorder_aggravated", events)
        self.assertEqual(player.digestive_disorder["layers"], 2)
        before = player.formal_attributes["dex"]
        rm.treat_nutrition_disease(player, "digestive", "medicine")
        self.assertEqual(player.formal_attributes["dex"], before - 2)
        self.assertIsNone(player.digestive_disorder)

    def test_alcohol_uses_independent_multiplier_and_forced_sleep_hook(self):
        player = self.make_player()
        for _ in range(3):
            rm.consume_alcohol(player, FixedRandom(randoms=[.9]))
        social = rm.CheckSpec("str", 1, social=True, check_context="story")
        ordinary = rm.CheckSpec("str", 1, social=False, check_context="story")
        self.assertAlmostEqual(rm.alcohol_check_multiplier(player, social), .85)
        self.assertAlmostEqual(rm.alcohol_check_multiplier(player, ordinary), .85)
        rm.consume_alcohol(player, FixedRandom(randoms=[.9]))
        events = rm.consume_alcohol(player, FixedRandom(randoms=[.9]))
        self.assertIn("forced_drunk_sleep", events)
        self.assertIn("drunk_hospital_event_hook", events)


if __name__ == "__main__":
    unittest.main()
