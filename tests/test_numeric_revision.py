import random
import unittest
from game.systems import rm_core as rm


class NumericFoundationTests(unittest.TestCase):
    def player(self):
        return rm.create_initial_character(dict(str=10, dex=10, int=10), random.Random(1))

    def test_buy_points_and_initial_faces(self):
        p = self.player()
        self.assertEqual((p.formal_attributes['con'], p.formal_attributes['pow'], p.energy, p.health), (10, 10, 6, 30))
        self.assertEqual([list(d.faces) for d in p.dice_for('con')], [[1,2,3,4],[1,1,2,2]])
        self.assertEqual(sum(p.dice_for('str')[0].faces), 21+3)
        draft = rm.create_initial_character()
        self.assertEqual(rm.initial_attribute_points_remaining(draft), 27)
        for _ in range(27):
            draft = rm.reallocate_initial_attributes(draft, 'str', 1, random.Random(1))
        self.assertEqual(draft.formal_attributes['str'], 28)
        self.assertFalse(rm.can_reallocate_initial_attribute(draft, 'str', 1))
        with self.assertRaises(ValueError):
            rm.create_initial_character(dict(str=3,dex=3,int=2))

    def test_cap_keeps_counters_but_not_positive_overflow(self):
        p = self.player()
        p.formal_attributes['str'] = 95
        rm.add_attribute_value(p, 'str', 5)
        rm.add_attribute_bonus(p, 'str', 12)
        rm.add_formal_attribute(p, 'str', 3)
        self.assertEqual((p.formal_attributes['str'], p.attribute_values['str'], len(p.attribute_bonuses['str'])), (95,5,0))
        self.assertEqual(p.growth_reward_pending['str'], 2)
        rm.add_formal_attribute(p, 'str', -5)
        self.assertEqual(rm.effective_attribute(p, 'str'), 95)
        self.assertEqual(p.degradation_penalty_pending['str'], 5)
        p.attribute_values['str'] = -100
        self.assertEqual(rm.effective_attribute(p, 'str'), 0)

    def test_negative_layers_neither_award_nor_create_positive_capacity(self):
        p = self.player()
        p.formal_attributes['str'] = 100
        rm.add_attribute_bonus(p, 'str', -12)
        rm.add_attribute_bonus(p, 'str', 12)
        self.assertEqual(len(p.attribute_bonuses['str']), 12)
        self.assertTrue(all(b['value'] == -1 for b in p.attribute_bonuses['str']))
        self.assertEqual(p.growth_reward_pending['str'], 1)
        self.assertEqual(rm.effective_attribute(p, 'str'), 88)

    def test_independent_gain_and_progress_thresholds(self):
        p = self.player()
        rm.add_attribute_bonus(p, 'str', 12)
        rm.add_attribute_value(p, 'dex', 6)
        rm.add_formal_attribute(p, 'int', 3)
        self.assertEqual([p.growth_reward_pending[a] for a in ('str','dex','int')], [1,1,1])
        rm.add_dice_growth_progress(p, 'con', 29)
        rm.process_dice_growth_progress_on_small_rest(p)
        self.assertEqual((p.growth_reward_pending['con'],p.dice_growth_progress['con']), (1,11))

    def test_hp_curve_and_wounds(self):
        p = self.player()
        for con, hp in [(0,14),(10,30),(30,60),(60,100),(70,112),(100,144)]:
            p.formal_attributes['con'] = con
            self.assertEqual(rm.health_max(p), hp)
        p = self.player()
        rm.damage_health(p, 10)
        rm.add_formal_attribute(p, 'con', 1)
        self.assertEqual((p.health,rm.health_max(p)),(21,31))
        rm.test_console_adjust_formal_attribute(p, 'con', -2)
        self.assertEqual((p.health,rm.health_max(p)),(18,28))

    def test_conversion_at_cap_is_transfer_not_overflow(self):
        p = self.player()
        p.formal_attributes['str'] = 99
        rm.add_attribute_bonus(p, 'str', 1)
        class Convert:
            def random(self): return .9
        rm.process_small_rest(p, Convert())
        self.assertEqual((p.attribute_values['str'],len(p.attribute_bonuses['str'])),(1,0))
        class Formal:
            def random(self): return .1
        rm.process_large_rest(p, Formal())
        self.assertEqual((p.formal_attributes['str'],p.attribute_values['str']),(100,0))


