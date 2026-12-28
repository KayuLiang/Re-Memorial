# Keep the prescription, selection and dose settlement independent of the artwork.
init -5 python:
    def rm_pillbox_get(name):
        return renpy.get_screen_variable(name, "medicine_panel")

    def rm_pillbox_set(name, value):
        renpy.set_screen_variable(name, value, "medicine_panel")

    def rm_pillbox_select(slot):
        if rm_pillbox_get("busy") or rm_pillbox_get("repeat_confirmation"):
            return
        # Old saves store the inverse of the selected slot.
        rm_ensure_player().current_rotation_step = (-slot) % rm_pillbox.SLOT_COUNT
        rm_pillbox_set("message", "")

    def rm_pillbox_take(context, confirmed=False):
        if rm_pillbox_get("busy"):
            return
        player = rm_ensure_player()
        item = rm_pillbox.selection(player, context)
        result = rm_pillbox.take_selected(player, context, confirmed, rng=renpy.random)
        if result.get("reason") == "repeat_confirmation_required":
            rm_pillbox_set("repeat_confirmation", True)
            return
        rm_pillbox_set("repeat_confirmation", False)
        if result.get("available"):
            # Commit exactly once before presentation; a save/load never reapplies a dose.
            rm_pillbox_set("busy", "take")
            rm_pillbox_set("message", "已服用" + item["definition"]["display_name"])

    def rm_pillbox_finish(context, before, node):
        if rm_pillbox_get("busy") or rm_pillbox_get("repeat_confirmation"):
            return
        result = rm_pillbox.finish_session(rm_ensure_player(), context, before)
        if node:
            renpy.end_interaction(result)
        else:
            renpy.hide_screen("medicine_panel")
            renpy.restart_interaction()


