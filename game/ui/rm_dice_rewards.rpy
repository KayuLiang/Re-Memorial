# Native port of docs/ui-refactor-web. The screens return choices; the flow settles them.
define RM_REWARD_ART = "gui/dice_reward/"
define RM_REWARD_INK = RM_CARD_INK
define RM_REWARD_SEMIBOLD = "fonts/source-han-serif/SourceHanSerifSC-SemiBold.otf"
define RM_REWARD_REGULAR = "fonts/source-han-serif/SourceHanSerifSC-Regular.otf"

init -8 python:
    def rm_reward_card_name(card):
        short = {
            "replace_random_face_random_die": "随机替换面值",
            "replace_random_face_chosen_die": "指定骰随机换面",
            "replace_chosen_face_chosen_die": "指定骰指定换面",
            "increase_random_face_random_die": "随机提升面值",
            "increase_random_face_chosen_die": "指定骰随机增值",
        }
        return rm_test_card_label(card) if card.get("fogged") else short.get(card["type"], rm_test_card_label(card))

    def rm_reward_card_copy(card):
        if not card.get("fogged") and card["type"] == "increase_chosen_face":
            return "选择一个指定骰子的指定骰面，使其数值永久+%d。" % card.get("increase_amount", 1)
        elif not card.get("fogged") and card["type"] == "add_light_enchant":
            return "随机为一颗可用骰子添加轻盈，使用时精力消耗减少1。"
        return rm_test_card_description(card).replace("选定", "指定")

    def rm_reward_card_short(card):
        if card.get("fogged"):
            return "确认后揭示效果。"
        amount = int(card.get("increase_amount", card.get("decrease_amount", 1)))
        if card.get("type")=="add_new_die" and card.get("die_sides") and card.get("face_total"):
            return "获得一颗D%d，骰面总和为%d。" % (card["die_sides"],card["face_total"])
        replacement = "替换为%d。" % card["new_face_value"] if "new_face_value" in card else "替换面值。"
        summaries = {
            "add_new_die": "获得一颗新的属性骰。",
            "upgrade_random_die_type": "随机骰子提升一个骰型。",
            "upgrade_chosen_die_type": "指定骰子提升一个骰型。",
            "replace_random_face_random_die": "随机骰子的随机骰面"+replacement,
            "replace_random_face_chosen_die": "指定骰子的随机骰面"+replacement,
            "replace_chosen_face_chosen_die": "指定骰子的指定骰面"+replacement,
            "increase_random_face_random_die": "随机骰子的随机骰面永久+%d。" % amount,
            "increase_random_face_chosen_die": "指定骰子的随机骰面永久+%d。" % amount,
            "increase_chosen_face": "指定骰子的指定骰面永久+%d。" % amount,
            "add_light_enchant": "随机骰子获得轻盈。",
            "add_swift_enchant": "随机骰子获得奖励骰状态。",
            "clear_negative_enchant": "清除指定骰子的负面附魔。",
            "convert_negative_enchant": "指定骰子的负面附魔转为正面。",
            "seal_die": "封印一颗骰子。",
            "shackle_die": "为一颗骰子添加枷锁。",
            "add_heavy_enchant": "为一颗骰子添加沉重。",
            "add_sluggish_enchant": "为一颗骰子添加迟滞。",
            "downgrade_die_type": "随机骰子降低一个骰型。",
            "decrease_random_face": "随机骰子的随机骰面-%d。" % amount,
            "decrease_random_face_chosen_die": "指定骰子的随机骰面-%d。" % amount,
            "decrease_chosen_face": "指定骰子的指定骰面-%d。" % amount,
        }
        return summaries.get(card.get("type"), rm_reward_card_copy(card))

    def rm_reward_attribute_code(attribute):
        """The card watermark is the actual affected attribute, never an effect verb."""
        return str(attribute or "").upper()

    def rm_reward_card_data(card, attribute, penalty=False):
        copy = rm_reward_card_copy(card)
        return dict(
            kind="penalty" if penalty else "reward",
            title=rm_reward_card_name(card),
            code=rm_reward_attribute_code(attribute),
            body=copy,
            short=rm_reward_card_short(card),
        )

    def rm_reward_skip_focus():
        screen = "rm_test_pending_card_choice"
        cancel = renpy.get_displayable(screen, "reward_skip_cancel")
        renpy.set_focus(screen, "reward_skip_accept" if renpy.display.focus.get_focused() is cancel else "reward_skip_cancel")

    def rm_reward_skip(request):
        pending = rm_ensure_player().growth_reward_pending
        attr = request["attr"]
        if request["mode"] == "growth" and request["remaining"] > 0 and pending[attr] > 0:
            pending[attr] -= 1
            request["remaining"] = 0

    def rm_reward_receipt(before, after, fallback):
        changes = []
        changed = None
        for die in after:
            old = before.get(die["id"])
            prefix = "%s D%d · %02d：" % (die["label"], die["sides"], die["serial"])
            if old is None:
                changes.append(prefix+"获得新骰子")
            else:
                if old["sides"] != die["sides"]:
                    changes.append(prefix+"D%d → D%d" % (old["sides"], die["sides"]))
                for i, (a,b) in enumerate(zip(old["faces"], die["faces"])):
                    if a != b:
                        changes.append(prefix+"第%d面：%s → %s" % (i+1, a, b))
                if old["enchantment_label"] != die["enchantment_label"]:
                    changes.append(prefix+old["enchantment_label"]+" → "+die["enchantment_label"])
                if old["faces"] == die["faces"] and old["enchantment_label"] == die["enchantment_label"]:
                    continue
            changed = changed or die
        return (changed, "\n".join(changes) or fallback)

