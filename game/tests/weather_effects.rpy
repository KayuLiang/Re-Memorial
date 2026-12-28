label rm_weather_test_scene:
    scene bg snow_forest
    show weather snow
    pause
    return

label rm_weather_flash_test_scene:
    scene bg snow_forest
    show weather rain
    pause 0.3
    show weather_lightning
    pause 0.07
    $ renpy.screenshot("E:/ChatGPT/Temp/rememorial-weather/flash-script.png")
    pause 0.8
    hide weather_lightning
    pause
    return

testcase weather_effects:
    python:
        import os
        os.makedirs("E:/ChatGPT/Temp/rememorial-weather", exist_ok=True)
    run Start("rm_weather_test_scene")
    pause 1.0
    assert eval renpy.showing("weather snow")
    run Function(renpy.screenshot, "E:/ChatGPT/Temp/rememorial-weather/snow-a.png")
    pause 1.0
    run Function(renpy.screenshot, "E:/ChatGPT/Temp/rememorial-weather/snow-b.png")
    $ renpy.show("weather rain")
    $ renpy.restart_interaction()
    pause 1.0
    assert eval renpy.showing("weather rain") and not renpy.showing("weather snow")
    run Function(renpy.screenshot, "E:/ChatGPT/Temp/rememorial-weather/rain-a.png")
    pause 0.5
    run Function(renpy.screenshot, "E:/ChatGPT/Temp/rememorial-weather/rain-b.png")
    $ renpy.show("weather_lightning")
    $ renpy.restart_interaction()
    pause 0.06
    run Function(renpy.screenshot, "E:/ChatGPT/Temp/rememorial-weather/lightning-first.png")
    pause 0.06
    run Function(renpy.screenshot, "E:/ChatGPT/Temp/rememorial-weather/lightning.png")
    pause 0.7
    $ renpy.hide("weather_lightning")
    $ renpy.hide("weather")
    assert eval not renpy.showing("weather rain") and not renpy.showing("weather_lightning")
testcase weather_flash:
    python:
        import os
        os.makedirs("E:/ChatGPT/Temp/rememorial-weather", exist_ok=True)
    run Start("rm_weather_flash_test_scene")
    pause 1.8
    assert eval not renpy.showing("weather_lightning")

testcase story_weather:
    run Start("story_1_1_1")
    advance until "少年人轻盈的声音被夹着雪片的寒风吹散了。"
    assert eval renpy.showing("bg mountain_inn_exterior") and renpy.showing("weather snow")
    pause .5
    screenshot "E:/ChatGPT/Temp/ReMemorial-formal/story-snow.png"
    advance until "山腰的旅店里挤满了香客。"
    assert eval renpy.showing("bg mountain_inn_placeholder") and not renpy.showing("weather")
    screenshot "E:/ChatGPT/Temp/ReMemorial-formal/story-inn.png"
    advance until "厚重的毛制门帘落下，就把嘈杂的声音都隔绝在身后，面前只剩下山林里静谧的声响。"
    assert eval renpy.showing("weather snow")
    advance until "皎洁的月光照着缆绳，在山中划出两道摇摆的银线。"
    assert eval not renpy.showing("weather")
    advance until "天色既白，风雪却再次加重了。"
    assert eval renpy.showing("weather snow")
    advance until "……综上所述，虽然各项指标都稳定下来了，但是我个人是不建议你这么早出院的。"
    assert eval not renpy.showing("weather")
    run MainMenu(confirm=False)
