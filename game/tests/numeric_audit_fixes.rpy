# Exercise real story, wake and reward labels after the numerical audit.
label rm_numeric_audit_story_preview:
    $ _autosave = False
    $ opening_active = False
    $ story_hud_hidden = True
    $ rm_tutorial_check_seen = True
    $ rm_player = rm_core.create_initial_character({'str':10,'dex':10,'int':10},renpy.random)
    $ rm_player.find_die('dex_1').faces = [6]*6
    $ rm_core.add_emotion(rm_player,rm_core.EMOTION_JOY)
    $ rm_core.start_turn(rm_player,'morning_1')
    jump story_1_1_3_help_thief

label rm_numeric_audit_wake_preview:
    $ _autosave = False
    $ opening_active = False
    $ story_hud_hidden = True
    $ rm_tutorial_check_seen = True
    $ rm_player = rm_core.create_initial_character({'str':10,'dex':10,'int':10},renpy.random)
    $ rm_player.long_emotions['confidence'] = True
    $ rm_player.find_die('pow_1').faces = [20]*20
    $ rm_player.energy = 3
    $ rm_player.day = 2
    $ rm_player.sleep_pending = rm_core.RevertableDict(forced_coma=False,night_actions=1,slept_day=1)
    $ rm_core.start_turn(rm_player,'wake_check')
    call rm_test_wake_flow
    "起床结算完成。"
    while True:
        pause

label rm_numeric_audit_story_mania_i:
    $ numeric_audit_story_stage = 1
    jump rm_numeric_audit_story_mania_preview

label rm_numeric_audit_story_mania_iii:
    $ numeric_audit_story_stage = 3
    jump rm_numeric_audit_story_mania_preview

label rm_numeric_audit_story_mania_preview:
    $ _autosave = False
    $ opening_active = False
    $ story_hud_hidden = True
    $ rm_tutorial_check_seen = True
    $ rm_player = rm_core.create_initial_character({'str':10,'dex':10,'int':10},renpy.random)
    $ rm_player.energy = 20
    $ rm_player.disease_state = rm_core.DISEASE_MANIA
    $ rm_player.disease_stage = numeric_audit_story_stage
    $ rm_player.find_die('dex_1').faces = [2]*6 if numeric_audit_story_stage == 1 else [1,2,6,6,6,6]
    $ rm_player.dice_pool.append(rm_core.RMDice('audit_dex','dex',[2]*4 if numeric_audit_story_stage == 1 else [1,2,6,6]))
    $ rm_core.start_turn(rm_player,'morning_1')
    jump story_1_1_3_help_thief

label rm_numeric_audit_fog_preview:
    $ _autosave = False
    $ opening_active = False
    $ story_hud_hidden = True
    $ rm_tutorial_growth_seen = True
    $ rm_player = rm_core.create_initial_character({'str':10,'dex':10,'int':10},renpy.random)
    $ rm_player.growth_reward_pending['str'] = 1
    $ rm_player.find_die('str_1').faces = [1,2,3,4,5,6]
    call rm_test_resolve_pending_cards
    "迷雾结算完成。"
    while True:
        pause

label rm_numeric_audit_rest_preview:
    $ _autosave = False
    $ opening_active = False
    $ story_hud_hidden = True
    $ rm_player = rm_core.create_initial_character({'str':10,'dex':10,'int':10},renpy.random)
    $ rm_core.start_turn(rm_player,'morning_1')
    $ rm_player.current_weather = rm_core.WEATHER_LIGHT_RAIN
    scene bg doctor_office
    $ numeric_audit_indoor_rest = rm_test_execute_rest_schedule('test_rest')
    $ numeric_audit_indoor_mood = rm_player.mood
    $ rm_player.mood = 0
    scene bg train_platform
    $ numeric_audit_outdoor_rest = rm_test_execute_rest_schedule('test_rest')
    $ numeric_audit_outdoor_mood = rm_player.mood
    "休息环境结算完成。"
    while True:
        pause

label rm_numeric_audit_penalty_fog_preview:
    $ _autosave = False
    $ opening_active = False
    $ story_hud_hidden = True
    $ rm_tutorial_degradation_seen = True
    $ rm_player = rm_core.create_initial_character({'str':10,'dex':10,'int':10},renpy.random)
    $ rm_player.degradation_penalty_pending['str'] = 1
    call rm_test_resolve_pending_cards
    "双选迷雾结算完成。"
    while True:
        pause

