# Isolated UI fixture. No sample data is assigned to the live player.
label rm_case_prototype_test_entry:
    $ rm_player = None
    $ rm_case_history = {}
    $ rm_case_owner = None
    call screen rm_case_prototype
    return

label rm_case_prototype_real_player_test_entry:
    $ rm_player = rm_core.create_initial_character({"str": 10, "dex": 10, "int": 10}, rng=renpy.random)
    $ del rm_player.dice_growth_progress
    call screen rm_case_prototype
    return

screen rm_case_prototype_ink_boundary_test(motion):
    zorder 400
    add Solid("#fff")
    use rm_case_ink_panel(motion)

testsuite case_prototype:
    parameter (proto_width, proto_height) = [(2560, 1440), (1920, 1080), (1280, 720)]
    parameter proto_preferences = [None]
    parameter proto_window = [None]
    before testcase:
        python:
            import os
            proto_output = "E:/ChatGPT/Temp/rememorial-case-prototype/%dx%d" % (proto_width, proto_height)
            os.makedirs(proto_output, exist_ok=True)
            proto_preferences = (_preferences.fullscreen, _preferences.physical_size)
            _preferences.fullscreen = False
            proto_window = renpy.display.draw.info['max_window_size']
            renpy.display.draw.info['max_window_size'] = (max(proto_width, proto_window[0]), max(proto_height, proto_window[1]))
    after testcase:
        python:
            _preferences.fullscreen, _preferences.physical_size = proto_preferences
            renpy.display.draw.info['max_window_size'] = proto_window
            renpy.display.draw.resize()
        if not eval main_menu:
            run MainMenu(confirm=False)

testcase case_prototype.interactions:
    run Start("rm_case_prototype_test_entry")
    run Function(renpy.set_physical_size, (proto_width, proto_height))
    pause .75
    assert screen "rm_case_prototype"
    assert eval renpy.get_physical_size() == (proto_width, proto_height)
    assert id "proto_metric_0"
    assert id "proto_slip_0"
    python:
        proto_motion = renpy.get_screen_variable('motion', 'rm_case_prototype')
        proto_settings = dict(RM_CASE_INK_SETTINGS)
        proto_context = renpy.get_screen_variable('context', 'rm_case_prototype')
        assert proto_context[2] is True
        renpy.screenshot(proto_output + '/overview.png')
    click id "proto_metric_0"
    assert eval bool(renpy.get_screen_variable('case_metric', 'rm_case_prototype'))
    click id "proto_slip_0"
    pause .65
    assert eval renpy.get_screen_variable('panel_tab', 'rm_case_prototype') == 'statuses'
    assert eval renpy.get_screen_variable('case_status', 'rm_case_prototype') == proto_context[0]['statuses'][0]['id']
    assert id "proto_status_description"
    assert eval proto_motion.position == RM_CASE_INK_PAGES[1][2]
    run Function(renpy.screenshot, proto_output + '/status-detail.png')
    click id "proto_status_back"
    pause .65
    assert eval renpy.get_screen_variable('case_status', 'rm_case_prototype') is None
    assert eval proto_motion.position == RM_CASE_INK_PAGES[3][2]
    click id "proto_filter_all"
    click id "proto_page_next"
    assert eval renpy.get_screen_variable('case_page', 'rm_case_prototype') == 1
    run Function(renpy.screenshot, proto_output + '/status-page-two.png')
    click id "proto_filter_locked"
    assert eval renpy.get_screen_variable('case_page', 'rm_case_prototype') == 0
    click id "proto_status_row_0"
    pause .65
    assert "未解锁"
    click id "proto_status_back"
    click id "proto_filter_owned"
    pause .65
    run Function(renpy.screenshot, proto_output + '/status-list.png')
    click id "proto_tab_attributes"
    pause .65
    assert eval proto_motion.position == RM_CASE_INK_PAGES[2][2]
    run Function(renpy.screenshot, proto_output + '/attributes.png')
    click id "proto_attribute_str"
    assert eval renpy.get_screen_variable('case_attribute', 'rm_case_prototype') == 'str'
    assert id "proto_attribute_detail"
    run Function(renpy.screenshot, proto_output + '/attribute-detail.png')
    click id "proto_attribute_back"
    assert eval renpy.get_screen_variable('case_attribute', 'rm_case_prototype') is None
    click id "proto_attribute_dex"
    assert eval renpy.get_screen_variable('case_attribute', 'rm_case_prototype') == 'dex'
    click id "proto_attribute_con"
    assert eval renpy.get_screen_variable('case_attribute', 'rm_case_prototype') == 'con'
    click id "proto_attribute_int"
    assert eval renpy.get_screen_variable('case_attribute', 'rm_case_prototype') == 'int'
    click id "proto_attribute_pow"
    assert eval renpy.get_screen_variable('case_attribute', 'rm_case_prototype') == 'pow'
    run Function(renpy.screenshot, proto_output + '/attribute-detail-right.png')
    click id "proto_tab_skills"
    pause .2
    assert eval renpy.get_screen_variable('panel_tab', 'rm_case_prototype') == 'skills'
    assert id "proto_feature_empty"
    click id "proto_tab_spells"
    pause .2
    assert id "proto_feature_empty"
    click id "proto_tab_summary"
    pause .65
    keysym "q"
    pause .15
    assert eval renpy.get_screen_variable('panel_tab', 'rm_case_prototype') == 'summary'
    keysym "r"
    pause .15
    assert eval renpy.get_screen_variable('panel_tab', 'rm_case_prototype') == 'summary'
    click id "proto_tab_attributes"
    pause .15
    assert eval renpy.get_screen_variable('panel_tab', 'rm_case_prototype') == 'attributes'
    assert eval renpy.get_screen_variable('case_attribute', 'rm_case_prototype') is None
    run Function(renpy.screenshot, proto_output + '/nav-dark-transition.png')
    click id "proto_tab_summary"
    pause .15
    assert eval renpy.get_screen_variable('panel_tab', 'rm_case_prototype') == 'summary'
    run Function(renpy.screenshot, proto_output + '/nav-light-transition.png')
    assert eval RM_CASE_INK_SETTINGS == proto_settings
    assert eval rm_player is None and rm_case_history == {}
    click id "proto_close"
    assert not screen "rm_case_prototype"
    assert eval rm_player is None and rm_case_history == {}

