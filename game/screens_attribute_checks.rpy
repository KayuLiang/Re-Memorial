init python:
    from collections import Counter
    ATTRIBUTE_DICE_TABS = (
        ("all", "全部骰子"),
        ("usable", "可用骰子"),
        ("str", "力量骰子"),
        ("dex", "灵巧骰子"),
        ("con", "体质骰子"),
        ("int", "智识骰子"),
        ("pow", "意志骰子"),
    )

    def attribute_toggle_die_selection(selected_die_ids, die_id, max_dice):
        selected = list(selected_die_ids or [])
        if die_id in selected:
            selected.remove(die_id)
        elif len(selected) < int(max_dice):
            selected.append(die_id)
        return selected

    def attribute_dice_options_for_tab(required_stat, tab, allowed_stats=None):
        options = list(get_attribute_check_dice_options(required_stat, allowed_stats))
        if tab == "all":
            return options
        if tab == "usable":
            return [die for die in options if die["selectable"]]
        return [die for die in options if die["stat"] == tab]

    def attribute_dice_selection_error(required_stat, selected_die_ids, min_dice=1, required_die_stats=None):
        selected = normalize_attribute_die_ids(selected_die_ids)
        if len(selected) < int(min_dice):
            return "至少需要选择{}颗骰子。".format(int(min_dice))
        if required_die_stats:
            character = rm_ensure_player()
            selected_stats = set()
            for die_id in selected:
                die = character.find_die(die_id)
                if die is not None:
                    selected_stats.add(die.attribute)
            for attribute in required_die_stats:
                if attribute not in selected_stats:
                    return "本次检定至少需要一颗【{}】骰子。".format(rm_core.ATTRIBUTE_LABELS.get(attribute, attribute))
        return ""



    def rm_check_die_label(die, faces=None):
        serial = next(i for i, item in enumerate(rm_ensure_player().dice_for(die.attribute), 1) if item.id == die.id)
        return "{} d{} · {:02d}".format(rm_core.ATTRIBUTE_LABELS[die.attribute],len(die.faces if faces is None else faces),serial)

    def rm_check_rows(result):
        core = result.get("_result")
        ids = core.dice_ids if core else result.get("die_ids", (result.get("die_id"),))
        values = [item["value"] for item in core.dice_results] if core else result.get("rolls", ())
        rows = []
        for index, value in enumerate(values):
            die = rm_ensure_player().find_die(ids[index]) if index < len(ids) else None
            entry = core.dice_results[index] if core else {}
            # Old saves predate face snapshots; only those use the live die.
            faces = tuple(entry.get("faces", die.faces if die else result.get("die_faces", ())))
            label = rm_check_die_label(die,faces) if die else "骰子 {}".format(index+1)
            attempts = entry.get("rolls", ())
            mode = entry.get("mode", "normal")
            attempts_text = " / ".join(str(v) for v in attempts) if len(attempts)>1 else ""
            if attempts_text:
                attempts_text += " · " + {"bonus":"取较高", "penalty":"取较低", "normal":"普通投掷"}[mode]
            rows.append(dict(die_id=entry.get('die_id',ids[index] if index<len(ids) else str(index)),label=label, value=value, faces=faces, attempts=attempts_text))
        return rows

    def rm_check_reason(reason):
        labels = dict(energy_shortage="精力不足", forced_energy_shortage="精力不足，强制行动按失败结算",
            no_usable_dice="没有可用骰子", no_usable_con_die="没有可用的体质骰子",
            attribute_dice_not_configured="尚未配置属性骰子", storm_blocks_outdoors="暴风雨阻止了户外行动",
            rain_blocks_outdoor_sport="当前降雨阻止了户外运动", weather_blocked="当前天气阻止了行动")
        if reason and reason.startswith("missing_required_die:"):
            return "缺少必需的{}骰子".format(rm_core.ATTRIBUTE_LABELS.get(reason.split(":")[1], ""))
        return labels.get(reason, reason or "未完成投掷")

    def rm_check_formula(preview, attribute):
        left = "体质骰点数×2＋其他骰点数" if 2 in preview['score_weights'] else "骰面合计"
        return "{} ≥ {}   困难 ≥ {}".format(left, preview['target'], preview['hard_target'])

    def rm_check_face_summary(faces):
        if len(faces) >= 8 and tuple(faces) == tuple(range(1,len(faces)+1)):
            return "1–{} · 各一面".format(len(faces))
        if len(faces) <= 6 or tuple(faces) == tuple(range(1,21)):
            return format_die_faces(faces)
        return " / ".join(str(value) if count == 1 else "{}×{}".format(value,count) for value,count in sorted(Counter(faces).items()))

