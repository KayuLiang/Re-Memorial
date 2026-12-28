# Run via python tools/run_renpy_suite.py action_selector.
label rm_selector_preview:
    $ opening_active = False
    $ story_hud_hidden = False
    $ _autosave = False
    $ rm_ui_test_skin_active = False
    $ rm_tutorial_check_seen = True
    $ rm_test_start_flow()
    $ rm_core.start_turn(rm_player, "morning_1")
    $ rm_test_sync_clock()
    scene bg bedroomfro_home
    jump rm_test_schedule_choice

testsuite action_selector:
    after testcase:
        run MainMenu(confirm=False)

testcase action_selector.map_and_cards:
    run Start("rm_selector_preview")
    pause until screen "rm_test_schedule_select" timeout 5
    $ sel_before = (rm_player.energy, rm_player.current_time_slot, renpy.random.getstate(), rm_test_training_location)
    move pos (256,700)
    pause .2
    screenshot "E:/ChatGPT/Temp/rememorial-selector-1215/native-desk.png"
    click pos (2440,105)
    assert not screen "character_panel"
    click id "sel_card_television"
    assert eval renpy.get_screen_variable("preview","rm_test_schedule_select") == "television"
    assert eval renpy.get_screen_variable("chosen","rm_test_schedule_select") is None
    click id "sel_card_television"
    assert eval renpy.get_screen_variable("chosen","rm_test_schedule_select") == "television"
    click id "sel_fold"
    assert id "sel_resume"
    click id "hud_nav_user-square"
    assert screen "character_panel"
    keysym "K_ESCAPE"
    assert id "sel_resume"
    click id "sel_resume"
    assert eval renpy.get_screen_variable("chosen","rm_test_schedule_select") == "television"
    click id "sel_remove"
    keysym "K_e"
    assert id "sel_card_test_dex_training"
    keysym "K_m"
    assert id "sel_point_家"
    click id "sel_list_圣唐纳德面包房"
    move id "sel_point_地下铁餐吧"
    pause .2
    screenshot "E:/ChatGPT/Temp/rememorial-selector-1215/native-street.png"
    click id "sel_link_metro_1"
    assert id "sel_point_第十二街"
    pause .2
    screenshot "E:/ChatGPT/Temp/rememorial-selector-1215/native-city.png"
    click id "sel_city_models"
    assert screen "rm_city_models"
    click id "city_models_close"
    assert not screen "rm_city_models"
    assert id "sel_point_第十二街"
    click id "sel_point_苏活商店街"
    assert id "sel_point_大学城"
    pause .4
    click id "sel_point_苏活商店街"
    move id "sel_link_metro_1"
    pause .2
    screenshot "E:/ChatGPT/Temp/rememorial-selector-1215/native-shops.png"
    click id "sel_point_苏活室内集市"
    click id "sel_floor2"
    assert id "sel_point_千禧年唱片店"
    pause .2
    screenshot "E:/ChatGPT/Temp/rememorial-selector-1215/native-market.png"
    click id "sel_floor3"
    assert id "sel_point_松树洞"
    keysym "K_ESCAPE"
    assert id "sel_point_超市"
    click id "sel_link_第十二街_0"
    assert id "sel_point_超市"
    click id "sel_link_第十二街_0"
    click id "sel_list_十二号公园"
    click id "sel_list_十二号公园"
    assert id "sel_card_test_jogging"
    click id "sel_card_test_jogging"
    keysym "K_RETURN"
    assert eval renpy.get_screen_variable("chosen","rm_test_schedule_select") == "test_jogging"
    assert eval (rm_player.energy, rm_player.current_time_slot, renpy.random.getstate(), rm_test_training_location) == sel_before
    pause .2
    screenshot "E:/ChatGPT/Temp/rememorial-selector-1215/native-run.png"
    click id "sel_confirm"
    assert screen "attribute_dice_select"
    assert eval selected_schedule == "test_jogging" and rm_test_training_location == "park"
    click id "check_back"
    assert screen "rm_test_schedule_select"

