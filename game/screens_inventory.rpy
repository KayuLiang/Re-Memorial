default inventory_message = ""
default rm_inventory_seen = []

init -5 python:
    from game.systems import rm_inventory

    def rm_inventory_art(item, size):
        art = item.get("art")
        if art is None:
            return Text("图片待补", font=rememorial_ui_font, size=32, color=RM_CARRY_PAPER)
        return Transform(art, xysize=(size, size), fit="contain")

    def rm_inventory_seen_item(item_id):
        if item_id and item_id not in store.rm_inventory_seen:
            store.rm_inventory_seen = store.rm_inventory_seen + [item_id]

    def rm_inventory_choose(item_id):
        renpy.set_screen_variable("selected_item", item_id, "inventory_panel")
        renpy.set_screen_variable("inspect", False, "inventory_panel")
        renpy.get_screen_variable("detail_scroll", "inventory_panel").change(0)
        rm_inventory_seen_item(item_id)

    def rm_inventory_filter(category):
        first = rm_inventory.selected(rm_inventory.rows(store.inventory, category))
        renpy.set_screen_variable("current_category", category, "inventory_panel")
        rm_inventory_choose(first["id"] if first else None)
        renpy.get_screen_variable("grid_scroll", "inventory_panel").change(0)

    def rm_inventory_inspection(item_id, zoom):
        item = rm_inventory.info(item_id)
        art, width, height = item.get("inspection", (item["art"], 1040, 1040))
        return art, int(width * zoom), int(height * zoom)

    def rm_inventory_zoom(delta=0, reset=False):
        get = lambda key: renpy.get_screen_variable(key,"inventory_panel")
        zoom = 1.0 if reset else max(.5,min(2.0,get("image_zoom")+delta))
        renpy.set_screen_variable("image_zoom",zoom,"inventory_panel")
        art, width, height = rm_inventory_inspection(get("selected_item"), zoom)
        get("image_x").change(max(0,(width-1900)/2))
        get("image_y").change(max(0,(height-980)/2))


