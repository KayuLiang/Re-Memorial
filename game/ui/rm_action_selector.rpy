# The selector holds a draft. Only the final Execute action returns a schedule to the game.
define RM_SEL = "gui/action_selector/"
define RM_SEL_INK = "#101115"
define RM_SEL_PAPER = "#fff9e7"
define RM_SEL_YELLOW = "#ffe34d"
define RM_SEL_CYAN = "#35f4ec"
define RM_SEL_MUTED = "#b9bec2"

# This is presentation state for the trip from the action desk into a check.
# It deliberately contains only ordinary data, so a save made at either end of
# the handoff remains valid.
default rm_check_plan_draft = None
default rm_action_location = None

init python:
    import json
    with renpy.file("gui/action_selector/map.json") as _selector_file:
        RM_MAP = json.load(_selector_file)
    RM_PLACES = RM_MAP["entries"]
    RM_TRAIN_AT = {"家":"home", "铁熊健身房":"gym", "十二号公园":"park"}
    RM_SCENE_SITES = {"home":"家", "gym":"铁熊健身房", "park":"十二号公园", "library":"市立图书馆",
                      "school":"教学楼", "hospital":"市立第一医院", "hospital_entrance":"市立第一医院",
                      "cafe":"日巴克咖啡", "bar":"“猎人”麦芽酒馆"}
    # Title, category, short description, Phosphor Fill glyph, game-facing details.
    RM_HAND = {
        "reading": ("阅读", "学习", "阅读书籍", "book-open", "进行智力检定，根据结果推进阅读进度。"),
        "television": ("看电视", "休闲", "观看电视节目", "television", "进行智力检定，根据结果改善心情。"),
        "housework": ("做家务", "生活", "整理居家环境", "broom", "进行灵巧检定。成功增加一层居家环境，困难成功或大成功增加两层。"),
        "test_rest": ("休息", "恢复", "恢复精力", "armchair", "就地休息。随机掷一颗可用的体质骰，按点数恢复精力。"),
        "test_strength_training": ("负重训练", "训练", "锻炼力量", "barbell", "使用力量骰进行训练。家中需要哑铃，健身房深夜关闭。"),
        "test_dex_training": ("协调训练", "训练", "锻炼灵巧", "person-simple-tai-chi", "使用灵巧骰进行训练。家中需要平衡器材，健身房深夜关闭。"),
        "test_jogging": ("慢跑", "训练", "锻炼体质", "person-simple-run", "至少选择一颗体质骰，可搭配力量骰和灵巧骰。在家需要跑步机。"),
        "test_sleep": ("睡觉", "恢复", "结束今天", "bed", "结束今天的行动，进入睡眠结算。"),
    }
    RM_CARD_ACTION_GROUPS = {
        "reading": "学习", "television": "休息", "housework": "休息",
        "test_rest": "休息", "test_sleep": "休息",
        "test_strength_training": "运动", "test_dex_training": "运动", "test_jogging": "运动",
    }
    RM_CARD_ACTION_CODES = {
        "reading": "INT", "television": "INT", "housework": "DEX",
        "test_strength_training": "STR",
        "test_dex_training": "DEX", "test_jogging": "CON",
    }
    RM_CARD_ACTION_WORDS = {"test_rest": "REST", "test_sleep": "SLEEP"}
    # Display metadata only.  The keys remain the stable map.json identifiers,
    # so duplicate shop names can retain distinct cards without changing travel.
    RM_CARD_PLACE_WORDS = {
        "第十二街":"TWELFTH", "大学城":"CAMPUS", "苏活商店街":"SOHO", "苏活社区诊所":"CLINIC",
        "市立第一医院":"HOSPITAL", "博物馆岛":"MUSEUM", "白鹿堡":"FOREST", "家":"HOME",
        "822便利店·第十二街店":"822", "四郎河粉":"RICE NOODLE", "圣唐纳德面包房":"BAKERY",
        "老橡树餐厅":"OAK", "地下铁餐吧":"SUBWAY", "铁熊健身房":"GYM", "十二号公园":"PARK",
        "社区活动中心":"COMMUNITY", "泡泡自助洗衣房":"LAUNDRY", "市立图书馆":"LIBRARY",
        "教学楼":"SCHOOL", "大学艺术中心":"ARTS", "日巴克咖啡":"CAFE", "食堂":"CANTEEN",
        "活动中心":"ACTIVITY", "行政楼":"ADMIN", "大学城体育馆":"SPORTS", "旧天堂书店":"BOOKS",
        "822便利店":"822", "大学城小吃街":"FOOD", "庭院餐厅":"COURTYARD", "文印店":"PRINT",
        "苏活室内集市":"MARKET", "超市":"SUPERMARKET", "日巴克咖啡·苏活店":"CAFE",
        "帽子披萨":"PIZZA", "“猎人”麦芽酒馆":"HUNTER", "熊猫大厨辣椒炒肉":"PANDA",
        "新天地家具城":"FURNITURE", "运动器材店":"SPORTS", "服装店":"CLOTHES", "伊卡洛斯书店":"ICARUS",
        "花店":"FLOWERS", "水果店":"FRUIT", "蔬菜店":"VEGETABLE", "肉店":"BUTCHER",
        "千禧年唱片店":"RECORDS", "渔具店":"FISHING", "星月夜":"MOONLIGHT", "松树洞":"PINE",
    }
    RM_CARD_OUTDOOR = {
        "第十二街", "大学城", "苏活商店街", "博物馆岛", "白鹿堡", "十二号公园", "大学城小吃街",
    }

    def rm_sel_image(name):
        return RM_SEL + name + ".png"

    def rm_sel_action_card_data(card, short=None, note="", place=None):
        if card == "outing":
            medical = place in rm_outing.HOSPITALS
            shopping = place in rm_outing.SHOPPING_STOPS
            limit = rm_outing.shop_limit(rm_action_location)
            description = ("本轮可逛 %d 家。中途可以回家，逛满后留在最后一家店。" % limit
                           if shopping else "到访后自动回家，消耗一个行动轮。")
            return dict(kind="action", title=rm_outing_title(place), code="", word="SHOP" if shopping else "VISIT",
                        group="外出", art="gui/opening/phosphor/hospital-fill.svg" if medical else "gui/hud_flat/backpack_ink.svg",
                        caption=place, body=description, short="本轮可逛 %d 家" % limit if shopping else "到访后回家", note="")
        title, category, brief, glyph, details = RM_HAND[card]
        code = RM_CARD_ACTION_CODES.get(card, "")
        return dict(kind="action", title=title, code=code, word=RM_CARD_ACTION_WORDS.get(card, code or title.upper()),
                    group=RM_CARD_ACTION_GROUPS.get(card, category),
                    art=RM_SEL + "icons/" + glyph + "-fill.svg", caption=brief,
                    body=details, short=(short if short is not None else brief), note=note)

    def rm_sel_place_card_data(place, short=None, note=""):
        info = RM_PLACES[place]
        group = "户外" if place in RM_CARD_OUTDOOR else "室内"
        effect = info.get("effect") or ()
        # A place's note repeats its structured effect verbatim.
        caption = " · ".join(effect[:2]) if effect else (info.get("note") or short or group)
        body = " ".join(effect[2:]) if effect else info.get("info", "")
        return dict(kind="place", title=info["name"], code="", word=RM_CARD_PLACE_WORDS.get(place, "PLACE"), group=group,
                    art=rm_sel_image(info["photo"]), caption=caption, body=body,
                    short=(short if short is not None else group), note=note)

    def rm_sel_section(page):
        return "shops" if page.startswith("floor") else page

    def rm_sel_district(entry):
        return RM_MAP["districts"][rm_sel_section(RM_PLACES[entry]["page"])]

    def rm_sel_trip(start, end):
        a = start if RM_PLACES[start]["page"] == "city" else rm_sel_district(start)
        b = end if RM_PLACES[end]["page"] == "city" else rm_sel_district(end)
        return next((row[2:] for row in RM_MAP["trips"] if (row[0],row[1]) in ((a,b),(b,a))), None)

    def rm_sel_cards(place):
        if rm_outing_available(place):
            return ["outing"]
        if place == "市立图书馆":
            return ["reading"]
        if place == "十二号公园":
            return ["test_jogging"]
        if place not in RM_TRAIN_AT:
            return []
        candidates = list(RM_HAND)
        if not rm_test_schedule_available("test_sleep"):
            candidates.remove("test_sleep")
        if place != "家":
            candidates = [a for a in candidates if a in rm_core.TEST_TRAINING_SCHEDULE_ATTRIBUTES]
        return candidates

    def rm_sel_reason(card, place):
        if card == "outing":
            return ""
        if card in rm_core.TEST_TRAINING_SCHEDULE_ATTRIBUTES:
            loc = RM_TRAIN_AT[place]
            if not rm_core.training_schedule_legal(rm_ensure_player(), card, loc)[0]:
                return rm_test_schedule_unavailable_text(card, loc)
        elif not rm_test_schedule_available(card):
            return rm_test_schedule_unavailable_text(card)
        return ""

    def rm_sel_confirm(place, schedule, pick_content=False):
        fields = {"place":place, "card":schedule, "area":RM_PLACES[place]["page"]}
        if schedule in ("reading", "television"):
            fields["item"] = rm_media_material or rm_media_default(schedule)
        draft = rm_check_plan_draft or {}
        same = all(draft.get(k)==fields.get(k) for k in ("place","card","item"))
        actions = [SetVariable("rm_check_plan_draft", draft if same else fields)]
        if pick_content:
            return actions + [Return("pick_media")]
        if schedule in rm_core.TEST_TRAINING_SCHEDULE_ATTRIBUTES:
            actions.append(SetVariable("rm_test_training_location", RM_TRAIN_AT[place]))
        if rm_test_schedule_uses_check(schedule):
            actions.append(With(Dissolve(.16)))
        return actions + [Return(schedule)]

    def rm_sel_equip(card, place):
        actions = [SetScreenVariable("chosen", card), SetScreenVariable("preview", None)]
        if card in ("reading", "television"):
            if not rm_media_material or rm_media_material.get("schedule") != card:
                actions.append(SetVariable("rm_media_material", rm_media_default(card)))
        else:
            actions.append(SetVariable("rm_media_material", None))
        if rm_check_plan_draft and (rm_check_plan_draft["place"]!=place or rm_check_plan_draft["card"]!=card):
            actions.append(SetVariable("rm_check_plan_draft",None))
        return actions

    def rm_sel_drop(drags, drop):
        d = drags[0]
        d.snap(d.start_x, d.start_y)
        if drop is not None:
            renpy.run(rm_sel_equip(d.drag_name, renpy.get_screen_variable("place")))

    def rm_sel_order(page):
        return [n for group, names in RM_MAP["directory"][rm_sel_section(page)] for n in names]

    def rm_sel_navigate(page, entry, arm=False, follow=True):
        if page != "city" and follow:
            rows = [n for group,names in RM_MAP["directory"][rm_sel_section(page)] for n in [group]+names]
            adj = renpy.get_screen_variable("directory_scroll")
            if entry in rows:
                y = rows.index(entry) * 54
                adj.change(max(0, min(y, max(adj.value, y + 54 - 756))))
            else:
                adj.change(0)
        renpy.set_screen_variable("page", page)
        renpy.set_screen_variable("target", entry)
        renpy.set_screen_variable("armed", arm)
        renpy.set_screen_variable("route", None)
        renpy.set_screen_variable("over", None)

    def rm_sel_show_place(entry, follow=True):
        return Function(rm_sel_navigate, RM_PLACES[entry]["page"], entry, True, follow)

    def rm_sel_back(page, route):
        if route:
            return SetScreenVariable("route", None)
        if page == "city":
            return [SetScreenVariable("page", None), SetScreenVariable("over", None)]
        if page.startswith("floor"):
            return Function(rm_sel_navigate, "shops", "苏活室内集市")
        return Function(rm_sel_navigate, "city", RM_MAP["districts"][page])

    def rm_sel_accept(entry, chosen, outing):
        if entry in RM_MAP["doors"]:
            page = RM_MAP["doors"][entry]
            return Function(rm_sel_navigate, page, next(iter(RM_MAP["pages"][page]["points"])))
        if outing:
            return Return(entry) if entry in rm_outing.SHOPPING_STOPS and entry not in rm_outing_state["visited"] else None
        if entry not in RM_TRAIN_AT and not rm_outing_available(entry) and not RM_PLACES[entry].get("activity"):
            return None
        if chosen not in rm_sel_cards(entry) or rm_sel_reason(chosen, entry):
            chosen = None
        return [SetScreenVariable("place", entry), SetScreenVariable("page", None),
                SetScreenVariable("over", None), SetScreenVariable("route", None),
                SetScreenVariable("first", 0)] + rm_sel_equip(chosen, entry)

    def rm_sel_point(page, entry, target, armed, chosen, outing, from_list=False):
        accept = rm_sel_accept(entry, chosen, outing)
        if entry == "苏活室内集市" or (armed and entry == target and accept):
            return accept
        if from_list:
            return rm_sel_show_place(entry, False)
        return Function(rm_sel_navigate, page, entry, True)

