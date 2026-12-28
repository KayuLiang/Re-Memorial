# The draft is screen-local. Only the final button returns ingredients to the adapter.
init python:
    import json
    with renpy.file("systems/cooking_core/data/icons.json") as _kitchen_file:
        RM_COOK_ICONS = json.load(_kitchen_file)["items"]

    RM_KITCHEN_TYPES = {"全部": None, "蔬菜": "vegetable", "水果": "fruit", "肉类": "meat",
                        "海鲜": "seafood", "菌菇": "mushroom", "其他": "other", "加工品": "processed"}

    def rm_kitchen_icon(name):
        return Transform(Image("gui/cooking/mdi/" + name + ".svg", dpi=960),
                         matrixcolor=ColorizeMatrix(RM_KITCHEN_INK, RM_KITCHEN_INK))

    def rm_kitchen_plate(color, radius):
        # Nine-slice the existing round button so the corner radius stays fixed.
        side = 2 * radius + 2
        face = Transform(rm_sel_image("pill-cream"), xysize=(side, side),
                         matrixcolor=ColorizeMatrix(color, color))
        return Frame(face, radius, radius)

    def rm_kitchen_catalog(category):
        stock = []
        for item in rm_cooking_stock:
            if item in stock:
                continue
            row = RM_COOK_ITEMS[cooking_core._item_id(item)]
            tags = row["categories"]
            key = RM_KITCHEN_TYPES[category]
            if (not key or key in tags or (key == "processed" and row["processed"])
                    or (key == "other" and not any(t in tags for t in RM_KITCHEN_TYPES.values()))):
                stock.append(item)
        return stock

    def rm_kitchen_scroll_end(adjustment):
        # Layout can repeat. Only new portions should move a scrolled tray to the end.
        if adjustment.range > getattr(adjustment, "previous_range", 0):
            adjustment.value = adjustment.range
        adjustment.previous_range = adjustment.range

    def rm_kitchen_thumb(width, focused=False):
        body, grip = (RM_SEL_YELLOW, RM_KITCHEN_MUTED) if focused else (RM_KITCHEN_MUTED, RM_SEL_YELLOW)
        return Composite((width, 40),
            (0, 9), Transform(rm_kitchen_plate(body, 11), xysize=(width, 22)),
            ((width-32)//2, 17), Transform(rm_kitchen_plate(grip, 3), xysize=(32, 6)))

    def rm_kitchen_remove(pot, index):
        return SetScreenVariable("pot", pot[:index] + pot[index+1:])

    def rm_kitchen_candidates(view):
        return [cooking_core.display_name(c["recipe"], view["stats"]) for c in view["candidates"]]

define RM_KITCHEN_TRAY = "#eeefef"
define RM_KITCHEN_INK = "#42474c"
define RM_KITCHEN_MUTED = "#5a6067"
define RM_KITCHEN_TAB = "#dfe2e5"
# Centres of the visible strips inside the window's bevels.
define RM_KITCHEN_HEADER_Y = 42
define RM_KITCHEN_FOOTER_Y = 874

style rm_kitchen_label is rm_sel_label:
    color RM_KITCHEN_INK

screen rm_kitchen_counter():
    add "gui/cooking/counter.png" pos (15,83) xysize (1166,336)

screen rm_kitchen_tab(caption, command, selected=False, width=138):
    button:
        style "rm_sel_control"
        xysize (width, 52)
        background rm_kitchen_plate(RM_SEL_YELLOW if selected else RM_KITCHEN_TAB, 24)
        hover_background rm_kitchen_plate(RM_SEL_CYAN, 24)
        action command
        text caption style "rm_kitchen_label" size 26 hover_color RM_SEL_INK align (.5,.5)

screen rm_kitchen_window(heading, back=None, close=None):
    # Preserve the outline of the original action window.
    add rm_sel_image("window") pos (-8,-8)
    add rm_sel_image("window") pos (0,0) xysize (1760,907) matrixcolor (BrightnessMatrix(.135) * InvertMatrix(1.0) * SaturationMatrix(0.0))
    add rm_sel_image("title") matrixcolor ColorizeMatrix(RM_KITCHEN_INK, RM_KITCHEN_INK) xysize (160+len(heading)*43,72)
    text heading style "rm_sel_label" size 43 xpos (99 if back else 38) ycenter 34
    if back:
        imagebutton:
            id "k_back"
            pos (16,4)
            idle rm_sel_image("back")
            hover rm_sel_image("back-over")
            alt "返回"
            action back
        frame:
            background Frame(rm_sel_image("chip-yellow"), 7,7)
            padding (21,4)
            xanchor 1.0 xpos 1618 ycenter RM_KITCHEN_HEADER_Y
            text ("{}    /    精力 {}".format(rm_test_turn_text(),rm_player.energy)) style "rm_kitchen_label" size 28
        imagebutton:
            id "k_close"
            xpos 1644 ycenter RM_KITCHEN_HEADER_Y
            idle rm_sel_image("fold")
            hover rm_sel_image("fold-over")
            alt "离开厨房"
            action close
        key "K_ESCAPE" action back
        key "mouseup_3" action back
    add Solid(RM_KITCHEN_TRAY) pos (15,83) xysize (1166,766)
    add Solid("#ffffff") pos (1210,83) xysize (531,766)
    add rm_sel_image("paper") pos (1219,93) crop (0,0,512,234)

screen rm_kitchen_cta(caption, command):
    button:
        id "sel_confirm"
        style "rm_sel_control"
        pos (31,668)
        xysize (469,76)
        background rm_kitchen_plate(RM_SEL_YELLOW,38)
        hover_background rm_kitchen_plate(RM_SEL_PAPER,38)
        insensitive_background rm_kitchen_plate(RM_KITCHEN_INK,38)
        sensitive command is not None
        action command
        text caption style "rm_sel_label" color RM_CARD_INK insensitive_color RM_CARD_MIST size 32 align (.5,.5)
    if command:
        key "K_RETURN" action command
        key "K_KP_ENTER" action command

screen rm_kitchen_paper(title, tag, meta, art, intro, notes, caption, command):
    fixed:
        pos (1210,83)
        xysize (531,766)
        add rm_kitchen_icon(art) xysize (198,198) xcenter 265 ycenter 126
        frame:
            pos (31,257) xysize (146,49)
            padding (0,0)
            background Solid(RM_SEL_CYAN)
            text tag style "rm_kitchen_label" size 28 align (.5,.5)
        text meta style "rm_sel_copy" size 25 xpos 500 xanchor 1.0 ycenter 281
        text title style "rm_kitchen_label" size min(51,455//max(1,len(title))) xpos 31 ycenter 342
        add Solid(RM_KITCHEN_INK) pos (31,375) xysize (469,4)
        text intro style "rm_sel_copy" size 29 xpos 31 ycenter 410
        for dx in range(31,500,14):
            add Solid("#827f78") pos (dx,447) xysize (7,2)
        viewport:
            pos (31,465)
            scrollbars "vertical"
            vscrollbar_xsize 7
            vscrollbar_unscrollable "hide"
            xysize (469,184)
            mousewheel True
            draggable True
            text notes style "rm_sel_copy" size 26 xmaximum 438
        use rm_kitchen_cta(caption, command)
        if not command:
            key "K_RETURN" action NullAction()
            key "K_KP_ENTER" action NullAction()

screen rm_kitchen_pot(pot):
    default pot_scroll = ui.adjustment(step=122, force_step="release", ranged=rm_kitchen_scroll_end)
    use rm_kitchen_counter
    add Solid(RM_SEL_YELLOW) xcenter 598 ycenter 162 xysize (226, 13)
    text ("本锅食材  %02d 份" % len(pot)) style "rm_kitchen_label" size 32 xcenter 598 ycenter 151

    # One continuous tray keeps the placement area visible even before the first pick.
    add rm_kitchen_plate("#f9f9f9",26) xcenter 598 ypos 184 xysize (506,146)
    add rm_kitchen_plate("#a5aaad",26) xcenter 598 ypos 181 xysize (506,146)
    add rm_kitchen_plate("#c2c6c9",24) xcenter 598 ypos 185 xysize (502,140)
    if pot:
        viewport:
            xcenter 598 ypos 198
            xysize (min(4, len(pot))*122-10, 112)
            mousewheel "horizontal"
            draggable True
            xadjustment pot_scroll
            hbox:
                spacing 10
                for i,item in enumerate(pot):
                    $ name = cooking_core._item_id(item)
                    $ icon = RM_COOK_ICONS.get(name) or RM_COOK_ICONS.get(RM_COOK_ITEMS[name].get("source"))
                    button:
                        id ("k_remove_%d"%i)
                        style "rm_sel_control"
                        xysize (112,112)
                        background rm_kitchen_plate("#ffffff",16)
                        hover_background rm_kitchen_plate(RM_SEL_CYAN,16)
                        action rm_kitchen_remove(pot,i)
                        if icon:
                            add rm_kitchen_icon(icon) xysize (52,52) xcenter 56 ycenter 36
                        text name style "rm_kitchen_label" size 21 xmaximum 108 text_align .5 xcenter 56 ycenter (84 if icon else 56)
        if len(pot) > 4:
            $ thumb_width = max(56, 328*4//len(pot))
            add rm_kitchen_plate("#aeb4b9", 7) pos (359,342) xysize (328,14)
            bar:
                id "k_pot_slider"
                alt "左右滚动查看锅中食材"
                pos (359,329) xysize (328,40)
                adjustment pot_scroll
                base_bar Solid("#0000")
                thumb rm_kitchen_thumb(thumb_width)
                hover_thumb rm_kitchen_thumb(thumb_width, True)
                thumb_shadow None
                left_gutter 0 right_gutter 0 thumb_offset 0
        text "点击食材取回" style "rm_kitchen_label" size 21 xcenter (774 if len(pot)>4 else 598) ycenter 349
    else:
        text "点击下方食材放入这里" style "rm_kitchen_label" size 32 xcenter 598 ycenter 253

screen rm_kitchen_pantry(pot, category, page):
    $ goods = rm_kitchen_catalog(category)
    $ page_size = 14
    $ end = max(0, (len(goods) - 1) // page_size)
    $ prev = SetScreenVariable("page", max(0, page - 1))
    $ nxt = SetScreenVariable("page", min(end, page + 1))

    hbox:
        pos (36, 433)
        spacing 8
        for group in RM_KITCHEN_TYPES:
            use rm_kitchen_tab(group, [SetScreenVariable("category", group), SetScreenVariable("page", 0)], category == group, 133)

    if not goods:
        text "暂无这类食材" style "rm_kitchen_label" color RM_KITCHEN_MUTED size 32 xcenter 598 ycenter 655

    for i, item in enumerate(goods[page * page_size:page * page_size + page_size]):
        $ name = cooking_core._item_id(item)
        $ row = RM_COOK_ITEMS[name]
        $ icon = RM_COOK_ICONS.get(name) or RM_COOK_ICONS.get(row.get("source"))
        $ left = rm_cooking_stock.count(item) - pot.count(item)
        $ column = i % 7
        $ row_index = i // 7
        $ in_pot = item in pot
        button:
            id ("k_add_%d" % i)
            style "rm_sel_control"
            pos (38 + 162 * column, 509 + 162 * row_index)
            xysize (146, 146)
            background rm_kitchen_plate(RM_SEL_YELLOW if in_pot else "#ffffff", 18)
            hover_background rm_kitchen_plate(RM_SEL_CYAN, 18)
            insensitive_background rm_kitchen_plate("#e3e5e7", 18)
            sensitive left > 0
            action SetScreenVariable("pot", pot + [item])
            hovered SetScreenVariable("inspection", name)
            unhovered SetScreenVariable("inspection", None)

            frame:
                pos (9, 9) xysize (40, 40)
                padding (0, 0)
                background rm_kitchen_plate("#d3a12a" if in_pot else "#717983", 20)
                hover_background rm_kitchen_plate("#007a75", 20)
                insensitive_background rm_kitchen_plate("#b7bec5", 20)
                text str(left) style "rm_kitchen_label" size 21 align (.5, .5):
                    at Transform(subpixel=True, yoffset=-1)
                    color ("#303236" if in_pot else "#ffffff")
                    hover_color "#ffffff"
                    insensitive_color RM_KITCHEN_INK
            if icon:
                add rm_kitchen_icon(icon) xysize (62, 62) xcenter 73 ycenter 66
            text name style "rm_kitchen_label" size (21 if len(name)>4 else 32) xmaximum 138 text_align .5 xcenter 73 ycenter (118 if icon else 83)

    if end:
        key "K_q" action prev
        key "K_e" action nxt
        hbox:
            xpos 36 ycenter RM_KITCHEN_FOOTER_Y
            spacing 32
            use rm_sel_footer_button("Q", "上一页", prev, light=True)
            text ("%d / %d" % (page + 1, end + 1)) style "rm_kitchen_label" yalign .5
            use rm_sel_footer_button("E", "下一页", nxt, light=True)

    hbox:
        xpos 1160 xanchor 1.0 ycenter RM_KITCHEN_FOOTER_Y
        spacing 48
        if pot:
            $ clear = SetScreenVariable("pot", [])
            key "K_r" action clear
            use rm_sel_footer_button("R", "清空本锅", clear, light=True)
        use rm_sel_footer_button("ESC", "返回", Return(False), light=True)

screen rm_kitchen_dice(view, chosen):
    $ dice = rm_core.usable_dice_for_attributes(rm_player, ("dex","int"))
    $ cost = 2 if len(chosen)==3 else 1
    use rm_kitchen_counter
    add Solid(RM_SEL_YELLOW) xcenter 598 ycenter 266 xysize (468,21)
    text "烹饪检定" style "rm_kitchen_label" size 32 xcenter 598 ycenter 160
    text ("食材 {0:g}  ＋  骰点  ≥  {1}".format(view["stats"]["fixed_total"],view["target"])) style "rm_kitchen_label" size 43 xcenter 598 ycenter 244
    text "选择 1 至 3 颗灵巧或智识骰" style "rm_kitchen_label" size 21 xcenter 598 ycenter 337
    add Solid(RM_SEL_CYAN) pos (36,437) xysize (172,43)
    text ("已选 %d / 3"%len(chosen)) style "rm_kitchen_label" xcenter 122 ycenter 458
    text ("消耗精力  %d"%cost) style "rm_kitchen_label" xpos 236 ycenter 458
    if not dice:
        text "没有可用的灵巧或智识骰" style "rm_sel_label" color RM_KITCHEN_MUTED size 32 xcenter 598 ycenter 612
    viewport:
        xcenter 598 ypos 501
        xysize (min(1124,max(1,len(dice)*228-19)),338)
        mousewheel "horizontal"
        draggable True
        scrollbars ("horizontal" if len(dice)>5 else None)
        hbox:
            xalign .5
            spacing 19
            for i, die in enumerate(dice):
                $ picked = die.id in chosen
                button:
                    id ("k_die_%d"%i)
                    style "rm_sel_control"
                    xysize RM_CARD_HAND
                    background Solid("#0000")
                    hover_background Solid("#0000")
                    insensitive_background Solid("#0000")
                    sensitive picked or len(chosen)<3
                    action SetScreenVariable("chosen", attribute_toggle_die_selection(chosen,die.id,3))
                    use rm_dice_card(rm_core.dice_summary(die), False, False)
                    if picked:
                        add Frame(RM_CARD_ROOT+"focus.png",20,20) xysize RM_CARD_HAND
                        frame:
                            pos (17,224) xysize (99,28)
                            padding (8,3)
                            background Frame(rm_sel_image("pill-yellow"),10,10)
                            text ("已选 %d"%(chosen.index(die.id)+1)) style "rm_sel_label" color RM_CARD_INK size 20 align (.5,.5)

screen rm_kitchen():
    modal True
    zorder 192
    default pot = list(rm_cooking_pending["ingredients"]) if rm_cooking_pending else []
    default category = "全部"
    default page = 0
    default stage = "prep"
    default chosen = []
    default inspection = None
    $ view = rm_cooking_preview(pot) if pot else None
    $ prep = [SetScreenVariable("stage","prep"),SetScreenVariable("chosen",[])]
    $ back = Return(False) if stage=="prep" else prep
    $ heading = {"prep":"烹饪备料","book":"菜谱档案","dice":"选择骰子","matches":"配方解析"}[stage]
    fixed:
        pos (400,267)
        xysize (1760,907)
        use rm_kitchen_window(heading,back,Return(False))
        if stage=="book":
            use rm_cookbook(prep)
        elif stage=="matches":
            use rm_kitchen_matches(view,prep)
        else:
            if stage=="prep":
                hbox:
                    xpos 1318 xanchor 1.0 ycenter RM_KITCHEN_HEADER_Y
                    spacing 32
                    if view and view.get("competition"):
                        use rm_kitchen_tab("配方解析",SetScreenVariable("stage","matches"),False,158)
                    use rm_kitchen_tab("菜谱档案",SetScreenVariable("stage","book"),False,158)
                use rm_kitchen_pot(pot)
                use rm_kitchen_pantry(pot,category,page)
            else:
                use rm_kitchen_dice(view,chosen)
                hbox:
                    xpos 36 ycenter RM_KITCHEN_FOOTER_Y
                    use rm_sel_footer_button("ESC","返回备料",back, light=True)
            $ command = None
            $ art = "pot-steam"
            $ tag = "本锅预览"
            $ meta = "试玩食材"
            if not view:
                $ title = "还没下锅"
                $ intro = "选择食材"
                $ notes = "试试米饭和蛋，做一份蛋炒饭。\n同一种食材可以放入多份。" if rm_cooking_stock else "食材已用完，返回餐点选择其他用餐方式。"
                $ caption = "待选食材"
                if inspection:
                    $ row = RM_COOK_ITEMS[inspection]
                    $ title,tag = inspection,"食材"
                    $ art = RM_COOK_ICONS.get(inspection,"pot-steam")
                    $ intro = "食材加值 {:+g}".format(row["fixed"])
                    $ notes = row.get("description","")
            elif view["kind"]=="processed":
                $ title = view["item"]["id"]
                $ tag = "加工品"
                $ art = RM_COOK_ICONS.get(title,"pot-steam")
                $ intro = "无需检定   /   消耗 1 精力"
                $ notes = RM_COOK_ITEMS[title].get("natural_effect","可以继续用作食材。")
                $ same = len(pot)==1 and cooking_core._item_id(pot[0])==title
                $ caption = "请搭配其他食材" if same else "精力不足" if rm_player.energy<1 else "开始加工"
                if not same and rm_player.energy>=1:
                    $ command = Return((pot,[],None))
            elif view.get("target") is None:
                $ title = "未匹配菜谱" if not view["candidates"] else "暂不可制作"
                $ intro = "调整本锅食材"
                $ notes = "试试加入其他食材，或点击锅中的食材取回一份。" if not view["candidates"] else "这道菜还缺少检定数值，请更换配方。"
                $ caption = "等待调整"
            else:
                $ names = rm_kitchen_candidates(view)
                $ candidate = view["candidates"][0]
                $ title = names[0] if len(names)==1 else "%d 道候选料理"%len(names)
                $ meta = candidate["recipe"]["spec"] if len(names)==1 else "随机制作一道"
                $ intro = "目标 {}    /    食材加值 {:+g}".format(view["target"],view["stats"]["fixed_total"])
                $ notes = "、".join(names) if len(names)>1 else candidate["recipe"].get("food_text",{}).get("natural_effect","")
                if candidate["conflict"]:
                    $ notes = "口味冲突 {}，可能影响品质。\n".format(candidate["conflict"])+notes
                if stage=="prep":
                    $ command = SetScreenVariable("stage","dice") if rm_player.energy>=1 else None
                    $ caption = "选择骰子" if command else "精力不足"
                else:
                    $ cost = 2 if len(chosen)==3 else 1
                    $ caption = "请先选骰" if not chosen else "精力不足" if rm_player.energy<cost else "开始烹饪"
                    if chosen and rm_player.energy>=cost:
                        $ command = Return((pot,chosen,None))
                    $ notes = "选 1 或 2 颗消耗 1 精力，选 3 颗消耗 2 精力。\n试玩烹饪等级 0。"
                    if chosen:
                        $ notes += "\n可得分数 {} 至 {}。".format(*(view["stats"]["fixed_total"]+sum(fn(rm_player.find_die(d).faces) for d in chosen) for fn in (min,max)))
                    if len(names)==1 and cooking_core.quick_cook_unlocked(rm_cooking_mastery,candidate["recipe"]["id"]) and rm_player.energy>=1:
                        fixed:
                            pos (910,431) xysize (242,55)
                            use rm_kitchen_tab("快速烹饪 · 1 精力",Return((pot,[],candidate["recipe"]["id"])),True,242)
            use rm_kitchen_paper(title,tag,meta,art,intro,notes,caption,command)


screen rm_kitchen_result(result,items,dice):
    modal True
    zorder 192
    default rolled_at = time.monotonic()
    $ food = rm_kitchen_food(result)
    $ output = result.get("produced_item")
    $ name = result.get("name") or output["id"]
    $ recipe = next((row for row in RM_COOK_RECIPES if row["id"]==result.get("recipe_id")),None)
    $ info = recipe.get("food_text_variants",{}).get(name,recipe.get("food_text",{})) if recipe and not output else RM_COOK_ITEMS[name]
    $ desc = info.get("description","")
    $ keep = Return("keep") if output else None
    $ rank = {"big_failure":"大失败","failure":"失败","success":"成功","hard_success":"困难成功","big_success":"大成功"}.get(result.get("rank"))
    $ rolls = result.get("rolls",[])
    $ effect_text = "    ".join("{} {:+g}".format(label,food[k]) for k,label in (("energy","精力"),("mood","心境"),("fullness","饱腹")) if food and food.get(k))
    fixed:
        pos (400,267)
        xysize (1760,907)
        use rm_kitchen_window("加工完成" if output else "烹饪完成",keep,keep)
        use rm_kitchen_counter
        $ ingredient_names = " · ".join(cooking_core._item_id(i) for i in items)
        text (ingredient_names if len(ingredient_names)<=22 else "共投入 %d 份食材"%len(items)) style "rm_kitchen_label" size 21 xcenter 598 ycenter 160
        add Solid(RM_SEL_YELLOW) xcenter 598 ycenter 265 xysize (min(490,len(name)*53+40),24)
        text name style "rm_kitchen_label" size 53 xcenter 598 ycenter 243
        text (result.get("quality","加工品") + ("    /    大份" if result.get("large_portion") else "")) style "rm_kitchen_label" size 32 xcenter 598 ycenter 333
        if rolls:
            for i,value in enumerate(rolls):
                $ center = 598+(2*i-len(rolls)+1)*153
                if i < len(dice):
                    add RMDiceArt(rm_player.find_die(dice[i]).faces,204,opened=rolled_at,roll_value=value,roll_delay=.12*i) xcenter center ycenter 565
                add Solid(RM_SEL_CYAN) xcenter center ycenter 682 xysize (85,50)
                text str(value) style "rm_kitchen_label" size 38 xcenter center ycenter 682
            text ("{}    /    得分 {:g}    /    目标 {}".format(rank,result["score"],result["target"])) style "rm_kitchen_label" size 37 xcenter 598 ycenter 774
        else:
            text ("已收入食材，可在加工品中找到。" if output else "快速烹饪完成") style "rm_kitchen_label" size 35 xcenter 598 ycenter 619
        text ("精力 −{}    ".format(result["energy_cost"])+("烹饪经验 {:+g}".format(result["xp_delta"]) if recipe else "")) style "rm_kitchen_label" size 25 xpos 36 ycenter RM_KITCHEN_FOOTER_Y
        if keep:
            hbox:
                xpos 905 ycenter RM_KITCHEN_FOOTER_Y
                use rm_sel_footer_button("ESC","收好，继续备料",keep, light=True)
        $ meta = ("可再次入锅" if output else rm_test_turn_text())
        $ tag = result.get("spec","加工品")
        $ notes = desc if food else info.get("natural_effect","不可直接食用。")
        if food:
            $ extra = rm_food_extras(food)
            if extra:
                $ notes = extra + "\n" + notes
        use rm_kitchen_paper(name,tag,meta,RM_COOK_ICONS.get(name,"food-variant"),effect_text or "不可直接食用",notes,"食用并结束本餐" if food else "继续备料",Return("eat") if food else keep)


init python:
    def rm_food_extras(food):
        labels = RM_COOK_RULES["food_effect_labels"]
        parts = []
        for key, count in food.get("positive_layers",{}).items():
            if count:
                parts.append("{} {} 层".format(labels[key],count))
        for key in food.get("special_effects",[]):
            if key in labels:
                parts.append(labels[key])
        for effects in [food.get("positive_probabilities",{}),food.get("negative_effects",{})] + food.get("negative_outcome_groups",[]):
            for key,p in effects.items():
                parts.append("{:g}% {}".format(p*100,labels[key]))
        for key,rule in food.get("probabilistic_layers",{}).items():
            parts.append("{:g}% {} {} 层".format(rule["probability"]*100, labels[key],rule["layers"]))
        keys = set(food.get("special_effects",[])) | set(food.get("positive_layers",{})) | set(food.get("positive_probabilities",{}))
        pending = [labels[k] for k in labels if k in keys and k not in rm_core.EMOTION_LABELS and k!="tea_focus"]
        if pending:
            parts.append("本次试玩仅记录" + "、".join(pending) + "，未应用到角色。")
        return "，".join(parts)

screen rm_kitchen_matches(view,back):
    $ trace = view["competition"]
    $ names = rm_kitchen_candidates(view)
    text "匹配到的菜谱" style "rm_kitchen_label" size 34 xpos 47 ycenter 142
    text "口味冲突" style "rm_kitchen_label" size 26 xcenter 650 ycenter 142
    text "筛选结果" style "rm_kitchen_label" size 26 xcenter 953 ycenter 142
    viewport:
        pos (44,195)
        xysize (1116,620)
        mousewheel True
        draggable True
        vbox:
            spacing 10
            for c in trace["matched"]:
                $ final = c in trace["finalists"]
                $ reason = "最终候选" if final else "口味冲突较高" if c not in trace["after_conflict"] else "配方优先级较低" if c not in trace["after_priority"] else "被其他菜谱覆盖"
                $ ink = RM_SEL_INK if final else RM_KITCHEN_MUTED
                fixed:
                    xysize (1100,70)
                    add Solid(RM_SEL_YELLOW if final else "#ffffff")
                    text cooking_core.display_name(c["recipe"],view["stats"]) style "rm_sel_label" size 30 color ink xpos 23 ycenter 35
                    text str(c["conflict"]) style "rm_sel_label" size 30 color ink xcenter 606 ycenter 35
                    text reason style "rm_sel_label" size 27 color ink xcenter 909 ycenter 35
    use rm_kitchen_paper("最终候选","本锅预览","共 %d 道"%len(names),"pot-steam","随机制作一道" if len(names)>1 else "已确定菜谱","、".join(names),"返回备料",back)
    hbox:
        xpos 36 ycenter RM_KITCHEN_FOOTER_Y
        use rm_sel_footer_button("ESC","返回备料",back, light=True)

