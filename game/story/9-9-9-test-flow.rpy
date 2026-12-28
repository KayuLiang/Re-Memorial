label rm_ui_test_menu:
    menu:
        "接下来要测试什么呢？"

        "对话框UI":
            $ rm_ui_test_skin_active = True
            call screen rm_ui_test_dialogue_preview
            jump rm_ui_test_menu

        "时钟与心境条":
            $ rm_ui_test_skin_active = True
            call screen rm_ui_test_hud_preview
            jump rm_ui_test_menu

        "检定界面":
            $ rm_ui_test_skin_active = True
            $ rm_test_start_flow()
            jump rm_test_flow_loop

        "奖励选择":
            $ rm_ui_test_skin_active = True
            call rm_ui_test_reward_choice
            jump rm_ui_test_menu

        "旋转药盒":
            call rm_pillbox_demo
            jump rm_ui_test_menu

        "病例交互原型":
            call rm_case_prototype_demo
            jump rm_ui_test_menu

        "病例墨液切页":
            call rm_case_ink_demo
            jump rm_ui_test_menu

        "返回标题菜单":
            $ rm_ui_test_skin_active = False
            return


label rm_ui_test_reward_choice:
    $ rm_ui_test_skin_active = True
    $ rm_test_start_flow()
    $ rm_test_reward_request = rm_test_prepare_growth_reward_test()
    if rm_test_reward_request:
        call rm_test_resolve_pending_cards
        "[rm_test_pending_result_text]"
    else:
        "奖励选择测试无法启动：没有可用的成长奖励。"
    return


label rm_test_flow_start:
    # 餐次、六个常规行动轮、睡觉决定，以及最多三个深夜行动轮。
    $ rm_ui_test_skin_active = False
    $ rm_test_start_flow()
    jump rm_test_flow_loop


label rm_test_flow_loop:
    if rm_core.is_dead(rm_ensure_player()):
        jump rm_health_end
    $ rm_test_sync_clock()
    $ rm_test_node = rm_ensure_player().current_time_slot
    $ rm_medicine_context = rm_pillbox.due_context(rm_ensure_player())
    if rm_medicine_context:
        call rm_medicine_node(rm_medicine_context)

    if rm_test_node in rm_core.MEAL_SLOTS:
        menu:
            "现在是[rm_test_turn_text()]时间。"
            "吃饭":
                $ rm_core.choose_meal(rm_ensure_player(), True)
            "自己做饭":
                call rm_kitchen_flow
            "不吃":
                $ rm_core.choose_meal(rm_ensure_player(), False)
        jump rm_test_flow_loop

    if rm_test_node in rm_core.SLEEP_DECISIONS:
        menu:
            "今天就到这里，还是继续？"
            "睡觉":
                call rm_test_sleep_flow
            "继续行动":
                $ rm_core.continue_night(rm_ensure_player())
            "吃夜宵" if rm_test_node in ("night_break_1", "night_break_2") and not rm_ensure_player().night_snack_eaten:
                $ rm_core.choose_night_snack(rm_ensure_player())
        jump rm_test_flow_loop

    if rm_test_node == "forced_sleep":
        "你再也撑不住了，眼前一黑，失去了意识。"
        call rm_test_sleep_flow
        jump rm_test_flow_loop

    if rm_test_node == "wake_check":
        call rm_test_wake_flow
        jump rm_test_flow_loop

    "现在是[rm_test_day_text()][rm_test_turn_text()]时间点。"
    "接下来要做什么。"

label rm_test_schedule_choice:

    call screen rm_test_schedule_select
    $ selected_schedule = _return

    if selected_schedule == "__rm_ui_test_exit__":
        $ rm_ui_test_skin_active = False
        jump rm_ui_test_menu

    if selected_schedule == "pick_media":
        call screen rm_media_picker(rm_check_plan_draft["card"])
        if _return and _return != rm_media_material:
            $ rm_media_material = _return
            $ rm_check_plan_draft = dict(place=rm_check_plan_draft["place"], area=rm_check_plan_draft["area"], card=rm_check_plan_draft["card"], item=rm_media_material)
        jump rm_test_schedule_choice

    $ rm_destination = rm_check_plan_draft["place"]
    if selected_schedule == "outing":
        $ rm_check_plan_draft = None
        call rm_outing_flow(rm_action_location or "家", rm_destination)
        $ rm_action_location = _return
        $ rm_core.end_action_round(rm_ensure_player(), rng=renpy.random)
        call rm_test_resolve_pending_cards
        $ rm_test_advance_turn(selected_schedule)
        jump rm_test_flow_loop

    if rm_test_schedule_uses_check(selected_schedule):
        call rm_test_schedule_check_flow(selected_schedule)
        if _return is False:
            jump rm_test_schedule_choice
    else:
        $ rm_check_plan_draft = None
        $ rm_test_outcome = rm_test_execute_rest_schedule(selected_schedule)

    "[rm_test_last_result_text]"

    if rm_test_outcome.get("available", True):
        $ rm_action_location = rm_destination
        call rm_test_resolve_pending_cards
        $ rm_test_advance_turn(selected_schedule)
    jump rm_test_flow_loop


