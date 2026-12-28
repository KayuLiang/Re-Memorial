# Regression coverage for shared growth rules and the real die-choice screen.
testsuite dice_growth:
    parameter saved_afm = [None]
    before testcase:
        $ saved_afm = _preferences.afm_enable
        $ _preferences.afm_enable = False
    after testcase:
        $ _preferences.afm_enable = saved_afm
        run MainMenu(confirm=False)

testcase dice_growth.training_penalty_before_next_round:
    run Start("rm_test_flow_start")
    $ rm_tutorial_check_seen = True
    $ rm_tutorial_degradation_seen = True
    pause until screen "choice" timeout 5
    python:
        rm_player.mood = 0
        rm_player.degradation_progress["str"] = 5
        rm_player.training_load = 2
        rm_player.find_die("str_1").faces = [1] * 6
        rm_player.dice_pool.append(rm_core.RMDice("str_regression", "str", [1] * 6))
        rm_player.energy = rm_core.energy_max(rm_player)
    click "不吃"
    pause .2
    click pos (1500, 1250)
    pause .2
    click pos (1500, 1250)
    pause until screen "rm_test_schedule_select" timeout 5
    click id "sel_open"
    click id "sel_list_铁熊健身房"
    click id "sel_list_铁熊健身房"
    click id "sel_card_test_strength_training"
    click id "sel_card_test_strength_training"
    click id "sel_confirm"
    pause until screen "attribute_dice_select" timeout 5
    $ renpy.set_screen_variable("selected_die_ids", renpy.python.RevertableList(("str_1", "str_regression")), screen="attribute_dice_select")
    run Function(renpy.restart_interaction)
    pause .2
    click id "check_review"
    pause .2
    click id "check_confirm"
    pause until screen "attribute_check_roll_animation" timeout 5
    click id "check_roll_action"
    pause until screen "attribute_check_result" timeout 7
    pause until screen "attribute_check_result" timeout 5
    assert eval rm_test_check_result["_result"].dice_ids == ["str_1", "str_regression"]
    assert eval rm_test_check_result["_result"].rank == rm_core.RESULT_BIG_FAILURE
    pause until eval renpy.get_screen_variable("result_ready","attribute_check_result") timeout 2
    click id "check_continue"
    assert eval rm_player.degradation_penalty_pending["str"] == 1
    assert eval rm_player.degradation_progress["str"] == 0
    assert eval rm_player.current_time_slot == "morning_1"
    pause .2
    click pos (1500, 1250)
    pause .2
    click pos (1500, 1250)
    pause until screen "rm_test_pending_card_choice" timeout 5
    assert eval rm_test_pending_request["mode"] == "degradation"
    assert eval rm_player.current_time_slot == "morning_1"
    # Choose two distinct displayed cards; the pending count is consumed after both.
    $ rm_test_pending_request['cards'] = renpy.python.RevertableList(rm_core.RevertableDict(type='seal_die',choice_index=i) for i in range(3))
    run Function(renpy.restart_interaction)
    click id "growth_card_0"
    click id "growth_confirm"
    pause until not screen "rm_test_pending_card_choice" timeout 5
    assert eval rm_player.degradation_penalty_pending["str"] == 1
    assert eval rm_test_pending_request['remaining'] == 1
    pause .2
    click pos (1500, 1250)
    pause .2
    click pos (1500, 1250)
    pause until screen "rm_test_pending_card_choice" timeout 5
    click id "growth_card_0"
    click id "growth_confirm"
    pause until not screen "rm_test_pending_card_choice" timeout 5
    assert eval rm_player.degradation_penalty_pending["str"] == 0
    assert eval rm_player.current_time_slot == "morning_1"
    pause .2
    click pos (1500, 1250)
    assert eval rm_player.current_time_slot == "morning_2"
    assert eval rm_player.degradation_progress["str"] == 0

testcase dice_growth.training_target_survives_reentry:
    run Start("rm_test_flow_start")
    $ rm_tutorial_check_seen = True
    pause until screen "choice" timeout 5
    $ rm_player.training_load = 1
    click "不吃"
    pause .2
    click pos (1500, 1250)
    pause .2
    click pos (1500, 1250)
    pause until screen "rm_test_schedule_select" timeout 5
    click id "sel_open"
    click id "sel_list_铁熊健身房"
    click id "sel_list_铁熊健身房"
    click id "sel_card_test_strength_training"
    click id "sel_card_test_strength_training"
    click id "sel_confirm"
    pause until screen "attribute_dice_select" timeout 5
    $ first_training_target = rm_test_requirement
    click id "check_back"
    pause until screen "rm_test_schedule_select" timeout 5
    click id "sel_open"
    click id "sel_list_铁熊健身房"
    click id "sel_list_铁熊健身房"
    click id "sel_card_test_strength_training"
    click id "sel_card_test_strength_training"
    click id "sel_confirm"
    pause until screen "attribute_dice_select" timeout 5
    assert eval rm_test_requirement == first_training_target
    assert eval rm_player.current_time_slot == "morning_1"

