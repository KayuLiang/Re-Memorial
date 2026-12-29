# Developer-only fixtures: these statuses are not applied to authored scenes.
init python:
    def rm_status_test_transform(widget_id):
        widget = renpy.get_displayable("rm_test_status_overlay", widget_id)
        def find(node, parent=None):
            if isinstance(node, Transform) and getattr(node.function, "func", None) is rm_status_motion:
                parent = node
            if node is widget:
                return parent
            for child in node.visit():
                if child is not None:
                    found = find(child, parent)
                    if found is not None:
                        return found
            return None
        return find(renpy.get_screen("rm_test_status_overlay"))

    def rm_status_test_player():
        player = rm_core.create_initial_character()
        player.ember = 180
        player.ect_residual_days = 27
        player.drug_dependence = True
        player.pending_bipolar_medications.update(lithium=True, aripiprazole=True, lamotrigine=True)
        player.trazodone_sleep_bonus_day = player.day
        player.current_weather = rm_core.WEATHER_CLOUDY
        player.current_temperature = 50
        player.fatigue_layers = 2
        player.hunger_level = 1
        player.palpitations = True
        player.intoxication = 1
        player.good_routine = True
        player.energy = min(player.energy, rm_core.energy_max(player))
        for emotion, layers in (("anxiety", 2), ("distraction", 3), ("joy", 1)):
            rm_core.add_emotion(player, emotion, layers)
        player.long_emotions.update(confidence=True, doubt=True)
        player.injuries.update(fracture=dict(reinjury=0), strain=dict(reinjury=0), sprain=dict(reinjury=1))
        player.digestive_disorder = dict(layers=1)
        player.malnutrition = dict(layers=2)
        player.training_fatigue.update({key: 2 for key in rm_core.TEST_TRAINING_SCHEDULE_ATTRIBUTES})
        player.time_habits.update({"morning:study": True, "afternoon:training": True})
        return player

testsuite status_hud:
    parameter saved_status_preferences = [None]
    parameter saved_status_limit = [None]
    parameter (status_width, status_height) = [(2560, 1440), (1920, 1080), (1280, 720)]
    before testcase:
        python:
            saved_status_preferences = (_preferences.afm_enable, _preferences.transitions, _preferences.fullscreen, _preferences.physical_size)
            _preferences.afm_enable = False
            _preferences.transitions = 2
            saved_status_limit = renpy.display.draw.info["max_window_size"]
            renpy.display.draw.info["max_window_size"] = (max(status_width, saved_status_limit[0]), max(status_height, saved_status_limit[1]))
            renpy.set_physical_size((status_width, status_height))
    after testcase:
        python:
            _preferences.afm_enable, _preferences.transitions, _preferences.fullscreen, _preferences.physical_size = saved_status_preferences
            renpy.display.draw.info["max_window_size"] = saved_status_limit
            renpy.display.draw.resize()
        run MainMenu(confirm=False)

testcase status_hud.flow:
    run Start("rm_hud_visual_preview")
    run SetVariable("story_hud_effects", [])
    pause .3
    assert not id "status_hud"
    run Function(rm_core.add_dice_growth_progress, rm_player, "int", 2)
    assert not id "status_hud"
    run Function(rm_core.add_emotion, rm_player, rm_core.EMOTION_EXCITEMENT, 2)
    assert id "status_item_emotion_excitement"
    assert not id "status_item_dice_growth_int"
    pause .2
    screenshot ("E:/ChatGPT/Temp/rememorial-hud-native-20261123/%dx%d/status-excitement.png" % (status_width,status_height))
    click id "status_item_emotion_excitement"
    assert screen "rm_hud_details"
    assert not "智识骰子成长进度"
    keysym "K_ESCAPE"
    run SetVariable("rm_player", rm_status_test_player())
    pause .3
    assert id "status_expand"
    assert not id "status_item_weather"
    assert eval len(rm_sticker_status_layout(rm_sticker_status_rows())) < len(rm_sticker_status_rows())
    assert eval all(item['x'] + item['width'] <= 328 and item['y'] < 336 for item in rm_sticker_status_layout(rm_sticker_status_rows()))
    assert eval rm_sticker_location() == "医院"
    assert eval rm_sticker_weather()[0] == "sun-cloudy"
    move pos (1200, 700)
    screenshot ("E:/ChatGPT/Temp/rememorial-hud-native-20261123/%dx%d/status-full.png" % (status_width,status_height))
    click id "status_expand"
    assert screen "rm_hud_details"
    assert "状态"
    assert not id "hud_nav_user-square"
    keysym "K_ESCAPE"
    assert not screen "rm_hud_details"
    assert "界面排版测试"
    run Function(renpy.set_focus, "rm_test_status_overlay", "status_expand")
    keysym "K_RETURN"
    assert screen "rm_hud_details"
    keysym "K_ESCAPE"
    move id "status_item_ember"
    pause .2
    assert id "status_hud_tip"
    run SetVariable("rm_player", rm_core.create_initial_character())
    run SetVariable("story_hud_effects", [dict(id="emotion_anxiety", label="焦虑", category="emotion", display_count=2, tooltip="测试状态详情。")])
    pause .2
    assert id "status_item_emotion_anxiety"
    assert not id "status_expand"
    assert eval rm_sticker_weather() == (None, [])
    screenshot ("E:/ChatGPT/Temp/rememorial-hud-native-20261123/%dx%d/status-sparse.png" % (status_width,status_height))
    run SetVariable("story_hud_effects", [dict(id="long_label", label="很长的剧情长期状态名称用于测试自动省略与完整详情", display_count=180, tooltip="测试内容。")])
    pause .2
    assert eval rm_sticker_status_layout(rm_sticker_status_rows())[0]['text'].endswith("…")
    move id "status_item_long_label"
    pause .2
    assert id "status_hud_tip"
    click id "status_item_long_label"
    assert screen "rm_hud_details"
    assert "很长的剧情长期状态名称用于测试自动省略与完整详情"
    keysym "K_ESCAPE"
    run SetVariable("story_hud_effects", [])
    pause .2
    assert not id "status_hud"
    assert not id "status_expand"