testcase action_selector.drag_and_preview:
    run Start("rm_selector_preview")
    pause until screen "rm_test_schedule_select" timeout 5
    drag pos (766,930) to pos (998,545) steps 10
    assert eval renpy.get_screen_variable("chosen","rm_test_schedule_select") == "television"
    keysym "K_r"
    click id "sel_card_reading"
    assert eval renpy.get_screen_variable("preview","rm_test_schedule_select") == "reading"
    click id "sel_card_reading"
    assert eval renpy.get_screen_variable("chosen","rm_test_schedule_select") == "reading"
    assert id "sel_media"
    keysym "K_m"
    pause until id "sel_link_苏活社区诊所_0" timeout 2
    click id "sel_link_苏活社区诊所_0"
    assert eval renpy.get_screen_variable("route","rm_test_schedule_select") == "苏活社区诊所"
    click id "sel_link_苏活社区诊所_0"
    assert eval renpy.get_screen_variable("place","rm_test_schedule_select") == "苏活社区诊所"
    pause .2
    screenshot "E:/ChatGPT/Temp/rememorial-selector-1215/native-clinic.png"
    assert eval not renpy.get_displayable("rm_test_schedule_select", "sel_confirm").is_sensitive()
    click pos (1872,1054)
    assert screen "rm_test_schedule_select"
    keysym "K_m"
    assert id "sel_point_家"
    click id "sel_back"
    click id "sel_point_大学城"
    click id "sel_point_大学城"
    assert id "sel_point_市立图书馆"
    move pos (250,700)
    pause .2
    screenshot "E:/ChatGPT/Temp/rememorial-selector-1215/native-campus.png"
    keysym "K_ESCAPE"
    assert id "sel_point_大学城"
    keysym "K_ESCAPE"
    assert id "sel_open"
    keysym "K_ESCAPE"
    assert id "sel_resume"
    keysym "K_ESCAPE"
    assert id "sel_open"

testcase action_selector.menu_and_scroll:
    run Start("rm_test_flow_start")
    $ rm_tutorial_check_seen = True
    pause until screen "choice" timeout 5
    click "不吃"
    pause .2
    click pos (1500, 1250)
    pause .2
    click pos (1500, 1250)
    pause until screen "rm_test_schedule_select" timeout 5
    move pos (274,750)
    pause .2
    screenshot "E:/ChatGPT/Temp/rememorial-selector-1215/native-entry.png"
    scroll amount 2 pos (756,930)
    pause .2
    screenshot "E:/ChatGPT/Temp/rememorial-selector-1215/native-scroll.png"
    assert id "sel_card_test_jogging"
    scroll amount -2 pos (756,930)
    pause .2
    assert id "sel_card_reading"
    click id "sel_card_housework"
    click id "sel_confirm"
    assert eval renpy.get_screen_variable("chosen","rm_test_schedule_select") == "housework"
    keysym "K_RETURN"
    assert screen "attribute_dice_select"
    assert eval selected_schedule == "housework" and rm_test_required_stat == "dex"

testcase action_selector.dice_draft_and_roll:
    run Start("rm_selector_preview")
    pause until screen "rm_test_schedule_select" timeout 5
    $ draft_before = (rm_player.energy,rm_player.current_time_slot,renpy.random.getstate())
    click id "sel_card_television"
    click id "sel_card_television"
    click id "sel_confirm"
    pause until screen "attribute_dice_select" timeout 4
    assert eval rm_hud_visible()
    move id "check_plan_open"
    pause .3
    assert id "check_plan_close"
    move pos (2091,743)
    pause .2
    assert not id "check_plan_close"
    click id "check_die_int_1"
    click id "check_back"
    pause until screen "rm_test_schedule_select" timeout 4
    assert eval renpy.get_screen_variable("chosen","rm_test_schedule_select")=="television"
    click id "sel_confirm"
    pause until screen "attribute_dice_select" timeout 4
    assert eval renpy.get_screen_variable("selected_die_ids","attribute_dice_select")==["int_1"]
    keysym "K_ESCAPE"
    pause until screen "rm_test_schedule_select" timeout 4
    click id "sel_card_housework"
    click id "sel_card_housework"
    click id "sel_confirm"
    pause until screen "attribute_dice_select" timeout 4
    assert eval renpy.get_screen_variable("selected_die_ids","attribute_dice_select")==[]
    pause .25
    drag pos (1082,944) to pos (1415,535) steps 14
    pause .2
    assert eval renpy.get_screen_variable("slots","attribute_dice_select")==[None,None,"dex_1"]
    click id "check_review"
    assert eval draft_before==(rm_player.energy,rm_player.current_time_slot,renpy.random.getstate())
    click id "check_confirm"
    pause until screen "attribute_check_roll_animation" timeout 5
    assert eval renpy.get_screen_variable("roll_table","attribute_check_roll_animation").card_slots==(2,)
    assert eval not rm_table_for_roll(dict(rm_test_check_result,_check_retry=True)).card_slots
    click id "check_roll_action"
    pause until screen "attribute_check_result" timeout 7
    assert eval rm_test_check_result["_check_plan"]["card"]=="housework"
    assert eval rm_check_plan_draft is None
    pause until eval renpy.get_screen_variable("result_ready","attribute_check_result") timeout 2
    click id "check_continue"
