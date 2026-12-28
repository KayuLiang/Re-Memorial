# Exercise the actual GPU surface, including idle motion and rapid retargeting.
testsuite case_ink:
    parameter (ink_width, ink_height) = [(2560, 1440), (1920, 1080), (1280, 720)]
    parameter ink_saved_preferences = [None]
    parameter ink_saved_window = [None]
    before testcase:
        python:
            import os
            ink_output = "E:/ChatGPT/Temp/rememorial-case-ink/%dx%d" % (ink_width, ink_height)
            os.makedirs(ink_output, exist_ok=True)
            ink_saved_preferences = (_preferences.fullscreen, _preferences.physical_size)
            _preferences.fullscreen = False
            ink_saved_window = renpy.display.draw.info["max_window_size"]
            renpy.display.draw.info["max_window_size"] = (max(ink_width, ink_saved_window[0]), max(ink_height, ink_saved_window[1]))
    after testcase:
        python:
            _preferences.fullscreen, _preferences.physical_size = ink_saved_preferences
            renpy.display.draw.info["max_window_size"] = ink_saved_window
            renpy.display.draw.resize()
        if not eval main_menu:
            run MainMenu(confirm=False)

testcase case_ink.motion:
    run Start("rm_case_ink_demo")
    run Function(renpy.set_physical_size, (ink_width, ink_height))
    pause .75
    assert screen "rm_case_ink_preview"
    assert id "case_ink_surface"
    assert eval renpy.get_physical_size() == (ink_width, ink_height)
    python:
        ink_motion = renpy.get_screen_variable("motion", "rm_case_ink_preview")
        ink_clock = ink_motion.clock
        renpy.screenshot(ink_output + "/reference-a.png")
    pause .6
    assert eval ink_motion.clock > ink_clock + .3
    run Function(renpy.screenshot, ink_output + "/reference-b.png")
    pause .9
    run Function(renpy.screenshot, ink_output + "/reference-c.png")
    # Leave a full flow cycle visible at the slower viscous speed.
    pause 3.2
    run Function(renpy.screenshot, ink_output + "/reference-d.png")
    click id "case_ink_summary"
    pause .65
    assert eval ink_motion.page == "summary" and ink_motion.position == ink_motion.target
    run Function(renpy.screenshot, ink_output + "/summary.png")
    click id "case_ink_attributes"
    pause .65
    assert eval ink_motion.page == "attributes" and ink_motion.position == ink_motion.target
    run Function(renpy.screenshot, ink_output + "/attributes.png")
    click id "case_ink_statuses"
    pause .65
    assert eval ink_motion.page == "statuses" and ink_motion.position == ink_motion.target
    run Function(renpy.screenshot, ink_output + "/statuses.png")
    # Interruption must start from the last rendered position, never an endpoint.
    click id "case_ink_attributes"
    pause .12
    python:
        ink_interrupted = ink_motion.position
        ink_motion.select("summary")
        assert ink_motion.origin == ink_interrupted
    pause .65
    assert eval ink_motion.position == ink_motion.target
    click id "case_ink_pause"
    pause .15
    python:
        ink_clock = ink_motion.clock
        renpy.screenshot(ink_output + "/paused-a.png")
    pause .4
    assert eval ink_motion.clock == ink_clock
    run Function(renpy.screenshot, ink_output + "/paused-b.png")
    click id "case_ink_pause"
    pause .2
    assert eval ink_motion.clock > ink_clock
    click id "case_ink_close"
    assert not screen "rm_case_ink_preview"
