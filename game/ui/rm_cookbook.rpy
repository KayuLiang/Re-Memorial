# In-window cookbook for the cooking action. The host supplies the live recipe
# table so recipe content remains owned by cooking_core.
screen rm_cookbook(back):
    default spec_filter = "全部"
    default selected_id = (RM_COOK_RECIPES[0]["id"] if RM_COOK_RECIPES else None)
    default page = 0

    $ specs = ["全部", "饮料", "甜品", "简餐", "盛宴"]
    $ filtered = [recipe for recipe in RM_COOK_RECIPES if spec_filter == "全部" or recipe.get("spec") == spec_filter]
    $ page_size = 10
    $ page_count = max(1, (len(filtered) + page_size - 1) // page_size)
    $ page = min(page, page_count - 1)
    $ shown = filtered[page * page_size:(page + 1) * page_size]
    $ recipe = next((row for row in shown if row["id"] == selected_id), None)
    $ recipe = recipe or (shown[0] if shown else None)
    $ selected_id = recipe["id"] if recipe else None
    $ mastery = rm_cooking_mastery.get(selected_id, {}) if selected_id else {}

    fixed:
        pos (15, 83)
        xysize (1166, 766)
        add Solid(RM_SEL_CYAN) pos (28, 25) xysize (162, 38)
        text "菜谱档案" style "rm_sel_label" color RM_SEL_INK size 27 xcenter 109 ycenter 44
        text "已知料理与熟练度" style "rm_kitchen_label" size 30 xpos 214 ycenter 44
        add Solid("#575a60") pos (28, 78) xysize (1110, 2)

        hbox:
            pos (28, 100)
            spacing 12
            for spec in specs:
                button:
                    id ("cookbook_spec_" + spec)
                    style "rm_sel_control"
                    xysize (132, 48)
                    background rm_kitchen_plate(RM_SEL_YELLOW if spec == spec_filter else RM_KITCHEN_TAB, 23)
                    hover_background rm_kitchen_plate(RM_SEL_CYAN,23)
                    action [SetLocalVariable("spec_filter", spec), SetLocalVariable("page", 0), SetLocalVariable("selected_id", next((recipe["id"] for recipe in RM_COOK_RECIPES if spec == "全部" or recipe.get("spec") == spec), None))]
                    text spec style "rm_kitchen_label" size 25 hover_color RM_SEL_INK align (.5, .5)

        if shown:
            vbox:
                pos (28, 170)
                xysize (1110, 505)
                spacing 7
                for entry in shown:
                    $ selected = entry["id"] == selected_id
                    button:
                        id ("cookbook_recipe_" + entry["id"])
                        style "rm_sel_control"
                        xysize (1110, 44)
                        background Solid(RM_SEL_YELLOW if selected else "#ffffff")
                        hover_background Solid(RM_SEL_CYAN)
                        action SetLocalVariable("selected_id", entry["id"])
                        text entry["name"] style "rm_sel_label" color RM_SEL_INK size 27 xpos 16 ycenter 22
                        text (entry.get("spec") or "待配置") style "rm_sel_copy" color (RM_SEL_INK if selected else RM_KITCHEN_MUTED) size 22 xpos 875 ycenter 22
                        text ("完成 {} 次".format(rm_cooking_mastery.get(entry["id"], {}).get("total", 0))) style "rm_sel_copy" color (RM_SEL_INK if selected else RM_KITCHEN_MUTED) size 21 xpos 957 ycenter 22
        else:
            text "此规格暂无菜谱。" style "rm_sel_label" color RM_KITCHEN_MUTED size 30 xcenter 583 ycenter 405

        if page_count > 1:
            button:
                id "cookbook_prev"
                style "rm_sel_control"
                pos (28, 697)
                xysize (176, 47)
                background rm_kitchen_plate(RM_KITCHEN_TAB,23)
                hover_background rm_kitchen_plate(RM_SEL_CYAN,23)
                sensitive page > 0
                action SetLocalVariable("page", page - 1)
                text "上一页" style "rm_kitchen_label" hover_color RM_SEL_INK size 25 align (.5, .5)
            text ("第 {} / {} 页".format(page+1,page_count)) style "rm_kitchen_label" size 25 xcenter 582 ycenter 721
            button:
                id "cookbook_next"
                style "rm_sel_control"
                pos (962, 697)
                xysize (176, 47)
                background rm_kitchen_plate(RM_KITCHEN_TAB,23)
                hover_background rm_kitchen_plate(RM_SEL_CYAN,23)
                sensitive page < page_count - 1
                action SetLocalVariable("page", page + 1)
                text "下一页" style "rm_kitchen_label" hover_color RM_SEL_INK size 25 align (.5, .5)

    fixed:
        pos (1210, 83)
        xysize (531, 766)
        add Solid(RM_SEL_YELLOW) pos (31, 25) xysize (182, 47)
        add rm_kitchen_icon("book-open-page-variant") xysize (31, 31) xpos 42 ycenter 48
        text "料理详情" style "rm_sel_label" color RM_SEL_INK size 25 xpos 82 ycenter 48
        if recipe:
            $ detail = recipe.get("food_text", {})
            $ description = detail.get("description") or recipe.get("description") or "暂无已审核简介。"
            $ natural_effect = detail.get("natural_effect") or "效果说明待配置。"
            text recipe["name"] style "rm_sel_label" color RM_SEL_INK size (48 if len(recipe["name"]) <= 7 else max(27, 270 // len(recipe["name"]))) xcenter 265 ycenter 118
            add Solid(RM_SEL_INK) pos (31, 155) xysize (469, 4)
            text (recipe.get("spec") or "规格待配置") style "rm_sel_label" color RM_SEL_INK size 27 xpos 31 ypos 177
            text ("已制作 {} 次".format(mastery.get("total", 0))) style "rm_sel_copy" size 24 xpos 342 ypos 178
            viewport:
                pos (31, 222)
                xysize (469, 403)
                mousewheel True
                draggable True
                scrollbars "vertical"
                vscrollbar_xsize 8
                vscrollbar_unscrollable "hide"
                vbox:
                    xsize 424
                    spacing 17
                    text "简介" style "rm_sel_label" color RM_SEL_INK size 29
                    text description style "rm_sel_copy" size 24
                    add Solid("#827f78") xsize 424 ysize 2
                    text "效果" style "rm_sel_label" color RM_SEL_INK size 29
                    text natural_effect style "rm_sel_copy" size 24
        else:
            text "暂无可查看料理。" style "rm_sel_label" color RM_SEL_INK size 34 xcenter 265 ycenter 350
        use rm_kitchen_cta("返回备料", back)
