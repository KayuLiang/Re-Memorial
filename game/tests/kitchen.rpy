testsuite kitchen:
    parameter saved_window = [None]
    parameter saved_kitchen_timeout = [None]
    before testcase:
        python:
            saved_window = (_preferences.fullscreen, _preferences.physical_size, renpy.display.draw.info["max_window_size"])
            saved_kitchen_timeout = _test.timeout
            # The full-size screenshot sequence can exceed the default five seconds.
            _test.timeout = 20
    after testcase:
        $ _test.timeout = saved_kitchen_timeout
        $ _preferences.fullscreen, _preferences.physical_size, renpy.display.draw.info["max_window_size"] = saved_window
        $ renpy.display.draw.resize()
        run MainMenu(confirm=False)

testcase kitchen.meal:
    run Start("rm_test_flow_start")
    pause until screen "choice" timeout 5
    $ renpy.display.draw.info["max_window_size"] = (2560,1440)
    run Function(renpy.set_physical_size, (2560,1440))
    pause .5
    click "自己做饭"
    pause until screen "rm_kitchen" timeout 5
    $ before_kitchen = (list(rm_cooking_stock),rm_player.energy,rm_player.current_time_slot)
    move pos (200,700)
    screenshot "E:/ChatGPT/Temp/rememorial-kitchen/prep.png"
    click id "k_add_0"
    click id "k_add_0"
    click id "k_add_0"
    move pos (200,700)
    screenshot "E:/ChatGPT/Temp/rememorial-kitchen/empty-stock.png"
    click id "k_remove_2"
    click id "k_remove_1"
    assert eval renpy.get_screen_variable("pot","rm_kitchen")==["米饭"]
    click id "k_add_1"
    assert eval renpy.get_screen_variable("pot","rm_kitchen")==["米饭","蛋"]
    move pos (200,700)
    screenshot "E:/ChatGPT/Temp/rememorial-kitchen/rice.png"
    move id "k_add_2"
    pause .2
    screenshot "E:/ChatGPT/Temp/rememorial-kitchen/hover.png"
    click "配方解析"
    screenshot "E:/ChatGPT/Temp/rememorial-kitchen/matches.png"
    click id "sel_confirm"
    click "菜谱档案"
    click id "cookbook_next"
    assert id "cookbook_recipe_recipe_014"
    click id "cookbook_spec_甜品"
    click id "cookbook_next"
    click id "cookbook_next"
    click id "cookbook_prev"
    click id "cookbook_spec_甜品"
    move pos (200,700)
    screenshot "E:/ChatGPT/Temp/rememorial-kitchen/book.png"
    click id "sel_confirm"
    assert eval renpy.get_screen_variable("pot","rm_kitchen")==["米饭","蛋"]
    click id "sel_confirm"
    click id "k_die_0"
    click id "k_back"
    assert eval renpy.get_screen_variable("pot","rm_kitchen")==["米饭","蛋"]
    keysym "K_ESCAPE"
    pause until screen "choice" timeout 3
    assert eval (rm_cooking_stock,rm_player.energy,rm_player.current_time_slot) == before_kitchen
    assert eval rm_cooking_pending is None
    click "自己做饭"
    click id "k_add_0"
    click id "k_add_1"
    click id "sel_confirm"
    click id "k_die_0"
    click id "k_die_1"
    move pos (200,700)
    screenshot "E:/ChatGPT/Temp/rememorial-kitchen/dice.png"
    click id "sel_confirm"
    pause until screen "rm_kitchen_result" timeout 5
    assert eval rm_player.energy == before_kitchen[1]-1 and rm_player.current_time_slot == "breakfast"
    assert eval rm_cooking_stock.count("米饭")==2 and rm_cooking_stock.count("蛋")==2
    assert eval len(rm_cooking_xp_deltas)==1 and rm_cooking_mastery["recipe_025"]["total"]==1
    move pos (200,700)
    pause 2
    screenshot "E:/ChatGPT/Temp/rememorial-kitchen/result.png"
    click id "sel_confirm"
    assert eval rm_player.current_time_slot=="morning_1" and rm_player.meal_choices["breakfast"]
    assert eval rm_player.energy==before_kitchen[1] and rm_player.hunger_level==0
    assert eval len(rm_cooking_journal["receipts"])==1 and rm_cooking_pending is None