label rm_numeric_audit_outdoor_rest_preview:
    $ _autosave = False
    $ opening_active = False
    $ story_hud_hidden = True
    $ rm_player = rm_core.create_initial_character({'str':10,'dex':10,'int':10},renpy.random)
    $ rm_player.energy = 0
    $ rm_player.current_weather = rm_core.WEATHER_STORM
    $ rm_player.current_temperature = 0
    $ rm_core.start_turn(rm_player,'morning_1')
    scene bg train_platform
    jump rm_test_schedule_choice

testsuite numeric_audit_fixes:
    parameter saved_afm = [None]
    before testcase:
        $ saved_afm = _preferences.afm_enable
        $ _preferences.afm_enable = False
    after testcase:
        $ _preferences.afm_enable = saved_afm
        run MainMenu(confirm=False)

testcase numeric_audit_fixes.story_bonus_and_result:
    run Start('rm_numeric_audit_story_preview')
    advance until screen 'attribute_dice_select'
    click id 'check_die_dex_1'
    click id 'check_review'
    click id 'check_confirm'
    pause until screen 'attribute_check_choose_bonus_dice' timeout 5
    click expression rm_check_die_label(rm_player.find_die('dex_1'))
    click '开始投骰'
    pause until screen 'attribute_check_roll_animation' timeout 5
    assert eval thief_check_result['available'] and getattr(thief_check_result['_result'],'action_settlement',None) is None
    assert eval rm_player.mood == 0 and rm_player.check_streak['success'] == 0
    assert eval rm_player.current_time_slot == 'morning_1' and rm_player.dice_growth_progress['dex'] == 0
    click id 'check_roll_action'
    pause until screen 'attribute_check_result' timeout 8
    pause until eval renpy.get_screen_variable('result_ready','attribute_check_result') timeout 3
    click id 'check_continue'
    assert eval rm_player.mood == 1 and rm_player.check_streak['success'] == 1
    assert eval thief_check_result['_result'].action_settlement is not None

testcase numeric_audit_fixes.wake_bonus_before_new_emotions:
    run Start('rm_numeric_audit_wake_preview')
    advance until screen 'choice'
    click '选择起床骰子'
    pause until screen 'attribute_dice_select' timeout 5
    click id 'check_die_pow_1'
    click id 'check_review'
    click id 'check_confirm'
    pause until screen 'attribute_check_choose_bonus_dice' timeout 5
    assert eval rm_core.emotion_layers(rm_player,rm_core.EMOTION_DISTRACTION) == 0
    click expression rm_check_die_label(rm_player.find_die('pow_1'))
    click '开始投骰'
    pause until screen 'attribute_check_roll_animation' timeout 5
    assert eval rm_wake_result.available and rm_wake_result.energy_cost == 0
    click id 'check_roll_action'
    pause until screen 'attribute_check_result' timeout 8
    pause until eval renpy.get_screen_variable('result_ready','attribute_check_result') timeout 3
    $ renpy.random.seed(1)
    click id 'check_continue'
    assert eval rm_player.energy == 3 and rm_core.emotion_layers(rm_player,rm_core.EMOTION_DISTRACTION) == 1
    assert eval rm_player.current_time_slot == 'breakfast'

testcase numeric_audit_fixes.fog_null_consumes_pending_once:
    run Start('rm_numeric_audit_fog_preview')
    advance until screen 'rm_test_pending_card_choice'
    $ rm_test_pending_request['cards'] = rm_core.RevertableList([rm_core.RevertableDict(type='increase_chosen_face',increase_amount=2,choice_index=0,fogged=True),rm_core.RevertableDict(type='seal_die',choice_index=1,fogged=False)])
    run Function(renpy.restart_interaction)
    assert '迷雾卡'
    assert not '提升指定面值'
    click id 'growth_card_0'
    $ renpy.random.seed(20)
    click id 'growth_confirm'
    pause until screen 'rm_reward_receipt_screen' timeout 5
    assert eval reward_card['fog_mode'] == 'null' and rm_test_pending_request['remaining'] == 0
    assert eval rm_player.growth_reward_pending['str'] == 0
    assert not screen 'rm_test_pending_die_choice'
    click id 'growth_receipt_continue'
    assert '迷雾结算完成'

