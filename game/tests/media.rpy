# Run via python tools/run_renpy_suite.py media.
label rm_media_picker_preview:
    $ rm_media_preview_result = None
    call screen rm_media_picker("reading")
    $ rm_media_preview_result = _return
    "媒体预览已选择。"
    pause
    return

label rm_media_television_preview:
    $ rm_media_preview_result = None
    call screen rm_media_picker("television")
    $ rm_media_preview_result = _return
    "媒体预览已选择。"
    pause
    return

label rm_media_cancel_preview:
    $ rm_media_preview_result = "unchanged"
    call screen rm_media_picker("reading")
    $ rm_media_preview_result = _return
    "媒体预览已关闭。"
    pause
    return

testsuite media:
    after testcase:
        run MainMenu(confirm=False)

testcase media.reading_default:
    run Start("rm_media_picker_preview")
    pause until screen "rm_media_picker" timeout 4
    assert id "media_option_free_reading"
    screenshot "E:/ChatGPT/Temp/ReMemorial-formal/media.png"
    click id "media_option_free_reading"
    click id "media_confirm"
    assert eval rm_media_preview_result["id"] == "free_reading" and rm_media_preview_result["kind"] == "review"

testcase media.television_default:
    run Start("rm_media_television_preview")
    pause until screen "rm_media_picker" timeout 4
    screenshot "E:/ChatGPT/Temp/ReMemorial-formal/television.png"
    click id "media_option_default_television"
    click id "media_confirm"
    assert eval rm_media_preview_result["id"] == "default_television"

testcase media.cancel:
    run Start("rm_media_cancel_preview")
    pause until screen "rm_media_picker" timeout 4
    click id "media_cancel"
    assert eval rm_media_preview_result is False

testcase media.selector_to_reading_check:
    run Start("rm_selector_preview")
    pause until screen "rm_test_schedule_select" timeout 5
    click id "sel_card_reading"
    click id "sel_card_reading"
    click id "sel_media"
    pause until screen "rm_media_picker" timeout 4
    screenshot "E:/ChatGPT/Temp/ReMemorial-formal/media.png"
    click id "media_option_free_reading"
    click id "media_confirm"
    pause until screen "rm_test_schedule_select" timeout 4
    click id "sel_media"
    click id "media_cancel"
    pause until screen "rm_test_schedule_select" timeout 4
    assert eval rm_media_material["id"] == "free_reading"
    click id "sel_confirm"
    pause until screen "attribute_dice_select" timeout 4

testcase media.library_reading:
    run Start("rm_selector_preview")
    pause until screen "rm_test_schedule_select" timeout 5
    click id "sel_card_reading"
    click id "sel_card_reading"
    click id "sel_open"
    click id "sel_link_metro_1"
    click id "sel_point_大学城"
    click id "sel_point_大学城"
    click id "sel_point_市立图书馆"
    click id "sel_point_市立图书馆"
    assert id "sel_media"
    assert eval rm_media_material["id"] == "free_reading" and rm_action_location == "家"
    click id "sel_confirm"
    pause until screen "attribute_dice_select" timeout 5
    assert eval rm_test_preview_spec.location == "library"
    click id "check_back"
    assert eval rm_action_location == "家" and rm_player.current_time_slot == "morning_1"
