# Explicit developer fixtures for the 2026-10 numeric revision.
label rm_numeric_revision_rollback_preview:
    $ _autosave = False
    $ opening_active = False
    $ story_hud_hidden = True
    $ rm_player = rm_core.create_initial_character({"str":10,"dex":10,"int":10}, renpy.random)
    $ rm_core.start_turn(rm_player, "morning_1")
    $ numeric_revision_check = None
    "新版数值变化前。"
    python:
        rm_player.mood = 100
        rm_core.apply_disease_entry(rm_player)
        rm_player.mood = -100
        rm_core.apply_disease_switch(rm_player)
        numeric_revision_material = dict(id="numeric_test_book",kind="short")
        rm_core.apply_reading_progress(rm_player,numeric_revision_material,rm_core.RESULT_BIG_SUCCESS)
        rm_player.reading_fatigue = 2
        rm_core.grant_home_environment(rm_player,2)
        rm_player.training_compensation_pending['str'] = 1
        rm_player.morning_disease_events.append('numeric_test_recovery')
        rm_core.complete_school_session(rm_player,'numeric_test_session')
        numeric_revision_check = rm_core.perform_check(rm_player,rm_core.CheckSpec('str',5,['str_1']),renpy.random)
        rm_core.end_turn(rm_player,rm_core.RevertableDict(check=numeric_revision_check),renpy.random)
    "新版数值变化后。"
    while True:
        pause

label rm_numeric_revision_activity_preview:
    $ _autosave = False
    $ opening_active = False
    $ story_hud_hidden = True
    $ rm_test_flow_active = False
    $ rm_tutorial_check_seen = True
    $ rm_media_material = None
    $ rm_player = rm_core.create_initial_character({"str":10,"dex":10,"int":10},renpy.random)
    $ rm_player.find_die('int_1').faces = [6]*6
    $ rm_player.find_die('dex_1').faces = [6]*6
    $ rm_core.start_turn(rm_player,'morning_1')
    call rm_test_schedule_check_flow('television')
    "电视行动结算完成。"
    # Keep the second UI sample independent of the first action's random emotion.
    $ rm_player.emotions.clear()
    $ rm_player.long_emotions.clear()
    call rm_test_schedule_check_flow('housework')
    "家务行动结算完成。"
    while True:
        pause

label rm_numeric_revision_mania_preview:
    $ _autosave = False
    $ opening_active = False
    $ story_hud_hidden = True
    $ rm_tutorial_check_seen = True
    $ rm_test_training_location = 'home'
    $ rm_player = rm_core.create_initial_character({"str":10,"dex":10,"int":10},renpy.random)
    $ rm_player.home_equipment['dumbbell_level'] = 2
    $ rm_player.disease_state = rm_core.DISEASE_MANIA
    $ rm_player.disease_stage = 2
    $ rm_player.find_die('str_1').faces = [2]*6
    $ rm_player.dice_pool.append(rm_core.RMDice('numeric_retry','str',[2]*6))
    $ rm_core.start_turn(rm_player,'morning_1')
    call rm_test_schedule_check_flow('test_strength_training')
    "追加检定结算完成。"
    while True:
        pause

