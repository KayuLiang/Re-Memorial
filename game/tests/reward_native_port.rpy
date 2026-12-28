label rm_reward_native_fixture:
    $ _autosave = False
    $ rm_ui_test_skin_active = False
    $ rm_player = rm_core.create_initial_character()
    $ rm_player.find_die('str_1').faces = [1, 2, 3, 4, 5, 6]
    $ rm_player.growth_reward_pending['str'] = 1
    $ native_request = rm_core.pending_card_request(rm_player, True, 'str', renpy.random)
    $ native_request['cards'] = rm_core.RevertableList(rm_core.RevertableDict(type='increase_chosen_face', increase_amount=1, choice_index=i, fogged=False) for i in range(5))
    call rm_reward_growth_flow(native_request)
    "奖励流程结束。"
    return

testcase reward_native_port:
    run Start('rm_reward_native_fixture')
    run Function(renpy.set_physical_size, (1280, 720))
    click id 'growth_card_1'
    assert eval renpy.get_screen_variable('selected_slots', 'rm_test_pending_card_choice') == (1,)
    click id 'growth_card_0'
    screenshot ('E:/ChatGPT/Temp/rememorial-reward-native/ordered.png')
    assert eval renpy.get_screen_variable('selected_slots', 'rm_test_pending_card_choice') == (1, 0)
    click id 'growth_skip'
    screenshot ('E:/ChatGPT/Temp/rememorial-reward-native/skip.png')
    pause .1
    assert eval renpy.display.focus.get_focused() is renpy.get_displayable('rm_test_pending_card_choice', 'reward_skip_cancel')
    keysym 'K_TAB'
    assert eval renpy.display.focus.get_focused() is renpy.get_displayable('rm_test_pending_card_choice', 'reward_skip_accept')
    keysym 'K_ESCAPE'
    pause .1
    assert eval renpy.get_screen_variable('selected_slots', 'rm_test_pending_card_choice') == (1, 0)
    assert eval renpy.display.focus.get_focused() is renpy.get_displayable('rm_test_pending_card_choice', 'growth_skip')
    assert eval rm_player.growth_reward_pending['str'] == 1
    click id 'growth_confirm'
    click id 'growth_die_str_1'
    screenshot ('E:/ChatGPT/Temp/rememorial-reward-native/die.png')
    click id 'growth_confirm'
    click id 'growth_face_0'
    screenshot ('E:/ChatGPT/Temp/rememorial-reward-native/face.png')
    click id 'growth_back'
    click id 'growth_back'
    assert screen 'rm_test_pending_card_choice'
    assert eval rm_player.find_die('str_1').faces[0] == 1
    click id 'growth_confirm'
    click id 'growth_die_str_1'
    click id 'growth_confirm'
    click id 'growth_face_0'
    click id 'growth_confirm'
    assert eval rm_player.find_die('str_1').faces[0] == 2
    assert eval rm_player.growth_reward_pending['str'] == 1
    screenshot ('E:/ChatGPT/Temp/rememorial-reward-native/receipt.png')
    click id 'rm_dice_faces'
    assert eval renpy.get_screen_variable('die','rm_dice_net')['faces'][0] == 2
    keysym "K_ESCAPE"
    assert screen 'rm_reward_receipt_screen'
    assert eval renpy.display.focus.get_focused() is renpy.get_displayable("rm_reward_receipt_screen","rm_dice_faces")
    click id 'growth_receipt_continue'
    click id 'growth_back'
    assert screen 'rm_reward_receipt_screen'
    assert eval rm_player.find_die('str_1').faces[0] == 2
    click id 'growth_receipt_continue'
    click id 'growth_die_str_1'
    click id 'growth_confirm'
    click id 'growth_face_0'
    click id 'growth_confirm'
    assert eval rm_player.find_die('str_1').faces[0] == 3
    assert eval rm_player.growth_reward_pending['str'] == 0
    click id 'growth_receipt_continue'

testcase reward_native_skip:
    run Start('rm_reward_native_fixture')
    click id 'growth_skip'
    click id 'reward_skip_accept'
    assert eval rm_player.growth_reward_pending['str'] == 0
    assert eval rm_player.find_die('str_1').faces == [1, 2, 3, 4, 5, 6]

testcase reward_native_collection_entry:
    run Start('rm_dice_visual_preview')
    $ rm_player.growth_reward_pending['str'] = 1
    click id 'dice_tab_growth'
    click id 'dice_growth_rewards'
    advance until screen 'rm_test_pending_card_choice'
    click id 'growth_skip'
    click id 'reward_skip_accept'
    assert eval rm_player.growth_reward_pending['str'] == 0
    assert screen 'character_panel'

testcase reward_native_single:
    run Start('rm_reward_native_fixture')
    $ native_request['cards'][:] = native_request['cards'][:4]
    run Function(renpy.restart_interaction)
    click id 'growth_card_0'
    click id 'growth_card_1'
    assert eval renpy.get_screen_variable('selected_card', 'rm_test_pending_card_choice') == 1
    click id 'growth_confirm'
    click id 'growth_die_str_1'
    click id 'growth_confirm'
    click id 'growth_face_0'
    click id 'growth_confirm'
    assert eval rm_player.find_die('str_1').faces[0] == 2
    assert eval rm_player.growth_reward_pending['str'] == 0
    click id 'growth_receipt_continue'

testcase reward_native_three:
    run Start('rm_reward_native_fixture')
    $ native_request['cards'][:] = native_request['cards'][:3]
    run Function(renpy.restart_interaction)
    click id 'growth_card_0'
    click id 'growth_card_2'
    assert eval renpy.get_screen_variable('selected_card', 'rm_test_pending_card_choice') == 2
    assert eval renpy.get_displayable('rm_test_pending_card_choice', 'growth_confirm').is_sensitive()
