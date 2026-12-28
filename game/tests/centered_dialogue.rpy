# Exercise the production opening scene and the existing ordinary-dialogue preview.
testsuite centered_dialogue:
    parameter saved_preferences = [None]
    parameter saved_window_limit = [None]
    parameter (test_width, test_height) = [(2560,1440),(1920,1080),(1280,720)]
    before testcase:
        python:
            saved_preferences = (_preferences.afm_enable, _preferences.text_cps, _preferences.fullscreen, _preferences.physical_size)
            _preferences.afm_enable = False
            _preferences.text_cps = 0
            saved_window_limit = renpy.display.draw.info['max_window_size']
            renpy.display.draw.info['max_window_size'] = (max(test_width,saved_window_limit[0]),max(test_height,saved_window_limit[1]))
            renpy.set_physical_size((test_width,test_height))
    after testcase:
        python:
            _preferences.afm_enable, _preferences.text_cps, _preferences.fullscreen, _preferences.physical_size = saved_preferences
            renpy.display.draw.info['max_window_size'] = saved_window_limit
            renpy.display.draw.resize()
        run MainMenu(confirm=False)

testcase centered_dialogue.centered_and_ordinary_are_separate:
    run Start('opening_scene_02')
    assert screen 'opening_tap_to_start'
    click pos (1280,720)
    pause .5
    assert not screen 'opening_tap_to_start'
    assert not screen 'opening_water_wait'
    assert not screen 'opening_water_drop'
    assert screen 'story_centered_say'
    assert not screen 'say'
    assert '弗洛，弗洛——'
    assert eval renpy.get_displayable('story_centered_say','what').get_placement()[:4] == (.5,.5,.5,.5)
    $ renpy.screenshot('E:/ChatGPT/Temp/rememorial-centered-fix-20261017/centered-%dx%d.png' % (test_width,test_height))
    run Jump('rm_hud_visual_preview')
    pause 1.5
    assert screen 'say'
    assert not screen 'story_centered_say'
    assert eval renpy.get_displayable('say','what').style.xpos == notebook_dialogue_x
    assert eval renpy.get_displayable('say','what').style.ypos == notebook_dialogue_y
    $ renpy.screenshot('E:/ChatGPT/Temp/rememorial-centered-fix-20261017/ordinary-%dx%d.png' % (test_width,test_height))

testcase centered_dialogue.chapter_title_and_timestamp:
    run Start('rm_hud_visual_preview')
    pause 1.5
    assert eval rm_hud_visible()
    # Enter the real black-scene/title sequence, without replaying the hospital dialogue.
    run Jump(next(node.name for node in renpy.game.script.all_stmts if isinstance(node, renpy.ast.Scene) and isinstance(node.next, renpy.ast.Say) and node.next.what == '第一章 RECOVERY'))
    pause .5
    assert '第一章 RECOVERY'
    assert screen 'story_centered_say'
    assert not screen 'say'
    assert eval not rm_hud_visible()
    assert eval renpy.get_displayable('story_centered_say','what').get_placement()[:4] == (.5,.5,.5,.5)
    $ renpy.screenshot('E:/ChatGPT/Temp/rememorial-title-time-fix-20261017/chapter-%dx%d.png' % (test_width,test_height))
    click pos (1280,720)
    pause 1.0
    assert '20XX年8月18日 星期五 下午 14：30'
    assert screen 'story_centered_say'
    assert not screen 'say'
    assert eval not rm_hud_visible()
    assert eval renpy.get_displayable('story_centered_say','what').get_placement()[:4] == (.5,.5,.5,.5)
    $ renpy.screenshot('E:/ChatGPT/Temp/rememorial-title-time-fix-20261017/time-%dx%d.png' % (test_width,test_height))
    click pos (1280,720)
    pause 1.5
    assert screen 'say'
    assert not screen 'story_centered_say'
    assert eval rm_hud_visible()
    assert eval renpy.get_displayable('say','what').style.xpos == notebook_dialogue_x
    assert eval renpy.get_displayable('say','what').style.ypos == notebook_dialogue_y
    $ renpy.screenshot('E:/ChatGPT/Temp/rememorial-title-time-fix-20261017/after-time-%dx%d.png' % (test_width,test_height))