transform rm_reward_option_motion(enabled):
    on idle:
        easeout .14 zoom 1.0
    on hover:
        easeout .14 zoom (1.03 if enabled else 1.0)
    on activate:
        zoom (.99 if enabled else 1.0)

screen rm_reward_paper():
    add Transform("gui/case/prototype/paper.png", xysize=(2560,1440))
    add Frame(RM_REWARD_ART+"page-edge.png", 24,24) xysize (2560,1440)

screen rm_reward_card_art(card, attribute=None, penalty=False, detail=False):
    use rm_card(rm_reward_card_data(card, attribute, penalty), detail=detail)

screen rm_reward_button(caption, button_id, callback, x=1280, y=1328, width=584, enabled=True):
    button:
        id button_id
        style "rm_dice_button"
        pos (x,y) anchor (.5,.5) xysize (width,96)
        background Frame(rm_sel_image("pill-yellow" if enabled else "pill-cream"),44,44)
        hover_background Frame(rm_sel_image("pill-cream"),44,44)
        sensitive enabled
        action callback
        text caption align (.5,.5) size 40 color (RM_CARD_INK if enabled else RM_CARD_EDGE) font RM_CARD_HEAVY

screen rm_reward_skip_option(caption, button_id, x, callback):
    button:
        id button_id
        style "rm_dice_button"
        pos (x,820) anchor (.5,.5) xysize (240,88)
        background None
        hover_background AlphaMask(Solid("#945548", xysize=(240,88)), Transform(RM_REWARD_ART+"button-fill.png", xysize=(240,88)))
        at rm_reward_option_motion(bool(_preferences.transitions))
        action callback
        add AlphaMask(Solid(RM_CARD_INK, xysize=(240,88)), Transform(RM_REWARD_ART+"button-outline.png", xysize=(240,88)))
        text caption:
            align (.5,.5) size 40 font RM_REWARD_SEMIBOLD
            color RM_REWARD_INK hover_color "#fff5df"

