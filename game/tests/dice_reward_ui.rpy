label rm_reward_ui_flow(progress=rm_core.GROWTH_THRESHOLD):
    $ _autosave = False
    $ rm_ui_test_skin_active = False
    $ opening_active = False
    $ story_hud_hidden = True
    $ rm_player = rm_core.create_initial_character()
    $ rm_player.find_die('str_1').faces = [1,2,3,4,5,6]
    $ rm_player.dice_growth_progress['str'] = progress
    $ rm_core.add_degradation_progress(rm_player,'str',6)
    $ rm_core.process_small_rest(rm_player,renpy.random)
    scene bg doctor_office
    call rm_test_resolve_pending_cards
    "结算完成。"
    return

testsuite dice_reward_ui:
    parameter (reward_width,reward_height) = [(1280,720),(1920,1080),(2560,1440)]
    parameter reward_prefs = [None]
    parameter reward_window = [None]
    before testcase:
        python:
            reward_prefs = (_preferences.afm_enable,_preferences.physical_size,_preferences.transitions)
            _preferences.afm_enable = False
            _preferences.transitions = 0 if reward_width==1280 else 2
            reward_window = renpy.display.draw.info['max_window_size']
            renpy.display.draw.info['max_window_size'] = (max(reward_width,reward_window[0]),max(reward_height,reward_window[1]))
            renpy.set_physical_size((reward_width,reward_height))
    after testcase:
        python:
            _preferences.afm_enable,_preferences.physical_size,_preferences.transitions = reward_prefs
            renpy.display.draw.info['max_window_size'] = reward_window
            renpy.display.draw.resize()
        run MainMenu(confirm=False)

testcase dice_reward_ui.back_and_penalty:
    run Start('rm_reward_ui_flow')
    advance until screen 'rm_test_pending_card_choice'
    python:
        # Fixed options exercise every UI branch without changing production draws.
        rm_test_pending_request['cards'] = [dict(type='increase_chosen_face',increase_amount=2),dict(type='upgrade_chosen_die_type'),dict(type='replace_chosen_face_chosen_die',new_face_value=9)]
        for i, card in enumerate(rm_test_pending_request['cards']):
            card['choice_index'] = i
        reward_options = list(rm_test_pending_request['cards'])
        reward_rng = renpy.random.getstate()
    run Function(renpy.restart_interaction)
    click id 'growth_card_0'
    screenshot (rm_check_ui_shot('reward-options',reward_width,reward_height))
    click id 'growth_confirm'
    click id 'growth_die_str_1'
    screenshot (rm_check_ui_shot('reward-cabinet',reward_width,reward_height))
    click id 'growth_confirm'
    pause 1.6
    assert not eval renpy.get_displayable('rm_test_pending_face_choice','growth_face_5').is_sensitive()
    click id 'growth_face_2'
    screenshot (rm_check_ui_shot('reward-face',reward_width,reward_height))
    click id 'growth_back'
    assert screen 'rm_test_pending_die_choice'
    click id 'growth_back'
    assert screen 'rm_test_pending_card_choice'
    assert eval rm_test_pending_request['cards'] == reward_options
    assert eval renpy.random.getstate() == reward_rng
    assert eval rm_player.growth_reward_pending['str'] == 1
    assert eval rm_player.find_die('str_1').faces == [1,2,3,4,5,6]
    assert eval renpy.get_screen_variable('selected_card','rm_test_pending_card_choice') == 0
    click id 'growth_confirm'
    click id 'growth_die_str_1'
    click id 'growth_confirm'
    pause 1.6
    click id 'growth_face_2'
    click id 'growth_confirm'
    assert eval rm_player.find_die('str_1').faces == [1,2,5,4,5,6]
    assert eval rm_player.growth_reward_pending['str'] == 0
    click id 'growth_receipt_continue'
    advance until screen 'rm_test_pending_card_choice'
    assert eval rm_test_pending_request['mode']=='degradation'
    python:
        rm_test_pending_request['cards'] = [dict(type='decrease_chosen_face'),dict(type='add_sluggish_enchant'),dict(type='shackle_die')]
        for i, card in enumerate(rm_test_pending_request['cards']):
            card['choice_index'] = i
    run Function(renpy.restart_interaction)
    click id 'growth_card_0'
    screenshot (rm_check_ui_shot('penalty-options',reward_width,reward_height))
    click id 'growth_confirm'
    click id 'growth_die_str_1'
    click id 'growth_confirm'
    pause 1.6
    click id 'growth_face_2'
    screenshot (rm_check_ui_shot('penalty-face',reward_width,reward_height))
    click id 'growth_confirm'
    assert eval rm_player.find_die('str_1').faces == [1,2,4,4,5,6]
    assert eval rm_test_pending_request['remaining'] == 1
    advance until screen 'rm_test_pending_card_choice'
    click id 'growth_card_0'
    click id 'growth_confirm'
    assert eval rm_player.degradation_penalty_pending['str'] == 0