class NumericCheckTests(unittest.TestCase):
    player = NumericFoundationTests.player
    def test_forced_energy_failure_still_settles_training_once(self):
        p=self.player();p.energy=0
        spec=rm.CheckSpec('str',rm.training_requirement_from_attribute_value(10),
                          [p.dice_for('str')[0].id],forced=True,training=True)
        spec.schedule_id='test_strength_training'
        result=rm.perform_check(p,spec,random.Random(2))
        self.assertEqual((result.rank,result.reason),(rm.RESULT_FAILURE,'forced_energy_shortage'))
        self.assertIs(result.spec,spec)
        self.assertEqual(result.requirement,rm.check_thresholds(p,spec,p.dice_for('str'))['normal'])
        rm.end_action_round(p,check=result,rng=random.Random(1))
        self.assertEqual((p.training_load,p.dice_growth_progress['str']),(1,3))
        mood=p.mood
        rm.end_action_round(p,check=result,rng=random.Random(1))
        self.assertEqual((p.training_load,p.dice_growth_progress['str'],p.mood),(1,3,mood))

    def test_end_turn_advances_only_once_for_same_result(self):
        p=self.player();rm.start_turn(p,'morning_1')
        result=rm.perform_check(p,rm.CheckSpec('str',5,[p.dice_for('str')[0].id]),random.Random(2))
        payload=rm.RevertableDict(check=result)
        first=rm.end_turn(p,payload,random.Random(2))
        slot=p.current_time_slot; mood=p.mood
        self.assertIs(rm.end_turn(p,payload),first)
        self.assertIs(rm.end_turn(p,rm.RevertableDict(check=result)),first)
        self.assertEqual((p.current_time_slot,p.mood),(slot,mood))

    def test_unavailable_check_does_not_create_disease_opportunity(self):
        p=self.player();p.mood=100;p.energy=0
        result=rm.perform_check(p,rm.CheckSpec('str',5,['str_1']))
        self.assertFalse(result.available)
        self.assertFalse(rm.end_action_round(p,check=result)['available'])
        self.assertEqual((p.disease_state,p.mood,p.energy),(rm.DISEASE_NONE,100,0))
    def test_unrounded_thresholds_and_preview_enumeration(self):
        from game.systems import rm_dice_view as view
        p=self.player()
        p.dice_pool=rm.RevertableList([rm.RMDice('a','str',[1,2,3,4]),rm.RMDice('b','con',[1,1,2,2])])
        p.energy=20
        spec=rm.CheckSpec('str',7.75,['a','b'],allowed_dice_attributes=('str','con'),training=True)
        limits=rm.check_thresholds(p,spec,p.dice_pool)
        self.assertEqual((limits['raw'],limits['normal'],limits['hard']),(6.75,6,13))
        rng=random.Random(1); before=rng.getstate()
        preview=view.check_selection(p,spec,rng)
        expected=sum(x+2*y>=6 for x in (1,2,3,4) for y in (1,1,2,2))/16
        self.assertEqual(preview['success_probability'],expected)
        self.assertEqual(rng.getstate(),before)
        result=rm.perform_check(p,spec,random.Random(2))
        self.assertEqual(result.total, sum(w*r['value'] for w,r in zip((1,2),result.dice_results)))
        self.assertEqual(result.requirement,preview['target'])

    def test_stages_are_persistent_and_sleep_exempt(self):
        p=self.player()
        for direction in (rm.DISEASE_MANIA,rm.DISEASE_DEPRESSION):
            p.disease_state=direction
            for stage in (1,2,3):
                p=self.player();p.disease_state=direction;p.disease_stage=stage;p.mood=0
                self.assertNotEqual(rm.mood_state(p),rm.MOOD_STABLE)
                p.dice_pool=rm.RevertableList([rm.RMDice(str(i),'con',[4]*4) for i in range(3)])
                self.assertEqual(rm.perform_sleep_quality_check(p,random.Random(1)).quality,rm.SLEEP_QUALITY_EXCELLENT)
        p.disease_state=rm.DISEASE_NONE;p.mood=95
        self.assertEqual(rm.mood_state(p),rm.MOOD_STABLE)

    def test_equal_face_is_not_all_minimum_failure(self):
        dice=[rm.RMDice('a','str',[4]*4),rm.RMDice('b','str',[1,2,3,4])]
        self.assertEqual(rm.result_rank(5,6,5,dice),rm.RESULT_FAILURE)
        self.assertEqual(rm.result_rank(1,10,1,[rm.RMDice('c','str',[1,2,3,4])]),rm.RESULT_BIG_FAILURE)

    def test_mania_threshold_and_retry_cost(self):
        p=self.player();p.disease_state=rm.DISEASE_MANIA;p.disease_stage=2
        p.energy=20
        p.dice_pool=rm.RevertableList([rm.RMDice('a','str',[2]*4),rm.RMDice('b','str',[2,2,4,4])])
        spec=rm.CheckSpec('str',10,['a','b'])
        result=rm.perform_check(p,spec,random.Random(1))
        self.assertEqual(result.rank,rm.RESULT_FAILURE)
        raw=result.raw_threshold
        attempt=rm.perform_mania_retry(p,result,random.Random(1))
        self.assertEqual(attempt.energy_cost,1)
        self.assertAlmostEqual(attempt.raw_threshold,raw*1.35)
        attempt=rm.perform_mania_retry(p,result,random.Random(1))
        self.assertAlmostEqual(attempt.raw_threshold,raw*1.5)
        self.assertIsNone(rm.perform_mania_retry(p,result))


