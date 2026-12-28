# Native counterpart of the action desk. Coordinates are local to the 1760 x 907 window.
init python:
    def rm_check_slots(actual, previous, limit):
        # Automatic shackles precede the manually selected dice in the check.
        slots = [key if key in actual else None for key in previous[:limit]]
        slots += [None] * (limit-len(slots))
        if any(key not in slots for key in actual):
            # A newly attached die takes precedence, just like selected_dice().
            return list(actual)+[None]*(limit-len(actual))
        return slots

    def rm_check_move(slots, manual, key, target):
        positions = list(slots)
        old = positions.index(key) if key in positions else None
        if target == "toggle":
            target = "pool" if old is not None else positions.index(None)
        if target == "pool":
            if old is None or key not in manual:
                return
            positions[old] = None
        else:
            if old is None and positions[target] is not None:
                return
            if old is not None:
                positions[old] = positions[target]
            positions[target] = key
        return positions, [v for v in positions if v and (v in manual or v == key)]

    def rm_check_pick(key, target="toggle"):
        state = renpy.get_screen("attribute_dice_select").scope
        change = rm_check_move(state["slots"], state["selected_die_ids"], key, target)
        if change:
            state["slot_order"], state["selected_die_ids"] = change
        state["over_die"] = None
        renpy.restart_interaction()

    def rm_check_dragging(drags):
        d = drags[0]
        state = renpy.get_screen("attribute_dice_select").scope
        if state["drag_cancelled"]:
            return
        drop = d.drag_group.get_drop_at(drags, d.x+d.grab_x, d.y+d.grab_y)
        target = drop.drag_name[0] if drop else None
        intent = (d.drag_name[1],target)
        if state["drag_intent"] != intent:
            state["drag_intent"] = intent
            state["over_die"] = None
            renpy.restart_interaction()

    def rm_check_drop(drags, drop):
        d = drags[0]
        d.snap(d.start_x,d.start_y)
        state = renpy.get_screen("attribute_dice_select").scope
        cancelled = state["drag_cancelled"]
        state["drag_intent"], state["drag_cancelled"] = None, False
        if drop and not cancelled:
            rm_check_pick(d.drag_name[1],drop.drag_name[0])
        else:
            renpy.restart_interaction()

    def rm_check_die_state(die, selectable, actual, manual, limit):
        if die.id in actual:
            return "已选" if die.id in manual else "联动"
        if not selectable:
            return "封印" if die.is_sealed() else "属性不符"
        return "已满" if len(actual)>=limit else "可选"

    def rm_check_serial(die):
        return next(i for i,other in enumerate(rm_ensure_player().dice_for(die.attribute),1) if other.id == die.id)

    def rm_check_tip_note(die, status, character, spec):
        if status not in ("可选", "已选"):
            return {"封印":"封印中的骰子无法参与检定", "属性不符":"本次检定无法使用该属性", "已满":"先移除一颗骰子", "联动":"枷锁骰自动加入骰组"}[status]
        change = rm_dice_view.check_selection_change(character, spec, renpy.random, die.id)
        prefix = ("移除" if status=="已选" else "加入") + " D%d 后   " % len(die.faces)
        if not change["dice"]:
            return prefix + "清空骰组"
        return prefix + (rm_check_reason(change["reason"]) if change["reason"] else
            "通过率 %s    消耗 %d 精力" % (rm_dice_view.probability_text(change["success_probability"]), change["cost"]))

    def rm_check_need(p, spec, allowed, character):
        minimum = rm_core.min_dice_for_check(spec, rm_core.mood_check_profile(rm_core.mood_state(character)))
        count = str(minimum) if minimum==p["limit"] else "%d–%d" % (minimum,p["limit"])
        attr = "、".join(rm_core.ATTRIBUTE_LABELS[a] for a in allowed)
        if len(allowed)>1 and spec.required_dice_attributes:
            return count+" 颗，含"+"、".join(rm_core.ATTRIBUTE_LABELS[a] for a in spec.required_dice_attributes)
        return count+" 颗"+attr+"骰"

    def rm_check_slot_x(index):
        return 397 + 257 * index