style rm_sel_label is default:
    font RM_STICKER_BLACK
    size 25
    color RM_SEL_PAPER
    outlines []
    bold False
    line_leading 0
    line_spacing 0

style rm_sel_copy is rm_sel_label:
    font RM_STICKER_BOLD
    color RM_SEL_INK
    size 24
    line_spacing 3

style rm_sel_control is button:
    padding (0, 0)
    background None
    hover_background None
    insensitive_background None
    activate_sound None

screen rm_sel_footer_button(code, caption, command, light=False):
    button:
        style "rm_sel_control"
        id ("sel_key_" + code)
        action command
        ysize 53
        hbox:
            spacing 10
            yalign .5
            add rm_sel_image("key-" + code) yalign .5 zoom .91 matrixcolor (InvertMatrix(1.0) if light else None)
            text caption style "rm_sel_label" font RM_STICKER_BOLD size 24 yalign .5:
                color (RM_SEL_INK if light else RM_SEL_PAPER)
                hover_color ("#006862" if light else RM_SEL_YELLOW)

screen rm_sel_cta(caption, command, left, top):
    button:
        id "sel_confirm"
        style "rm_sel_control"
        pos (left, top)
        xysize (RM_CARD_DETAIL[0], 77)
        background Frame(rm_sel_image("pill-yellow"),36,36)
        hover_background Frame(rm_sel_image("pill-cream"),36,36)
        insensitive_background Frame(rm_sel_image("confirm-off"),45,36)
        sensitive command is not None
        action command
        text caption style "rm_sel_label" color RM_CARD_INK insensitive_color RM_CARD_MIST size 32 align (.5,.5) yoffset -2
    if command:
        key "K_RETURN" action command
        key "K_KP_ENTER" action command

