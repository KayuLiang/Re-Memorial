# Compact side panels shared by story, dialogue and the action desk.
# Coordinates are native 2560 × 1440 units. Text sizes map to the project-wide
# 1920 × 1080 hierarchy after the 4 / 3 canvas conversion.

init python:
    RM_HUD_SIDE_PANEL_WIDTH = 376
    RM_HUD_SIDE_LEFT_X = 0
    RM_HUD_SIDE_RIGHT_X = 2184
    RM_HUD_SIDE_TOP = 464
    RM_HUD_SIDE_STATUS_ROW = 48
    RM_HUD_SIDE_STATUS_MAX_ROWS = 7

    def rm_hud_side_text_width(text, count=False):
        style = "rm_hud_side_status_count" if count else "rm_hud_side_status_name"
        return int(renpy.render(Text(text, style=style, substitute=False), 2048, 128, 0, 0).get_size()[0] + .999)

    def rm_sticker_status_layout(rows):
        """Lay out the real status names in two columns before using the more slip."""
        visible = []
        column_width = 164
        for index, item in enumerate(rows):
            row = index // 2
            if row >= RM_HUD_SIDE_STATUS_MAX_ROWS:
                break
            count_width = max(22, rm_hud_side_text_width(item['display_count'], True) + 10)
            cell_width = column_width * (2 if index == len(rows) - 1 and index % 2 == 0 else 1)
            name_limit = cell_width - count_width - 7
            text = rm_hud_status.fit_name(item['display_name'], name_limit, rm_hud_side_text_width)
            name_width = rm_hud_side_text_width(text)
            visible.append(dict(item, text=text, name_width=name_width,
                                count_width=count_width, width=cell_width,
                                x=(index % 2) * column_width, y=row * RM_HUD_SIDE_STATUS_ROW))
        return visible


screen rm_sticker_panel_label(kind, x, y, angle):
    add rm_sticker_art(kind + "-label", 144, 76):
        pos (x, y)
        anchor (.5, .5)
        rotate angle


screen rm_hud_side_status_slip(item):
    fixed:
        xysize (item['width'], 36)
        text item['text']:
            style "rm_hud_side_status_name"
            pos (0, 2)
            substitute False
        fixed:
            pos (item['name_width'] + 7, -2)
            xysize (item['count_width'], 22)
            add Solid("#ffe34d")
            text item['display_count']:
                style "rm_hud_side_status_count"
                xalign .5
                yalign .5
                substitute False


screen rm_sticker_status():
    $ rows = rm_sticker_status_rows()
    $ visible = rm_sticker_status_layout(rows)
    $ line_count = max(1, (len(visible) + 1) // 2)
    $ panel_height = max(176, 77 + line_count * RM_HUD_SIDE_STATUS_ROW) + (48 if len(visible) < len(rows) else 0)
    $ text_top = 60 if line_count > 1 else 82
    if rows:
        fixed:
            id "status_hud"
            pos (RM_HUD_SIDE_RIGHT_X, RM_HUD_SIDE_TOP)
            xysize (RM_HUD_SIDE_PANEL_WIDTH, panel_height)
            add rm_sticker_art("side-right", RM_HUD_SIDE_PANEL_WIDTH, panel_height)
            use rm_sticker_panel_label("status", 200, 0, 9.5)
            for item in visible:
                button:
                    id ("status_item_" + item['id'])
                    pos (32 + item['x'], text_top + item['y'])
                    xysize (item['width'], 36)
                    style "rm_hud_side_status_button"
                    tooltip item['tooltip']
                    alt item['display_name'] + "，" + item['display_count'] + "。" + item['tooltip']
                    action Show("rm_hud_details", title="状态", rows=[dict(title=r['display_name'] + " " + r['display_count'], tooltip=r['tooltip']) for r in rows])
                    use rm_hud_side_status_slip(item)
            if len(visible) < len(rows):
                imagebutton:
                    id "status_expand"
                    pos (RM_HUD_SIDE_PANEL_WIDTH - 72, panel_height - 64)
                    xysize (68, 60)
                    idle Transform(RM_STICKER + "more-paper.svg", xysize=(64, 56))
                    hover Transform(RM_STICKER + "more-paper.svg", xysize=(68, 60))
                    alt "查看全部状态"
                    action Show("rm_hud_details", title="状态", rows=[dict(title=r['display_name'] + " " + r['display_count'], tooltip=r['tooltip']) for r in rows])
        $ status_tip = GetTooltip()
        if status_tip:
            frame:
                id "status_hud_tip"
                pos (2560, RM_HUD_SIDE_TOP + panel_height + 16)
                anchor (1.0, 0.0)
                xsize RM_HUD_SIDE_PANEL_WIDTH
                background "#292923f2"
                padding (16, 12)
                text status_tip style "rm_sticker_body" size 21 substitute False


screen rm_sticker_quests():
    for kind, heading, y, limit in (("main", "主线", RM_HUD_SIDE_TOP, 1), ("side", "支线", RM_HUD_SIDE_TOP + 320, 2)):
        $ quests = [q for q in story_hud_quests if q['kind'] == kind]
        if quests:
            $ unread = sum(bool(q.get('unread', False)) for q in quests)
            $ lines = sum(max(1, (len(q["title"]) + 8) // 9) for q in quests[:limit])
            $ height = max(176, 112 + 50 * lines) + (38 if len(quests) > limit else 0)
            $ text_y = 82 if lines == 1 else 62
            fixed:
                pos (RM_HUD_SIDE_LEFT_X, y)
                xysize (RM_HUD_SIDE_PANEL_WIDTH, height)
                add rm_sticker_art("side-left", RM_HUD_SIDE_PANEL_WIDTH, height)
                use rm_sticker_panel_label(kind, 176, 0, -6.5)
                if kind == "side" and unread:
                    add rm_sticker_art("unread-badge", 38, 38) pos (211, -54)
                    text (str(unread) if unread < 100 else "99+"):
                        xcenter 230 ycenter -35
                        style "rm_hud_side_status_count"
                vbox:
                    pos (24, text_y)
                    xsize 304
                    spacing 10
                    for quest in quests[:limit]:
                        textbutton quest['title']:
                            style "rm_hud_side_quest_button"
                            text_style "rm_hud_side_quest_button_text"
                            action Show("rm_hud_details", title=heading, rows=quests)
                if len(quests) > limit:
                    imagebutton:
                        id ("hud_" + kind + "_more")
                        pos (RM_HUD_SIDE_PANEL_WIDTH - 74, height - 67)
                        xysize (68, 60)
                        idle Transform(RM_STICKER + "more-paper.svg", xysize=(64, 56))
                        hover Transform(RM_STICKER + "more-paper.svg", xysize=(68, 60))
                        alt ("查看全部" + heading)
                        action Show("rm_hud_details", title=heading, rows=quests)


style rm_hud_side_status_button is button:
    padding (0, 0)
    background None
    hover_background "#ffe34d22"

style rm_hud_side_status_name is gui_text:
    font RM_STICKER_BOLD
    size 32
    color "#fff7de"
    bold False
    outlines []
    layout "nobreak"

style rm_hud_side_status_count is gui_text:
    font RM_STICKER_NUMBER
    size 21
    color "#292923"
    bold False
    outlines []

style rm_hud_side_quest_button is button:
    xsize 304
    padding (0, 0)
    background None

style rm_hud_side_quest_button_text is rm_sticker_body:
    font RM_STICKER_BLACK
    xalign .5
    size 32
    xsize 304
    text_align .5
    color "#fff7de"
    hover_color "#ffe34d"
    bold False
    outlines []
    line_spacing 7
