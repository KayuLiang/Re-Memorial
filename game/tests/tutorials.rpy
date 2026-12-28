# Exercise the real tutorial labels and their gameplay entry points.
label rm_tutorial_check_fixture:
    $ _autosave = False
    $ opening_active = False
    $ rm_player = rm_core.create_initial_character()
    $ rm_tutorial_fixture_before = (renpy.random.getstate(), rm_player.energy)
    scene bg doctor_office
    call rm_attribute_check_select("str", min_dice=2, max_dice=2, requirement=9, check_kind="教程测试", allowed_stats=("str", "dex"), required_die_stats=("str", "dex"), thought="先试着选择骰子。")
    $ rm_tutorial_fixture_cancel = _return
    call rm_attribute_check_select("pow", max_dice=2, requirement=10, action_type=rm_core.ACTION_WAKE, thought="该起床了。")
    $ rm_tutorial_fixture_ids = _return
    "教程测试：选骰返回。"
    return

label rm_tutorial_status_fixture:
    $ _autosave = False
    $ opening_active = False
    $ story_hud_status_unlocked = True
    $ rm_player = rm_core.create_initial_character()
    $ rm_core.apply_initial_gameplay_statuses(rm_player)
    scene bg doctor_office
    call rm_status_tutorial
    call rm_status_tutorial
    "教程测试：状态介绍结束。"
    return

label rm_tutorial_settlement_fixture:
    $ _autosave = False
    $ opening_active = False
    $ rm_player = rm_core.create_initial_character()
    scene bg doctor_office
    call rm_test_resolve_pending_cards
    "教程测试：无待结算。"
    $ rm_player.growth_reward_pending["str"] = 1
    $ rm_player.degradation_penalty_pending["str"] = 1
    call rm_test_resolve_pending_cards
    $ rm_player.growth_reward_pending["str"] = 1
    call rm_test_resolve_pending_cards
    "教程测试：结算结束。"
    return

testsuite tutorials:
    parameter tutorial_afm = [None]
    before testcase:
        $ tutorial_afm = _preferences.afm_enable
        $ _preferences.afm_enable = False
    after testcase:
        $ _preferences.afm_enable = tutorial_afm
        run MainMenu(confirm=False)

testcase tutorials.first_check_cancel_and_load:
    run Start("rm_tutorial_check_fixture")
    assert screen "say"
    assert eval not rm_tutorial_check_seen
    advance until screen "attribute_dice_select"
    assert eval rm_tutorial_check_seen
    assert eval (renpy.random.getstate(), rm_player.energy) == rm_tutorial_fixture_before
    assert eval renpy.get_screen_variable("requirement", "attribute_dice_select") == 9
    assert eval renpy.get_screen_variable("allowed_stats", "attribute_dice_select") == ("str", "dex")
    assert eval renpy.get_screen_variable("required_die_stats", "attribute_dice_select") == ("str", "dex")
    click id "check_back"
    assert screen "attribute_dice_select"
    assert eval rm_tutorial_fixture_cancel == "__rm_check_cancel__"
    assert eval renpy.get_screen_variable("required_stat", "attribute_dice_select") == "pow"
    assert eval renpy.get_screen_variable("preview", "attribute_dice_select")["cost"] == 0
    run Function(renpy.save, "tutorial-check", include_screenshot=False)
    run SetVariable("rm_tutorial_check_seen", False)
    run Function(renpy.load, "tutorial-check")
    assert eval rm_tutorial_check_seen
    assert screen "attribute_dice_select"
    click id "check_die_pow_1"
    click id "check_review"
    click id "check_confirm"
    assert eval rm_tutorial_fixture_ids == ["pow_1"]
    assert eval (renpy.random.getstate(), rm_player.energy) == rm_tutorial_fixture_before

testcase tutorials.status_once:
    run Start("rm_tutorial_status_fixture")
    assert eval not rm_tutorial_status_seen
    assert eval story_hud_status_unlocked
    advance until eval rm_tutorial_status_seen
    assert eval renpy.get_screen_variable("what", "say") == "教程测试：状态介绍结束。"

testcase tutorials.pending_reward_and_penalty:
    run Start("rm_tutorial_settlement_fixture")
    assert eval not rm_tutorial_growth_seen and not rm_tutorial_degradation_seen
    assert eval rm_test_pending_request is None
    assert not screen "rm_test_pending_card_choice"
    advance until screen "rm_test_pending_card_choice"
    assert eval rm_tutorial_growth_seen and not rm_tutorial_degradation_seen
    assert eval rm_player.growth_reward_pending["str"] == 1
    $ rm_test_pending_request["cards"] = [dict(choice_index=0, type="add_new_die", die_sides=6, face_total=18)]
    run Function(renpy.restart_interaction)
    click id "growth_card_0"
    click id "growth_confirm"
    click id "growth_receipt_continue"
    advance until screen "rm_test_pending_card_choice"
    assert eval rm_tutorial_degradation_seen
    assert eval rm_player.growth_reward_pending["str"] == 0 and rm_player.degradation_penalty_pending["str"] == 1
    $ rm_test_pending_request["cards"] = [dict(choice_index=i, type="decrease_random_face") for i in range(3)]
    run Function(renpy.restart_interaction)
    click id "growth_card_0"
    click id "growth_confirm"
    advance until screen "rm_test_pending_card_choice"
    assert eval rm_test_pending_request["remaining"] == 1
    click id "growth_card_0"
    click id "growth_confirm"
    advance until screen "rm_test_pending_card_choice"
    assert eval rm_player.degradation_penalty_pending["str"] == 0
    assert eval rm_tutorial_growth_seen and rm_tutorial_degradation_seen
    $ rm_test_pending_request["cards"] = [dict(choice_index=0, type="add_new_die", die_sides=6, face_total=18)]
    run Function(renpy.restart_interaction)
    click id "growth_card_0"
    click id "growth_confirm"
    click id "growth_receipt_continue"
    advance until "教程测试：结算结束。"
    assert eval rm_player.growth_reward_pending["str"] == 0