label rm_test_sleep_flow:
    $ rm_core.settle_medication_day(rm_ensure_player())
    $ rm_sleep_dice_ids = [die.id for die in rm_core.usable_dice(rm_ensure_player(), "con")]
    $ rm_sleep_bonus_counts = rm_core.sleep_advantage_counts(rm_ensure_player(), rm_core.usable_dice(rm_ensure_player(), "con"))
    $ rm_sleep_bonus_count = max(0, rm_sleep_bonus_counts[0] - rm_sleep_bonus_counts[1])
    $ rm_sleep_bonus_die_ids = []
    if rm_sleep_bonus_count and rm_sleep_dice_ids:
        call screen attribute_check_choose_bonus_dice(rm_sleep_dice_ids, rm_sleep_bonus_count)
        $ rm_sleep_bonus_die_ids = _return
    $ rm_test_outcome = rm_test_execute_rest_schedule("test_sleep", bonus_die_ids=rm_sleep_bonus_die_ids)
    if rm_core.is_dead(rm_ensure_player()):
        jump rm_health_end
    "[rm_test_last_result_text]"
    call rm_test_resolve_pending_cards
    return


label rm_test_wake_flow:
    "该起床了。这次意志检定不消耗精力。"
    if rm_core.usable_dice(rm_ensure_player(), "pow"):
        $ rm_wake_requirement = rm_core.wake_requirement(rm_ensure_player())
        $ rm_wake_max_dice = rm_core.max_dice_for_check(rm_core.CheckSpec("pow", rm_wake_requirement), rm_core.mood_check_profile(rm_core.mood_state(rm_ensure_player())))
        $ rm_wake_dice = None
        while rm_wake_dice is None:
            menu:
                "选择起床骰子":
                    pass
            call rm_attribute_check_select("pow", min_dice=1, max_dice=rm_wake_max_dice, requirement=rm_wake_requirement, check_kind="起床", action_type=rm_core.ACTION_WAKE, thought="该起床了。")
            $ rm_wake_dice = _return
            if rm_wake_dice == "__rm_check_cancel__":
                $ rm_wake_dice = None
        if rm_wake_dice == "__rm_ui_test_exit__":
            $ rm_ui_test_skin_active = False
            jump rm_ui_test_menu
        $ rm_wake_spec = rm_core.CheckSpec("pow", rm_wake_requirement, rm_wake_dice, action_type=rm_core.ACTION_WAKE)
        $ rm_wake_advantage, rm_wake_disadvantage = rm_core.check_advantage_counts(rm_ensure_player(), rm_wake_spec, dice=[rm_ensure_player().find_die(die_id) for die_id in rm_wake_dice])
        $ rm_wake_bonus_dice = []
        if rm_wake_advantage > rm_wake_disadvantage:
            call screen attribute_check_choose_bonus_dice(rm_wake_dice, rm_wake_advantage-rm_wake_disadvantage)
            $ rm_wake_bonus_dice = _return
        $ rm_wake_result = rm_core.perform_wake_check(rm_ensure_player(), rm_wake_requirement, rm_wake_dice, rng=renpy.random, bonus_die_ids=rm_wake_bonus_dice)
        if not rm_wake_result.available:
            jump rm_test_wake_flow
        $ rm_wake_display = rm_test_result_dict_for_schedule(rm_wake_result, rm_ensure_player(), rm_wake_dice, "test_sleep")
        call screen attribute_check_roll_animation(rm_wake_display)
        call screen attribute_check_result(rm_wake_display)
    else:
        "没有可用的意志骰，你没能提前醒来。"
        $ rm_wake_result = rm_core.RESULT_FAILURE
    $ rm_wake_outcome = rm_core.finish_wake(rm_ensure_player(), rm_wake_result, rng=renpy.random)
    if rm_core.is_dead(rm_ensure_player()):
        jump rm_health_end
    $ rm_test_sync_clock()
    if rm_wake_outcome["skip_morning"] == 2:
        "醒来时已经到了午饭时间。"
    elif rm_wake_outcome["skip_morning"] == 1:
        "你睡过了上午的第一轮。"
    else:
        "你按正常时间起床了。"
    if "healthy_routine_blocked" in rm_wake_outcome["events"]:
        if "good_routine_spent" in rm_wake_outcome["events"]:
            "健康作息抵消了本次疲劳和涣散，随后消失。"
        else:
            "健康作息抵消了本次疲劳和涣散，并保留下来。"
    elif "good_routine_spent" in rm_wake_outcome["events"]:
        "这次健康作息未能抵消熬夜影响，并已消耗。"
    if rm_wake_outcome["fatigue"]:
        "熬夜带来了1层疲劳，精力上限降低1点。"
    if rm_wake_outcome["distraction"]:
        "提前起床带来了[rm_wake_outcome['distraction']]层涣散。"
    $ rm_wake_disease_events = [event for event in rm_wake_outcome["events"] if isinstance(event, dict) or isinstance(event, str) and event.startswith(("deep_fatigue_", "recover_", "training_compensation:", "enter_", "deepen_", "switch_to_"))]
    if rm_wake_disease_events:
        $ rm_wake_disease_text = rm_test_event_text(rm_wake_disease_events)
        "[rm_wake_disease_text]"
    call rm_test_resolve_pending_cards
    return