screen rm_sel_header(page, here, back, fold):
    $ indoor = page and page.startswith("floor")
    $ heading = ("商店街  /  苏活室内集市" if indoor else "选择地点" if page == "city" else RM_MAP["pages"][page]["title"] if page else "行动选择")
    # Keep the full cassette clear at global x < 496 when this centred panel is open.
    $ heading_x = 194 if page else 273
    $ tab_x = heading_x + len(heading) * 43 + 55
    add rm_sel_image("title") xysize (tab_x, 72)
    text heading style "rm_sel_label" size 43 xpos heading_x ycenter 34
    if page:
        imagebutton:
            id "sel_back"
            pos (96,4)
            idle rm_sel_image("back")
            hover rm_sel_image("back-over")
            alt ("返回行动选择" if page == "city" else "返回上级地图")
            action back
        if indoor:
            hbox:
                pos (tab_x + 8, 9)
                spacing 3
                for i in (1,2,3):
                    $ level = "floor%d" % i
                    button:
                        id ("sel_" + level)
                        style "rm_sel_control"
                        xysize (91, 54)
                        background Frame(rm_sel_image("change-yellow" if level == page else "change-ink"),20,20)
                        hover_background Frame(rm_sel_image("change-cyan"),20,20)
                        action Function(rm_sel_navigate, level, next(iter(RM_MAP["pages"][level]["points"])))
                        text ("{}F".format(i)) style "rm_sel_label" size 29 color (RM_SEL_INK if level == page else RM_SEL_PAPER) hover_color RM_SEL_INK align (.5,.5)
        frame:
            background Frame(rm_sel_image("chip-yellow"), 7,7)
            padding (21,4)
            xanchor 1.0 xpos 1618 ycenter 36
            $ here_text = RM_PLACES[here]["name"]
            $ area = RM_PLACES[here]["page"]
            $ prefix = "" if area == "city" or here_text not in (RM_PLACES[here]["name"],"健身房","公园","学校","图书馆","咖啡馆","酒吧") else RM_MAP["pages"][area]["title"] + " · "
            text ("当前  /  " + prefix + here_text) style "rm_sel_label" size 28 color RM_SEL_INK
    else:
        frame:
            pos (96,10)
            xysize (155,51)
            padding (0,0)
            background Frame(rm_sel_image("chip-yellow"), 7,7)
            text ("第 %d 轮" % (rm_ensure_player().time_slot_index + 1)) style "rm_sel_label" size 32 color RM_SEL_INK align (.5,.5)
    imagebutton:
        id "sel_fold"
        pos (1644,4)
        idle rm_sel_image("fold")
        hover rm_sel_image("fold-over")
        alt "收起行动选择"
        action fold