# Selection is by physical slot. Hovering only changes the adjacent detail.
screen rm_reward_choice_paper(cards, order=(), required=1, interactive=False, blocked=False, attribute=None, penalty=None):
    use rm_reward_paper()
    default preview_card = None
    $ is_penalty = penalty is not None
    $ row_width = len(cards)*248-40
    $ left = (2560-row_width-560)//2
    if is_penalty:
        text rm_test_pending_card_title(penalty) xalign .5 ypos 75 size 72 color RM_CARD_INK font RM_REWARD_SEMIBOLD
        text ("尚需选择 %d 项，依次结算" % penalty.get("remaining",1)) xalign .5 ypos 195 size 32 color RM_CARD_INK font RM_REWARD_REGULAR
    else:
        text ("成长奖励 · 选择两张" if required==2 else "成长奖励 · 选择卡牌"):
            xalign .5 ypos 75 size 72 color RM_CARD_INK font RM_REWARD_SEMIBOLD
    add Frame(RM_CARD_ROOT+"tag.png",8,8) pos (left-75,360) xysize (row_width+710,728)
    for index, card in enumerate(cards):
        $ selected = index in order
        fixed:
            pos (left+index*248,568) xysize RM_CARD_HAND
            if interactive:
                button:
                    id ("growth_card_"+str(index))
                    style "rm_dice_button"
                    xysize RM_CARD_HAND
                    alt rm_reward_card_name(card)
                    background None hover_background None
                    hover_foreground Frame(RM_CARD_ROOT+"focus.png",20,20)
                    sensitive not blocked and (selected or required==1 or len(order)<required)
                    hovered SetLocalVariable("preview_card", index)
                    unhovered SetLocalVariable("preview_card", None)
                    if required==1:
                        action SetScreenVariable("selected_card", None if selected and not is_penalty else index)
                    else:
                        action SetScreenVariable("selected_slots", tuple(i for i in order if i!=index) if selected else order+(index,))
                    use rm_reward_card_art(card, attribute, penalty=is_penalty)
            else:
                use rm_reward_card_art(card, attribute, penalty=is_penalty)
            if selected:
                add Frame(RM_CARD_ROOT+"focus.png",20,20) pos (-4,-4) xysize (216,320)
                if required==2:
                    add rm_card_stamp(str(order.index(index)+1),58,60,RM_CARD_INK) xcenter 104 ycenter  (-47)
    $ detail_index = preview_card if preview_card is not None else (order[-1] if order else 0)
    if cards and interactive:
        fixed:
            pos (left+row_width+144,412) xysize RM_CARD_DETAIL
            use rm_reward_card_art(cards[detail_index], attribute, penalty=is_penalty, detail=True)
        if required==2:
            text ("已选 %d / 2" % len(order)) xcenter (left+row_width//2) ycenter 987 size 36 color RM_CARD_INK font RM_CARD_BODY
        elif is_penalty:
            text ("已选  "+rm_test_card_label(cards[order[0]]) if order else "选择后确认"):
                xcenter (left+row_width//2) ycenter 987 size 30 color RM_CARD_INK font RM_CARD_BODY

screen rm_test_pending_card_choice(request, initial=(), batch_started=False):
    modal True
    zorder 215
    style_prefix "rm_dice"
    default selected_card = (initial[0] if initial else None)
    default selected_slots = initial
    default skipping = False
    default restore_skip = False
    $ cards = request.get("cards", [])
    if request["mode"] != "growth":
        use rm_penalty_card_choice(request, selected_card)
    else:
        $ required = 2 if len(cards)==5 and not batch_started else 1
        $ order = selected_slots if required==2 else (() if selected_card is None else (selected_card,))
        $ ready = len(order)==required
        $ chosen = (tuple(cards[i] for i in order) if required==2 else cards[order[0]]) if ready else None
        use rm_reward_choice_paper(cards, order, required, interactive=True, blocked=skipping, attribute=request.get("attr"))
        if skipping:
            add Frame(rm_sel_image("pill-yellow" if ready else "pill-cream"),44,44) pos (988,1280) xysize (584,96)
            text "确认" xalign .5 ycenter 1328 size 40 font RM_CARD_HEAVY color (RM_CARD_INK if ready else RM_CARD_EDGE)
            text "跳过 ›" xpos 2338 ypos 1301 size 40 color RM_REWARD_INK font RM_REWARD_SEMIBOLD
            add Solid("#251d177a")
            add Transform("gui/case/prototype/paper.png", xysize=(1120,424)) pos (720,508)
            add Frame(RM_REWARD_ART+"page-edge.png", 24,24) pos (720,508) xysize (1120,424)
            text "跳过本次奖励？" pos (784,572) size 50 font RM_REWARD_SEMIBOLD color RM_REWARD_INK
            text "本次奖励不会生效，确认后将跳过这一份奖励。" pos (784,665) size 40 font RM_REWARD_REGULAR color RM_REWARD_INK
            $ cancel = [SetScreenVariable("skipping", False), SetScreenVariable("restore_skip", True)]
            use rm_reward_skip_option("取消", "reward_skip_cancel", 1148, cancel)
            use rm_reward_skip_option("跳过", "reward_skip_accept", 1412, Return("__rm_reward_skip__"))
            key "game_menu" action cancel
            key "K_TAB" action Function(rm_reward_skip_focus)
            key "shift_K_TAB" action Function(rm_reward_skip_focus)
            timer .01 action Function(renpy.set_focus, "rm_test_pending_card_choice", "reward_skip_cancel")
        else:
            use rm_allow_game_menu
            use rm_reward_button("确认", "growth_confirm", Return(chosen), enabled=ready)
            if not batch_started:
                button:
                    id "growth_skip"
                    pos (2338,1280) ysize 96
                    action SetScreenVariable("skipping", True)
                    text "跳过 ›" size 40 font RM_REWARD_SEMIBOLD color RM_REWARD_INK
            if restore_skip:
                timer .01 action [SetScreenVariable("restore_skip", False), Function(renpy.set_focus, "rm_test_pending_card_choice", "growth_skip")]
            if order:
                textbutton "取消选择" id "growth_clear" pos (100,1300) action [SetScreenVariable("selected_card", None), SetScreenVariable("selected_slots", ())]



screen rm_penalty_card_choice(request, selected_card):
    style_prefix "rm_dice"
    use rm_allow_game_menu
    $ cards = request.get("cards", [])
    $ order = () if selected_card is None else (selected_card,)
    use rm_reward_choice_paper(cards,order,interactive=True,attribute=request.get("attr"),penalty=request)
    if selected_card is not None:
        key "game_menu" action SetScreenVariable("selected_card", None)
        textbutton "取消选择" id "growth_clear" xpos 345 ypos 1216 action SetScreenVariable("selected_card",None)
    button:
        id "growth_confirm"
        xalign .5 ypos 1184 xysize (540,96)
        background Frame(rm_sel_image("pill-yellow"),44,44)
        hover_background Frame(rm_sel_image("pill-cream"),44,44)
        insensitive_background Frame(RM_CARD_ROOT+"tag.png",8,8)
        sensitive selected_card is not None
        action Return(cards[selected_card] if selected_card is not None else None)
        text ("打开骰组" if selected_card is not None and rm_test_card_needs_die_choice(cards[selected_card]) else "确认并应用"):
            align (.5,.5) size 38 color RM_CARD_INK font RM_REWARD_SEMIBOLD
    if rm_ui_test_skin_active:
        use rm_ui_test_close_button()

screen rm_reward_sidebar(request, card, die=None, face_index=None, face_mode=False):
    style_prefix "rm_dice"
    add Solid("#667586") xpos 1682 ypos 110 xysize (878,1330)
    text ("选择骰面" if face_mode else "选择骰子") pos (1756,174) size 76 color RM_DICE_PAPER
    text rm_test_card_label(card or {}) pos (1760,292) xsize 680 size 44 color "#dac799"
    add Solid("#667069") pos (1756,380) xysize (692,2)
    text rm_test_card_description(card or {}) pos (1756,424) xsize 692 size 35 color RM_DICE_PAPER line_spacing 10
    add Solid("#667069") pos (1756,652) xysize (692,2)
    if die:
        text ("%s D%d · %02d" % (die['label'],die['sides'],die['serial'])) pos (1756,690) size 42 color RM_DICE_PAPER
        text ("附魔："+die['enchantment_label']) pos (1756,760) size 30 color "#bfc3b8"
        text "变化预览" pos (1756,866) size 31 color "#dac799"
        if not face_mode or face_index is not None:
            text rm_dice_view.growth_comparison(rm_ensure_player().find_die(die['id']),card or {},face_index):
                id "growth_comparison"
                pos (1756,923) xsize 692 size 40 color RM_DICE_PAPER line_spacing 10
        else:
            text "点击展开的骰面，查看变化。\n淡色骰面不符合本次条件。" pos (1756,923) xsize 692 size 35 color "#bfc3b8"
    else:
        text "从骰组选择一颗骰子。\n这里只陈列符合条件的目标。" pos (1756,724) xsize 692 size 37 color "#bfc3b8" line_spacing 14
    text "确认前不会应用本次效果。" pos (1756,1162) size 29 color "#bfc3b8"
    button:
        id "growth_confirm"
        pos (1756,1230) xysize (692,110)
        background RM_DICE_PAPER hover_background "#ded3b3" insensitive_background "#626a65"
        sensitive die is not None and (not face_mode or face_index is not None)
        action Return(face_index if face_mode else die['id'] if die else None)
        text ("展开并选择骰面" if not face_mode and card and rm_test_card_needs_face_choice(card) else "确认并应用") align (.5,.5) size 46

screen rm_test_pending_die_choice(request, card=None, allow_back=False, reward_context=None):
    modal True
    zorder 216
    style_prefix "rm_dice"
    default selected_die = None
    default dice_page = 0
    use rm_allow_game_menu
    add Solid(RM_DICE_PAPER)
    $ candidate_ids = {d['id'] for d in rm_test_pending_dice_choices(request,card)}
    $ pool = [d for d in rm_dice_view.rows(rm_ensure_player()) if d['id'] in candidate_ids]
    $ page_count = max(1,(len(pool)+5)//6)
    $ page = min(dice_page,page_count-1)
    $ selected = next((d for d in pool if d['id']==selected_die),None)
    if reward_context is not None:
        use rm_reward_dice_stage(request, card, reward_context, pool, selected, page, page_count, allow_back)
    else:
        text "骰组" pos (68,0) size 96
        text ("/  "+rm_core.ATTRIBUTE_LABELS[request['attr']]) pos (326,36) size 54
        if allow_back:
            textbutton "返回选项" id "growth_back" pos (1330,38) action Return("__rm_reward_back__")
        if selected_die is not None:
            key "game_menu" action SetScreenVariable("selected_die",None)
        elif allow_back:
            key "game_menu" action Return("__rm_reward_back__")
        add Solid(RM_CARD_RULE) pos (24,124) xysize (1626,2)
        text ("可选骰子  /  %d 枚" % len(pool)) pos (76,171) size 35
        for index, die in enumerate(pool[page*6:page*6+6]):
            button:
                id ("growth_die_"+die['id'])
                alt ("%s D%d 第%d枚" % (die['label'],die['sides'],die['serial']))
                xpos (245+index%3*480) ypos (302+index//3*420) xysize RM_CARD_HAND
                background None hover_background None
                foreground (Frame(RM_CARD_ROOT+"focus.png",20,20) if die['id']==selected_die else None)
                hover_foreground Frame(RM_CARD_ROOT+"focus.png",20,20)
                action SetScreenVariable("selected_die",die['id'])
                use rm_dice_card(die, interactive=False)
        text ("%d / %d" % (page+1,page_count)) xpos 800 xanchor .5 ypos 1340 size 37
        textbutton "‹" id "dice_page_prev" pos (670,1322) xysize (72,80) sensitive page>0 action SetScreenVariable("dice_page",page-1)
        textbutton "›" id "dice_page_next" pos (875,1322) xysize (72,80) sensitive page+1<page_count action SetScreenVariable("dice_page",page+1)
        if selected:
            textbutton "取消选择" id "growth_clear" pos (1190,1346) action SetScreenVariable("selected_die",None)
        use rm_reward_sidebar(request,card,selected)
        if rm_ui_test_skin_active:
            use rm_ui_test_close_button()

screen rm_test_pending_face_choice(die_id, card=None, allow_back=False, reward_context=None):
    modal True
    zorder 217
    style_prefix "rm_dice"
    default selected_face = None
    default dice_rotation = None
    default dice_offset = 0
    default dice_opened = time.monotonic()
    default dice_scroll = (0.0,0.0,time.monotonic())
    use rm_allow_game_menu
    $ die = next(d for d in rm_dice_view.rows(rm_ensure_player()) if d['id']==die_id)
    $ allowed_faces = [f['index'] for f in rm_test_pending_face_choices(die_id,card=card)]
    if reward_context is not None:
        use rm_reward_face_stage(card, reward_context, die, selected_face, allowed_faces, dice_offset, allow_back)
    else:
        add Solid(RM_DICE_PAPER)
        text "骰组" pos (68,0) size 96
        text ("/  "+die['label']) pos (326,36) size 54
        add Solid(RM_CARD_RULE) pos (24,124) xysize (1626,2)
        if allow_back:
            textbutton "返回选骰" id "growth_back" pos (1330,38) action Return("__rm_reward_back__")
        if selected_face is not None:
            key "game_menu" action SetScreenVariable("selected_face",None)
        elif allow_back:
            key "game_menu" action Return("__rm_reward_back__")
        use rm_dice_expanded(die,selected_face,dice_offset,dice_opened,(195,398),dice_scroll,picker=True,allowed_faces=allowed_faces,rotation=dice_rotation)
        if selected_face is not None:
            textbutton "取消选择" id "growth_clear" pos (1190,1346) action SetScreenVariable("selected_face",None)
        use rm_reward_sidebar(None,card,die,selected_face,True)
        if rm_ui_test_skin_active:
            use rm_ui_test_close_button()

screen rm_reward_workflow(context, title, allow_back=False, back_action=None):
    use rm_reward_choice_paper(context["cards"], context["order"], context["required"], attribute=context.get("attr"))
    add Solid("#344152c9")
    add Transform(RM_REWARD_ART+"button-paper.png", xysize=(920,112)) xalign .5 ypos 64
    text title xalign .5 ypos 76 size 54 font RM_REWARD_SEMIBOLD color RM_CARD_INK
    if allow_back:
        textbutton "‹  返回":
            id "growth_back"
            pos (76,72) xysize (230,88)
            text_size 40 text_font RM_REWARD_SEMIBOLD text_color "#faf4e6"
            action back_action
        key "game_menu" action back_action
    else:
        use rm_allow_game_menu

screen rm_reward_dice_stage(request, card, context, pool, selected, page, page_count, allow_back):
    $ back = SetScreenVariable("selected_die", None) if selected else Return("__rm_reward_back__")
    use rm_reward_workflow(context, "成长奖励%s · %s" % (context["step"], "核对骰子" if selected else "选择骰子"), allow_back or selected is not None, back)
    if selected:
        fixed:
            pos (800,322) xysize RM_CARD_DETAIL
            use rm_dice_card(selected, detail=True, interactive=True)
        fixed:
            pos (1344,322) xysize RM_CARD_DETAIL
            use rm_reward_card_art(card, request.get("attr"), detail=True)
        text rm_dice_view.growth_comparison(rm_ensure_player().find_die(selected["id"]),card):
            id "growth_comparison"
            xalign .5 ycenter 1090 xsize 1080 size 36 text_align .5 font RM_CARD_BODY color "#faf4e6"
        use rm_reward_button("确认", "growth_confirm", Return(selected["id"]))
    else:
        $ visible = pool[page*6:page*6+6]
        for i, die in enumerate(visible):
            $ shift = i-(len(visible)-1)/2.0
            fixed:
                pos (int(1280+shift*214),int(748+abs(shift)*26)) anchor (.5,.5)
                xysize RM_CARD_HAND
                at Transform(rotate=shift*5)
                use rm_dice_card(die, interactive=False)
        for i, die in enumerate(visible):
            $ shift = i-(len(visible)-1)/2.0
            button:
                id ("growth_die_"+die["id"])
                style "rm_dice_button"
                pos (int(1280+shift*214),int(748+abs(shift)*26)) anchor (.5,.5)
                xysize RM_CARD_HAND
                alt ("%s D%d 第%d枚" % (die["label"],die["sides"],die["serial"]))
                background None hover_background "#61442e22"
                action SetScreenVariable("selected_die",die["id"])
        if not pool:
            text "没有符合条件的骰子" xalign .5 ypos 620 size 50 font RM_REWARD_SEMIBOLD color RM_REWARD_INK
        if page_count>1:
            textbutton "‹" id "dice_page_prev" pos (1010,1280) xysize (120,96) sensitive page>0 action SetScreenVariable("dice_page",page-1)
            text ("%d / %d" % (page+1,page_count)) xalign .5 ypos 1300 size 40 font RM_REWARD_REGULAR color RM_REWARD_INK
            textbutton "›" id "dice_page_next" pos (1430,1280) xysize (120,96) sensitive page+1<page_count action SetScreenVariable("dice_page",page+1)

screen rm_reward_face_stage(card, context, die, selected_face, allowed_faces, offset, allow_back):
    use rm_reward_workflow(context, "成长奖励%s · 选择骰面" % context["step"], allow_back, Return("__rm_reward_back__"))
    fixed:
        pos (1176,595) xysize RM_CARD_HAND
        use rm_dice_card(die, interactive=False)
    $ start = offset
    $ indices = range(start,min(start+9,die["sides"]))
    for j,i in enumerate(indices):
        $ angle = math.pi-j*math.pi/max(1,len(indices)-1)
        $ x = int(1280+704*math.cos(angle))
        $ y = int(824-448*math.sin(angle))
        button:
            id ("growth_face_"+str(i))
            style "rm_dice_button"
            pos (x,y) anchor (.5,.5) xysize (128,142)
            alt ("第%d面，面值%s" % (i+1,die["faces"][i]))
            sensitive i in allowed_faces
            background Transform(RM_REWARD_ART+"button-paper.png", xysize=(128,142), alpha=(.5 if i not in allowed_faces else 1.0), matrixcolor=TintMatrix("#d5b58a") if i==selected_face else None)
            hover_foreground Frame(RM_CARD_ROOT+"focus.png",20,20)
            action SetScreenVariable("selected_face",i)
            text str(die["faces"][i]) xalign .5 ypos 6 size 54 color RM_REWARD_INK font RM_REWARD_SEMIBOLD
            text ("第%d面" % (i+1)) xalign .5 ypos 87 size 26 color RM_REWARD_INK font RM_REWARD_REGULAR
    if die["sides"]>9:
        $ last = ((die["sides"]-1)//9)*9
        $ prev = SetScreenVariable("dice_offset",max(0,start-9))
        $ following = SetScreenVariable("dice_offset",min(last,start+9))
        textbutton "上一组" id "dice_arc_prev" text_color "#faf4e6" text_insensitive_color "#aab2bc" pos (100,1100) sensitive start>0 action prev
        text ("%d–%d / %d" % (start+1,indices[-1]+1,die["sides"])) pos (110,1190) size 36 font RM_REWARD_REGULAR color "#faf4e6"
        textbutton "下一组" id "dice_arc_next" text_color "#faf4e6" text_insensitive_color "#aab2bc" pos (2250,1100) sensitive start<last action following
        key "K_LEFT" action prev
        key "K_RIGHT" action following
        key "K_HOME" action SetScreenVariable("dice_offset",0)
        key "K_END" action SetScreenVariable("dice_offset",last)
    if selected_face is not None:
        text rm_dice_view.growth_comparison(rm_ensure_player().find_die(die["id"]),card,selected_face):
            id "growth_comparison"
            xalign .5 ypos 1208 size 36 font RM_CARD_BODY color "#faf4e6"
    use rm_reward_button("确认", "growth_confirm", Return(selected_face), enabled=selected_face is not None)

screen rm_reward_receipt_screen(context, receipt, back_review=False):
    modal True
    zorder 218
    use rm_reward_workflow(context, "成长奖励%s · 应用回执" % context["step"])
    $ die, summary = receipt
    if die:
        fixed:
            pos (1072,270) xysize RM_CARD_DETAIL
            use rm_dice_card(die, detail=True, interactive=True)
    add Transform(RM_REWARD_ART+"button-paper.png", xysize=(1296,224)) pos (632,938)
    text summary xalign .5 ycenter 1050 xsize 1168 text_align .5 size 40 font RM_REWARD_REGULAR color RM_REWARD_INK
    use rm_reward_button("继续", "growth_receipt_continue", Return())
    if back_review:
        key "game_menu" action Return()

label rm_reward_growth_flow(request):
    $ reward_slots = ()
    $ reward_initial = ()
    $ reward_receipt = None
    $ reward_context = None
    $ reward_prior_context = None
    while request["remaining"] > 0:
        if not reward_slots:
            call screen rm_test_pending_card_choice(request, reward_initial, reward_receipt is not None)
            if _return == "__rm_ui_test_exit__":
                return _return
            if _return == "__rm_reward_skip__":
                $ rm_reward_skip(request)
                return
            $ reward_choices = _return if isinstance(_return, tuple) else (_return,)
            $ reward_initial = tuple(next(i for i,c in enumerate(request["cards"]) if c is choice) for choice in reward_choices)
            $ reward_slots = tuple((choice["choice_index"], dict(choice)) for choice in reward_choices)
            $ reward_context = dict(cards=tuple(dict(c) for c in request["cards"]), order=reward_initial, required=len(reward_slots), attr=request.get("attr"), step=(" · 1/2" if len(reward_slots)==2 else " · 2/2" if reward_receipt else ""))
        $ reward_slot, reward_original = reward_slots[0]
        $ reward_card = next((c for c in request["cards"] if c["choice_index"]==reward_slot), None)
        if reward_receipt and (reward_card != reward_original or not rm_core.is_growth_reward_legal(rm_ensure_player(),request["attr"],reward_card)):
            "第一项奖励使原定的第二项不再适用。请选择剩余的一项。"
            $ reward_slots = ()
            $ reward_initial = ()
        else:
            $ reward_card = rm_core.reveal_pending_card(request,reward_card,rng=renpy.random)
            $ reward_die = None
            $ reward_face = None
            $ reward_back = False
            if rm_test_card_needs_die_choice(reward_card):
                $ reward_targeting = True
                while reward_targeting:
                    call screen rm_test_pending_die_choice(request, reward_card, allow_back=not bool(reward_card.get("fog_mode")) or reward_receipt is not None, reward_context=reward_context)
                    if _return == "__rm_ui_test_exit__":
                        return _return
                    if _return == "__rm_reward_back__":
                        if reward_receipt:
                            call screen rm_reward_receipt_screen(reward_prior_context, reward_receipt, True)
                        else:
                            $ reward_targeting = False
                            $ reward_back = True
                    else:
                        $ reward_die = _return
                        if rm_test_card_needs_face_choice(reward_card):
                            call screen rm_test_pending_face_choice(reward_die, reward_card, allow_back=not bool(reward_card.get("fog_mode")), reward_context=reward_context)
                            if _return == "__rm_ui_test_exit__":
                                return _return
                            if _return != "__rm_reward_back__":
                                $ reward_face = _return
                                $ reward_targeting = False
                        else:
                            $ reward_targeting = False
            if reward_back:
                $ reward_slots = ()
            else:
                $ reward_before = {d["id"]:d for d in rm_dice_view.rows(rm_ensure_player(), request["attr"])}
                $ reward_previous_remaining = request["remaining"]
                if len(reward_slots)==2:
                    $ request["remaining"] = 2
                $ reward_expected_remaining = request["remaining"] - 1
                $ reward_card = rm_test_apply_card_selection(reward_card,reward_die,reward_face)
                $ rm_test_pending_result_text = rm_test_apply_pending_card(request,reward_card)
                if request["remaining"] != reward_expected_remaining:
                    $ request["remaining"] = reward_previous_remaining
                    $ reward_slots = ()
                    $ reward_initial = ()
                    "[rm_test_pending_result_text]"
                else:
                    $ reward_receipt = rm_reward_receipt(reward_before,rm_dice_view.rows(rm_ensure_player(),request["attr"]),rm_test_pending_result_text)
                    $ reward_prior_context = reward_context
                    call screen rm_reward_receipt_screen(reward_context,reward_receipt)
                    $ reward_slots = reward_slots[1:]
                    $ reward_context = dict(reward_context,step=" · 2/2")
    return


