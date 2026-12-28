# Run via python tools/run_renpy_suite.py city_models.
label rm_city_models_preview:
    call screen rm_city_models(place="苏活室内集市")
    "城市模型预览结束。"
    return

testsuite city_models:
    before testcase:
        python:
            import os
            os.makedirs("E:/ChatGPT/Temp/rememorial-city-models", exist_ok=True)
    after testcase:
        run MainMenu(confirm=False)

testcase city_models.navigation:
    run Start("rm_city_models_preview")
    pause until screen "rm_city_models" timeout 5
    assert id "city_models_title"
    assert eval renpy.get_screen_variable("region_id", "rm_city_models") == "soho"
    click id "city_models_feature_floor2"
    assert eval renpy.get_screen_variable("feature_id", "rm_city_models") == "floor2"
    click id "city_models_region_berlin"
    assert eval renpy.get_screen_variable("region_id", "rm_city_models") == "berlin"
    click id "city_models_feature_fair"
    assert eval renpy.get_screen_variable("feature_id", "rm_city_models") == "fair"
    screenshot "E:/ChatGPT/Temp/rememorial-city-models/berlin-fair.png"
    click id "city_models_region_campus"
    click id "city_models_feature_art"
    screenshot "E:/ChatGPT/Temp/rememorial-city-models/campus-art.png"
    click id "city_models_close"
    assert not screen "rm_city_models"