screen rm_check_card(die, status, focus=False, show_model=True):
    $ selected = status in ("已选","联动")
    $ blocked = not selected and status != "可选"
    fixed:
        xysize RM_CARD_HAND
        use rm_dice_card(rm_core.dice_summary(die), interactive=False, show_model=show_model)
        if focus:
            add Frame(RM_CARD_ROOT+"focus.png",20,20) pos (-4,-4) xysize (216,320)
        if blocked:
            add Solid(RM_CARD_INK+"80")
        frame:
            pos (17,224) xysize (99,28)
            padding (8,3)
            background Frame(rm_sel_image("pill-yellow" if selected else "pill-cream"),10,10)
            text (status+"  %02d"%rm_check_serial(die)) style "rm_sel_label" color RM_CARD_INK size 17 align (.5,.5)

screen rm_check_placeholder(index, locked, focus):
    $ tint = RM_CARD_GOLD if focus else RM_CARD_EDGE if locked else RM_CARD_RULE
    fixed:
        xysize RM_CARD_HAND
        $ fill = RM_CARD_DEEP if locked else RM_CARD_INK
        add Frame(RM_CARD_ROOT+"tag.png",8,8) xysize RM_CARD_HAND matrixcolor ColorizeMatrix(fill,fill)
        add Frame(RM_CARD_ROOT+"focus.png",20,20) xysize RM_CARD_HAND matrixcolor ColorizeMatrix(tint,tint)
        text ("0%d"%(index+1)) style "rm_sel_number" size 76 color tint xcenter 104 ycenter 127
        text ("不可用" if locked else "待选骰子") style "rm_sel_copy" size 24 color (RM_CARD_MIST if locked else "#faf4e6") xcenter 104 ycenter 200

transform rm_check_tip_in:
    alpha 0.0
    pause .13
    easein .11 alpha 1.0

transform rm_check_tip_slide(direction):
    xoffset -26*direction
    pause .13
    easein .13 xoffset 0

screen rm_check_die_tip(anchor, character, spec):
    $ die_id, status, x, y = anchor
    $ die = character.find_die(die_id)
    $ right = x < 805
    $ detail_x = x+RM_CARD_HAND[0] if right else x-RM_CARD_DETAIL[0]
    $ row = dict(rm_core.dice_summary(die), serial=rm_check_serial(die))
    # The clickable faces sit in the gap between the slot and pool rows.
    # Moving from a card onto its detail must keep the preview alive.
    mousearea:
        pos (min(x,detail_x),29)
        xysize (RM_CARD_HAND[0]+RM_CARD_DETAIL[0], max(624,y+RM_CARD_HAND[1]-29))
        unhovered SetScreenVariable("over_die",None)
    fixed:
        if _preferences.transitions:
            at rm_check_tip_in
        add Solid("#28364596") pos (-400,-267) xysize (2560,1440)
        fixed:
            pos (detail_x,29)
            xysize RM_CARD_DETAIL
            if _preferences.transitions:
                at rm_check_tip_slide(1 if right else -1)
            use rm_dice_card(row,detail=True)
        fixed:
            pos (x,y)
            xysize RM_CARD_HAND
            use rm_check_card(die,status,True)
        text rm_check_tip_note(die,status,character,spec) style "rm_sel_label" size 23 xanchor 1.0 xpos 1714 ycenter 880

