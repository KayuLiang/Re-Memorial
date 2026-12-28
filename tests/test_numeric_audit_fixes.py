import ast
import random
import textwrap
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from game.systems import rm_core as rm


class Fixed(random.Random):
    def __init__(self, sample=.99, high=False):
        super().__init__(1)
        self.sample, self.high = sample, high

    def random(self): return self.sample
    def choice(self, seq): return max(seq) if self.high and isinstance(seq[0], int) else seq[0]
    def randint(self, a, b): return b if self.high else a


class NumericAuditFixTests(unittest.TestCase):
    def player(self):
        return rm.create_initial_character(dict(str=10, dex=10, int=10), random.Random(1))

    def test_recovery_uses_full_daytime_probability_after_pow_changes(self):
        p=self.player()
        p.disease_state=rm.DISEASE_DEPRESSION; p.disease_stage=2
        p.daily_recovery_count=1; p.formal_attributes['pow']=95
        rm.process_disease_end_turn_checks(p,Fixed())
        probability=p.recovery_check_snapshots[0]['probability']
        p.formal_attributes['pow']=0; p.mood=90
        self.assertGreater(probability,.04)
        self.assertEqual(rm.settle_deferred_recovery(p,Fixed(.04)),['deferred_recovery'])
        self.assertEqual(p.disease_stage,1)
        self.assertEqual(len(p.morning_disease_events),1)
        self.assertEqual(rm.settle_deferred_recovery(p,Fixed(0)),[])

    def test_recovery_from_previous_episode_is_discarded(self):
        p=self.player(); p.disease_state=rm.DISEASE_DEPRESSION; p.disease_stage=2
        p.daily_recovery_count=1
        rm.process_disease_end_turn_checks(p,Fixed())
        p.disease_episode+=1
        self.assertEqual(rm.settle_deferred_recovery(p,Fixed(0)),[])
        self.assertEqual(p.disease_stage,2)

    def test_switch_discards_chances_recorded_before_the_new_state(self):
        p=self.player(); p.disease_state=rm.DISEASE_DEPRESSION; p.disease_stage=2
        p.daily_recovery_count=1
        rm.process_disease_end_turn_checks(p,Fixed())
        rm.apply_disease_switch(p)
        rm.apply_disease_switch(p)
        self.assertEqual(rm.settle_deferred_recovery(p,Fixed(0)),[])
        self.assertEqual(p.disease_stage,3)

    def test_sleep_floors_right_side_and_restores_from_raw_sum(self):
        class Three(Fixed):
            def choice(self, seq): return 2 if 3 in seq else 1
        p=self.player(); p.palpitations=True
        result=rm.perform_sleep_quality_check(p,Three())
        self.assertEqual((result.dice_total,result.requirement,result.quality),(3,3,rm.SLEEP_QUALITY_GOOD))
        p.energy=0
        self.assertEqual(rm.restore_sleep_energy(p,result.quality,False,result.dice_total)['after'],6)

    def test_retry_does_not_erase_main_big_failure_or_repeat_settlement(self):
        for stage, expected in ((1,1),(3,2)):
            p=self.player(); p.disease_state=rm.DISEASE_MANIA; p.disease_stage=stage; p.energy=30
            p.dice_pool=rm.RevertableList([rm.RMDice('a','str',[1,2,6,6]),rm.RMDice('b','str',[1,2,6,6])])
            result=rm.perform_check(p,rm.CheckSpec('str',6,['a','b']),Fixed())
            self.assertEqual(result.rank,rm.RESULT_BIG_FAILURE)
            self.assertTrue(rm.perform_mania_retry(p,result,Fixed(high=True)).success)
            self.assertEqual(result.rank,rm.RESULT_FAILURE)
            rm.end_action_round(p,check=result,rng=Fixed())
            rm.end_action_round(p,check=result,rng=Fixed())
            self.assertEqual(p.degradation_progress['str'],expected)

    def test_space_rules_apply_per_growth_unit_and_direct_reward(self):
        p=self.player(); result=rm.CheckResult(attribute='int',rank=rm.RESULT_HARD_SUCCESS)
        result.spec=rm.CheckSpec('int',0,location='home')
        rm.award_action_growth(p,result,rng=Fixed(0))
        self.assertEqual(p.dice_growth_progress['int'],0)
        result.rank=rm.RESULT_BIG_SUCCESS
        rm.award_action_growth(p,result,rng=Fixed(0))
        self.assertEqual(p.growth_reward_pending['int'],0)
        result.spec.location='library'; result.spec.schedule_category='study'
        result.rank=rm.RESULT_SUCCESS
        rm.award_action_growth(p,result,rng=Fixed(0))
        self.assertEqual(p.dice_growth_progress['int'],4)

    def test_bipolar_ember_retains_fraction(self):
        p=self.player(); p.bipolar_ember=180
        with patch.object(Fixed,'uniform',return_value=20.75):
            self.assertEqual(rm.bipolar_ember_delta(p,Fixed(0)),20.75)

    def test_ember_medicine_and_withdrawal_modifiers_add_for_each_direction(self):
        cases = ((('lithium','aripiprazole'),(),.60,1.0),
                 (('lithium','aripiprazole','lamotrigine'),(),.75,.75),
                 ((),('lithium','aripiprazole'),1.20,1.075),
                 (('lithium',),('aripiprazole',),.975,.85))
        for medicines,withdrawals,positive,negative in cases:
            for sign,factor in ((1,positive),(-1,negative)):
                with self.subTest(medicines=medicines,withdrawals=withdrawals,sign=sign):
                    p=self.player(); p.bipolar_ember=180; p.mood=sign*30
                    p.pending_bipolar_medications.update((medicine,True) for medicine in medicines)
                    for medicine in withdrawals: rm.apply_withdrawal(p,medicine)
                    with patch.object(Fixed,'uniform',return_value=20.75):
                        delta=rm.bipolar_ember_delta(p,Fixed(0))
                    self.assertAlmostEqual(delta,sign*20.75*factor)
                    self.assertEqual(dict(p.pending_bipolar_medications),{})
                    self.assertEqual(dict(p.withdrawal_ember_multipliers),{})
                    with patch.object(Fixed,'uniform',return_value=20.75):
                        self.assertEqual(rm.bipolar_ember_delta(p,Fixed(0)),sign*20.75)

    def test_ember_combines_drugs_before_exactly_one_ordinary_mood_settlement(self):
        p=self.player(); p.bipolar_ember=180; p.mood=30
        p.pending_bipolar_medications.update(lithium=True,aripiprazole=True)
        with patch.object(Fixed,'uniform',return_value=20.75), patch.object(rm,'apply_mood_delta',wraps=rm.apply_mood_delta) as apply:
            rm.settle_morning_mood(p,Fixed(0))
        self.assertEqual(apply.call_count,1)
        self.assertAlmostEqual(apply.call_args.args[1],20.75*.60)
        self.assertAlmostEqual(p.mood,30+20.75*.60/.85)

    def test_low_hp_and_other_modifiers_add_before_one_directional_multiplier(self):
        p=self.player(); p.formal_attributes['pow']=30; p.health=rm.health_max(p)*.05
        p.mood_worsening_modifier=.10
        for mood,delta,expected in ((-20,-10,-13.5),(-20,40,26),(20,-40,-26),(0,-10,-10)):
            p.mood=mood
            self.assertAlmostEqual(rm.adjusted_mood_delta(p,delta),expected)
        self.assertTrue(any(row['label']=='生命值极低' for row in rm.status_summary(p)))
        p.health=rm.health_max(p)*.10
        self.assertAlmostEqual(rm.mood_worsening_modifier(p),.25)
        p.health=rm.health_max(p)*.30
        self.assertAlmostEqual(rm.mood_worsening_modifier(p),.10)

    def test_daytime_sleep_requires_drunkenness_and_keeps_training_load(self):
        p=self.player(); rm.start_turn(p,'morning_1'); p.intoxication=2
        self.assertFalse(rm.begin_daytime_drunk_sleep(p,Fixed())['available'])
        p.intoxication=3; p.training_load=4; p.current_weather=rm.WEATHER_LIGHT_RAIN
        self.assertEqual(rm.begin_daytime_drunk_sleep(p,Fixed())['reason'],'bonus_choice_required')
        self.assertTrue(rm.begin_daytime_drunk_sleep(p,Fixed(),['con_1'])['available'])
        self.assertEqual(p.training_load,4)

    def test_continued_sleep_uses_active_sleep_without_stacking_day_energy(self):
        p=self.player(); rm.start_turn(p,'afternoon_2'); p.intoxication=3; p.energy=0
        day=rm.begin_daytime_drunk_sleep(p,Fixed())
        self.assertEqual(day['energy_after'],4)
        with patch.object(rm,'restore_sleep_energy',wraps=rm.restore_sleep_energy) as restore:
            night=rm.continue_daytime_sleep_to_next_day(p,Fixed())
        self.assertTrue(night['available'])
        self.assertEqual(night['energy_before'],0)
        self.assertEqual(night['quality_check'].dice_total,2)
        self.assertEqual(restore.call_count,1)
        self.assertEqual((p.day,p.energy),(2,4))

    def test_normal_sleep_entry_also_handles_continuation_and_awake_break(self):
        for awake in (False,True):
            p=self.player(); rm.start_turn(p,'afternoon_2'); p.intoxication=3; p.energy=0
            rm.begin_daytime_drunk_sleep(p,Fixed())
            if awake:
                rm.continue_night(p)
                self.assertIsNone(p.daytime_sleep_pending)
                rm.advance_time_slot(p)
            night=rm.begin_sleep(p,Fixed())
            self.assertEqual(night['energy_before'],4 if awake else 0)
            self.assertIsNone(p.daytime_sleep_pending)

    def test_rain_rest_reads_location_and_sleep_gets_indoor_mood(self):
        for location,outdoors,expected in (('home',False,5.25),('park',True,-5),(None,False,0)):
            p=self.player(); p.current_weather=rm.WEATHER_LIGHT_RAIN
            rest=rm.resolve_test_day_rest(p,Fixed(),location,outdoors)
            self.assertEqual(rest['mood_delta_base'],expected)
            rm.end_action_round(p,rest['mood_delta_base'],rng=Fixed())
            self.assertAlmostEqual(p.mood,expected)
        p=self.player(); p.current_weather=rm.WEATHER_LIGHT_RAIN; rm.start_turn(p,'sleep_decision')
        with patch.object(rm,'apply_mood_delta',wraps=rm.apply_mood_delta) as apply:
            night=rm.begin_sleep(p,Fixed(),['con_1'])
        self.assertEqual(apply.call_args_list[0].args[1],rm.CHECK_MOOD_DELTAS[night['quality_check'].rank]+5)

    def opening_functions(self,p,rng):
        ns=dict(_rm_core=rm,rm_opening_character=lambda:p,renpy=SimpleNamespace(random=rng))
        source=(Path(__file__).resolve().parents[1]/'game/opening_stats.rpy').read_text(encoding='utf-8')
        tree=ast.parse(textwrap.dedent(source.split('init python:\n',1)[1]))
        for node in tree.body:
            if isinstance(node,ast.FunctionDef) and node.name!='rm_opening_character':
                exec(compile(ast.Module(body=[node],type_ignores=[]),source[:0]+'opening_stats.rpy','exec'),ns)
        return ns

    def test_real_story_wrapper_selects_bonus_and_settles_once_without_time_or_growth(self):
        p=self.player(); p.find_die('dex_1').faces=[6]*6
        rm.start_turn(p,'morning_1'); rm.add_emotion(p,rm.EMOTION_JOY)
        ns=self.opening_functions(p,Fixed())
        self.assertEqual(ns['attribute_check_bonus_count']('dex',['dex_1']),1)
        self.assertFalse(ns['perform_attribute_check']('dex',['dex_1'])['available'])
        display=ns['perform_attribute_check']('dex',['dex_1'],bonus_die_ids=['dex_1'])
        self.assertEqual(p.mood,0)
        self.assertIsNone(getattr(display['_result'],'action_settlement',None))
        ns['finalize_attribute_check'](display)
        before=p.mood
        ns['finalize_attribute_check'](display)
        self.assertEqual(p.mood,before)
        self.assertEqual(p.current_time_slot,'morning_1')
        self.assertEqual(p.dice_growth_progress['dex'],0)
        self.assertGreater(p.mood,0)

    def test_story_retry_settles_final_rank_once_and_keeps_main_degradation(self):
        class Two(Fixed):
            def choice(self,seq): return 2 if isinstance(seq[0],int) and 2 in seq else seq[0]
        for stage,initial_rng,expected_degradation in ((1,Two(),0),(3,Fixed(),2)):
            with self.subTest(stage=stage):
                p=self.player(); rm.start_turn(p,'morning_1'); p.energy=20
                p.disease_state=rm.DISEASE_MANIA; p.disease_stage=stage
                p.find_die('dex_1').faces=[1,2,6,6,6,6]
                p.dice_pool.append(rm.RMDice('b','dex',[1,2,6,6]))
                ns=self.opening_functions(p,initial_rng)
                display=ns['perform_attribute_check']('dex',['dex_1','b'])
                result=display['_result']
                self.assertEqual((p.mood,p.check_streak['failure'],p.check_streak['success']),(0,0,0))
                self.assertIsNone(getattr(result,'action_settlement',None))
                while not result.success:
                    self.assertTrue(rm.perform_mania_retry(p,result,Fixed(high=True)).success)
                with patch.object(rm,'settle_check_emotions',wraps=rm.settle_check_emotions) as emotions:
                    ns['finalize_attribute_check'](display)
                    ns['finalize_attribute_check'](display)
                self.assertEqual(emotions.call_count,1)
                self.assertEqual((display['rank'],display['success']),(rm.RESULT_SUCCESS,True))
                self.assertEqual((p.mood,p.check_streak['success'],p.check_streak['failure']),(1,1,0))
                self.assertEqual(p.degradation_progress['dex'],expected_degradation)
                self.assertEqual((p.current_time_slot,p.disease_turns,p.daily_recovery_count),('morning_1',0,0))
                self.assertFalse(any(p.dice_growth_progress.values()))

    def test_story_retry_big_failure_penalty_is_separate_from_main_penalty(self):
        p=self.player(); p.energy=20; p.disease_state=rm.DISEASE_MANIA; p.disease_stage=3
        p.find_die('dex_1').faces=[1,2,6,6,6,6]
        p.dice_pool.append(rm.RMDice('b','dex',[1,2,6,6]))
        ns=self.opening_functions(p,Fixed())
        display=ns['perform_attribute_check']('dex',['dex_1','b'])
        retry=rm.perform_mania_retry(p,display['_result'],Fixed())
        self.assertEqual(retry.rank,rm.RESULT_BIG_FAILURE)
        self.assertEqual(p.degradation_progress['dex'],3)
        ns['finalize_attribute_check'](display)
        ns['finalize_attribute_check'](display)
        self.assertEqual(p.degradation_progress['dex'],5)

    def rest_functions(self,p,rng,location,outdoors):
        source=(Path(__file__).resolve().parents[1]/'game/systems/rm_test_schedules.rpy').read_text(encoding='utf-8')
        block=source.split('init -9 python:\n',1)[1].split('\nstyle ',1)[0]
        ns=dict(rm_core=rm,rm_ensure_player=lambda:p,rm_actual_rest_location=lambda:(location,outdoors),
                store=SimpleNamespace(rm_test_training_location='park',rm_media_material=None),
                renpy=SimpleNamespace(random=rng))
        exec(compile(textwrap.dedent(block),'rm_test_schedules.rpy','exec'),ns)
        return ns

    def test_outdoor_rest_rejects_storm_and_blizzard_before_rolling_or_restoring(self):
        for weather in (rm.WEATHER_STORM,rm.WEATHER_BLIZZARD):
            p=self.player(); rm.start_turn(p,'morning_1'); p.current_weather=weather; p.energy=0
            rm.add_emotion(p,rm.EMOTION_DISTRACTION)
            ns=self.rest_functions(p,Fixed(),'park',True)
            with patch.object(rm,'roll_die') as roll, patch.object(rm,'end_action_round') as settle:
                result=ns['rm_test_execute_rest_schedule']('test_rest')
            self.assertFalse(result['available'])
            self.assertEqual(result['reason'],'severe_weather_blocks_outdoors')
            roll.assert_not_called(); settle.assert_not_called()
            self.assertEqual((p.energy,p.mood,p.current_time_slot),(0,0,'morning_1'))
            self.assertEqual(rm.emotion_layers(p,rm.EMOTION_DISTRACTION),1)
            self.assertEqual(p.exposure_rounds['cold'],0)

    def test_real_rest_wrapper_exposes_only_outdoors_without_check_or_growth(self):
        for temperature,attempts,disease in ((0,2,'cold'),(20,1,'cold'),(80,1,'heat'),(100,2,'heat'),(50,0,None)):
            for outdoors in (False,True):
                p=self.player(); rm.start_turn(p,'morning_1'); p.current_weather=rm.WEATHER_SUNNY
                p.current_temperature=temperature; p.energy=0
                ns=self.rest_functions(p,Fixed(),'park' if outdoors else 'home',outdoors)
                with patch.object(rm,'environment_disease_probability',return_value=.123), \
                     patch.object(rm,'roll_probability',wraps=rm.roll_probability) as probability, \
                     patch.object(rm,'perform_check') as check:
                    result=ns['rm_test_execute_rest_schedule']('test_rest')
                self.assertTrue(result['rest']['available'])
                self.assertGreater(p.energy,0); self.assertEqual(p.mood,0)
                check.assert_not_called()
                self.assertEqual(sum(call.args[0]==.123 for call in probability.call_args_list),attempts if outdoors else 0)
                self.assertEqual(sum(p.exposure_rounds.values()),int(outdoors and disease is not None))
                self.assertFalse(any(p.dice_growth_progress.values()))
                self.assertEqual(p.check_streak['success'],0)
                self.assertEqual(p.current_time_slot,'morning_1')

    def test_explicit_and_check_outdoors_do_not_double_environment_exposure(self):
        p=self.player(); p.current_temperature=0
        check=rm.perform_check(p,rm.CheckSpec('dex',1,['dex_1'],outdoors=True),Fixed(high=True))
        with patch.object(rm,'process_environment_exposure',wraps=rm.process_environment_exposure) as exposure:
            rm.end_action_round(p,check=check,outdoors=True,rng=Fixed())
        self.assertEqual(exposure.call_count,1)

    def test_remaining_penalty_fog_survives_first_visible_choice(self):
        p=self.player(); p.degradation_penalty_pending['str']=1
        request=rm.RevertableDict(mode='degradation',attr='str',remaining=2,cards=rm.RevertableList(
            rm.RevertableDict(type='seal_die',choice_index=i,fogged=i>0) for i in range(3)))
        with patch.object(rm,'draw_degradation_penalty_cards') as draw:
            self.assertTrue(rm.apply_pending_card_choice(p,request,request['cards'][0],Fixed())['applied'])
        draw.assert_not_called()
        self.assertEqual([card['fogged'] for card in request['cards']],[True,True])
        self.assertTrue(all('fog_mode' not in card for card in request['cards']))
        self.assertEqual((request['remaining'],p.degradation_penalty_pending['str']),(1,1))
        card=rm.reveal_pending_card(request,request['cards'][0],Fixed(.5))
        self.assertEqual(card['fog_mode'],'null')
        self.assertTrue(rm.apply_pending_card_choice(p,request,card,Fixed())['applied'])
        self.assertEqual((request['remaining'],p.degradation_penalty_pending['str']),(0,0))

    def test_penalty_two_distinct_choices_consume_only_one_pending_count(self):
        p=self.player(); p.degradation_penalty_pending['str']=1
        request=rm.pending_card_request(p,False,'str',Fixed())
        request['cards']=rm.RevertableList(rm.RevertableDict(type='seal_die',choice_index=i) for i in range(3))
        self.assertEqual(request['remaining'],2)
        first=request['cards'][0]
        self.assertTrue(rm.apply_pending_card_choice(p,request,first,Fixed())['applied'])
        self.assertEqual((p.degradation_penalty_pending['str'],request['remaining']),(1,1))
        self.assertNotIn(first['choice_index'],[c['choice_index'] for c in request['cards']])
        self.assertFalse(rm.apply_pending_card_choice(p,request,first,Fixed())['applied'])
        self.assertTrue(rm.apply_pending_card_choice(p,request,request['cards'][0],Fixed())['applied'])
        self.assertEqual((p.degradation_penalty_pending['str'],request['remaining']),(0,0))

    def test_fog_random_extra_assigns_required_targets(self):
        p=self.player()
        with patch.object(rm,'draw_growth_reward_cards',return_value=[dict(type='increase_chosen_face',increase_amount=2)]):
            before=list(p.find_die('str_1').faces)
            outcome=rm.apply_random_card(p,'str',True,Fixed())
        self.assertTrue(outcome['applied'])
        self.assertNotEqual(list(p.find_die('str_1').faces),before)
        p.growth_reward_pending['str']=1
        request=rm.pending_card_request(p,True,'str',Fixed())
        card=request['cards'][0]; card['fogged']=True
        rm.reveal_pending_card(request,card,Fixed(.90))
        self.assertEqual(card['fog_mode'],'null')
        before=list(p.find_die('str_1').faces)
        self.assertTrue(rm.apply_pending_card_choice(p,request,card,Fixed())['applied'])
        self.assertEqual(p.growth_reward_pending['str'],0)
        self.assertEqual(list(p.find_die('str_1').faces),before)

    def test_first_penalty_invalidates_second_and_redraws_a_legal_replacement(self):
        p=self.player(); p.degradation_penalty_pending['str']=1
        p.find_die('str_1').faces=[1,2,1,1]
        first=rm.RevertableDict(type='decrease_chosen_face',die_id='str_1',face_index=1,decrease_amount=2,choice_index=0)
        second=rm.RevertableDict(type='decrease_random_face',decrease_amount=1,choice_index=1,fogged=True)
        request=rm.RevertableDict(mode='degradation',attr='str',remaining=2,cards=rm.RevertableList([first,second]))
        with patch.object(rm,'draw_degradation_penalty_cards',return_value=[dict(type='seal_die')]) as draw:
            self.assertTrue(rm.apply_pending_card_choice(p,request,first,Fixed())['applied'])
        draw.assert_called_once()
        self.assertEqual(request['cards'][0]['type'],'seal_die')
        self.assertEqual(request['cards'][0]['choice_index'],1)
        self.assertTrue(request['cards'][0]['fogged'])
        self.assertEqual(p.degradation_penalty_pending['str'],1)
        rm.reveal_pending_card(request,request['cards'][0],Fixed(.1))
        self.assertTrue(rm.apply_pending_card_choice(p,request,request['cards'][0],Fixed())['applied'])
        self.assertEqual(p.degradation_penalty_pending['str'],0)

    def test_degradation_original_weights_and_face_floor(self):
        self.assertEqual(sum(rm.DEGRADATION_PENALTY_WEIGHTS.values()),120)
        self.assertEqual(rm.DECREASE_FACE_AMOUNT_WEIGHTS,{'decrease_random_face':{1:15,2:5},'decrease_random_face_chosen_die':{1:15,2:15},'decrease_chosen_face':{1:5,2:15}})
        p=self.player(); die=p.find_die('str_1'); die.faces=[1,1,2,1]
        card=dict(type='decrease_random_face_chosen_die',die_id=die.id,decrease_amount=2)
        self.assertTrue(rm.apply_degradation_penalty(p,'str',card,Fixed())['applied'])
        self.assertEqual(list(die.faces),[1]*4)
        self.assertFalse(rm.is_degradation_penalty_legal(p,'str',card))


if __name__=='__main__': unittest.main()