screen rm_sel_map_card(here, entry, accept):
    $ details = RM_PLACES[entry]
    $ journey = rm_sel_trip(here, entry)
    $ door = entry in RM_MAP["doors"]
    $ data = rm_sel_place_card_data(entry, "可进入" if accept else "暂未开放")
    fixed:
        pos (1210,84)
        xysize (528,759)
        fixed:
            xcenter 264 xysize RM_CARD_DETAIL
            use rm_card(data, detail=True)
        if journey:
            $ mode, minutes, distance = journey
            hbox:
                xcenter 264 ycenter 644 spacing 8
                text mode style "rm_sel_copy" size 21 color RM_CARD_MIST
                text ("%.1f 公里 / 预计 %d 分钟" % (distance, minutes)) style "rm_sel_copy" size 21 color RM_CARD_MIST
        $ button_text = ("进入集市" if entry == "苏活室内集市" else "进入街区") if door else "确定" if accept else "暂未开放"
        use rm_sel_cta(button_text, accept, 56, 670)

style rm_sel_number is rm_sel_label:
    font "gui/hud_sticker/fonts/BarlowCondensed-BlackItalic.ttf"
    color RM_SEL_INK
    size 42
    yalign .5

screen rm_sel_patch(patch):
    if patch:
        add rm_sel_image(patch[2]) pos (patch[0],patch[1])