testcase dice_growth.sleep_converts_training_once:
    run Start("rm_test_flow_start")
    pause until screen "choice" timeout 5
    python:
        rm_player.dice_growth_progress["dex"] = 18
        rm_core.start_turn(rm_player, "sleep_decision")
    run Jump("rm_test_flow_loop")
    pause until screen "choice" timeout 5
    click "睡觉"
    assert eval rm_test_outcome["events"].count("growth_reward_pending:dex") == 1
    assert eval rm_player.dice_growth_progress["dex"] == 0
    assert eval rm_player.growth_reward_pending["dex"] == 1
    assert eval rm_player.day == 102
    assert eval rm_player.current_time_slot == "breakfast"
    # Card selection is covered separately; this case checks the sleep payout.
    $ rm_player.growth_reward_pending["dex"] = 0
    pause .2
    click pos (1500, 1250)
    pause until screen "choice" timeout 5
    python:
        rm_core.start_turn(rm_player, "sleep_decision")
    run Jump("rm_test_flow_loop")
    pause until screen "choice" timeout 5
    click "睡觉"
    assert eval "growth_reward_pending:dex" not in rm_test_outcome["events"]
    assert eval rm_player.growth_reward_pending["dex"] == 0
    assert eval rm_player.day == 103

testcase dice_growth.chosen_upgrade:
    run Start("rm_test_dice_growth_choice")
    pause until screen "rm_test_pending_die_choice" timeout 5
    assert eval [die["id"] for die in rm_test_pending_dice_choices(rm_test_pending_request, rm_test_pending_card)] == ["str_1"]
    assert id "growth_die_str_1"
    assert not id "growth_die_str_capped"
    click id "growth_die_str_1"
    click id "growth_confirm"
    pause until screen "choice" timeout 5
    assert eval len(rm_player.find_die("str_1").faces) == 8
    assert eval rm_player.find_die("str_1").faces[-2:] == [1, 6]
    assert eval len(rm_player.find_die("str_capped").faces) == 12
    assert eval rm_player.growth_reward_pending["str"] == 0

label rm_test_dice_growth_choice:
    $ rm_player = rm_core.create_initial_character()
    $ rm_player.find_die("str_1").faces = [1, 2, 3, 4, 5, 6]
    $ rm_player.dice_pool.append(rm_core.RMDice("str_capped", "str", [12] * 12))
    $ rm_player.growth_reward_pending["str"] = 1
    $ rm_test_pending_request = {"mode": "growth", "attr": "str"}
    $ rm_test_pending_card = {"type": "upgrade_chosen_die_type"}
    $ rm_test_pending_card['choice_index'] = 0
    $ rm_test_pending_request.update(remaining=1,cards=rm_core.RevertableList([rm_test_pending_card]))
    call screen rm_test_pending_die_choice(rm_test_pending_request, rm_test_pending_card)
    $ rm_test_pending_card = rm_test_apply_card_selection(rm_test_pending_card, _return)
    $ rm_test_pending_result_text = rm_test_apply_pending_card(rm_test_pending_request, rm_test_pending_card)
    menu:
        "返回":
            return

testcase dice_growth.chosen_increase:
    run Start("rm_test_dice_growth_increase")
    pause until screen "rm_test_pending_die_choice" timeout 5
    assert eval [die["id"] for die in rm_test_pending_dice_choices(rm_test_pending_request, rm_test_pending_card)] == ["str_1"]
    assert not id "growth_die_str_capped"
    click id "growth_die_str_1"
    click id "growth_confirm"
    pause until screen "rm_test_pending_face_choice" timeout 5
    assert eval rm_test_pending_face_choices("str_1", card=rm_test_pending_card) == [{"index": 2, "value": 5}]
    pause 1.6
    click id "growth_face_2"
    click id "growth_confirm"
    pause until screen "choice" timeout 5
    assert eval rm_player.find_die("str_1").faces == [6] * 6
    assert eval rm_player.growth_reward_pending["str"] == 0

label rm_test_dice_growth_increase:
    $ rm_player = rm_core.create_initial_character()
    $ rm_player.find_die("str_1").faces = [6, 6, 5, 6, 6, 6]
    $ rm_player.dice_pool.append(rm_core.RMDice("str_capped", "str", [8] * 8))
    $ rm_player.growth_reward_pending["str"] = 1
    $ rm_test_pending_request = {"mode": "growth", "attr": "str"}
    $ rm_test_pending_card = {"type": "increase_chosen_face", "increase_amount": 2}
    $ rm_test_pending_card['choice_index'] = 0
    $ rm_test_pending_request.update(remaining=1,cards=rm_core.RevertableList([rm_test_pending_card]))
    call screen rm_test_pending_die_choice(rm_test_pending_request, rm_test_pending_card)
    $ rm_test_pending_card = rm_test_apply_card_selection(rm_test_pending_card, _return)
    call screen rm_test_pending_face_choice(rm_test_pending_card["die_id"], rm_test_pending_card)
    $ rm_test_pending_card = rm_test_apply_card_selection(rm_test_pending_card, face_index=_return)
    $ rm_test_pending_result_text = rm_test_apply_pending_card(rm_test_pending_request, rm_test_pending_card)
    menu:
        "返回":
            return