testcase status_hud.live_components:
    run Start("rm_hud_visual_preview")
    run Function(renpy.hide, "pal")
    run SetField(rm_player, "mood", -4.65897)
    pause .5
    assert eval renpy.get_displayable("top_status", "hud_mood_value").text == ["−5"]
    assert eval rm_status_mood_tooltip().startswith("Mood：-5（") and rm_player.mood == -4.65897
    screenshot ("E:/ChatGPT/Temp/rememorial-hud-native-20261123/%dx%d/mood-integer.png" % (status_width,status_height))
    run SetField(rm_player, "mood", -0.2)
    assert eval renpy.get_displayable("top_status", "hud_mood_value").text == ["0"]
    assert eval rm_status_mood_tooltip().startswith("Mood：0（")
    run SetField(rm_player, "mood", 4.65897)
    assert eval renpy.get_displayable("top_status", "hud_mood_value").text == ["+5"]
    run SetField(rm_player, "current_weather", "light_rain")
    run SetField(rm_player, "weather_overlays", ["fog", "wind", "thunder"])
    run SetField(rm_player, "day", 365)
    run SetField(rm_player, "mood", 100)
    run SetField(rm_player, "energy", 0)
    run SetField(rm_player, "health", 15)
    run SetVariable("rm_player", rm_status_test_player())
    run SetField(rm_player, "day", 365)
    run SetField(rm_player, "current_weather", "light_rain")
    run SetField(rm_player, "weather_overlays", ["fog", "wind", "thunder"])
    run SetField(rm_player, "mood", 100)
    run SetField(rm_player, "energy", 0)
    run SetField(rm_player, "health", 15)
    pause .3
    assert eval rm_sticker_weather() == ("rain", ["fog", "wind", "lightning"])
    assert eval len(rm_sticker_day_layout(365)) == 3
    assert eval [rm_sticker_mood_x(v) for v in (-100, 0, 100)] == [0, 107, 214]
    assert id "hud_balance_slot"
    assert id "hud_magic_lock"
    assert not id "hud_magic_slot"
    assert not id "hud_magic_value"
    move pos (1450, 700)
    screenshot ("E:/ChatGPT/Temp/rememorial-hud-native-20261123/%dx%d/integrated.png" % (status_width,status_height))
    run SetField(rm_player, "mood", -100)
    run SetField(rm_player, "energy", rm_status_energy_max())
    run SetField(rm_player, "health", rm_status_health()[1])
    run SetField(rm_player, "day", 999)
    pause .2
    assert eval len(rm_sticker_day_layout(999)) == 3
    screenshot ("E:/ChatGPT/Temp/rememorial-hud-native-20261123/%dx%d/meters-full.png" % (status_width,status_height))
    run SetField(rm_player, "health", 0)
    pause .2
    assert id "health_death_title"
    screenshot ("E:/ChatGPT/Temp/rememorial-hud-native-20261123/%dx%d/health-zero.png" % (status_width,status_height))
    run SetField(rm_player, "health", 15)
    run SetVariable("story_hud_character_panel_unlocked", False)
    run SetVariable("story_hud_inventory_unlocked", False)
    run SetVariable("story_hud_medicine_unlocked", False)
    run SetVariable("inventory", [])
    assert not id "hud_nav_user-square"
    assert not id "hud_nav_dice-five"
    assert not id "hud_nav_backpack"
    assert not id "hud_nav_pill"
    assert not id "hud_nav_device-mobile"
    run SetVariable("story_hud_character_panel_unlocked", True)
    assert id "hud_nav_user-square"
    assert id "hud_nav_dice-five"
    assert not id "hud_nav_backpack"
    run SetVariable("story_hud_inventory_unlocked", True)
    run SetVariable("story_hud_medicine_unlocked", True)
    assert id "hud_nav_backpack"
    assert id "hud_nav_pill"
    assert not id "hud_nav_device-mobile"
    run SetVariable("inventory", ["手机"])
    assert id "hud_nav_device-mobile"