screen rm_sel_directory(page, here, target, armed, chosen, over, directory_scroll, route, outing):
    $ section = rm_sel_section(page)
    $ groups = RM_MAP["directory"][section]
    $ nrows = len(groups) + len(rm_sel_order(page))
    viewport:
        id "sel_list"
        pos (10,84)
        xysize (222,756)
        yadjustment directory_scroll
        mousewheel True
        draggable True
        vbox:
            for group, entries in groups:
                fixed:
                    xysize (222,54)
                    text group style "rm_sel_copy" size 20 color RM_SEL_CYAN xpos 13 ycenter 27
                    add Solid("#569796") pos (64,27) xysize (148,1)
                for item in entries:
                    $ row = RM_PLACES[item]
                    $ level = row["page"]
                    $ active = item == target and not route
                    $ bright = active or over == item
                    button:
                        style "rm_sel_control"
                        id ("sel_list_" + item)
                        xysize (222,54)
                        background (Solid(RM_SEL_YELLOW if active else RM_SEL_CYAN) if bright else None)
                        action rm_sel_point(page, item, target, armed, chosen, outing, True)
                        hovered SetScreenVariable("over", item)
                        unhovered SetScreenVariable("over", None)
                        text row["name"] style "rm_sel_label" color (RM_SEL_INK if bright else RM_SEL_PAPER) size 22 xpos 13 ycenter 26
                        if item == here:
                            if len(row["name"]) < 5:
                                text "当前地点" style "rm_sel_copy" color ("#494b50" if bright else RM_SEL_MUTED) size 16 xpos 180 xanchor 1.0 ycenter 27
                            add rm_sel_image("star") xpos 182 ycenter 27
                        elif level.startswith("floor") or item == "超市":
                            text ("3 层" if item == "超市" else "集市 " + level[-1] + "F") style "rm_sel_copy" color ("#494b50" if bright else RM_SEL_MUTED) size 16 xpos 214 xanchor 1.0 ycenter 27
    if nrows > 14:
        vbar:
            pos (238,84)
            xysize (11,756)
            value YScrollValue("sel_list")
            base_bar Solid("#1e2026")
            thumb rm_sel_image("rail")
            thumb_offset 0
            thumb_shadow None
            bar_vertical True
            bar_invert True
            top_gutter 0 bottom_gutter 0