label rm_numeric_revision_weekend_preview:
    $ _autosave = False
    $ opening_active = False
    python:
        rm_player=rm_core.create_initial_character({'str':10,'dex':10,'int':10},renpy.random)
        rm_player.day=rm_player.weekday=7
        for die in rm_player.dice_pool:
            die.faces=[4]*4 if die.attribute=='con' else [6]*6 if die.attribute in ('str','dex','int') else die.faces
        rm_player.energy=rm_core.energy_max(rm_player)
        rm_player.training_compensation_pending['str']=1
        rm_core.start_day(rm_player)
        numeric_revision_actions=[]
        tasks=('strength','reading','television','housework','rest','dex')
        while rm_player.current_time_slot!='sleep_decision':
            if rm_player.current_time_slot in rm_core.MEAL_SLOTS:
                rm_core.choose_meal(rm_player,True)
                continue
            task=tasks[len(numeric_revision_actions)]
            if task=='rest':
                numeric_revision_rest=rm_core.resolve_test_day_rest(rm_player,renpy.random)
                numeric_revision_turn=rm_core.RevertableDict(events=numeric_revision_rest['events'])
            else:
                attr='str' if task=='strength' else 'dex' if task in ('housework','dex') else 'int'
                die_id=rm_player.dice_for(attr)[0].id
                if task in ('strength','dex'):
                    spec=rm_core.CheckSpec(attr,rm_core.test_training_requirement(rm_player,attr),[die_id],training=True,sport=True,bonus_die_ids=[die_id]*10)
                else:
                    material=dict(id='numeric_journey',kind='short') if task=='reading' else None
                    spec=rm_core.make_activity_spec(rm_player,task,[die_id],material=material,bonus_die_ids=[die_id]*10)
                check=rm_core.perform_check(rm_player,spec,renpy.random)
                assert check.available,check.reason
                numeric_revision_turn=rm_core.RevertableDict(check=check)
            rm_core.end_turn(rm_player,numeric_revision_turn,renpy.random)
            numeric_revision_actions.append(task)
        numeric_revision_night=rm_core.begin_sleep(rm_player,renpy.random,bonus_die_ids=['con_1']*10)
    "跨周行动结算完成。"
    while True:
        pause

testsuite numeric_revision:
    parameter saved_afm = [None]
    before testcase:
        $ saved_afm = _preferences.afm_enable
        $ _preferences.afm_enable = False
    after testcase:
        $ _preferences.afm_enable = saved_afm
        run MainMenu(confirm=False)

testcase numeric_revision.rollback_new_fields:
    run Start('rm_numeric_revision_rollback_preview')
    pause .2
    assert "新版数值变化前"
    click pos (1500,1250)
    pause .2
    assert "新版数值变化后"
    assert eval rm_player.disease_state == rm_core.DISEASE_DEPRESSION and rm_player.disease_stage == 2
    assert eval rm_player.training_compensation_pending['str'] == 1
    assert eval rm_player.book_progress['numeric_test_book'] == 6 and len(rm_player.reading_information_queue) == 2
    assert eval rm_player.reading_fatigue == 2 and len(rm_player.home_environment_expiries) == 2
    assert eval isinstance(numeric_revision_check,rm_core.RevertableObject) and numeric_revision_check.time_advanced
    assert eval isinstance(rm_player.book_progress,rm_core.RevertableDict) and isinstance(rm_player.reading_information_queue,rm_core.RevertableList)
    run Rollback(force=True)
    pause .2
    assert "新版数值变化前"
    assert eval rm_player.disease_state == rm_core.DISEASE_NONE and rm_player.disease_stage == 0
    assert eval rm_player.book_progress == {} and rm_player.reading_information_queue == []
    assert eval rm_player.training_compensation_pending['str'] == 0 and rm_player.morning_disease_events == []
    assert eval rm_player.reading_fatigue == 0 and rm_player.home_environment_expiries == []
    assert eval rm_player.formal_attributes['pow'] == 10 and rm_player.completed_school_sessions == {}
    assert eval numeric_revision_check is None and rm_player.current_time_slot == 'morning_1'

testcase numeric_revision.save_new_fields_and_settlement:
    run Start('rm_numeric_revision_rollback_preview')
    pause .2
    click pos (1500,1250)
    pause .2
    assert "新版数值变化后"
    run Function(renpy.save,'numeric-revision',include_screenshot=False)
    python:
        rm_player.book_progress.clear()
        rm_player.reading_information_queue.clear()
        rm_player.training_compensation_pending['str'] = 0
    run Function(renpy.load,'numeric-revision')
    pause .2
    assert "新版数值变化后"
    assert eval rm_player.book_progress['numeric_test_book'] == 6 and len(rm_player.reading_information_queue) == 2
    assert eval rm_player.training_compensation_pending['str'] == 1
    $ numeric_revision_mood = rm_player.mood
    run Function(rm_core.end_turn,rm_player,rm_core.RevertableDict(check=numeric_revision_check))
    assert eval rm_player.current_time_slot == 'morning_2' and rm_player.mood == numeric_revision_mood