screen rm_check_summary(p, spec, allowed, plan, header, character, projecting):
    $ title = rm_check_plan_title(plan,header["kind"])
    $ need = rm_check_need(p,spec,allowed,character)
    $ limits = [("骰子要求",need),("通过条件","任意点数" if p["target"]<=1 else "合计 ≥ %g 点"%p["target"]),("困难成功","任意点数" if p["hard_target"]<=1 else "合计 ≥ %g 点"%p["hard_target"])]
    $ note = "先选重投目标" if p["bonus_choice_pending"] and not p["reason"] else rm_dice_view.probability_text(p["success_probability"])
    $ span = p["total_range"]
    $ low = p["remaining"]<0
    $ maximum = rm_core.energy_max(character)
    fixed:
        pos (1210,83)
        xysize (531,766)
        add Solid(RM_SEL_PAPER)
        add Solid("#ede4cd") pos (30,26) xysize (163,46)
        text (rm_core.ATTRIBUTE_LABELS[spec.attribute]+"检定") style "rm_sel_label" size 27 color RM_SEL_INK xcenter 111 ycenter 49
        text (rm_check_plan_place(plan) if plan else header["action_type_label"]) style "rm_sel_copy" size 25 xanchor 1.0 xpos 496 ycenter 49
        text title style "rm_sel_label" size min(43,454//max(1,len(title))) color RM_SEL_INK xpos 30 ycenter 112
        add Solid(RM_SEL_INK) pos (30,149) xysize (466,4)
        for i, (heading, value) in enumerate(limits):
            $ center = 193+i*56
            if i==1:
                add Solid(RM_SEL_YELLOW) xpos 240 ycenter center xysize (256,46)
            text heading style "rm_sel_copy" size 26 color "#494743" xpos 30 ycenter center
            text value style "rm_sel_label" size min(29,326//max(1,len(value))) color RM_SEL_INK xanchor 1.0 xpos 484 ycenter center id ("check_formula" if i==1 else "check_rule_%s"%i)
        add Solid("#3e3d39") pos (0,349) xysize (531,233)
        text ("预计合计" if projecting else "加权合计" if 2 in p["score_weights"] else "骰面合计") style "rm_sel_copy" color "#e7e2d2" size 26 xpos 30 ycenter 387
        text (("%g–%g 点" % span) if span else "尚未选骰" if not p["dice"] else "待定") style "rm_sel_label" size 29 xanchor 1.0 xpos 496 ycenter 387
        for dx in range(30,494,13):
            add Solid("#a69f91") pos (dx,423) xysize (7,2)
        text "通过率" style "rm_sel_copy" size 26 color RM_SEL_PAPER xpos 30 ycenter 465
        text "消耗精力" style "rm_sel_copy" size 26 color RM_SEL_PAPER xanchor 1.0 xpos 496 ycenter 465
        text note id "check_probability" style "rm_sel_number" font (RM_STICKER_BOLD if p["success_probability"] is None else "gui/hud_sticker/fonts/BarlowCondensed-BlackItalic.ttf") size (30 if len(note)>5 and p["success_probability"] is None else 76) color RM_SEL_PAPER xpos 30 ycenter 523
        text str(p["cost"]) id "check_cost" style "rm_sel_number" size 76 color RM_SEL_YELLOW xanchor 1.0 xpos 496 ycenter 523
        text ("精力不足" if low else "投后剩余") style "rm_sel_copy" size 26 color ("#a83930" if low else RM_SEL_INK) xpos 30 ycenter 626
        text (("还差 %d 精力"%-p["remaining"]) if low else "%g / %g"%(p["remaining"],maximum) if maximum >= character.energy and maximum else "%g"%p["remaining"]) id "check_remaining" style "rm_sel_label" color ("#a83930" if low else RM_SEL_INK) size 29 xanchor 1.0 xpos 496 ycenter 626


screen rm_check_key(letter, caption, key_id, command):
    button:
        id key_id
        style "rm_sel_control"
        action command
        ysize 53
        hbox:
            spacing 10
            yalign .5
            fixed:
                xysize (36,32)
                add Solid(RM_SEL_PAPER)
                add Solid("#242529") pos (2,2) xysize (32,28)
                add Solid(RM_SEL_PAPER) pos (5,5) xysize (26,22)
                text letter style "rm_sel_number" size 20 align (.5,.5)
            text caption style "rm_sel_copy" color RM_SEL_PAPER hover_color RM_SEL_YELLOW size 24 yalign .5

screen rm_check_history(item,character):
    $ close = SetScreenVariable("history_open",False)
    $ read = character.book_nodes_unlocked.get(item["id"],0)
    $ nodes = (rm_media_material or {}).get("node_texts",())[:read]
    key "game_menu" action close
    key "K_h" action close
    button:
        style "attribute_check_confirm_dim"
        action close
    frame:
        style "attribute_check_confirm_modal"
        vbox:
            spacing 26
            text "已读信息" style "rm_sel_label" color RM_SEL_INK size 38
            text ("当前阅读进度  %d"%character.book_progress.get(item["id"],0)) style "rm_sel_copy"
            viewport:
                ysize 396 mousewheel True draggable True
                vbox:
                    spacing 18
                    for note in nodes:
                        if note:
                            text note style "rm_sel_copy" xsize 1060
                    if not any(nodes):
                        text "尚无已解锁的内容" style "rm_sel_copy"
            textbutton "返回选骰" style "attribute_check_button" action close