class NumericDiseaseTests(unittest.TestCase):
    player = NumericFoundationTests.player

    class Zero:
        def random(self): return 0

    def enter(self, stage=2):
        p=self.player();p.mood=-100
        rm.apply_disease_entry(p)
        p.disease_stage=stage
        p.mood=0
        p.recovery_rounds_remaining=0
        return p

    def test_k_mood_and_fractional_cap(self):
        p=self.player()
        for pow_value,k in [(10,.85),(30,1),(60,1.15),(95,1.21125),(100,1.21125)]:
            p.formal_attributes['pow']=pow_value
            self.assertAlmostEqual(rm.pow_k(p),k)
        p.formal_attributes['pow']=60;p.mood=-30
        self.assertAlmostEqual(rm.apply_mood_delta(p,40),46)
        self.assertAlmostEqual(p.mood,16)
        p.mood=0
        self.assertAlmostEqual(rm.apply_mood_delta(p,.1),.1)

    def test_daily_probability_anchors(self):
        for x,p in [(60,.05),(90,.25)]:
            self.assertAlmostEqual(1-(1-rm.disease_enter_base_probability(x))**7,p)
        self.assertEqual(rm.disease_enter_base_probability(100),1)
        self.assertAlmostEqual(1-(1-rm.stable_base_probability(0))**7,.25)
        self.assertEqual(rm.stable_base_probability(60),0)
        self.assertEqual(rm.switch_base_probability(21),1)

    def test_two_recoveries_use_snapshots_and_morning_event(self):
        p=self.enter()
        before=p.formal_attributes['pow']
        events=rm.process_disease_end_turn_checks(p,self.Zero())
        self.assertEqual(p.disease_stage,1)
        self.assertEqual(p.formal_attributes['pow'],before)
        rm.process_disease_end_turn_checks(p,self.Zero())
        self.assertEqual(len(p.recovery_check_snapshots),1)
        p.mood=90  # eligibility is retained from the recorded action, not recomputed here
        rm.settle_deferred_recovery(p,self.Zero())
        self.assertEqual(p.disease_state,rm.DISEASE_NONE)
        self.assertEqual(p.daily_recovery_count,2)
        self.assertEqual(len(p.morning_disease_events),1)
        self.assertEqual(p.formal_attributes['pow'],before+5)
        self.assertFalse(rm.settle_deferred_recovery(p,self.Zero()))

    def test_entry_worsening_conversion_and_pow_single_penalty(self):
        p=self.player();p.mood=-100
        rm.process_disease_end_turn_checks(p,self.Zero())
        self.assertEqual((p.disease_stage,p.formal_attributes['pow'],p.degradation_penalty_pending['pow']),(1,5,1))
        p.disease_days=8;p.mood=-100
        rm.process_disease_end_turn_checks(p,self.Zero())
        self.assertEqual((p.disease_stage,p.mood,p.disease_days),(2,-25,8))
        p.mood=100
        rm.process_disease_end_turn_checks(p,self.Zero())
        self.assertEqual((p.disease_state,p.disease_stage,p.mood,p.disease_days),(rm.DISEASE_MANIA,3,25,8))
        self.assertEqual(p.degradation_penalty_pending['pow'],3)
        self.assertEqual(p.formal_attribute_gain_counters['pow'],0)

    def test_man_dep_counts_overflow_input_and_snapshot(self):
        p=self.enter(1);p.formal_attributes['pow']=30
        p.mood=-99;p.disease_mood_baseline=-99;p.dep=299
        rm.apply_mood_delta(p,-10)
        self.assertEqual((p.mood,p.dep),(-100,300))
        rm.apply_mood_delta(p,30)
        self.assertEqual(p.man,29)
        rm.apply_mood_delta(p,-5)
        self.assertEqual(p.man,24)

    def test_no_new_ember_or_event_while_remaining_iii(self):
        p=self.enter(3)
        self.assertIsNone(p.ember)
        p.disease_event_queue.clear();p.mood=-100
        rm.process_disease_end_turn_checks(p,self.Zero())
        self.assertIsNone(rm.maybe_trigger_disease_random_event(p))