testcase numeric_revision.television_and_housework_ui:
    run Start('rm_numeric_revision_activity_preview')
    pause until screen 'attribute_dice_select' timeout 5
    click id 'check_die_int_1'
    click id 'check_review'
    click id 'check_confirm'
    pause until screen 'attribute_check_roll_animation' timeout 5
    click id 'check_roll_action'
    pause until screen 'attribute_check_result' timeout 8
    pause until eval renpy.get_screen_variable('result_ready','attribute_check_result') timeout 3
    click id 'check_continue'
    assert "电视行动结算完成"
    assert eval rm_test_outcome['check'].rank == rm_core.RESULT_HARD_SUCCESS
    assert eval abs(rm_player.mood-12.6) < 1e-9 and 0 <= rm_player.dice_growth_progress['int'] <= 4
    assert eval rm_player.attribute_bonuses['int'] == [] and rm_player.training_load == 0
    pause .2
    click pos (1500,1250)
    pause until screen 'attribute_dice_select' timeout 5
    click id 'check_die_dex_1'
    click id 'check_review'
    click id 'check_confirm'
    pause until screen 'attribute_check_roll_animation' timeout 5
    click id 'check_roll_action'
    pause until screen 'attribute_check_result' timeout 8
    pause until eval renpy.get_screen_variable('result_ready','attribute_check_result') timeout 3
    click id 'check_continue'
    assert "家务行动结算完成"
    assert eval rm_core.home_environment_layers(rm_player) == 2 and rm_player.home_environment_expiries == [8,8]
    assert eval rm_test_outcome['check'].space_mood_factor == 1.05 and rm_player.training_load == 0

testcase numeric_revision.mania_retry_ui:
    run Start('rm_numeric_revision_mania_preview')
    pause until screen 'attribute_dice_select' timeout 5
    click id 'check_die_str_1'
    click id 'check_die_numeric_retry'
    click id 'check_review'
    click id 'check_confirm'
    pause until screen 'attribute_check_roll_animation' timeout 5
    click id 'check_roll_action'
    pause until screen 'attribute_check_result' timeout 8
    assert eval rm_test_check_result['_result'].rank == rm_core.RESULT_FAILURE
    pause until eval renpy.get_screen_variable('result_ready','attribute_check_result') timeout 3
    click id 'check_continue'
    pause until screen 'choice' timeout 5
    python:
        rm_player.find_die('str_1').faces = [6]*6
        rm_player.find_die('numeric_retry').faces = [6]*6
    click '追加检定'
    pause until screen 'attribute_check_roll_animation' timeout 5
    click id 'check_roll_action'
    pause until screen 'attribute_check_result' timeout 8
    assert eval rm_retry_result.success and rm_retry_result.energy_cost == 1
    pause until eval renpy.get_screen_variable('result_ready','attribute_check_result') timeout 3
    click id 'check_continue'
    assert "追加检定结算完成"
    assert eval rm_test_outcome['check'].rank == rm_core.RESULT_SUCCESS and rm_player.training_load == 1
    assert eval rm_player.energy == 3 and rm_player.dice_growth_progress['str'] == 6
    assert eval len(rm_test_outcome['check'].retry_attempts) == 1

testcase numeric_revision.six_actions_sleep_and_weekend:
    run Start('rm_numeric_revision_weekend_preview')
    assert "跨周行动结算完成"
    assert eval numeric_revision_actions == ['strength','reading','television','housework','rest','dex']
    assert eval rm_player.day == 8 and rm_player.current_time_slot == 'breakfast'
    assert eval 'large_rest' in numeric_revision_night['events'] and rm_player.formal_attributes['pow'] == 11
    assert eval rm_player.training_load == 0 and rm_player.reading_fatigue == 0
    assert eval rm_player.book_progress['numeric_journey'] == 4 and len(rm_player.reading_information_queue) == 1
    assert eval rm_core.home_environment_layers(rm_player) == 2
    assert eval rm_player.training_compensation_pending['str'] == 0 and 'training_compensation:str:1' in numeric_revision_night['events']