screen attribute_dice_select(required_stat, min_dice=1, max_dice=3, requirement=6, check_kind=None, action_type="instant", allowed_stats=None, required_die_stats=None, thought=None, check_spec=None, plan=None):
    modal True
    zorder 230
    default selected_die_ids = list((plan or {}).get("dice_ids", ()))
    default slot_order = list((plan or {}).get("slots", ()))
    default pool_page = 0
    default over_die = None
    default drag_intent = None
    default drag_cancelled = False
    default plan_open = False
    default history_open = False
    default folded = False
    default selected_tab = "usable"
    default confirm_open = False
    default details_open = False
    use rm_allow_game_menu
    $ character = rm_ensure_player()
    $ allowed = _normal_attribute_tuple(allowed_stats, required_stat)
    $ spec = rm_core.CheckSpec(required_stat, requirement, selected_die_ids, action_type=action_type, max_dice=max_dice, min_dice=min_dice, allowed_dice_attributes=allowed, required_dice_attributes=tuple(required_die_stats or ()), is_late_night=character.current_time_slot in rm_core.TIME_SLOTS[6:])
    if action_type == rm_core.ACTION_WAKE:
        # This caller already passes the effective cap. Match perform_wake_check's
        # base spec so the mood reduction is applied exactly once.
        $ spec = rm_core.CheckSpec("pow", requirement, selected_die_ids, action_type=rm_core.ACTION_WAKE)
    if check_spec is not None:
        $ spec = rm_core.copy(check_spec)
        $ spec.dice_ids = list(selected_die_ids)
    $ preview = rm_dice_view.check_selection(character, spec, renpy.random)
    $ actual_ids = [die.id for die in preview['dice']]
    $ check_header = attribute_check_header(required_stat, requirement, action_type, check_kind)
    $ invalid_reason = attribute_dice_selection_error(required_stat, actual_ids, min_dice, required_die_stats)
    $ options = attribute_dice_options_for_tab(required_stat, selected_tab, allowed_stats)
    $ can_confirm = not invalid_reason and not preview['reason']

    $ slots = rm_check_slots(actual_ids,slot_order,preview["limit"])
    $ all_options = attribute_dice_options_for_tab(required_stat, "all", allowed_stats)
    $ pages = max(1,(len(options)+3)//4)
    $ page = min(pool_page,pages-1)
    $ shelf = options[page*4:page*4+4]
    $ shown = preview
    $ target = drag_intent[1] if drag_intent and not drag_cancelled else None
    if target is not None:
        $ projected = rm_check_move(slots, selected_die_ids, drag_intent[0], target)
        if projected:
            $ forecast_spec = rm_core.copy(spec)
            $ forecast_spec.dice_ids = projected[1]
            $ shown = rm_dice_view.check_selection(character, forecast_spec, renpy.random)
        else:
            $ target = None
    $ close_label = "返回行动选择" if plan else "返回上一步"
    $ save_draft = [SetDict(plan,"dice_ids",list(selected_die_ids)),SetDict(plan,"slots",list(slots))] if plan else []
    $ back = save_draft + [With(Dissolve(.15)),Return("__rm_check_cancel__")]
    $ review = [SetScreenVariable("over_die",None),SetScreenVariable("confirm_open", True)]
    $ detail = SetScreenVariable("details_open",True)
    $ item = (plan or {}).get("item") if (plan or {}).get("card") == "reading" else None
    if item and item.get("default"):
        $ item = None
    $ prev = [SetScreenVariable("pool_page",max(0,page-1)),SetScreenVariable("over_die",None)]
    $ nxt = [SetScreenVariable("pool_page",min(pages-1,page+1)),SetScreenVariable("over_die",None)]
    $ covered = plan_open or confirm_open or details_open or history_open or folded
    if not plan:
        use modal_dim_background
    if folded:
        key "K_ESCAPE" action SetScreenVariable("folded", False)
        key "K_RETURN" action SetScreenVariable("folded", False)
        button:
            style "rm_sel_control"
            xcenter 1280 ycenter 1220 xysize (418,91)
            background Frame(rm_sel_image("pill-yellow"),48,48)
            hover_background Frame(rm_sel_image("pill-cyan"),48,48)
            action SetScreenVariable("folded", False)
            text "继续选骰" style "rm_sel_label" size 40 color RM_SEL_INK align (.5,.5)
    else:
        if not covered:
            if drag_intent:
                key "K_ESCAPE" action SetScreenVariable("drag_cancelled",True)
            else:
                key "K_ESCAPE" action back
                key "K_f" action detail
                if item:
                    key "K_h" action SetScreenVariable("history_open",True)
                if can_confirm:
                    key "K_RETURN" action review
                    key "K_KP_ENTER" action review
                if pages>1:
                    for shortcut in ("K_q","K_LEFT","mousedown_4"):
                        key shortcut action prev
                    for shortcut in ("K_e","K_RIGHT","mousedown_5"):
                        key shortcut action nxt
        fixed:
            pos (400,267)
            xysize (1760,907)
            add rm_sel_image("window") pos (-8,-8)
            add rm_sel_image("title") xysize (421,72)
            imagebutton:
                id "check_back"
                pos (96,4)
                idle rm_sel_image("back")
                hover rm_sel_image("back-over")
                alt close_label
                action back
            text "检定准备" style "rm_sel_label" size 43 xpos 194 ycenter 34
            if plan:
                text ("第 %d 轮" % (character.time_slot_index+1)) style "rm_sel_label" size 32 xanchor 1.0 xpos 1610 ycenter 34
            imagebutton:
                id "check_fold"
                pos (1644,4)
                idle rm_sel_image("fold")
                hover rm_sel_image("fold-over")
                alt "收起检定准备"
                action SetScreenVariable("folded",True)
            if plan:
                add rm_sel_image("desk-"+plan["area"]) pos (15,83) xysize (1166,365) fit "cover"
                add Solid("#27292e84") pos (15,83) xysize (1166,365)
            else:
                add Solid("#424349") pos (15,83) xysize (1166,365)
            add Solid("#858687") pos (338,111) xysize (3,314)
            use rm_check_plan_pile(plan,check_header["kind"],plan_open)
            add Solid("#222328") pos (15,461) xysize (1166,388)
            add Solid("#151619") pos (15,461) xysize (167,388)
            for i, (tab_id, tab_label) in enumerate(ATTRIBUTE_DICE_TABS):
                $ active = selected_tab==tab_id
                $ count = sum(1 for opt in all_options if tab_id=="all" or (opt["selectable"] if tab_id=="usable" else opt["stat"]==tab_id))
                button:
                    id ("check_tab_"+tab_id)
                    style "rm_sel_control"
                    pos (24,473+i*52) xysize (149,50)
                    background (Solid("#f0e7d3") if active else None)
                    hover_background Solid(RM_SEL_YELLOW)
                    action [SetScreenVariable("selected_tab",tab_id),SetScreenVariable("pool_page",0),SetScreenVariable("over_die",None)]
                    fixed:
                        text tab_label[:-2] style "rm_sel_label" size 26 color (RM_SEL_INK if active else RM_SEL_PAPER) hover_color RM_SEL_INK xpos 17 ycenter 24
                        text str(count) style "rm_sel_number" size 28 color (RM_SEL_INK if active else RM_SEL_MUTED) hover_color RM_SEL_INK xanchor 1.0 xpos 133 ycenter 24
            text ("预览" if drag_intent else "已选") style "rm_sel_copy" size 23 color RM_SEL_MUTED xpos 219 ycenter 484
            text ("%d / %d"%(len(shown["dice"]),shown["limit"])) style "rm_sel_number" id "check_selected_count" size 30 color RM_SEL_YELLOW xpos 283 ycenter 483
            $ prompt = ("拖到骰位或拖回骰库" if drag_intent else "已选骰子可换位或拖回骰库" if actual_ids else "点选或拖入上方骰位")
            text prompt style "rm_sel_copy" size 21 color "#d1d2d1" xpos 388 ycenter 484
            if pages>1:
                for offset, label, cmd, enabled in ((0,"上页",prev,page>0),(168,"下页",nxt,page+1<pages)):
                    button:
                        style "rm_sel_control"
                        id ("check_next" if offset else "check_prev")
                        pos (904+offset,462) xysize (86,45)
                        sensitive enabled
                        action cmd
                        text label style "rm_sel_label" size 24 insensitive_color "#99999b" hover_color RM_SEL_YELLOW align (.5,.5)
                text ("%d / %d"%(page+1,pages)) style "rm_sel_number" size 27 color RM_SEL_YELLOW xcenter 1031 ycenter 483
            if not shelf:
                text "此分类没有骰子" style "rm_sel_label" size 29 color RM_SEL_MUTED xcenter 682 ycenter 669
            draggroup:
                id "check_pool"
                xysize (1181,850)
                drag:
                    drag_name ("pool",None)
                    pos (187,507)
                    draggable False
                    add Solid("#0000") xysize (989,330)
                for i in range(3):
                    $ key_id = slots[i] if i<len(slots) else None
                    $ px = rm_check_slot_x(i)
                    $ status = "已选" if key_id in selected_die_ids else "联动"
                    $ tip = (key_id,status,px,111)
                    drag:
                        id (("check_slot_" if key_id else "check_blank_")+str(i))
                        drag_name (i,key_id)
                        pos (px,111)
                        draggable bool(key_id and status=="已选")
                        droppable i<len(slots)
                        mouse_drop True
                        drag_offscreen True
                        dragging rm_check_dragging
                        dragged rm_check_drop
                        clicked (Function(rm_check_pick,key_id) if key_id and status=="已选" else None)
                        hovered (SetScreenVariable("over_die",tip) if key_id else None)

                        if key_id:
                            use rm_check_card(character.find_die(key_id),status,over_die==tip or target==i)
                        else:
                            use rm_check_placeholder(i,i>=len(slots),target==i)
                for i, option in enumerate(shelf):
                    $ die = character.find_die(option["id"])
                    $ status = rm_check_die_state(die,option["selectable"],actual_ids,selected_die_ids,preview["limit"])
                    $ px = 236+(4-len(shelf))*114+i*228
                    $ tip = (die.id,status,px,511)
                    $ clickable = status in ("可选","已选")
                    drag:
                        id (("check_die_" if clickable else "check_blocked_")+die.id)
                        drag_name ("hand",die.id,px)
                        pos (px,511)
                        draggable clickable
                        droppable False
                        mouse_drop True
                        drag_offscreen True
                        dragging rm_check_dragging
                        dragged rm_check_drop
                        clicked (Function(rm_check_pick,die.id) if clickable else None)
                        hovered SetScreenVariable("over_die",tip)

                        if clickable:
                            use rm_check_card(die,status,over_die==tip)
                        else:
                            button:
                                id ("check_die_"+die.id)
                                style "rm_sel_control"
                                sensitive False
                                xysize RM_CARD_HAND
                                use rm_check_card(die,status,over_die==tip)
            use rm_check_summary(shown,spec,allowed,plan,check_header,character,drag_intent)
            $ caption = rm_check_reason(preview["reason"]) if preview["reason"] else invalid_reason or "确认检定"
            button:
                id "check_review"
                style "rm_sel_control"
                pos (1242,753) xysize (464,77)
                background rm_sel_image("confirm")
                hover_background rm_sel_image("confirm-over")
                insensitive_background rm_sel_image("confirm-off")
                sensitive can_confirm and not confirm_open and not details_open and not drag_intent
                action review
                text caption style "rm_sel_label" size min(32,410//len(caption)) color RM_SEL_INK insensitive_color "#e0e1e2" align (.5,.5) yoffset -2
            hbox:
                pos (36,854) spacing 42
                use rm_sel_footer_button("ESC","取消拖动" if drag_intent else close_label,SetScreenVariable("drag_cancelled",True) if drag_intent else back)
                if not drag_intent:
                    use rm_check_key("F","检定明细","check_details",detail)
                    if item:
                        use rm_check_key("H","已读信息","check_history",SetScreenVariable("history_open",True))
            if over_die and not covered and not drag_intent:
                use rm_check_die_tip(over_die,character,spec)
    if plan_open:
        use rm_check_plan_open(plan,check_header["kind"],thought)
    if confirm_open:
        $ cancel = SetScreenVariable("confirm_open",False)
        $ commit = save_draft + [With(Dissolve(.20)),Return(actual_ids)]
        key "game_menu" action cancel
        key "K_RETURN" action commit
        key "K_KP_ENTER" action commit
        button:
            style "attribute_check_confirm_dim"
            action cancel
        fixed:
            align (.5,.5) xysize (880,406)
            add Solid(RM_SEL_PAPER)
            add Solid("#242529") ysize 78
            text "确认骰组" style "rm_sel_label" size 37 xpos 35 ycenter 37
            $ check_title = rm_check_plan_title(plan,check_header["kind"])
            text check_title style "rm_sel_copy" color RM_SEL_YELLOW size min(26,540//len(check_title)) xanchor 1.0 xpos 844 ycenter 38
            $ names = "   /   ".join(rm_check_die_label(die) for die in preview["dice"])
            text names style "rm_sel_label" color RM_SEL_INK size 29 xpos 39 ycenter 135
            add Solid("#cfc8b6") pos (39,179) xysize (802,2)
            $ rate = rm_dice_view.probability_text(preview["success_probability"])
            text ("需选择奖励重投目标" if preview["bonus_choice_pending"] else "通过率  "+rate) style "rm_sel_copy" size 27 xpos 39 ycenter 231
            text ("消耗 %d 精力    投后剩余 %d"%(preview["cost"],preview["remaining"])) style "rm_sel_copy" size 27 xanchor 1.0 xpos 840 ycenter 231
            button:
                id "check_cancel"
                style "rm_sel_control"
                pos (39,298) xysize (273,77)
                background Frame(rm_sel_image("pill-ink"),45,45)
                hover_background Frame(rm_sel_image("pill-cyan"),45,45)
                action cancel
                text "继续调整" style "rm_sel_label" hover_color RM_SEL_INK size 29 align (.5,.5)
            button:
                id "check_confirm" action commit
                style "rm_sel_control"
                pos (378,298) xysize (464,77)
                background rm_sel_image("confirm")
                hover_background rm_sel_image("confirm-over")
                text "确认" style "rm_sel_label" color RM_SEL_INK size 32 align (.5,.5)
    if history_open:
        use rm_check_history(item,character)
    if details_open:
        key "game_menu" action SetScreenVariable("details_open", False)
        button:
            style "attribute_check_confirm_dim"
            action SetScreenVariable("details_open", False)
        frame:
            style "attribute_check_confirm_modal"
            xsize 1500
            vbox:
                spacing 22 xfill True
                text "检定明细" style "rm_sel_label" size 38 color RM_SEL_INK
                text "成功率按实际骰面和当前修正计算，包含所有成功等级。" style "attribute_check_hint_text"
                viewport:
                    ysize 650 mousewheel True draggable True
                    scrollbars "vertical"
                    vscrollbar_xsize 10
                    vscrollbar_base_bar "#dfd7c8"
                    vscrollbar_thumb "#9c8d70"
                    vscrollbar_hover_thumb "#6c6048"
                    vscrollbar_unscrollable "hide"
                    vbox:
                        xsize 1340 spacing 20
                        if thought:
                            text thought id "check_thought" style "rm_sel_copy"
                        text ("可用属性  "+"、".join(rm_core.ATTRIBUTE_LABELS[a] for a in allowed)) style "rm_sel_copy"
                        text rm_check_formula(preview,required_stat) style "attribute_check_body"
                        if preview['total_range']:
                            text ("最终值范围 {:g}–{:g} · 失败率 {}".format(*preview['total_range'],rm_dice_view.probability_text(1-preview['success_probability']))) style "attribute_check_body"
                        text ("心境：{} · 骰面倍率 ×{:g}".format(rm_core.mood_label(rm_core.mood_state(character)),preview['dice_multiplier'])) style "attribute_check_body"
                        text ("奖励来源 {} / 惩罚来源 {} · 抵消后逐次重投；奖励可选目标，惩罚随机。".format(preview['advantage'],preview['disadvantage'])) style "attribute_check_hint_text"
                        for factor in rm_dice_view.check_factor_details(character,spec,len(actual_ids)):
                            text factor style "attribute_check_hint_text"
                        if preview['dice']:
                            for index, selected_die in enumerate(preview['dice']):
                                frame:
                                    background "#e6dfd0" padding (24,18) xfill True
                                    vbox:
                                        spacing 6
                                        text (rm_check_die_label(selected_die)+" · "+rm_core.enchantment_label(selected_die.enchantment)) style "attribute_check_body"
                                        text ("骰面："+format_die_faces(selected_die.faces)) style "attribute_check_hint_text" xsize 1240
                                        text ({'normal':'投一次，采用该点数','bonus':'投两次，取较高点数','penalty':'投两次，取较低点数'}[preview['modes'][index]]) style "attribute_check_hint_text"
                        else:
                            text "先选骰子，再查看本次骰面的投掷规则。" style "attribute_check_hint_text"
                        text "重复的面值会分别计入概率；更换骰组后，概率与精力同步更新。" style "attribute_check_hint_text"
                textbutton "返回选骰":
                    id "check_details_close"
                    style "attribute_check_button"
                    xalign 1.0
                    action SetScreenVariable("details_open", False)
    if rm_ui_test_skin_active:
        use rm_ui_test_close_button()

screen attribute_check_choose_bonus_dice(dice_ids, count, plan=None):
    modal True
    zorder 230
    default chosen = []
    use rm_allow_game_menu
    if plan:
        use rm_check_launch_pad(plan, dice_ids)
    use modal_dim_background
    fixed:
        align (.5,.5) xysize (1050,580)
        add Solid(RM_SEL_PAPER)
        add Solid("#242529") ysize 84
        text "选择奖励骰重投目标" style "rm_sel_label" size 36 xpos 38 ycenter 39
        text ("%d / %d"%(len(chosen),count)) style "rm_sel_number" size 42 color RM_SEL_YELLOW xanchor 1.0 xpos 1006 ycenter 40
        text "每颗奖励骰可重投一次，取较高点数。可以重复选择同一颗骰子。" style "rm_sel_copy" size 25 xpos 38 ycenter 132
        for i, die_id in enumerate(dice_ids):
            $ die = rm_ensure_player().find_die(die_id)
            $ selected = chosen.count(die_id)
            button:
                style "rm_sel_control"
                pos (39,185+i*83) xysize (972,73)
                background Solid(RM_SEL_YELLOW if selected else "#eae2cd")
                hover_background Solid(RM_SEL_CYAN)
                action SetScreenVariable("chosen",chosen+[die_id])
                sensitive len(chosen)<count
                fixed:
                    add rm_card_die_art(die.faces, size=91) xcenter 56 ycenter 36
                    text rm_check_die_label(die) style "rm_sel_copy" size 27 xpos 119 ycenter 35
                    text ("重投 %d 次"%selected if selected else "选择") style "rm_sel_label" color RM_SEL_INK size 26 xanchor 1.0 xpos 942 ycenter 35
        if chosen:
            textbutton "撤销上一次" style "rm_sel_control" text_style "rm_sel_copy" text_size 26 xpos 52 ycenter 494 action SetScreenVariable("chosen",chosen[:-1])
        if len(chosen)==count:
            use rm_sel_cta("开始投骰",[With(Dissolve(.18)), Return(chosen)],544,457)

transform rm_check_release_cards:
    pause .07
    easeout .38 alpha 0.0

screen rm_check_launch_pad(plan, dice_ids, models=True):
    fixed:
        pos (400,267)
        xysize (1760,907)
        add rm_sel_image("desk-"+plan["area"]) pos (15,83) xysize (1166,365) fit "cover"
        add Solid("#27292e84") pos (15,83) xysize (1166,365)
        add Solid("#858687") pos (338,111) xysize (3,314)
        use rm_check_plan_cards(plan,"")
        for i, occupied in enumerate(plan["slots"]):
            if not occupied:
                fixed:
                    pos (rm_check_slot_x(i),111)
                    use rm_check_placeholder(i,False,False)
        for key_id in dice_ids:
            fixed:
                pos (rm_check_slot_x(plan["slots"].index(key_id)),111)
                use rm_check_card(rm_ensure_player().find_die(key_id),"已选",show_model=models)

screen rm_check_backdrop(result, table):
    $ plan = result.get("_check_plan")
    if plan:
        add rm_sel_image("desk-"+plan["area"]) xysize (2560,1440) fit "cover"
        add Solid("#f3eee3db")
        if table.card_slots and _preferences.transitions and not table.showing_result and table.camera_elapsed<.55:
            fixed:
                at rm_check_release_cards
                use rm_check_launch_pad(plan,[r["die_id"] for r in table.rows],False)
    else:
        add Solid("#f3eee3ee")

init python:
    def rm_table_for_roll(result):
        table = RMRealtimeDice(rm_check_rows(result))
        plan = result.get("_check_plan")
        if plan and not result.get("_check_retry"):
            slots = plan["slots"]
            table.card_slots = tuple(slots.index(r["die_id"]) for r in table.rows)
        table.ink_seed = result.get('_roll_ink_seed',table.world['seed'])
        if not renpy.predicting():
            result['_roll_ink_seed'] = table.ink_seed
        return table

    def rm_remember_roll_pose(result, table):
        # Presentation only: serializable poses, never live GLTF objects or new rolls.
        result['_roll_poses'] = [(tuple(b['p']),tuple(b['q'])) for b in table.world['bodies']]
        result['_roll_ink_time'] = table.ink_time

    def rm_result_table(result):
        table = rm_table_for_roll(result)
        for index,body in enumerate(table.world['bodies']):
            poses = result.get('_roll_poses', ())
            if index < len(poses):
                position,pose = poses[index]
                body['p'],body['q'] = list(position),tuple(pose)
            else:
                body['q'] = body['target']
                body['p'][2] = rm_dice_motion.floor_height(body)
            body['settled'] = True
        table.world['phase'] = 'settled'
        table.camera_elapsed = .8
        table.showing_result = True
        table.ink_time = max(RM_ROLL_INK_DURATION,result.get('_roll_ink_time',0.0))
        return table

transform rm_check_table_exit(duration):
    ease duration alpha 0.0

transform rm_check_result_enter(delay):
    alpha 0.0
    yoffset 14
    pause delay
    easein .18 alpha 1.0 yoffset 0

screen attribute_check_roll_animation(result):
    modal True
    zorder 231
    default roll_table = rm_table_for_roll(result)
    default controls_ready = not _preferences.transitions
    use rm_allow_game_menu
    use rm_check_backdrop(result,roll_table)
    $ rows = roll_table.rows
    $ phase = roll_table.world['phase']
    $ roll_finished = phase == "settled"
    if not controls_ready and rows:
        timer max(.01,RM_ROLL_INK_DURATION-roll_table.ink_time) action SetScreenVariable("controls_ready",True)
    if phase == "ready" and rows:
        key "K_SPACE" action Function(roll_table.launch)
    if roll_finished or not rows:
        timer ((.55 if _preferences.transitions else .1) if rows else .01) action [Function(rm_remember_roll_pose,result,roll_table),Return()]
    if rows:
        use rm_check_roll_scene(roll_table,controls_ready)
        use rm_check_heading(result, phase, _preferences.transitions)
    else:
        add roll_table.ink_surface()

screen rm_check_heading(result, phase, entering):
    vbox:
        xalign .5 ypos (194 if result.get("_check_plan") else 232) spacing 2
        if entering:
            at rm_check_roll_labels_enter(RM_ROLL_INK_DURATION-.24)
        if result.get("_check_plan"):
            $ plan = result["_check_plan"]
            text (rm_check_plan_place(plan)+"   /   "+rm_check_plan_title(plan,"")) style "rm_sel_copy" color "#e4d2ae" size 24 xalign .5
        text ({"ready":"掷出骰子","rolling":"检定中","settled":"检定结果"}[phase]) style "rm_check_ink_title" xalign .5
        if result.get('available',False):
            text ("目标 {:g}".format(result['success_threshold'])) style "attribute_check_section_title" color "#e6d2a6" outlines [(2,"#202225",0,0)] xalign .5

screen rm_check_roll_scene(roll_table,controls_ready):
    $ phase = roll_table.world['phase']
    $ roll_finished = phase == "settled"
    add roll_table id "check_roll_table"
    fixed:
        align (.5,.5) xysize (1936,1100)
        hbox:
            xalign .5 ypos 860 spacing 36
            if _preferences.transitions and not roll_table.showing_result:
                at rm_check_roll_labels_enter(RM_ROLL_INK_DURATION-.34)
            for index,row in enumerate(roll_table.rows):
                vbox:
                    id ("check_roll_die_"+str(index))
                    xsize 430 spacing 5
                    text (row['label']+(("  ·  "+str(row['value'])) if roll_finished else "")) style "attribute_check_section_title" color "#fff7e6" xalign .5
                    if roll_finished and row['attempts']:
                        text ("投出 "+row['attempts']) style "attribute_check_hint_text" color "#c9c5ba" xalign .5 size 26
        if phase == 'ready' and controls_ready:
            hbox:
                xalign .5 ypos 954 spacing 44
                if _preferences.transitions:
                    at rm_check_roll_controls_enter
                text "在墨迹中拖拽后松手，或按空格掷出。" style "attribute_check_hint_text" color "#c9c5ba" yalign .5
                textbutton "掷出骰子":
                    id "check_roll_action"
                    style "attribute_check_button"
                    background None hover_background "#fff7e61c"
                    text_color "#e6d2a6" text_hover_color "#fff7e6"
                    action Function(roll_table.launch)

transform rm_check_roll_labels_enter(delay):
    alpha 0.0
    pause delay
    easein .20 alpha 1.0

transform rm_check_roll_controls_enter:
    alpha .02
    easein .20 alpha 1.0

screen attribute_check_result(result):
    modal True
    zorder 232
    default result_table = rm_result_table(result)
    default result_ready = False
    default details_open = False
    use rm_allow_game_menu
    $ completed = result.get('available',False)
    $ from_roll = bool(_preferences.transitions and result.get('_roll_poses'))
    $ reveal = .16 if from_roll else 0.0
    timer (reveal + .30) action SetScreenVariable("result_ready",True)
    use rm_check_backdrop(result,result_table)
    # Keep one moving ink layer underneath both the fading dice and the score.
    add result_table.ink_surface()
    use rm_check_heading(result, "settled", False)
    if from_roll and not result_ready:
        fixed:
            at rm_check_table_exit(reveal)
            use rm_check_roll_scene(result_table,False)
    button:
        id "check_continue"
        xfill True yfill True
        background None hover_background None
        sensitive result_ready and not details_open
        action Return()
        keyboard_focus False
    if result_ready and not details_open:
        key "K_RETURN" action Return()
        key "K_SPACE" action Return()
    if completed:
        text ("{:g}".format(result['total'])) style "attribute_check_result_number" xalign .5 ypos 466 id "check_total":
            if _preferences.transitions:
                at rm_check_result_enter(reveal)
    fixed:
        if _preferences.transitions:
            at rm_check_result_enter(reveal + .07)
        if completed:
            text attribute_check_rank_label(result['rank']) style "attribute_check_result_rank" xalign .5 ypos 768 id "check_rank"
        else:
            text "无法执行" style "attribute_check_result_rank" xalign .5 ypos 600 id "check_rank"
            text rm_check_reason(result.get('reason')) style "attribute_check_result_caption" xalign .5 ypos 720 id "check_result_reason"
    fixed:
        if _preferences.transitions:
            at rm_check_result_enter(reveal + .10)
        text "点击空白处继续" style "attribute_check_hint_text" color "#c9c5ba" xalign .5 ypos 1140
        if completed:
            textbutton "结算明细":
                id "check_result_details"
                xalign .5 ypos 1010
                background None hover_background "#fff7e61c"
                padding (30,12)
                text_style "attribute_check_body"
                text_color "#e6d2a6" text_hover_color "#fff7e6"
                sensitive result_ready
                action SetScreenVariable("details_open",True)
    if details_open:
        add Solid("#00000080")
        use rm_check_result_details(result)

screen rm_check_result_details(result):
    $ core = result.get('_result')
    $ rows = rm_check_rows(result)
    $ completed = result.get('available', False)
    button:
        style "attribute_check_panel"
        action NullAction()
        fixed:
            text "检定结果" style "attribute_check_title"
            add Solid("#b4aa96") ypos 88 xysize (1936,2)
            vbox:
                xpos 0 ypos 138 spacing 28 xsize 1080
                text (attribute_check_rank_label(result['rank']) if completed else "无法执行") style "attribute_check_total" id "check_details_rank"
                if rows:
                    text ("最终值 {:g}  /  目标 {:g}".format(result['total'], result['success_threshold'])) style "attribute_check_title"
                    text "各骰落点" style "attribute_check_section_title"
                    for index, row in enumerate(rows):
                        frame:
                            id ("check_result_die_"+str(index))
                            background "#e6dfd0" padding (24,16) xsize 1080
                            fixed:
                                ysize 56
                                text row['label'] style "attribute_check_body" xsize 360
                                text str(row['value']) style "attribute_check_section_title" xpos 390
                                if row['attempts']:
                                    text ("投出 "+row['attempts']) style "attribute_check_muted_text" xpos 580
                else:
                    text rm_check_reason(result.get('reason')) style "attribute_check_body"
            add Solid("#b4aa96") xpos 1192 ypos 138 xysize (1,740)
            vbox:
                xpos 1232 ypos 146 spacing 28 xsize 704
                text "结算明细" style "attribute_check_section_title"
                if rows:
                    text ("属性贡献  {:g}".format(result['stat_half'])) style "attribute_check_body"
                    text ("骰组点数  {:g}".format(core.dice_total if core else result.get('dice_total', sum(result['rolls'])))) style "attribute_check_body"
                    if core:
                        text ("骰组倍率  ×{:g}".format(core.dice_multiplier)) style "attribute_check_body"
                    text ("额外修正  {:+g}".format(result['mood_modifier'])) style "attribute_check_body"
                    if core:
                        text ("总值倍率  ×{:g}".format(getattr(core, 'final_multiplier', 1.0))) style "attribute_check_body"
                if core:
                    text ("精力成本  {}".format(core.energy_cost if core.available else 0)) style "attribute_check_section_title"
                text "继续后回到当前行动，查看后续结果。" style "attribute_check_muted_text"
            add Solid("#b4aa96") ypos 958 xysize (1936,2)
            textbutton "返回结果":
                id "check_result_details_close"
                style "attribute_check_button"
                xpos 1516 ypos 984 xsize 420
                action SetScreenVariable("details_open",False)

style attribute_check_panel is frame:
    align (.5,.5)
    xysize (2048,1152)
    background "#f3eee3"
    padding (56,48)
style attribute_check_title is gui_text:
    font rememorial_ui_font
    size 52
    color "#292923"
    bold False
    outlines []
style rm_check_ink_title is attribute_check_title:
    size 72
    color "#fff7e6"
    outlines [(3,"#202225",0,0)]
style attribute_check_total is attribute_check_title:
    size 92
style attribute_check_section_title is attribute_check_title:
    size 38
style attribute_check_body is attribute_check_title:
    size 32
    line_spacing 6
style attribute_check_muted_text is attribute_check_body:
    color "#625b50"
style attribute_check_hint_text is attribute_check_muted_text:
    size 28
style attribute_check_faces_text is attribute_check_body:
    size 26
style attribute_check_notice is attribute_check_body:
    color "#8b4436"
style attribute_check_button is button:
    background "#393c32"
    hover_background "#6c6048"
    insensitive_background "#d9d2c4"
    padding (28,18)
    keyboard_focus True
style attribute_check_button_text is attribute_check_body:
    color "#f3eee3"
    hover_color "#ffffff"
    insensitive_color "#81796c"
    align (.5,.5)
style attribute_check_tab_button is attribute_check_button:
    xsize 155
    padding (0,14)
    background "#e6dfd0"
    hover_background "#d4c7af"
    selected_background "#393c32"
style attribute_check_tab_button_text is attribute_check_body:
    size 28
    color "#292923"
    selected_color "#f3eee3"
    align (.5,.5)
style attribute_check_choice is button:
    background "#e6dfd0"
    hover_background "#ddd0b7"
    selected_background "#c9bb9e"
    selected_hover_background "#bfae89"
    insensitive_background "#eee9df"
    padding (24,18)
    keyboard_focus True
style attribute_check_die_frame is frame:
    background "#e6dfd0"
    padding (36,48)
    xysize (480,340)
style attribute_check_confirm_dim is button:
    xfill True
    yfill True
    background "#292923aa"
    hover_background "#292923aa"
    padding (0,0)
style attribute_check_confirm_modal is frame:
    align (.5,.5)
    xsize 1200
    background "#f3eee3"
    padding (56,48)

style attribute_check_result_caption is attribute_check_body:
    size 30
    color "#bfc1b9"
    text_align .5
style attribute_check_result_number is attribute_check_title:
    size 224
    color "#fff7e6"
    text_align .5
style attribute_check_result_rank is attribute_check_title:
    size 64
    color "#e6d2a6"
    text_align .5