testcase numeric_audit_fixes.fog_reveal_locks_card_then_allows_target_choice:
    run Start('rm_numeric_audit_fog_preview')
    advance until screen 'rm_test_pending_card_choice'
    $ rm_test_pending_request['cards'] = rm_core.RevertableList([rm_core.RevertableDict(type='increase_chosen_face',increase_amount=2,choice_index=0,fogged=True),rm_core.RevertableDict(type='seal_die',choice_index=1,fogged=False)])
    run Function(renpy.restart_interaction)
    click id 'growth_card_0'
    $ renpy.random.seed(1)
    click id 'growth_confirm'
    pause until screen 'rm_test_pending_die_choice' timeout 5
    assert eval reward_card['fog_mode'] == 'normal' and not reward_card['fogged']
    assert not id 'growth_back'
    click id 'growth_die_str_1'
    click id 'growth_confirm'
    pause until screen 'rm_test_pending_face_choice' timeout 5
    assert not id 'growth_back'
    pause 1.6
    click id 'growth_face_0'
    click id 'growth_confirm'
    assert eval rm_player.find_die('str_1').faces[0] == 3 and rm_player.growth_reward_pending['str'] == 0

testcase numeric_audit_fixes.rest_uses_actual_indoor_and_outdoor_scene:
    run Start('rm_numeric_audit_rest_preview')
    assert '休息环境结算完成'
    assert eval numeric_audit_indoor_mood == 5 and numeric_audit_outdoor_mood == -5
    assert eval numeric_audit_indoor_rest['turn'] is not None and numeric_audit_outdoor_rest['turn'] is not None
    assert eval rm_player.current_time_slot == 'morning_1' and not any(rm_player.dice_growth_progress.values())

testcase numeric_audit_fixes.story_mania_failure_then_success:
    run Start('rm_numeric_audit_story_mania_i')
    advance until screen 'attribute_dice_select'
    click id 'check_die_dex_1'
    click id 'check_die_audit_dex'
    click id 'check_review'
    click id 'check_confirm'
    pause until screen 'attribute_check_roll_animation' timeout 5
    assert eval thief_check_result['_result'].rank == rm_core.RESULT_FAILURE and rm_player.mood == 0
    click id 'check_roll_action'
    pause until screen 'attribute_check_result' timeout 8
    pause until eval renpy.get_screen_variable('result_ready','attribute_check_result') timeout 3
    click id 'check_continue'
    pause until screen 'choice' timeout 5
    assert eval rm_player.check_streak['failure'] == 0 and getattr(thief_check_result['_result'],'action_settlement',None) is None
    $ rm_player.find_die('dex_1').faces = [6]*6
    $ rm_player.find_die('audit_dex').faces = [6]*4
    click '追加检定'
    pause until screen 'attribute_check_roll_animation' timeout 5
    assert eval rm_story_retry_result.success and rm_player.mood == 0
    click id 'check_roll_action'
    pause until screen 'attribute_check_result' timeout 8
    pause until eval renpy.get_screen_variable('result_ready','attribute_check_result') timeout 3
    click id 'check_continue'
    assert '车厢里忽然掠过一阵风'
    assert eval thief_dex_success and thief_check_result['success'] and thief_check_result['rank'] == rm_core.RESULT_SUCCESS
    assert eval rm_player.mood == 1 and rm_player.check_streak['success'] == 1 and rm_player.check_streak['failure'] == 0
    assert eval rm_player.current_time_slot == 'morning_1' and rm_player.disease_turns == 0 and not any(rm_player.dice_growth_progress.values())
    $ finalize_attribute_check(thief_check_result)
    assert eval rm_player.mood == 1 and rm_player.check_streak['success'] == 1

testcase numeric_audit_fixes.story_mania_iii_keeps_original_big_failure:
    run Start('rm_numeric_audit_story_mania_iii')
    advance until screen 'attribute_dice_select'
    click id 'check_die_dex_1'
    click id 'check_die_audit_dex'
    click id 'check_review'
    $ renpy.random.reset()
    $ renpy.random.pushback([0.0, 0.0])
    click id 'check_confirm'
    pause until screen 'attribute_check_roll_animation' timeout 5
    assert eval thief_check_result['_result'].rank == rm_core.RESULT_BIG_FAILURE and rm_player.degradation_progress['dex'] == 0
    click id 'check_roll_action'
    pause until screen 'attribute_check_result' timeout 8
    pause until eval renpy.get_screen_variable('result_ready','attribute_check_result') timeout 3
    click id 'check_continue'
    pause until screen 'choice' timeout 5
    $ rm_player.find_die('dex_1').faces = [6]*6
    $ rm_player.find_die('audit_dex').faces = [6]*4
    click '追加检定'
    pause until screen 'attribute_check_roll_animation' timeout 5
    click id 'check_roll_action'
    pause until screen 'attribute_check_result' timeout 8
    pause until eval renpy.get_screen_variable('result_ready','attribute_check_result') timeout 3
    click id 'check_continue'
    pause until screen 'choice' timeout 5
    assert eval thief_check_result['_result'].rank == rm_core.RESULT_FAILURE and rm_player.mood == 0
    click '追加检定'
    pause until screen 'attribute_check_roll_animation' timeout 5
    click id 'check_roll_action'
    pause until screen 'attribute_check_result' timeout 8
    pause until eval renpy.get_screen_variable('result_ready','attribute_check_result') timeout 3
    click id 'check_continue'
    assert '车厢里忽然掠过一阵风'
    assert eval thief_check_result['success'] and rm_player.mood == 1
    assert eval rm_player.degradation_progress['dex'] == 2 and len(thief_check_result['_result'].retry_attempts) == 2
    assert eval rm_player.current_time_slot == 'morning_1' and rm_player.disease_turns == 0