testcase case_prototype.navigation_material:
    run Start("rm_case_prototype_test_entry")
    run Function(renpy.set_physical_size, (proto_width, proto_height))
    pause .7
    move id "proto_tab_attributes"
    pause .15
    assert eval renpy.get_screen_variable('nav_hover', 'rm_case_prototype') == 'attributes'
    assert eval renpy.get_screen_variable('panel_tab', 'rm_case_prototype') == 'summary'
    run Function(renpy.screenshot, proto_output + '/nav-hover.png')
    move pos (40, 240)
    python:
        # Freeze a genuine shared material frame with its contour through the
        # strip, so both polarities can be inspected in one native screenshot.
        test_ink = renpy.get_screen_variable('motion', 'rm_case_prototype')
        test_ink.paused = True
        test_ink.position = test_ink.origin = test_ink.target = (.36, 1.12)
        test_ink.progress = 1.0
    pause .15
    run Function(renpy.screenshot, proto_output + '/nav-local-inversion.png')
    python:
        test_ink.position = test_ink.origin = test_ink.target = RM_CASE_INK_PAGES[1][2]
        test_ink.clock = 0.0
    run Show("rm_case_prototype_ink_boundary_test", motion=test_ink)
    pause .15
    run Function(renpy.screenshot, proto_output + '/ink-limit-0.png')
    run SetField(test_ink, 'clock', 29.0)
    pause .15
    run Function(renpy.screenshot, proto_output + '/ink-limit-29.png')
    run Hide("rm_case_prototype_ink_boundary_test")
    click id "proto_close"
    assert not screen "rm_case_prototype"

testcase case_prototype.menu:
    run Start("rm_ui_test_menu")
    click "病例交互原型"
    pause .25
    assert screen "rm_case_prototype"
    click id "proto_close"
    pause .25
    assert screen "choice"
    click "返回标题菜单"
    pause .25
    assert eval main_menu

testcase case_prototype.readonly_player:
    run Start("rm_case_prototype_real_player_test_entry")
    pause .25
    assert eval not hasattr(rm_player, 'dice_growth_progress')
    assert eval not renpy.get_screen_variable('context', 'rm_case_prototype')[2]
    click id "proto_metric_1"
    pause .15
    assert eval not hasattr(rm_player, 'dice_growth_progress')
    click id "proto_close"
    assert eval not hasattr(rm_player, 'dice_growth_progress')