label rm_test_schedule_check_flow(schedule_id):
    if not rm_test_schedule_available(schedule_id):
        $ rm_test_last_result_text = rm_test_schedule_unavailable_text(schedule_id)
        return False
    $ rm_test_required_stat = rm_test_check_attribute(schedule_id)
    $ rm_test_requirement = rm_test_check_requirement(schedule_id)
    $ rm_test_check_kind = rm_test_schedule_names()[schedule_id]
    $ rm_test_allowed_stats = rm_test_allowed_die_attributes(schedule_id)
    $ rm_test_required_die_stats = rm_test_required_die_attributes(schedule_id)
    $ rm_test_preview_spec = rm_test_make_check_spec(schedule_id, requirement=rm_test_requirement)
    $ rm_test_check_plan = rm_check_plan_draft if (rm_check_plan_draft or {}).get("card") == schedule_id else None
    $ selected_die_ids = None

    while selected_die_ids is None:
        call rm_attribute_check_select(rm_test_required_stat, min_dice=1, max_dice=3, requirement=rm_test_requirement, check_kind=rm_test_check_kind, action_type=rm_core.ACTION_SCHEDULE, allowed_stats=rm_test_allowed_stats, required_die_stats=rm_test_required_die_stats, check_spec=rm_test_preview_spec, plan=rm_test_check_plan)
        $ selected_die_ids = _return

        if selected_die_ids == "__rm_check_cancel__":
            return False

        if selected_die_ids == "__rm_ui_test_exit__":
            $ rm_ui_test_skin_active = False
            jump rm_ui_test_menu

    $ rm_bonus_count = rm_test_bonus_reroll_count(schedule_id, selected_die_ids)
    $ rm_bonus_die_ids = []
    if rm_bonus_count:
        call screen attribute_check_choose_bonus_dice(selected_die_ids, rm_bonus_count, plan=rm_test_check_plan)
        $ rm_bonus_die_ids = _return
    $ rm_test_check_result = rm_test_perform_schedule_check(schedule_id, selected_die_ids, rm_test_requirement, rm_bonus_die_ids)
    if rm_test_check_plan:
        $ rm_test_check_result["_check_plan"] = rm_test_check_plan
    $ rm_check_plan_draft = None

    call screen attribute_check_roll_animation(rm_test_check_result)

    call screen attribute_check_result(rm_test_check_result)

    while rm_core.mania_retry_limit(rm_test_check_result['_result']) > getattr(rm_test_check_result['_result'], 'retry_count', 0):
        menu:
            "追加检定":
                $ rm_retry_result = rm_core.perform_mania_retry(rm_ensure_player(), rm_test_check_result['_result'], rng=renpy.random, bonus_die_ids=rm_bonus_die_ids)
                if rm_retry_result is not None and rm_retry_result.available:
                    $ rm_retry_display = rm_test_result_dict_for_schedule(rm_retry_result, rm_ensure_player(), selected_die_ids, schedule_id)
                    if rm_test_check_plan:
                        $ rm_retry_display["_check_plan"] = rm_test_check_plan
                        $ rm_retry_display["_check_retry"] = True
                    call screen attribute_check_roll_animation(rm_retry_display)
                    call screen attribute_check_result(rm_retry_display)
                else:
                    $ rm_test_check_result['_result'].retry_count = rm_core.mania_retry_limit(rm_test_check_result['_result'])
            "结束本次检定":
                $ rm_test_check_result['_result'].retry_count = rm_core.mania_retry_limit(rm_test_check_result['_result'])

    $ rm_test_outcome = rm_test_finalize_schedule_check(schedule_id, rm_test_check_result)
    while rm_ensure_player().reading_information_queue:
        $ rm_reading_node = rm_ensure_player().reading_information_queue[0]
        if rm_reading_node.get('text'):
            "[rm_reading_node['text']]"
        else:
            system "阅读信息节点[rm_reading_node['node']]：文本待配置。"
        $ rm_ensure_player().reading_information_queue.pop(0)
    return True


