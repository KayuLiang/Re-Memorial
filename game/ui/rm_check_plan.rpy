init python:
    def rm_check_plan_title(plan, check_header):
        if not plan:
            return check_header
        title = RM_HAND[plan["card"]][0]
        item = plan.get("item")
        return title+" · "+rm_check_book_name(item) if item else title

    def rm_check_book_name(item):
        return item.get("name") or item.get("title") or "阅读材料"

    def rm_check_plan_place(plan):
        return RM_PLACES[plan["place"]]["name"] if plan else "当前情境"

    def rm_check_plan_cards_data(plan, header):
        if not plan:
            return [dict(kind="person", title="检定情境", code="", word="PLAN", group="当前情境",
                         art="images/sprites/fro/spr_fro_casual_default.png", caption=header,
                         body=header, short="", note="")]
        current = rm_action_location or RM_SCENE_SITES.get(rm_actual_rest_location()[0],"家")
        cards = [rm_sel_place_card_data(plan["place"], "当前地点" if plan["place"]==current else "计划前往"),
                 rm_sel_action_card_data(plan["card"])]
        if plan.get("item"):
            cards.append(rm_media_card_data(plan["item"], plan["card"]))
        return cards

    def rm_check_plan_rows(plan, header, thought):
        if not plan:
            return [("弗洛的想法" if thought else "检定情境",header,thought or "")]
        place = RM_PLACES[plan["place"]]
        effect = place.get("effect")
        action = RM_HAND[plan["card"]]
        rows = [("场地效果",place["name"]+"  "+effect[0]+" "+effect[1],effect[2]+effect[3]) if effect else ("地点",place["name"],place["info"]),
                ("本次行动",action[0],action[4])]
        if plan.get("item"):
            book = plan["item"]
            if plan["card"] == "television" or book.get("default"):
                rows.append(("本次内容", rm_check_book_name(book), book.get("description", "")))
            else:
                rows.append(("阅读材料",rm_check_book_name(book),"已解锁 %d 条信息"%rm_ensure_player().book_nodes_unlocked.get(book["id"],0)))
        return rows

screen rm_check_plan_face(data):
    use rm_card(data, detail=False)

screen rm_check_plan_cards(plan, header):
    $ cards = rm_check_plan_cards_data(plan,header)
    for j,data in enumerate(cards):
        $ shift = j-(len(cards)-1)*.5
        fixed:
            xysize RM_CARD_HAND
            at Transform(rotate=6*shift,rotate_pad=False,xcenter=int(173+shift*35),ycenter=266)
            use rm_check_plan_face(data)

screen rm_check_plan_pile(plan, header, plan_open):
    if not plan_open:
        use rm_check_plan_cards(plan,header)
    button:
        id "check_plan_open"
        style "rm_sel_control"
        pos (15,85) xysize (320,363)
        action SetScreenVariable("plan_open", True)
        hovered SetScreenVariable("plan_open", True)
        alt "查看行动组合" 

transform rm_check_plan_spread(shift):
    subpixel True
    rotate_pad False
    xcenter int(573+shift*35)
    ycenter 533
    rotate 6*shift
    easeout .23 xcenter 567 ycenter int(720+shift*392) rotate 0

screen rm_check_plan_open(plan, header, thought):
    $ close = SetScreenVariable("plan_open",False)
    $ cards = rm_check_plan_cards_data(plan,header)
    key "game_menu" action close
    add Solid("#141519e8")
    button:
        id "check_plan_close"
        style "rm_sel_control"
        xysize (2560,1440)
        action close
        alt "返回骰组"
    for i,data in enumerate(cards):
        $ shift = i-(len(cards)-1)*.5
        fixed:
            xysize RM_CARD_HAND
            if _preferences.transitions:
                at rm_check_plan_spread(shift)
            else:
                xcenter 567 ycenter int(720+shift*392)
            use rm_check_plan_face(data)
    $ rows = rm_check_plan_rows(plan,header,thought)
    for i,(kind,heading,body) in enumerate(rows):
        vbox:
            xpos 800 ycenter int(720+(i-(len(rows)-1)*.5)*392)
            spacing 13
            text kind style "rm_sel_label" size 26 color RM_SEL_YELLOW
            text heading style "rm_sel_label" size 44 color RM_SEL_PAPER
            text body style "rm_sel_copy" size 30 color "#f0ece2" xsize 1030
    # Keep the hover region fixed as the cards fan out.
    mousearea:
        pos (415,352) xysize (320,363)
        unhovered close