class NumericTrainingTests(unittest.TestCase):
    player=NumericFoundationTests.player
    def test_five_point_bands_and_curves(self):
        self.assertEqual([rm.training_bonus_band(x) for x in (0,1,5,6,30,31,60,61,100)],[1,1,1,2,6,7,12,13,20])
        self.assertEqual(rm.build_strength_training_bonus_rolls(100,rm.RESULT_SUCCESS),[.5])
        self.assertEqual(rm.build_strength_training_bonus_rolls(30,rm.RESULT_HARD_SUCCESS),[1,1,1])
        self.assertAlmostEqual(rm.training_requirement_from_attribute_value(10),5.25)
        self.assertEqual([rm.test_training_progress_delta(r) for r in (rm.RESULT_BIG_FAILURE,rm.RESULT_FAILURE,rm.RESULT_SUCCESS,rm.RESULT_HARD_SUCCESS,rm.RESULT_BIG_SUCCESS)],[0,3,6,12,0])

    def test_compensation_nonconsecutive_and_morning_only(self):
        p=self.player()
        for _ in range(3):rm.record_training_compensation(p,'con',True,0)
        rm.record_training_compensation(p,'con',True,1)
        rm.record_training_compensation(p,'con',False,0)
        self.assertEqual(p.training_compensation['con'],3)
        for _ in range(5):rm.record_training_compensation(p,'con',True,0)
        self.assertEqual((p.training_compensation['con'],p.training_compensation_pending['con']),(0,2))
        self.assertFalse(p.attribute_bonuses['con'])
        rm.grant_morning_training_compensation(p)
        self.assertEqual(len(p.attribute_bonuses['con']),2)
        self.assertEqual(p.training_compensation_pending['con'],0)
        p.special_training_progress['str']=60
        events=rm.process_small_rest(p,random.Random(1))
        self.assertFalse(any(event.startswith('test_training_bonus:') for event in events))
        self.assertFalse(p.attribute_bonuses['str'])

    def test_training_final_action_awards_and_load_once(self):
        p=self.player();p.energy=20
        spec=rm.CheckSpec('str',4,['str_1'],training=True,sport=True)
        result=rm.perform_check(p,spec,random.Random(1))
        self.assertTrue(result.success)
        rm.end_action_round(p,check=result,rng=random.Random(2))
        before=(p.training_load,p.dice_growth_progress['str'],p.attribute_bonus_gain_counters['str'])
        rm.end_action_round(p,check=result,rng=random.Random(2))
        self.assertEqual(before,(p.training_load,p.dice_growth_progress['str'],p.attribute_bonus_gain_counters['str']))
        self.assertEqual(p.training_load,1)