screen inventory_panel(start_category="all"):
    modal True
    zorder 200
    default current_category = start_category
    default selected_item = None
    default grid_scroll = ui.adjustment()
    default detail_scroll = ui.adjustment()
    default inspect = False
    default image_zoom = 1.0
    default image_x = ui.adjustment()
    default image_y = ui.adjustment()
    $ rows = rm_inventory.rows(inventory, current_category)
    $ item = rm_inventory.selected(rows, selected_item)
    on "show" action If(selected_item is None, Function(rm_inventory_filter,start_category))

    if inspect and item:
        key "game_menu" action SetScreenVariable("inspect",False)
        key "mousedown_4" action Function(rm_inventory_zoom,.1)
        key "mousedown_5" action Function(rm_inventory_zoom,-.1)
        add Solid(RM_CARRY_BG)
        text item["name"] style "rm_carry_label" pos (100,40) size 80 color RM_CARRY_GOLD
        textbutton "返回" id "inventory_image_back" alt "返回背包" style "rm_carry_back" action SetScreenVariable("inspect",False)
        $ detail_art, art_width, art_height = rm_inventory_inspection(item["id"], image_zoom)
        viewport:
            id "inventory_image_viewport"
            pos (330,180) xysize (1900,980)
            xadjustment image_x yadjustment image_y
            draggable True
            arrowkeys True
            fixed:
                xysize (max(1900, art_width), max(980, art_height))
                add detail_art xysize (art_width, art_height) align (.5,.5)
        hbox:
            xalign .5 ypos 1256 spacing 32
            textbutton "缩小" id "inventory_zoom_out" style "rm_carry_button" action Function(rm_inventory_zoom,-.25)
            textbutton "还原" id "inventory_zoom_reset" style "rm_carry_button" action Function(rm_inventory_zoom,reset=True)
            textbutton "放大" id "inventory_zoom_in" style "rm_carry_button" action Function(rm_inventory_zoom,.25)
    else:
        key "game_menu" action Hide("inventory_panel")

        use rm_carry_stage("背包","backpack")
        textbutton "关闭" id "inventory_close" style "rm_carry_back" action Hide("inventory_panel")
        hbox:
            xpos 1026 ypos 78 spacing 40
            for key,label in rm_inventory.CATEGORIES:
                $ current = current_category == key
                button:
                    id ("inventory_category_"+key)
                    style "rm_carry_control"
                    xysize (206,102)
                    background (RM_CARRY_PAPER if current else "#e7efd100")
                    hover_background RM_CARRY_PAPER
                    action Function(rm_inventory_filter,key)
                    fixed:
                        text label style "rm_carry_label" size 36 align (.5,.46) color (RM_CARRY_INK if current else "#183933") hover_color RM_CARRY_INK
                        if current:
                            add Solid(RM_CARRY_GOLD) pos (18,92) xysize (170,8)

        if rows:
            viewport:
                id "inventory_grid"
                pos (1008,304) xysize (1452,914)
                yadjustment grid_scroll
                mousewheel True
                draggable True
                arrowkeys True
                pagekeys True
                vbox:
                    spacing 28
                    for row_index in range((len(rows)+3)//4):
                        hbox:
                            spacing 28
                            for col,cell in enumerate(rows[row_index*4:row_index*4+4]):
                                $ index = row_index*4 + col
                                $ chosen = item["id"] == cell["id"]
                                button:
                                    id ("inventory_item_%d" % index)
                                    style "rm_carry_control"
                                    xysize (342,438)
                                    background (RM_CARRY_GOLD if chosen else "#f8f4e9")
                                    hover_background (RM_CARRY_GOLD if chosen else "#caebe4")
                                    action Function(rm_inventory_choose,cell["id"])
                                    alt (cell["name"]+"，%d 件" % cell["count"])
                                    fixed:
                                        add Solid(RM_CARRY_FOCUS if chosen else RM_CARRY_TILE) pos (8,8) xysize (326,336)
                                        if cell.get("art") is not None:
                                            add rm_inventory_art(cell,268) pos (171,172) anchor (.5,.5)
                                        else:
                                            text cell["name"] style "rm_carry_label" size 34 xsize 290 text_align .5 pos (171,172) anchor (.5,.5) color RM_CARRY_INK
                                        text cell["name"] style "rm_carry_label" size 38 xsize 300 text_align .5 pos (171,382) anchor (.5,.5) color RM_CARRY_INK
                                        text ("×%d" % cell["count"]) style "rm_carry_label" size 32 color RM_CARRY_INK pos (318,320) anchor (1.0,1.0)
                                        if cell["id"] not in rm_inventory_seen:
                                            add Solid("#bd3825") pos (272,0) xysize (60,44)
                                            text "新" style "rm_carry_label" size 26 pos (302,20) anchor (.5,.5)
            if len(rows)>8:
                vbar:
                    id "inventory_scrollbar"
                    pos (2470,304) xysize (12,914)
                    base_bar "#90d9d2"
                    thumb RM_CARRY_GOLD
                    bar_invert True
                    thumb_offset 0
                    adjustment grid_scroll
        else:
            text "暂无物品" id "inventory_empty" style "rm_carry_label" color RM_CARRY_INK pos (1712,720) anchor (.5,.5)
            if current_category == "medicine" and story_hud_medicine_unlocked:
                text "可在药盒中查看处方药。" style "rm_carry_copy" color RM_CARRY_INK pos (1712,820) anchor (.5,.5)

        text ("共 %d 种物品" % len(rows)) style "rm_carry_copy" color "#24544e" pos (2270,1306) yanchor .5
        if item:
            $ has_art = item.get("art") is not None
            $ picture = rm_inventory_art(item,394) if has_art else None
            use rm_carry_detail(item["name"],"inventory_name",dict(rm_inventory.CATEGORIES)[item["category"]],picture,"持有 %d" % item["count"])
            viewport:
                id "inventory_details"
                pos (142,1018) xysize (704,150)
                yadjustment detail_scroll
                mousewheel True
                draggable True
                vbox:
                    spacing 8
                    text item["description"] style "rm_carry_body"
                    if item.get("source") or item.get("effect"):
                        add Solid("#26293236") xysize (704,3)
                    if item.get("source"):
                        text item["source"] style "rm_carry_body" color "#515661"
                    if item.get("effect"):
                        text item["effect"] style "rm_carry_body" color "#515661"
            button:
                id "inventory_preview"
                style "rm_carry_button"
                pos (96,1242)
                idle_background Frame(rm_sel_image("change-ink"),20,20)
                action [SetScreenVariable("inspect",True),Function(rm_inventory_zoom,reset=True)]
                sensitive has_art
                text "检视" style "rm_carry_button_text" color RM_CARRY_PAPER hover_color RM_CARRY_INK
            if item.get("verb"):
                button:
                    id "inventory_use"
                    style "rm_carry_button"
                    pos (448,1242)
                    idle_background Frame(rm_sel_image("change-cream"),20,20)
                    text item["verb"] style "rm_carry_button_text"
                    action NullAction()
                    sensitive False
                    alt (item["verb"]+"，"+rm_inventory.use_blocked_reason(item))
