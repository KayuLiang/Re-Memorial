# Interactive case-file study. This preview reads a snapshot; it never edits the player.
init -6 python:
    from copy import deepcopy
    import random
    from game.systems import rm_case, rm_core

    RM_CASE_PROTO_LIGHT = "#f0e5d0"
    RM_CASE_PROTO_INK = "#24251f"
    RM_CASE_PROTO_REGULAR = "fonts/source-han-serif/SourceHanSerifSC-Regular.otf"
    RM_CASE_PROTO_BOLD = "fonts/source-han-serif/SourceHanSerifSC-SemiBold.otf"
    # Replace these entries with final art without changing the interactions.
    RM_CASE_PROTO_ART = dict(paper="gui/case/prototype/paper.png", status=None, attributes=None)

    def rm_case_proto_context():
        state = deepcopy(getattr(store, "rm_player", None))
        example = state is None
        if example:
            state = rm_core.create_initial_character({"str": 10, "dex": 10, "int": 10}, random.Random(19))
            state.mood = .5
            state.energy = min(9, rm_core.energy_max(state))
            state.health = 15
            state.attribute_values["str"] = 1
            state.training_fatigue["test_jogging"] = 1
        rm_core.ensure_health(state)
        data = rm_case.snapshot(state, getattr(store, "story_hud_effects", []))
        data["health"] = dict(current=state.health, maximum=rm_core.health_max(state))
        history = rm_case.remember(dict(getattr(store, "rm_case_history", {})), data["statuses"])
        return data, history, example

    def rm_case_proto_motion():
        motion = RMCaseInkMotion()
        motion.paper_limit = 7.0 / 12.0
        motion.select("summary")
        motion.position = motion.origin = motion.target
        motion.progress = 1.0
        return motion

    def rm_case_proto_move(motion, tab, detail=False):
        motion.select("attributes" if tab == "attributes" else "summary" if tab == "summary" or detail else "statuses")

    def rm_case_proto_tab_action(motion, tab):
        return [SetScreenVariable("panel_tab", tab), SetScreenVariable("case_status", None),
                SetScreenVariable("case_page", 0), SetScreenVariable("case_attribute", None),
                SetScreenVariable("hover_attribute", None), SetScreenVariable("case_metric", None),
                Function(rm_case_proto_move, motion, tab)]

    class RMCaseProtoTab(renpy.Displayable):
        """Stationary hand-inked tab geometry; not an icon asset."""
        def __init__(self, active=False, lifted=False, notch=False, **kwargs):
            super(RMCaseProtoTab, self).__init__(**kwargs)
            self.active, self.lifted, self.notch = active, lifted, notch

        def render(self, width, height, st, at):
            w, h, scale = 256, 112, 4
            result = renpy.Render(w * scale, h * scale)
            canvas = result.canvas()
            ink = RM_CASE_PROTO_INK
            top = 5 if self.active else 13 if self.lifted else 21
            points = [(5, top+3), (w//3, top), (w-6, top+2), (w-3, h-9),
                      (w//2, h-6), (5, h-8)]
            if self.notch:
                points[2:2] = [(w-70, top+1), (w-58, top+18), (w-46, top+1)]
            def scaled(path):
                return [(int(x * scale), int(y * scale)) for x, y in path]
            if self.active:
                canvas.polygon("#f52614", scaled(points))
            # Fourfold rasterization plus subpixel downsampling softens only
            # the stroke edge; geometry and pigment never jitter frame to frame.
            canvas.polygon("#24251f33", scaled(points), 5 * scale)
            canvas.polygon(ink, scaled(points), 2 * scale)
            for x in (17, 28, w-28, w-17):
                path = scaled([(x, top+5), (x+.6, h//2), (x-.7, h-10)])
                canvas.lines("#24251f33", False, path, 4 * scale)
                canvas.lines(ink, False, path, 2 * scale)
            canvas.lines(ink, False, scaled([(8, h-15), (w//3, h-16), (w-8, h-14)]), 2 * scale)
            return result

    def rm_case_proto_number(value):
        return "{:g}".format(value)

    def rm_case_proto_icon(name, size=100):
        if name == "neuron":
            return Transform("gui/hud_flat/neuron.svg", xysize=(size, size), fit="contain")
        r, g, b = Color(RM_CASE_PROTO_LIGHT).rgb
        color = Matrix([0, 0, 0, r, 0, 0, 0, g, 0, 0, 0, b, 0, 0, 0, 1])
        return Transform("gui/hud_flat/source/" + name + ".svg", xysize=(size, size), matrixcolor=color)

    class RMCaseProtoMeter(renpy.Displayable):
        """A data gauge, with library artwork supplied separately by the screen."""
        def __init__(self, fraction, color, **kwargs):
            super(RMCaseProtoMeter, self).__init__(**kwargs)
            self.fraction = max(0.0, min(1.0, fraction))
            self.color = color

        def render(self, width, height, st, at):
            result = renpy.Render(240, 240)
            canvas = result.canvas()
            canvas.circle("#4b4c43", (120, 120), 115)
            top = int(230 - 220 * self.fraction)
            for y in range(max(10, top), 231):
                half = int(math.sqrt(max(0, 110 * 110 - (y - 120) ** 2)))
                canvas.line(self.color, (120 - half, y), (120 + half, y), 1)
            canvas.circle(RM_CASE_PROTO_INK, (120, 120), 116, 5)
            return result

    # The portrait, chart and hit targets share the approved hero composition.
    # Labels sit outside the figure while their leaders remain behind it.
    RM_CASE_PROTO_NODES = (
        ("str", 607, 655, 162, (310, 577)),
        ("dex", 780, 1270, 234, (440, 1210)),
        ("con", 1280, 280, 90, (1400, 248)),
        ("int", 1990, 655, 378, (2110, 577)),
        ("pow", 1780, 1270, 306, (1900, 1210)),
    )

    class RMCaseProtoChart(renpy.Displayable):
        def __init__(self, attributes, chosen=None, **kwargs):
            super(RMCaseProtoChart, self).__init__(**kwargs)
            self.values = [max(0, attributes[key]["effective"])
                           for key, x, y, angle, label in RM_CASE_PROTO_NODES]
            self.chosen = chosen

        def render(self, width, height, st, at):
            result = renpy.Render(5120, 2880)
            canvas = result.canvas()
            center, scale = (1280, 865), 2
            def point(angle, radius):
                angle = math.radians(angle)
                return (int((center[0] + 1.3 * math.cos(angle) * radius) * scale),
                        int((center[1] - math.sin(angle) * radius) * scale))
            maximum = max(10, max(self.values))
            peaks = []
            for index, (key, x, y, angle, label) in enumerate(RM_CASE_PROTO_NODES):
                value = self.values[index]
                radius = 310 + 160 * value / maximum
                peaks.append((angle, radius))
                # These leaders are intentionally drawn before the portrait.
                canvas.line("#e1c77b9c", (x * scale, y * scale), point(angle, 517), 6)
                canvas.circle("#f0e5d0", point(angle, 517), 6)
            outline = []
            for step in range(1801):
                angle = 90 + step / 5.0
                nearest = min(peaks, key=lambda item: abs((angle - item[0] + 180) % 360 - 180))
                delta = (angle - nearest[0] + 180) % 360 - 180
                radius = 310 + (nearest[1] - 310) * (1 + math.cos(math.radians(delta * 5))) / 2
                outline.append(point(angle, radius))
            canvas.polygon("#cbb67b25", outline)
            canvas.lines("#dfd1a1bd", False, outline + [outline[0]], 4)
            for key, x, y, angle, label in RM_CASE_PROTO_NODES:
                canvas.circle("#101713", (x * scale, y * scale), 128)
                canvas.circle("#e5d4a8aa" if key == self.chosen else "#d5cfb54d", (x * scale, y * scale), 145, 5 if key == self.chosen else 3)
            return result

screen rm_case_proto_paper():
    add RM_CASE_PROTO_ART["paper"] xysize (2560, 1440)

transform rm_case_proto_nav_ink(motion):
    mesh True
    shader ("rm.case_ink_divider", "rm.case_ink_marks")
    u_case_ink_header -1.0
    function motion.sample

screen rm_case_prototype():
    modal True
    zorder 260
    style_prefix "rm_case_proto"
    default context = rm_case_proto_context()
    default motion = rm_case_proto_motion()
    default panel_tab = "summary"
    default case_filter = "owned"
    default case_page = 0
    default case_status = None
    default case_attribute = None
    default hover_attribute = None
    default case_metric = None
    default nav_hover = None
    $ data, history, example = context
    $ dark = panel_tab == "attributes"
    use rm_case_proto_paper
    use rm_case_ink_panel(motion)

    fixed:
        xysize (2560, 1440)
        at rm_case_proto_nav_ink(motion)
        for index, (key, caption) in enumerate(RM_CASE_TABS):
            button:
                id ("proto_tab_" + key)
                pos (213 + index * 256, 88) xysize (256, 112)
                background Transform(RMCaseProtoTab(panel_tab == key, False, index in (1, 3)), zoom=.25, nearest=False)
                hover_background Transform(RMCaseProtoTab(panel_tab == key, True, index in (1, 3)), zoom=.25, nearest=False)
                hovered SetScreenVariable("nav_hover", key)
                unhovered SetScreenVariable("nav_hover", None)
                action rm_case_proto_tab_action(motion, key)
                text caption xalign .5 ycenter (56 if panel_tab == key else 60 if nav_hover == key else 64) size 50 font RM_CASE_PROTO_BOLD color (RM_CASE_PROTO_LIGHT if panel_tab == key else RM_CASE_PROTO_INK)
        button:
            id "proto_close"
            pos (2320, 88) xysize (112, 112)
            action Return()
            tooltip "关闭病例"
            add Transform("gui/case/prototype/close.png", xysize=(88, 88), matrixcolor=TintMatrix(RM_CASE_PROTO_INK)) align (.5, .5)

    if panel_tab == "summary":
        use rm_case_proto_overview(data, motion)
    elif panel_tab == "attributes":
        use rm_case_proto_attributes(data, case_attribute, hover_attribute, motion)
    elif panel_tab == "statuses":
        use rm_case_proto_statuses(data, history, case_filter, case_page, case_status, motion)
    else:
        text ("技能" if panel_tab == "skills" else "法术") pos (128, 330) size 80 font RM_CASE_PROTO_BOLD
        text "尚未开放" id "proto_feature_empty" pos (128, 484) size 40

    if case_metric and panel_tab == "summary":
        frame:
            pos (128, 1170) xysize (1340, 138)
            background Solid("#f0e5d0")
            padding (24, 18)
            text case_metric size 40 xsize 1270
    frame:
        pos (104, 1330) xysize (1120, 82)
        padding (24, 14)
        background Solid(RM_CASE_PROTO_LIGHT)
        text ("交互原型 · 示例数值 · 图案占位" if example else "交互原型 · 图案占位") size 40 color "#655a48"

    if case_status and panel_tab == "statuses":
        key "game_menu" action [SetScreenVariable("case_status", None), Function(rm_case_proto_move, motion, "statuses")]
    elif case_attribute and panel_tab == "attributes":
        key "game_menu" action [SetScreenVariable("case_attribute", None), SetScreenVariable("hover_attribute", None)]
    else:
        key "game_menu" action Return()

screen rm_case_proto_overview(data, motion, formal=False):
    style_prefix "rm_case_proto"
    fixed:
        xysize (2560, 1440)
        at rm_case_proto_nav_ink(motion)
        # Flo's fixed record fields fill the overview's left reading area.
        # The live page deliberately has no prototype/footer annotation.
        $ fields = (("姓名", "弗洛", 128, 320), ("病历编号", "未登记", 850, 320), ("性别", "男", 128, 460), ("年龄", "24", 850, 460), ("联系电话", "未登记", 128, 600))
        for label, value, x, y in fields:
            text label pos (x, y) size 40
            text value pos (x + 240, y - 8) size 50 font RM_CASE_PROTO_BOLD
        for y in (424, 564, 704):
            add Solid("#8e826a77") pos (128, y) xysize (1300, 2)
        $ mood = data["mood"]
        $ energy = data["energy"]
        $ health = data["health"]
        $ metrics = (("心境", "{:+g}".format(mood['value']), (mood['value'] + 100) / 200.0, "#8ca963", "neuron", "心境：%s（%s）" % (rm_case_proto_number(mood['value']), mood['label'])), ("精力", "%d/%d" % (energy['current'], energy['maximum']), float(energy['current']) / max(1, energy['maximum']), "#a3b872", "lightning", "精力：%d / %d。" % (energy['current'], energy['maximum'])), ("生命", "%s/%s" % (rm_case_proto_number(health['current']), rm_case_proto_number(health['maximum'])), float(health['current']) / max(1, health['maximum']), "#bb5159", "heart", "生命：当前生命 / 生命上限。"), ("魔力", "预留", 0.0, "#9b6db0", "star", "魔力：预留，尚未启用。"))
        for index, (label, number, fraction, color, icon, help_text) in enumerate(metrics):
            button:
                id ("proto_metric_" + str(index))
                pos (128 + index * 340, 790) xysize (280, 350)
                action SetScreenVariable("case_metric", help_text)
                add RMCaseProtoMeter(fraction, color) xpos 20
                add rm_case_proto_icon(icon, 110) pos (85, 65)
                text label ycenter 284 xalign .5 size 50 font RM_CASE_PROTO_BOLD
                text number ycenter 342 xalign .5 size 40

    frame:
        pos (1736, 300) xysize (640, 110)
        padding (24, 12)
        background Solid("#080a08e8")
        text "当前状态" size 50 font RM_CASE_PROTO_BOLD color RM_CASE_PROTO_LIGHT
    $ current = data['statuses']
    for index, status in enumerate(current[:5]):
        button:
            id ("proto_slip_" + str(index))
            pos (1750 + (index % 2) * 38, 460 + index * 132) xysize (600, 100)
            background Solid(RM_CASE_PROTO_LIGHT)
            hover_background Solid("#d8c7aa")
            at rm_case_slip(-4 if index % 2 == 0 else 4)
            padding (24, 14)
            action [SetScreenVariable("panel_tab", "statuses"), SetScreenVariable("case_filter", "owned"), SetScreenVariable("case_status", status['id']), SetScreenVariable("case_page", 0), Function(rm_case_proto_move, motion, "statuses", True)]
            text status['label'] size 40 xsize 540 yalign .5
    if not current:
        text "暂无状态" pos (1760, 480) size 40 color RM_CASE_PROTO_LIGHT
    textbutton "查看全部状态":
        id "proto_status_link"
        pos (1750, 1200) xysize (620, 90)
        background Solid(RM_CASE_PROTO_LIGHT)
        action [SetScreenVariable("panel_tab", "statuses"), SetScreenVariable("case_status", None), SetScreenVariable("case_page", 0), Function(rm_case_proto_move, motion, "statuses")]

screen rm_case_proto_attributes(data, selected, hovered, motion, formal=False):
    style_prefix "rm_case_proto"
    $ chosen = hovered or selected
    add Transform(RMCaseProtoChart(data['attributes'], chosen), zoom=.5, nearest=False)
    # Existing transparent portrait from the attribute study. Its lower edge intentionally
    # continues beyond the page, matching the hero composition.
    add Transform("gui/case/prototype/portrait-concept.png", xysize=(1150, 1150), fit="contain") pos (705, 520)
    fixed:
        xysize (2560, 1440)
        at rm_case_proto_nav_ink(motion)
        for index, (key, x, y, angle, label_pos) in enumerate(RM_CASE_PROTO_NODES):
            button:
                id ("proto_attribute_" + key)
                pos (x - 80, y - 80) xysize (160, 160)
                hovered SetScreenVariable("hover_attribute", key)
                unhovered SetScreenVariable("hover_attribute", None)
                action SetScreenVariable("case_attribute", key)
                add rm_case_icon(key, 90, True) pos (35, 35)
            $ label_x, label_y = label_pos
            hbox:
                pos (label_x, label_y)
                spacing 20
                text str(data['attributes'][key]['effective']) size 80 font RM_CASE_PROTO_BOLD color RM_CASE_PROTO_LIGHT
                vbox:
                    ypos 18
                    text rm_case.LABELS[key] size 50 font RM_CASE_PROTO_BOLD color RM_CASE_PROTO_LIGHT
                    text "当前生效" size 40 color RM_CASE_PROTO_LIGHT
    if chosen:
        $ row = data['attributes'][chosen]
        frame:
            id "proto_attribute_detail"
            pos (1900, 470) xysize (500, 750)
            background Solid(RM_CASE_PROTO_LIGHT)
            padding (32, 40)
            vbox:
                spacing 28
                text ("%s　%d" % (rm_case.LABELS[chosen], row['effective'])) xsize 436 size 50 font RM_CASE_PROTO_BOLD
                add Solid("#8e826a") xysize (436, 2)
                for label, value in (("正式属性", row['formal']), ("属性加值", row['value']), ("临时加成", row['bonus']), ("状态修正", row['status_modifier'])):
                    hbox:
                        xsize 436
                        text label size 40 xsize 290
                        text str(value) size 40 xsize 110 text_align 1.0
                text "点击节点保留说明。" size 40 color "#655a48"
        if selected:
            textbutton "收起说明":
                id "proto_attribute_back"
                pos (2100, 1110) xysize (270, 80)
                background Solid(RM_CASE_PROTO_LIGHT)
                action [SetScreenVariable("case_attribute", None), SetScreenVariable("hover_attribute", None)]

screen rm_case_proto_statuses(data, history, filter_key, page, selected, motion, formal=False):
    style_prefix "rm_case_proto"
    $ rows = rm_case.dictionary_rows(data['statuses'], history, filter_key)
    $ visible, actual_page, count = rm_case.page_rows(rows, page, 9)
    $ detail = next((row for row in rows if row['id'] == selected), None)
    for index, (key, caption) in enumerate(rm_case.FILTERS):
        button:
            id ("proto_filter_" + key)
            pos (128 + index * 340, 292) xysize (310, 100)
            background Solid(RM_CASE_PROTO_INK if key == filter_key else RM_CASE_PROTO_LIGHT)
            hover_background Solid("#86745d")
            action [SetScreenVariable("case_filter", key), SetScreenVariable("case_status", None), SetScreenVariable("case_page", 0), Function(rm_case_proto_move, motion, "statuses")]
            text caption align (.5, .5) size 40 color (RM_CASE_PROTO_LIGHT if key == filter_key else RM_CASE_PROTO_INK)
    $ card_width = 420 if detail else 650
    for index, row in enumerate(visible):
        button:
            id ("proto_status_row_" + str(index))
            pos (128 + (index % 3) * (card_width + 40), 472 + (index // 3) * 240) xysize (card_width, 190)
            background Solid("#e0cdb0" if row['id'] == selected else RM_CASE_PROTO_LIGHT)
            hover_background Solid("#d8c7aa")
            padding (24, 18)
            action [SetScreenVariable("case_status", row['id']), Function(rm_case_proto_move, motion, "statuses", True)]
            if row['id'] == selected:
                add Solid("#b7624d") pos (-24, -18) xysize (card_width, 5)
            $ title = row['label'] if row['unlocked'] else "未知状态"
            text (title if len(title) <= 14 else title[:13] + "…") size 50 xsize (card_width - 48) font RM_CASE_PROTO_BOLD
            text (row['value_text'][:10] if row['owned'] and row.get('value_text') else row['badge']) ypos 118 size 40 xsize (card_width - 48) color "#655a48"
    if not visible:
        text "暂无记录" id "proto_empty" pos (152, 500) size 50
    textbutton "上一页":
        id "proto_page_prev"
        pos (480, 1220) xysize (220, 90)
        sensitive actual_page > 0
        background Solid(RM_CASE_PROTO_LIGHT)
        action [SetScreenVariable("case_page", actual_page - 1), SetScreenVariable("case_status", None), Function(rm_case_proto_move, motion, "statuses")]
    text ("%d / %d" % (actual_page + 1, count)) pos (770, 1237) size 40
    textbutton "下一页":
        id "proto_page_next"
        pos (960, 1220) xysize (220, 90)
        sensitive actual_page + 1 < count
        background Solid(RM_CASE_PROTO_LIGHT)
        action [SetScreenVariable("case_page", actual_page + 1), SetScreenVariable("case_status", None), Function(rm_case_proto_move, motion, "statuses")]
    if detail:
        # The detail card keeps its own reading surface while the ink flows
        # behind it; white cavities cannot erase foreground white text.
        add Solid("#080a08e8") pos (1736, 390) xysize (690, 984)
        textbutton "收起详情":
            id "proto_status_back"
            pos (1760, 280) xysize (300, 90)
            background Solid(RM_CASE_PROTO_LIGHT)
            action [SetScreenVariable("case_status", None), Function(rm_case_proto_move, motion, "statuses")]
        $ detail_title = detail['label'] if detail['unlocked'] else "未解锁"
        text detail_title pos (1760, 410) xsize 640 size 50 font RM_CASE_PROTO_BOLD color RM_CASE_PROTO_LIGHT
        if RM_CASE_PROTO_ART['status']:
            add RM_CASE_PROTO_ART['status'] pos (1930, 540) xysize (280, 240)
        else:
            if not formal:
                text "状态图案占位" pos (1850, 620) size 40 color "#c5bfae"
        add Solid("#c5bfae66") pos (1760, 800) xysize (640, 2)
        viewport:
            id "proto_status_description"
            pos (1760, 834) xysize (640, 360)
            mousewheel True
            draggable True
            scrollbars "vertical"
            yinitial 0
            vbox:
                spacing 24
                if detail['owned'] and detail.get('value_text'):
                    text detail['value_text'] size 40 color RM_CASE_PROTO_LIGHT
                text detail['tooltip'] size 40 xsize 610 color RM_CASE_PROTO_LIGHT
        if not formal:
            text "获取途径" pos (1760, 1230) size 50 font RM_CASE_PROTO_BOLD color RM_CASE_PROTO_LIGHT
            text "尚未记录" pos (1760, 1310) size 40 color RM_CASE_PROTO_LIGHT

style rm_case_proto_text is gui_text:
    font RM_CASE_PROTO_REGULAR
    size 40
    color RM_CASE_PROTO_INK
    outlines []

style rm_case_proto_button is button:
    padding (0, 0)
    background None
    hover_background None
    keyboard_focus True

style rm_case_proto_button_text is rm_case_proto_text:
    align (.5, .5)
    hover_color "#986451"
    insensitive_color "#948b79"

style rm_case_proto_frame is frame:
    padding (0, 0)

style rm_case_proto_vscrollbar is rm_case_vscrollbar

label rm_case_prototype_demo:
    call screen rm_case_prototype
    return