testcase kitchen.process:
    run Start("rm_test_flow_start")
    pause until screen "choice" timeout 5
    click "自己做饭"
    click id "k_add_4"
    click id "sel_confirm"
    pause until screen "rm_kitchen_result" timeout 5
    assert eval rm_pot_result["item"]["id"]=="果酱"
    screenshot "E:/ChatGPT/Temp/rememorial-kitchen/jam.png"
    keysym "K_ESCAPE"
    assert screen "rm_kitchen"
    click "加工品"
    assert id "k_add_2"
    assert eval rm_player.current_time_slot=="breakfast" and rm_cooking_pending is None
    assert eval rm_cooking_stock.count("苹果")==2 and rm_cooking_stock[-1]["id"]=="果酱"
    click id "k_add_2"
    click "全部"
    click id "k_add_13"
    assert eval len(renpy.get_screen_variable("pot","rm_kitchen"))==2
    click id "k_close"
    click "吃饭"
    assert eval rm_player.current_time_slot=="morning_1"


testcase kitchen.three_dice:
    run Start("rm_test_flow_start")
    pause until screen "choice" timeout 5
    $ rm_player.dice_pool.append(rm_core.RMDice("dex_extra","dex",[1,2,3,4]))
    $ rm_player.energy = 1
    $ rm_cooking_start(["米饭","蛋"])
    click "自己做饭"
    pause until screen "rm_kitchen" timeout 5
    assert eval renpy.get_screen_variable("pot","rm_kitchen")==["米饭","蛋"]
    click id "sel_confirm"
    click id "k_die_0"
    click id "k_die_1"
    click id "k_die_2"
    assert eval len(renpy.get_screen_variable("chosen","rm_kitchen"))==3
    keysym "K_RETURN"
    assert screen "rm_kitchen"
    assert eval rm_player.energy==1 and rm_cooking_stock.count("米饭")==3
    assert eval len(renpy.get_screen_variable("chosen","rm_kitchen"))==3
    $ rm_player.energy = 2
    run Function(renpy.restart_interaction)
    click id "sel_confirm"
    pause until screen "rm_kitchen_result" timeout 5
    assert eval rm_player.energy==0 and len(rm_pot_result["rolls"])==3
    $ original_rolls = list(rm_pot_result["rolls"])
    $ repeated = rm_cooking_commit(rm_pot_dice,0)
    assert eval original_rolls==repeated["rolls"] and rm_player.energy==0 and len(rm_cooking_xp_deltas)==1

testcase kitchen.eat_processed:
    run Start("rm_test_flow_start")
    pause until screen "choice" timeout 5
    $ rm_player.hunger_level = -1
    click "自己做饭"
    click id "k_add_4"
    click id "sel_confirm"
    click id "sel_confirm"
    assert eval rm_player.meal_satiety_progress==1 and rm_player.current_time_slot=="morning_1"
    assert eval not any(cooking_core._item_id(i)=="果酱" for i in rm_cooking_stock)


testcase kitchen.pantry_pages:
    run Start("rm_test_flow_start")
    pause until screen "choice" timeout 5
    $ _preferences.fullscreen = False
    $ renpy.display.draw.info["max_window_size"] = (1920,1080)
    run Function(renpy.set_physical_size, (1920,1080))
    pause .75
    $ rm_cooking_add_ingredient("老干爹辣椒酱")
    click "自己做饭"
    click id "k_add_13"
    keysym "K_e"
    click id "k_add_0"
    assert eval renpy.get_screen_variable("pot","rm_kitchen")==["面粉","兽奶"]
    keysym "K_q"
    click id "k_add_0"
    click id "k_add_1"
    click id "k_add_8"
    click "加工品"
    move pos (200,700)
    screenshot "E:/ChatGPT/Temp/rememorial-kitchen/full.png"
    assert eval len(renpy.get_screen_variable("pot","rm_kitchen"))==5
    click id "k_remove_2"
    assert eval renpy.get_screen_variable("pot","rm_kitchen")==["面粉","兽奶","蛋","普通蘑菇"]
    assert not id "k_pot_slider"
    click "全部"
    click id "k_add_0"
    click id "k_add_2"
    click id "k_add_3"
    click id "k_add_4"
    assert id "k_pot_slider"
    move pos (200,700)
    screenshot "E:/ChatGPT/Temp/rememorial-kitchen/slider.png"
    drag pos (1005,616) to pos (934,616) steps 8
    assert eval renpy.get_widget("rm_kitchen", "k_pot_slider").adjustment.value == 244
    drag pos (923,616) to pos (810,616) steps 12
    screenshot "E:/ChatGPT/Temp/rememorial-kitchen/slider-left.png"
    click id "k_remove_0"
    assert eval renpy.get_screen_variable("pot","rm_kitchen")==["兽奶","蛋","普通蘑菇","米饭","水","方便面","苹果"]
    drag pos (853,616) to pos (1060,616) steps 12
    click id "k_remove_6"
    assert eval renpy.get_screen_variable("pot","rm_kitchen")[-1]=="方便面"
    keysym "K_r"
    assert not id "k_pot_slider"
    assert eval not renpy.get_screen_variable("pot","rm_kitchen")
    click id "k_close"
    pause until screen "choice" timeout 5
    assert eval rm_player.current_time_slot=="breakfast"