testcase numeric_audit_fixes.story_mania_can_decline_retry:
    run Start('rm_numeric_audit_story_mania_i')
    advance until screen 'attribute_dice_select'
    click id 'check_die_dex_1'
    click id 'check_die_audit_dex'
    click id 'check_review'
    click id 'check_confirm'
    pause until screen 'attribute_check_roll_animation' timeout 5
    click id 'check_roll_action'
    pause until screen 'attribute_check_result' timeout 8
    pause until eval renpy.get_screen_variable('result_ready','attribute_check_result') timeout 3
    click id 'check_continue'
    pause until screen 'choice' timeout 5
    click '结束本次检定'
    assert '趁着小偷冲过来的前一刻'
    assert eval not thief_dex_success and not thief_check_result['success']
    assert eval rm_player.mood == -5 and rm_player.check_streak['failure'] == 1 and rm_player.energy == 19

testcase numeric_audit_fixes.remaining_penalty_cards_stay_fogged:
    run Start('rm_numeric_audit_penalty_fog_preview')
    advance until screen 'rm_test_pending_card_choice'
    $ rm_test_pending_request['cards'] = rm_core.RevertableList(rm_core.RevertableDict(type='seal_die',choice_index=i,fogged=i>0) for i in range(3))
    run Function(renpy.restart_interaction)
    click id 'growth_card_0'
    click id 'growth_confirm'
    advance until screen 'rm_test_pending_card_choice'
    assert eval rm_test_pending_request['remaining'] == 1 and rm_player.degradation_penalty_pending['str'] == 1
    assert eval all(card.get('fogged') and not card.get('fog_mode') for card in rm_test_pending_request['cards'])
    assert '迷雾卡'
    click id 'growth_card_0'
    $ renpy.random.seed(5)
    click id 'growth_confirm'
    assert eval rm_test_pending_card['fog_mode'] == 'null' and rm_test_pending_request['remaining'] == 0
    assert eval rm_player.degradation_penalty_pending['str'] == 0

testcase numeric_audit_fixes.outdoor_rest_blocks_weather_and_exposes_temperature:
    run Start('rm_numeric_audit_outdoor_rest_preview')
    pause until screen 'rm_test_schedule_select' timeout 5
    click id "sel_card_test_rest"
    click id "sel_card_test_rest"
    click id "sel_confirm"
    assert '无法执行'
    assert eval rm_test_outcome['available'] is False and rm_test_outcome['reason'] == 'severe_weather_blocks_outdoors'
    assert eval rm_player.energy == 0 and rm_player.current_time_slot == 'morning_1' and rm_player.exposure_rounds['cold'] == 0
    $ rm_player.current_weather = rm_core.WEATHER_BLIZZARD
    advance until screen 'rm_test_schedule_select'
    click id "sel_card_test_rest"
    click id "sel_card_test_rest"
    click id "sel_confirm"
    assert '无法执行'
    assert eval rm_test_outcome['available'] is False and rm_player.energy == 0 and rm_player.current_time_slot == 'morning_1'
    $ rm_player.current_weather = rm_core.WEATHER_SUNNY
    advance until screen 'rm_test_schedule_select'
    $ renpy.random.seed(5)
    click id "sel_card_test_rest"
    click id "sel_card_test_rest"
    click id "sel_confirm"
    assert '休息（测试）完成'
    assert eval rm_test_outcome['rest']['outdoors'] and rm_test_outcome['rest']['location'] == 'train_platform'
    assert eval rm_player.energy > 0 and rm_player.exposure_rounds['cold'] == 1
    assert eval 'environment_exposure:cold:1' in rm_test_outcome['events']
    assert eval rm_player.mood == 0 and rm_player.check_streak['success'] == 0 and not any(rm_player.dice_growth_progress.values())
    pause .2
    click pos (1500, 1250)
    assert eval rm_player.current_time_slot == 'morning_2' and rm_player.exposure_rounds['cold'] == 1