screen rm_sel_map(page, here, chosen, target, armed, route, over, back, directory_scroll, outing):
    $ chart = RM_MAP["pages"][page]
    $ city = page == "city"
    $ marker = rm_sel_district(here) if city and RM_PLACES[here]["page"] != "city" else here
    $ points = chart["points"]
    $ order = list(points) if city else rm_sel_order(page)
    $ entry = route or target
    $ accept = rm_sel_accept(entry, chosen, outing)
    $ index = order.index(target) if target in order else -1
    $ prev = rm_sel_show_place(order[(index-1) % len(order)] if index >= 0 else order[-1])
    $ nxt = rm_sel_show_place(order[(index+1) % len(order)])
    key "K_q" action prev
    key "K_e" action nxt
    key "K_m" action back
    if not city:
        use rm_sel_directory(page, here, target, armed, chosen, over, directory_scroll, route, outing)
    fixed:
        pos (chart["x"],chart["y"])
        xysize (1173 if city else 928,759)
        add rm_sel_image(page)
        if over in points and over not in (target, marker):
            use rm_sel_patch(points[over]["over"])
        if marker in points:
            use rm_sel_patch(points[marker].get("current" if target==marker and not route else "here"))
        if not route and target != marker:
            use rm_sel_patch(points[target]["on"])
        for dest, link in chart["links"].items():
            if dest == over or dest == route:
                use rm_sel_patch(link["hover"])
        # The focus mask is the same projected silhouette as the shop. Labels take priority.
        for name, point in points.items():
            $ mx, my, mask = point["mask"]
            imagebutton:
                id ("sel_model_" + name)
                pos (mx,my)
                idle Transform(rm_sel_image(mask), alpha=0.0)
                focus_mask rm_sel_image(mask)
                alt RM_PLACES[name]["name"]
                hovered SetScreenVariable("over", name)
                unhovered SetScreenVariable("over", None)
                action rm_sel_point(page, name, target, armed, chosen, outing)
        for dest, link in chart["links"].items():
            $ go = (Function(rm_sel_navigate, "city", RM_MAP["districts"][page]) if dest == "metro" else accept if dest == route else [SetScreenVariable("route", dest), SetScreenVariable("armed",False)])
            for j, rect in enumerate(link["boxes"]):
                button:
                    id ("sel_link_%s_%d" % (dest,j))
                    style "rm_sel_control"
                    pos (rect[0],rect[1])
                    xysize (rect[2],rect[3])
                    focus_mask (Transform(rm_sel_image(link["hover"][2]), xysize=(rect[2],rect[3])) if dest != "metro" else None)
                    alt link["label"]
                    hovered SetScreenVariable("over", dest)
                    unhovered SetScreenVariable("over", None)
                    action go
        for name, point in points.items():
            $ lx, ly, lw, lh = point["label"]
            button:
                id ("sel_point_" + name)
                style "rm_sel_control"
                pos (lx,ly)
                xysize (lw,lh)
                alt RM_PLACES[name]["name"]
                hovered SetScreenVariable("over", name)
                unhovered SetScreenVariable("over", None)
                action rm_sel_point(page, name, target, armed, chosen, outing)
    use rm_sel_map_card(here, entry, accept)
    button:
        id "sel_city_models"
        style "rm_sel_control"
        pos (1320,858)
        xysize (300,44)
        background Frame(rm_sel_image("change-cream"),20,20)
        hover_background Frame(rm_sel_image("change-yellow"),20,20)
        action Show("rm_city_models", place=entry, close=Hide("rm_city_models"))
        text "城市模型" style "rm_sel_label" color RM_SEL_INK align (.5,.5)
    hbox:
        pos (36,854) spacing 42
        use rm_sel_footer_button("Q", "上一处", prev)
        use rm_sel_footer_button("E", "下一处", nxt)
        use rm_sel_footer_button("ESC", "取消路线预览" if route else ("返回本轮行程" if outing else "返回行动选择") if city else "返回上级地图", back)

screen rm_sel_card(data):
    # Interaction and status styling remain with the enclosing selector.  This
    # wrapper owns only the unified 2:3 card presentation.
    use rm_card(data, detail=False)

screen rm_sel_empty(which, picked):
    $ primary = which == 1
    $ edge = RM_SEL_CYAN if primary else RM_CARD_EDGE
    fixed:
        xysize RM_CARD_HAND
        add Frame(RM_CARD_ROOT+"tag.png",8,8) xysize RM_CARD_HAND matrixcolor ColorizeMatrix(RM_CARD_INK,RM_CARD_INK)
        add Frame(RM_CARD_ROOT+"focus.png",20,20) xysize RM_CARD_HAND matrixcolor ColorizeMatrix(edge,edge)
        text ("02" if primary else "03") style "rm_sel_number" size 34 color RM_CARD_MIST xcenter 104 ycenter 41
        if primary:
            text "?" style "rm_sel_number" size 118 color RM_SEL_CYAN xcenter 104 ycenter 135
        text ("选择行动" if primary else "无需道具" if picked else "先选择行动") style "rm_sel_label" color "#faf4e6" size 25 xcenter 104 ycenter (217 if primary else 156)

screen rm_sel_details(place, here, card, reason, caption, command):
    $ info = RM_PLACES[place]
    $ data = rm_sel_action_card_data(card, place=place) if card else rm_sel_place_card_data(place, "当前地点" if place == here else "计划前往")
    fixed:
        pos (1210,83)
        xysize (531,766)
        fixed:
            xcenter 265 xysize RM_CARD_DETAIL
            use rm_card(data, detail=True)
        if reason:
            text reason style "rm_sel_copy" size 20 color "#ffda48" xcenter 265 ycenter 645 xsize 500 text_align .5
        use rm_sel_cta(caption, command, 57, 668)

