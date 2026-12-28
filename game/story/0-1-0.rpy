default opening_active = False
default opening_consent_scroll = None


label story_0_1_0:
    $ opening_active = True
    jump opening_scene_00


label complete_opening_sequence:
    jump story_0_1_0


label opening_scene_00:
    scene black
    call screen opening_disclaimer_one
    jump opening_scene_02


label opening_scene_01:
    jump opening_scene_00


label opening_scene_02:
    scene black
    call screen opening_tap_to_start
    jump opening_scene_04


label opening_scene_03:
    # Retained entry label for existing scene references.
    jump opening_scene_04


label opening_scene_04:
    scene black
    story_centered "弗洛，弗洛——"
    pause 0.8
    jump opening_scene_05


label opening_scene_05:
    scene black
    show screen opening_system_desktop("opening_loading_body")
    $ hue_separation_start("glitch", scope="fullscreen")
    show screen crt_effect(mode="subtle")
    if persistent.crt_effect_enabled and _preferences.transitions:
        pause 1.78
    fro "我听到有人在叫我的名字。"
    jump opening_scene_06


label opening_scene_06:
    $ lines = []

    $ opening_play_sound("audio/opening/footsteps_urgent.ogg")
    $ lines.append("一阵急促的脚步声。")
    show screen opening_memory_overlay(lines)
    pause

    $ opening_play_sound("audio/opening/heavy_impact.ogg")
    $ lines.append("重物落地的闷响。")
    show screen opening_memory_overlay(lines)
    pause

    $ opening_play_sound("audio/opening/emergency_radio.ogg")
    $ lines.append("“现场安全，患者雄性，意识模糊——”")
    show screen opening_memory_overlay(lines)
    pause

    hide screen opening_memory_overlay
    with Dissolve(0.30)
    jump opening_scene_07


label opening_scene_07:
    show screen crt_effect(mode="interference")
    $ opening_play_sound("audio/opening/electrical_burst.ogg")
    show screen opening_system_desktop("opening_notice_body") with Dissolve(0.2)
    system "精神卫生系统已介入。"
    pause 0.28
    system "载入中。" (interact=False)
    pause 1.2
    jump opening_scene_08


label opening_scene_08:
    show screen opening_system_desktop("opening_records_body") with Dissolve(0.2)
    pause 2.25

    $ opening_play_sound("audio/opening/paper_flip.ogg")
    pause 2.85

    $ opening_play_sound("audio/opening/electronic_low.ogg")
    pause 2.95

    show screen opening_flash_once
    pause 0.06
    hide screen opening_flash_once
    pause 0.3
    jump opening_scene_09


label opening_scene_09:
    $ lines = []

    $ opening_play_sound("audio/opening/wind_gap.ogg")
    $ lines.append("风掠过车窗缝隙的尖啸。")
    show screen opening_memory_overlay(lines)
    pause

    $ opening_play_sound("audio/opening/stretcher_wheels.ogg")
    $ opening_play_sound("audio/opening/metal_scrape.ogg", channel="opening_foley")
    $ lines.append("金属的滚轮快速摩擦地面的叮铃声，担架床吱呀好像就要散架。")
    show screen opening_memory_overlay(lines)
    pause

    $ opening_play_sound("audio/opening/handoff_shout.ogg")
    $ lines.append("“交接！手术室准备！”")
    show screen opening_memory_overlay(lines)
    pause

    $ opening_play_sound("audio/opening/isolation_door.ogg")
    $ lines.append("然后是厚实的隔离门缓缓关上。")
    show screen opening_memory_overlay(lines)
    pause

    hide screen opening_memory_overlay
    with Dissolve(0.34)
    jump opening_scene_10


label opening_scene_10:
    show screen crt_effect(mode="subtle")
    show screen opening_system_desktop("opening_notice_body", ("consent",)) with Dissolve(0.2)
    system "您好，这里是市立精神卫生中心服务系统，请仔细阅读术前须知。"
    jump opening_scene_11