screen medicine_panel(context="manual", node=False):
    modal True
    zorder 200
    default busy = None
    default repeat_confirmation = False
    default message = ""
    default before = dict(rm_ensure_player().medicine_taken_today)
    $ player = rm_ensure_player()
    $ item = rm_pillbox.selection(player, context)
    $ selected = item["slot"]
    $ drug_info = item["definition"]
    $ dose = drug_info["dose"] if drug_info else 0
    $ unlocked = not busy and not repeat_confirmation
    $ recommended = player.recommended_drugs.get(context, ())
    key "game_menu" action If(repeat_confirmation, SetScreenVariable("repeat_confirmation", False), Function(rm_pillbox_finish, context, before, node))
    if unlocked:
        key "K_LEFT" action If(selected % 4 > 0, Function(rm_pillbox_select,selected-1), NullAction())
        key "K_RIGHT" action If(selected % 4 < 3, Function(rm_pillbox_select,selected+1), NullAction())
        key "K_UP" action If(selected >= 4, Function(rm_pillbox_select,selected-4), NullAction())
        key "K_DOWN" action If(selected < 4, Function(rm_pillbox_select,selected+4), NullAction())
    if busy:
        timer .42 action SetScreenVariable("busy",None)

    use rm_carry_stage("药盒","pill")
    text ({"morning":"晨间服药","evening":"晚间服药","manual":"随身药物"}[context]) style "rm_carry_label" color RM_CARRY_INK pos (1026,138) yanchor .5
    textbutton "完成" id "pillbox_finish" style "rm_carry_back":
        sensitive unlocked
        action Function(rm_pillbox_finish, context, before, node)

    text "药物列表" style "rm_carry_label" color RM_CARRY_INK pos (1008,252)
    text ("已放置  %d / 8" % sum(1 for drug in player.pillbox_slots if drug)) style "rm_carry_copy" color "#24544e" pos (2428,262) xanchor 1.0
    for slot, drug in enumerate(player.pillbox_slots):
        $ chosen = selected == slot
        $ definition = rm_core.DRUG_DEFINITIONS.get(drug)
        $ stock = player.medicine_counts.get(drug,0)
        $ slot_name = definition["display_name"] if definition else "空槽"
        button:
            id ("pillbox_slot_%d" % slot)
            pos (1008 + slot%4*364,338 + slot//4*462) xysize (336,438)
            style "rm_carry_control"
            background (RM_CARRY_GOLD if chosen else "#ffffff30")
            hover_background (RM_CARRY_GOLD if chosen else RM_CARRY_CYAN)
            action Function(rm_pillbox_select,slot)
            sensitive unlocked
            alt ("药位 %d，%s" % (slot+1, slot_name))
            fixed:
                if definition:
                    add Solid(RM_CARRY_FOCUS if chosen else RM_CARRY_TILE) pos (8,8) xysize (320,336)
                    add definition["sprite"] pos (160,178) anchor (.5,.5) xysize (254,254) fit "contain" alpha (1.0 if stock else .45)
                    if drug in recommended or definition["prn"]:
                        add Solid(RM_CARRY_GOLD) pos (210,6) xysize (120,58)
                        text ("推荐" if drug in recommended else "按需") style "rm_carry_label" size 30 color RM_CARRY_INK pos (270,35) anchor (.5,.5)
                    text (("×%d" % stock) if stock else "缺药") style "rm_carry_label" size 32 color RM_CARRY_INK pos (302,322) anchor (1.0,1.0)
                    text slot_name style "rm_carry_label" size 34 color RM_CARRY_INK pos (168,392) anchor (.5,.5)
                else:
                    add Solid("#f8f4e9a0") pos (8,8) xysize (320,422)
                    text "空槽" style "rm_carry_copy" color "#78918b" align (.5,.5)
                text ("%02d" % (slot+1)) style "rm_carry_label" font RM_CARRY_NUMBER size 38 color RM_CARRY_INK pos (20,12)

    if drug_info:
        $ art = Transform(drug_info["sprite"], xysize=(394,394), fit="contain")
        use rm_carry_detail(drug_info["display_name"],"pillbox_name","按需服用" if drug_info["prn"] else "处方药",art,"一次 %d 片" % dose)
        text ("库存 %d" % item["count"] if item["count"] else "缺药") id "pillbox_stock" style "rm_carry_label" color "#24544e" pos (142,1018)
        if item["recommended"]:
            text "推荐" id "pillbox_recommended" style "rm_carry_label" size 36 color "#006e67" pos (846,1018) xanchor 1.0
        add Solid("#26293236") pos (142,1084) xysize (704,3)
        text drug_info["description"] style "rm_carry_body" pos (142,1110) xsize 704
        if 0 < item["count"] < dose:
            text "不足一次剂量" id "pillbox_short" style "rm_carry_copy" color "#a33820" pos (142,1176)
        if item["taken"]:
            text "今日已服用" id "pillbox_taken" style "rm_carry_copy" color "#006e67" pos (846,1176) xanchor 1.0
    else:
        add Solid("#f8f4e9c8") pos (92,304) xysize (804,874)
        text "空槽" id "pillbox_name" style "rm_carry_label" color RM_CARRY_INK pos (494,655) anchor (.5,.5)
        text "未放置药物" style "rm_carry_copy" color RM_CARRY_INK pos (494,743) anchor (.5,.5)

    text "方向键选择药物" style "rm_carry_copy" color RM_CARRY_INK pos (982,1258) yanchor .5
    button:
        id "pillbox_take"
        style "rm_carry_button"
        text "服药" style "rm_carry_button_text" color RM_CARRY_PAPER hover_color RM_CARRY_INK
        pos (92,1242) xysize (804,96)
        idle_background Frame(rm_sel_image("change-ink"),20,20)
        sensitive unlocked and drug_info is not None and drug_info["enabled"] and item["count"] >= dose
        action Function(rm_pillbox_take, context)
    if message:
        text message id "pillbox_message" style "rm_carry_copy" color "#006e67" pos (494,1380) anchor (.5,.5)
        timer 1.6 action SetScreenVariable("message","")

    if repeat_confirmation:
        button:
            xfill True yfill True background "#111119cc"
            action NullAction()
        fixed:
            xysize (1060,452) align (.5,.5)
            add Solid(RM_CARRY_PAPER)
            add Solid(RM_CARRY_GOLD) ysize 112
            text drug_info["display_name"] style "rm_carry_label" color RM_CARRY_INK pos (530,56) anchor (.5,.5)
            text "今天已经服用过这种药。还要再吃吗？" style "rm_carry_body" pos (530,204) anchor (.5,.5)
            hbox:
                xalign .5 ypos 294 spacing 32
                textbutton "取消" id "pillbox_cancel_repeat" style "rm_carry_button" action SetScreenVariable("repeat_confirmation", False)
                textbutton "继续" id "pillbox_confirm_repeat" style "rm_carry_button":
                    idle_background Frame(rm_sel_image("change-ink"),20,20)
                    text_color RM_CARRY_PAPER text_hover_color RM_CARRY_INK
                    action Function(rm_pillbox_take, context, True)

label rm_medicine_node(context="morning"):
    call screen medicine_panel(context=context, node=True)
    return _return

label rm_pillbox_demo:
    $ rm_pillbox_demo_player = rm_player
    $ rm_player = rm_create_initial_character()
    $ rm_core.add_medicine_stock(rm_ensure_player(), "venlafaxine", 14)
    $ rm_core.add_medicine_stock(rm_ensure_player(), "trazodone", 12)
    $ rm_core.add_medicine_stock(rm_ensure_player(), "alprazolam", 5)
    $ rm_pillbox.set_prescription(rm_ensure_player(), rm_pillbox.INITIAL_SLOTS, rm_pillbox.INITIAL_RECOMMENDATIONS)
    call rm_medicine_node("morning")
    $ rm_player = rm_pillbox_demo_player
    return