screen rm_sel_desk(place, here, chosen, preview, over, first):
    $ site = RM_PLACES[place]
    $ cards = rm_sel_cards(place)
    $ total = len(cards)
    $ limit = max(0,total-5)
    $ displayed = cards[first:first+5]
    $ start_x = 37 + (5-len(displayed))*114
    $ open_map = [Function(rm_sel_navigate, RM_PLACES[here]["page"], here), SetScreenVariable("preview",None)]
    $ clear = rm_sel_equip(None, place)
    $ look = preview or (over if over in displayed else None if over == "open" else chosen)
    $ blocked = rm_sel_reason(look, place) if look else ""
    $ left = SetScreenVariable("first", max(0,first-1))
    $ right = SetScreenVariable("first", min(limit,first+1))
    if preview:
        $ command = rm_sel_equip(preview, place) if not blocked else None
        $ caption = "确定" if command else "暂不可用"
    elif chosen:
        $ command = rm_sel_confirm(place, chosen) if not rm_sel_reason(chosen,place) else None
        $ caption = "执行行动" if command else "暂不可用"
    else:
        $ command = None
        $ caption = "待选行动" if total else "暂未开放"
    $ area = site["page"]
    add rm_sel_image("desk-"+area if area != "city" else "city") pos (15,83) xysize (1166,380) fit "cover"
    if area == "city":
        add Solid("#090e1880") pos (15,83) xysize (1166,380)
    add Solid("#1e2026") pos (15,464) xysize (1166,386)
    for px in (423,773):
        add rm_sel_image("pill-ink") xysize (62,62) xcenter px ycenter 251
        text "+" style "rm_sel_label" size 39 xcenter px ycenter 246
    button:
        id "sel_location"
        style "rm_sel_control"
        pos (143,94)
        xysize RM_CARD_HAND
        action open_map
        hovered SetScreenVariable("over","open")
        unhovered SetScreenVariable("over",None)
        use rm_sel_card(rm_sel_place_card_data(place, "当前地点" if here==place else "计划前往"))
    if over == "open":
        add rm_sel_image("transfer") xcenter 247 ycenter 258
    button:
        id "sel_open"
        style "rm_sel_control"
        pos (143,414)
        xysize (209,41)
        background Frame(rm_sel_image("change-ink"),20,20)
        hover_background Frame(rm_sel_image("change-yellow"),20,20)
        hovered SetScreenVariable("over","open")
        unhovered SetScreenVariable("over",None)
        action open_map
        text "更换地点" style "rm_sel_label" size 25 hover_color RM_SEL_INK align (.5,.5)
    fixed:
        pos (843,94)
        xysize RM_CARD_HAND
        if chosen in ("reading", "television"):
            $ content = rm_media_material or rm_media_default(chosen)
            button:
                id "sel_media"
                style "rm_sel_control"
                xysize RM_CARD_HAND
                action rm_sel_confirm(place, chosen, pick_content=True)
                use rm_sel_card(rm_media_card_data(content, chosen))
            button:
                id "sel_change_media"
                style "rm_sel_control"
                pos (0,320)
                xysize (209,41)
                background Frame(rm_sel_image("change-ink"),20,20)
                hover_background Frame(rm_sel_image("change-yellow"),20,20)
                action rm_sel_confirm(place, chosen, pick_content=True)
                text "更换内容" style "rm_sel_label" size 25 hover_color RM_SEL_INK align (.5,.5)
        else:
            use rm_sel_empty(2,chosen)
    add Solid(RM_SEL_CYAN) pos (37,471) xysize (134,34)
    text "行动卡" style "rm_sel_label" color RM_SEL_INK size 32 xcenter 104 ycenter 487
    text ("%02d" % total) style "rm_sel_number" color RM_SEL_PAPER size 32 xpos 188 ycenter 486
    text "张" style "rm_sel_copy" color RM_SEL_MUTED size 21 xpos 229 ycenter 487
    if not total:
        text "此处暂无可执行的行动" style "rm_sel_label" color RM_SEL_MUTED size 30 xcenter 598 ycenter 663
    draggroup:
        xysize (1181,850)
        drag:
            drag_name "action-slot"
            draggable False
            pos (493,94)
            if chosen:
                use rm_sel_card(rm_sel_action_card_data(chosen, place=place))
            else:
                use rm_sel_empty(1,False)
        for idx, card in enumerate(displayed):
            $ placed = chosen == card
            $ focus = card == preview or (not preview and card == over)
            $ unavailable = rm_sel_reason(card,place)
            $ pick = rm_sel_equip(card, place) if preview == card and not unavailable else SetScreenVariable("preview",card)
            drag:
                id ("sel_card_" + card)
                drag_name card
                pos (start_x+228*idx,512)
                droppable False
                draggable not unavailable
                dragged rm_sel_drop
                clicked pick
                hovered SetScreenVariable("over",card)
                unhovered SetScreenVariable("over",None)
                fixed:
                    xysize RM_CARD_HAND
                    use rm_sel_card(rm_sel_action_card_data(card, place=place))
                    if unavailable or placed:
                        $ state_color = RM_CARD_MIST if unavailable else RM_CARD_GOLD
                        add Frame(RM_CARD_ROOT+"tag.png",8,8) pos (96,226) xysize (95,33) matrixcolor ColorizeMatrix(state_color,state_color)
                        add rm_card_text("不可用" if unavailable else "已放入",21) xcenter 143 ycenter 243
                    if focus or placed:
                        add Frame(RM_CARD_ROOT+"focus.png",20,20) pos (-4,-4) xysize (216,320)
    if chosen:
        imagebutton:
            id "sel_remove"
            pos (645,96)
            idle Transform(rm_sel_image("remove"),xysize=(53,53))
            hover Transform(rm_sel_image("remove-over"),xysize=(53,53))
            action clear
            alt "取回行动"
        key "K_r" action clear
    key "K_m" action open_map
    if limit:
        key "K_q" action left
        key "K_e" action right
        key "mousedown_4" action left
        key "mousedown_5" action right
        bar:
            pos (37,828)
            xysize (1121,21)
            value ScreenVariableValue("first", range=limit, step=1, force_step=True)
            thumb Transform(rm_sel_image("scroll"), xysize=(1121*5//total,10), yalign=.5)
            thumb_shadow None
            base_bar Solid("#101216")
            left_gutter 0 right_gutter 0 thumb_offset 0
    use rm_sel_details(place, here, look, blocked, caption, command)
    hbox:
        pos (36,854) spacing 42
        if limit:
            use rm_sel_footer_button("Q", "左移一张", left)
            use rm_sel_footer_button("E", "右移一张", right)
        use rm_sel_footer_button("M", "更换地点", open_map)
        if chosen:
            use rm_sel_footer_button("R", "取回指令", clear)

screen rm_test_schedule_select(outing=False):
    zorder 190
    default here = rm_outing_state["current_place"] if outing else rm_action_location or RM_SCENE_SITES.get(rm_actual_rest_location()[0], "家")
    default place = (rm_check_plan_draft or {}).get("place", here)
    default folded = False
    default page = RM_PLACES[here]["page"] if outing else None
    default target = here
    default armed = False
    default route = None
    default chosen = (rm_check_plan_draft or {}).get("card")
    default preview = None
    default over = None
    default first = 0
    default directory_scroll = ui.adjustment(step=54)

    $ fold = Return(False) if outing else [SetScreenVariable("folded", not folded), SetScreenVariable("over",None)]
    $ back = rm_sel_back(page,route) if page and not (outing and page == "city" and not route) else fold
    use rm_allow_game_menu
    key "K_ESCAPE" action (fold if folded else back)
    if folded:
        key "K_RETURN" action fold
        button:
            id "sel_resume"
            style "rm_sel_control"
            xcenter 1280 ycenter 1220
            xysize (418,91)
            background Frame(rm_sel_image("pill-yellow"),48,48)
            hover_background Frame(rm_sel_image("pill-cyan"),48,48)
            action fold
            text "安排行动" style "rm_sel_label" size 40 color RM_SEL_INK align (.5,.5)
    else:
        # Block clicks outside the decision window only while it is open.
        frame:
            modal True
            background None
            padding (0,0)
            xfill True yfill True
        fixed:
            pos (400,267)
            xysize (1760,907)
            add rm_sel_image("window") pos (-8,-8)
            use rm_sel_header(page, here, back, fold)
            if page:
                use rm_sel_map(page, here, chosen, target, armed, route, over, back, directory_scroll, outing)
            else:
                use rm_sel_desk(place, here, chosen, preview, over, int(first))
    if rm_ui_test_skin_active:
        use rm_ui_test_close_button()