label opening_scene_11:
    $ opening_consent_scroll = ui.adjustment(raw_changed=opening_consent_adjustment_changed, ranged=opening_consent_adjustment_ranged)
    show screen opening_system_desktop("opening_consent_body")
    show screen opening_consent_document(adjustment=opening_consent_scroll, dialogue_mode=True) with Dissolve(0.2)
    fro "应该怎么做？"
    system "请滑动滚轮以阅读全文。"
    $ renpy.hide_screen("opening_consent_document", immediately=True)
    $ opening_consent_scroll = ui.adjustment(raw_changed=opening_consent_adjustment_changed, ranged=opening_consent_adjustment_ranged)
    call screen opening_consent_document(adjustment=opening_consent_scroll, wait_to_bottom=True)
    show screen opening_consent_document(adjustment=opening_consent_scroll, dialogue_mode=True)
    fro "然后呢？"
    system "点击屏幕下方的右侧三角，进入下一页。"
    call screen opening_consent_document(adjustment=opening_consent_scroll)
    jump opening_scene_12


label opening_scene_12:
    show screen opening_system_desktop("opening_identity_preview_body") with Dissolve(0.2)
    system "请核对个人信息。"
    fro "姓名——"

    call screen opening_name_insert
    show screen opening_system_desktop("opening_identity_preview_body")

    fro "日期——"

    call screen opening_date_insert
    $ rm_start_opening_allocation()
    show screen opening_system_desktop("opening_identity_preview_body", (True,))

    fro "上面的初始属性——这是什么？"
    system "关于你在这场手术中物质的使用，一经确认无法更改，请保证你充分利用它们的价值。"
    system "个人信息确认无误后，请长按‘确认’按钮完成签名。"
    while True:
        call screen opening_identity_document with Dissolve(0.2)
        if _return == "previous":
            show screen opening_system_desktop("opening_consent_body")
            call screen opening_consent_document(adjustment=opening_consent_scroll) with Dissolve(0.2)
            show screen opening_system_desktop("opening_identity_preview_body", (True,))
        else:
            $ opening_consent_scroll = None
            jump opening_scene_13


label opening_scene_13:
    hide screen crt_effect
    show screen crt_effect(mode="shutdown")
    show screen opening_system_desktop("opening_verification_body", (
        ("核验通过。", 35),
        ("医疗单元已就位。", 72),
        ("意识将在 3 秒内重启。", 100),
    ), shutting_down=True)
    if not (persistent.crt_effect_enabled and _preferences.transitions):
        pause 1.05
    else:
        $ renpy.pause(0.78, hard=True, modal=False)

    $ hue_separation_stop()
    hide screen opening_system_desktop
    hide screen crt_effect
    jump opening_scene_14


label opening_scene_14:
    $ renpy.music.stop(channel="sound")
    $ renpy.music.stop(channel="opening_foley")
    # Each 0.25 s black card cuts to a separate illustration.
    show screen opening_countdown(3)
    $ renpy.pause(0.8, hard=True, modal=False)
    hide screen opening_countdown
    show screen opening_countdown(2)
    $ renpy.pause(0.8, hard=True, modal=False)
    hide screen opening_countdown
    show screen opening_countdown(1)
    if persistent.crt_effect_enabled and _preferences.transitions:
        $ renpy.pause(1.4, hard=True, modal=False)
    else:
        $ renpy.pause(0.8, hard=True, modal=False)
    hide screen opening_countdown
    scene black
    $ renpy.pause(2.5, hard=True, modal=False)

    hide screen opening_disclaimer_one
    hide screen opening_disclaimer_two
    hide screen opening_tap_to_start
    hide screen opening_water_wait
    hide screen opening_water_drop
    hide screen opening_countdown
    hide screen opening_memory_overlay
    hide screen opening_flash_once
    hide screen opening_consent_document
    hide screen opening_name_insert
    hide screen opening_date_insert
    hide screen opening_identity_document
    $ opening_active = False
    jump story_1_1_1