class NumericSleepTests(unittest.TestCase):
    player=NumericFoundationTests.player
    def test_all_morning_routes_deliver_pending_recovery_and_compensation_once(self):
        for route in ('normal','late','daytime'):
            with self.subTest(route=route):
                p=self.player();p.training_compensation_pending['str']=1
                p.morning_disease_events.append('recover_depression_i_to_stable')
                rm.start_turn(p,'sleep_decision')
                if route=='late':
                    rm.continue_night(p);rm.advance_time_slot(p)
                if route=='daytime':
                    p.daytime_sleep_pending=rm.RevertableDict(restored=0)
                    out=rm.continue_daytime_sleep_to_next_day(p,random.Random(2))
                else:
                    out=rm.begin_sleep(p,random.Random(2))
                    if route=='late':
                        self.assertNotIn('recover_depression_i_to_stable',out['events'])
                        out=rm.finish_wake(p,rm.RESULT_FAILURE,random.Random(2))
                self.assertEqual(out['events'].count('recover_depression_i_to_stable'),1)
                self.assertEqual(out['events'].count('training_compensation:str:1'),1)
                self.assertEqual(len(p.attribute_bonuses['str']),1)
                self.assertEqual(p.training_compensation_pending['str'],0)
                self.assertEqual(rm.settle_morning(p,random.Random(2)),[])
    def test_missing_bonus_choice_does_not_settle_medication_day(self):
        p=self.player();rm.start_turn(p,'sleep_decision')
        rm.add_emotion(p,rm.EMOTION_JOY)
        p.drug_dependences['venlafaxine']=True
        before=(p.medicine_day_settled,p.mood)
        result=rm.begin_sleep(p,random.Random(2))
        self.assertEqual(result['reason'],'bonus_choice_required')
        self.assertEqual((p.medicine_day_settled,p.mood),before)
        self.assertNotIn('venlafaxine',p.drug_free_days)
    def test_rest_bonus_and_mania_whole_amount(self):
        p=self.player();p.energy=0
        class First:
            def choice(self,values): return values[0]
        result=rm.resolve_test_day_rest(p,First())
        self.assertEqual((result['roll']['value'],result['restored']),(1,2))
        p.disease_state=rm.DISEASE_MANIA;p.disease_stage=3;p.energy=0
        self.assertEqual(rm.resolve_test_day_rest(p,First())['restored'],1)

    def test_sleep_table_preserves_remaining_and_new_cap(self):
        p=self.player();p.energy=1
        self.assertEqual(rm.restore_sleep_energy(p,rm.SLEEP_QUALITY_POOR,True,2)['after'],5)
        p.energy=1
        self.assertEqual(rm.restore_sleep_energy(p,rm.SLEEP_QUALITY_GOOD,True,2)['after'],6)
        p.energy=0
        self.assertEqual(rm.restore_sleep_energy(p,rm.SLEEP_QUALITY_EXCELLENT,True,6)['after'],7)
        self.assertEqual(rm.energy_max(p),7)
        for _ in range(3):self.assertEqual(rm.energy_max(p),7)
        self.assertEqual(p.energy,7)

    def test_health_routine_and_cap_growth_fill_equal_delta(self):
        p=self.player();p.energy=0
        cap=rm.energy_max(p)
        p.good_routine=True;rm.sync_energy_cap(p,cap)
        self.assertEqual((p.energy,rm.energy_max(p)),(1,7))
        p.dice_pool=rm.RevertableList([rm.RMDice(str(i),'con',[4]*4) for i in range(3)])
        self.assertEqual(rm.energy_max(p),19)
        rm.restore_sleep_energy(p,rm.SLEEP_QUALITY_EXCELLENT,True,12)
        self.assertEqual((p.energy,rm.energy_max(p)),(20,20))

    def test_day_settlement_pow_compensation_and_no_repeat(self):
        p=self.player();p.training_compensation_pending['con']=1
        rm.start_turn(p,'sleep_decision')
        result=rm.begin_sleep(p,random.Random(4))
        self.assertTrue(result['available'])
        self.assertEqual((p.day,p.formal_attributes['pow']),(2,11))
        self.assertEqual(len(p.attribute_bonuses['con']),1)
        self.assertEqual(p.training_compensation_pending['con'],0)
        self.assertFalse(rm.settle_morning(p,random.Random(4)))
        self.assertAlmostEqual(rm.wake_requirement(self.player()),13)

    def test_late_wake_uses_same_morning_delivery(self):
        p=self.player();p.training_compensation_pending['str']=1
        rm.start_turn(p,'night_break_1')
        result=rm.begin_sleep(p,random.Random(4))
        self.assertTrue(result['needs_wake_check'])
        self.assertEqual(p.training_compensation_pending['str'],1)
        rm.finish_wake(p,rm.RESULT_FAILURE,random.Random(3))
        self.assertEqual(p.training_compensation_pending['str'],0)
        self.assertEqual(p.last_morning_settled,p.day)