label rm_test_resolve_pending_cards(growth_only=False):
    $ rm_test_pending_request = rm_test_pending_card_request(growth_only=growth_only)
    while rm_test_pending_request:
        call rm_growth_settlement_tutorial(rm_test_pending_request["mode"])
        "[rm_test_pending_card_title(rm_test_pending_request)]"
        if rm_test_pending_request["mode"] == "growth":
            call rm_reward_growth_flow(rm_test_pending_request)
            if _return == "__rm_ui_test_exit__":
                $ rm_ui_test_skin_active = False
                jump rm_ui_test_menu
            $ rm_test_pending_request = rm_test_pending_card_request(growth_only=growth_only)
        else:
            $ rm_test_pending_confirmed = False
            while not rm_test_pending_confirmed:
                call screen rm_test_pending_card_choice(rm_test_pending_request)
                $ rm_test_pending_card = _return
                if rm_test_pending_card == "__rm_ui_test_exit__":
                    $ rm_ui_test_skin_active = False
                    jump rm_ui_test_menu

                $ rm_test_pending_card = rm_core.reveal_pending_card(rm_test_pending_request, rm_test_pending_card, rng=renpy.random)
                $ rm_test_pending_die_id = None
                $ rm_test_pending_face_index = None
                if rm_test_card_needs_die_choice(rm_test_pending_card):
                    $ rm_test_choosing_die = True
                    while rm_test_choosing_die:
                        call screen rm_test_pending_die_choice(rm_test_pending_request, rm_test_pending_card, allow_back=not bool(rm_test_pending_card.get('fog_mode')))
                        $ rm_test_pending_die_id = None if _return == "__rm_reward_back__" else _return
                        if rm_test_pending_die_id == "__rm_ui_test_exit__":
                            $ rm_ui_test_skin_active = False
                            jump rm_ui_test_menu
                        if rm_test_pending_die_id is not None and rm_test_card_needs_face_choice(rm_test_pending_card):
                            call screen rm_test_pending_face_choice(rm_test_pending_die_id, rm_test_pending_card, allow_back=not bool(rm_test_pending_card.get('fog_mode')))
                            $ rm_test_pending_face_index = None if _return == "__rm_reward_back__" else _return
                            if rm_test_pending_face_index == "__rm_ui_test_exit__":
                                $ rm_ui_test_skin_active = False
                                jump rm_ui_test_menu
                            $ rm_test_choosing_die = rm_test_pending_face_index is None
                        else:
                            $ rm_test_choosing_die = False
                $ rm_test_pending_confirmed = not rm_test_card_needs_die_choice(rm_test_pending_card) or rm_test_pending_die_id is not None

            $ rm_test_pending_card = rm_test_apply_card_selection(rm_test_pending_card, rm_test_pending_die_id, rm_test_pending_face_index)
            $ rm_test_pending_result_text = rm_test_apply_pending_card(rm_test_pending_request, rm_test_pending_card)
            "[rm_test_pending_result_text]"
            if rm_test_pending_request['remaining'] == 0:
                $ rm_test_pending_request = rm_test_pending_card_request()
    return


label test_rm_ui_layout_editor:
    call screen rm_ui_layout_editor("dice_select")
    return