testcase dice_reward_ui.fixed_replacement:
    run Start('rm_reward_ui_flow')
    advance until screen 'rm_test_pending_card_choice'
    python:
        rm_player.dice_pool.append(rm_core.RMDice('str_d12','str',[1]*12))
        rm_test_pending_request['cards'] = [rm_core.build_growth_reward_card(rm_player,'str',kind,rm_core.random.Random(1)) for kind in ('replace_chosen_face_chosen_die','replace_random_face_chosen_die','replace_random_face_random_die')]
        for i, card in enumerate(rm_test_pending_request['cards']):
            card['choice_index'] = i
        replacement_options = list(rm_test_pending_request['cards'])
        replacement_rng = renpy.random.getstate()
    run Function(renpy.restart_interaction)
    assert eval all(card['new_face_value']==9 for card in replacement_options)
    click id 'growth_card_0'
    screenshot (rm_check_ui_shot('fixed-replacement-card',reward_width,reward_height))
    click id 'growth_confirm'
    click id 'growth_die_str_d12'
    assert eval '上限限制' not in rm_dice_view.growth_comparison(rm_player.find_die('str_d12'),replacement_options[0])
    click id 'rm_dice_faces'
    assert screen 'rm_dice_net'
    keysym "K_ESCAPE"
    assert eval renpy.get_screen_variable("selected_die","rm_test_pending_die_choice") == "str_d12"
    click id 'growth_back'
    click id 'growth_die_str_1'
    assert eval '实际替换为 6' in rm_dice_view.growth_comparison(rm_player.find_die('str_1'),replacement_options[0])
    screenshot (rm_check_ui_shot('fixed-replacement-die',reward_width,reward_height))
    click id 'growth_confirm'
    pause 1.6
    click id 'growth_face_2'
    screenshot (rm_check_ui_shot('fixed-replacement-face',reward_width,reward_height))
    click id 'growth_back'
    click id 'growth_back'
    assert eval rm_test_pending_request['cards']==replacement_options
    assert eval renpy.random.getstate()==replacement_rng
    assert eval rm_player.find_die('str_1').faces==[1,2,3,4,5,6]
    assert eval renpy.get_screen_variable('selected_card','rm_test_pending_card_choice') == 0
    click id 'growth_confirm'
    click id 'growth_die_str_1'
    click id 'growth_confirm'
    pause 1.6
    click id 'growth_face_2'
    click id 'growth_confirm'
    assert eval rm_player.find_die('str_1').faces==[1,2,6,4,5,6]
    assert eval rm_player.find_die('str_d12').faces==[1]*12
    assert eval replacement_options[0]['new_face_value']==9
    assert eval rm_player.growth_reward_pending['str']==0

label rm_reward_paging_preview:
    call rm_reward_ui_flow()
    return

testcase dice_reward_ui.paging_and_random:
    run Start('rm_reward_paging_preview')
    advance until screen 'rm_test_pending_card_choice'
    python:
        rm_player.dice_pool = [rm_core.RMDice('reward_%d'%i,'str',list(range(1,21))) for i in range(7)]
        assert rm_test_pending_request['mode'] == 'growth'
        rm_test_pending_request['cards'] = [dict(type='increase_chosen_face',increase_amount=1,choice_index=0)]
        reward_rng = renpy.random.getstate()
    run Function(renpy.restart_interaction)
    click id 'growth_card_0'
    click id 'growth_confirm'
    click id 'dice_page_next'
    click id 'growth_die_reward_6'
    click id 'growth_confirm'
    pause 1.6
    keysym 'K_END'
    pause .5
    assert eval renpy.get_screen_variable('selected_face','rm_test_pending_face_choice') is None
    assert not eval renpy.get_displayable('rm_test_pending_face_choice','growth_confirm').is_sensitive()
    assert not eval renpy.get_displayable('rm_test_pending_face_choice','growth_face_19').is_sensitive()
    click id 'growth_face_18'
    screenshot (rm_check_ui_shot('reward-d20-face',reward_width,reward_height))
    assert eval renpy.random.getstate() == reward_rng
    click id 'growth_confirm'
    assert eval rm_player.find_die('reward_6').faces[18] == 20
    assert eval rm_player.find_die('reward_0').faces[18] == 19
    click id 'growth_receipt_continue'
    advance until screen 'rm_test_pending_card_choice'
    python:
        assert rm_test_pending_request['mode'] == 'degradation'
        rm_test_pending_request['cards'] = [dict(type='add_sluggish_enchant',choice_index=i) for i in range(2)]
        reward_rng = renpy.random.getstate()
    run Function(renpy.restart_interaction)
    click id 'growth_card_0'
    assert eval renpy.random.getstate() == reward_rng
    click id 'growth_confirm'
    assert not screen 'rm_test_pending_die_choice'
    assert eval rm_test_pending_request['remaining'] == 1
    assert eval sum(bool(d.enchantment) for d in rm_player.dice_pool)==1
    advance until screen 'rm_test_pending_card_choice'
    click id 'growth_card_0'
    click id 'growth_confirm'
    assert eval rm_player.degradation_penalty_pending['str'] == 0