class NumericActivityTests(unittest.TestCase):
    player=NumericFoundationTests.player
    def result(self,p,activity,rank,material=None,location=None):
        r=rm.CheckResult(attribute='dex' if activity=='housework' else 'int',rank=rank,
                         success=rank in (rm.RESULT_SUCCESS,rm.RESULT_HARD_SUCCESS,rm.RESULT_BIG_SUCCESS))
        r.spec=rm.make_activity_spec(p,activity,material=material,location=location)
        return r

    def test_tv_mood_and_ordinary_growth(self):
        for rank,expected in [(rm.RESULT_BIG_FAILURE,-15),(rm.RESULT_FAILURE,-5),(rm.RESULT_SUCCESS,6),(rm.RESULT_HARD_SUCCESS,12),(rm.RESULT_BIG_SUCCESS,20)]:
            p=self.player();r=self.result(p,'television',rank)
            rm.end_action_round(p,check=r,rng=random.Random(4))
            self.assertAlmostEqual(p.mood,expected)
            self.assertEqual(len(p.attribute_bonuses['int']),0)
            self.assertTrue(r.schedule_output['show_content'])

    def test_reading_fatigue_is_independent_and_nodes_multiple(self):
        p=self.player()
        material=dict(id='fixture_short',kind='short')
        r=self.result(p,'reading',rm.RESULT_BIG_SUCCESS,material)
        rm.end_action_round(p,check=r,rng=random.Random(4))
        self.assertEqual(p.book_progress['fixture_short'],6)
        self.assertEqual([n['node'] for n in p.reading_information_queue],[1,2])
        self.assertEqual(p.reading_fatigue,1)
        self.assertEqual(p.training_load,0)
        out=rm.apply_reading_progress(p,material,rm.RESULT_BIG_SUCCESS)
        self.assertEqual(out['nodes'],[])
        self.assertEqual(rm.make_activity_spec(p,'reading',material=material).schedule_mood,-10)
        self.assertEqual(rm.make_activity_spec(p,'television').schedule_mood,0)
        rm.end_day(p,random.Random(4),on_time=True)
        self.assertEqual(p.reading_fatigue,0)

    def test_housework_old_layer_mood_then_new_layer(self):
        p=self.player();r=self.result(p,'housework',rm.RESULT_SUCCESS,location='home')
        r.weather_mood_delta_base=10
        rm.end_action_round(p,check=r,rng=random.Random(4))
        self.assertAlmostEqual(p.mood,6*1.05)
        self.assertEqual(rm.home_environment_layers(p),1)
        p.day=3
        rm.grant_home_environment(p,1)
        self.assertEqual(p.home_environment_expiries,[8,10])
        p.day=4;rm.grant_home_environment(p,1)
        self.assertEqual(sorted(p.home_environment_expiries),[10,11])
        rm.grant_home_environment(p,2)
        self.assertEqual(p.home_environment_expiries,[11,11])
        p.day=11
        self.assertEqual(rm.home_environment_layers(p),0)

    def test_school_per_session_and_duplicate(self):
        p=self.player()
        self.assertEqual(rm.complete_school_session(p,'a')['granted'],1)
        self.assertEqual(rm.complete_school_session(p,'b')['granted'],1)
        self.assertEqual(rm.complete_school_session(p,'a')['granted'],0)
        self.assertEqual(p.formal_attributes['int'],12)
        p.day+=1
        rm.complete_school_session(p,'a')
        self.assertEqual((p.formal_attributes['int'],p.growth_reward_pending['int']),(13,1))


if __name__ == '__main__':
    unittest.main()
