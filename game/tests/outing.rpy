testsuite outing:
    after testcase:
        run MainMenu(confirm=False)

testcase outing.two_stops_then_home:
    run Start("rm_selector_preview")
    pause until screen "rm_test_schedule_select" timeout 5
    assert eval not renpy.showing("weather") and not renpy.showing("weather_lightning")
    click id "sel_open"
    click id "sel_link_metro_1"
    click id "sel_point_苏活商店街"
    click id "sel_point_苏活商店街"
    click id "sel_point_苏活室内集市"
    click id "sel_point_花店"
    click id "sel_point_花店"
    click id "sel_card_outing"
    click id "sel_card_outing"
    click id "sel_confirm"
    pause until screen "rm_outing_receipt" timeout 5
    assert eval rm_outing_summary()["place"] == "花店"
    assert eval not renpy.showing("weather") and not renpy.showing("weather_lightning")
    screenshot "E:/ChatGPT/Temp/ReMemorial-formal/outing.png"
    click id "sel_confirm"
    pause until screen "rm_test_schedule_select" timeout 5
    click id "sel_point_水果店"
    click id "sel_point_水果店"
    pause until screen "rm_outing_receipt" timeout 5
    assert eval rm_outing_summary()["place"] == "水果店"
    assert eval not rm_outing_summary()["can_continue"]
    click id "sel_confirm"
    advance until screen "rm_test_schedule_select"
    assert eval rm_player.current_time_slot == "morning_2"
    assert eval renpy.get_screen_variable("here", "rm_test_schedule_select") == "水果店"
    click id "sel_card_outing"
    click id "sel_card_outing"
    click id "sel_confirm"
    assert eval rm_outing_summary()["limit"] == 3
    click id "outing_home"
    pause until screen "choice" timeout 5
    assert eval rm_action_location == "家" and rm_player.current_time_slot == "lunch"

testcase outing.excursion_returns_home:
    run Start("rm_selector_preview")
    pause until screen "rm_test_schedule_select" timeout 5
    click id "sel_open"
    click id "sel_link_metro_1"
    click id "sel_point_博物馆岛"
    click id "sel_point_博物馆岛"
    click id "sel_card_outing"
    click id "sel_card_outing"
    assert eval rm_player.current_time_slot == "morning_1" and rm_action_location == "家"
    click id "sel_confirm"
    pause until screen "rm_outing_receipt" timeout 5
    assert eval rm_outing_summary()["visited"] == ("博物馆岛",) and rm_outing_summary()["returned_home"]
    click id "sel_confirm"
    advance until screen "rm_test_schedule_select"
    assert eval rm_player.current_time_slot == "morning_2" and rm_action_location == "家"
