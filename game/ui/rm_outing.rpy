default rm_outing_state = None

init -8 python:
    from game.systems import rm_outing

    def rm_outing_available(entry):
        return rm_outing.available(entry)

    def rm_outing_title(entry):
        return rm_outing.title(entry)

    def rm_outing_start(origin, destination):
        store.rm_outing_state = rm_outing.start(origin, destination)
        return store.rm_outing_state

    def rm_outing_visit(destination):
        store.rm_outing_state = rm_outing.visit(store.rm_outing_state, destination)
        return store.rm_outing_state

    def rm_outing_return_home():
        store.rm_outing_state = rm_outing.return_home(store.rm_outing_state)
        return store.rm_outing_state

    def rm_outing_summary():
        return rm_outing.summary(store.rm_outing_state)

screen rm_outing_receipt(summary):
    modal True
    zorder 200
    key "K_ESCAPE" action Return("home" if summary["can_continue"] else "done")
    add Solid("#101a20be")
    $ place = summary["visited"][-1]
    $ more = summary["can_continue"]
    $ round_trip = summary["returned_home"]
    fixed:
        xcenter 1280 ycenter 720
        xysize (1350, 756)
        add Solid(RM_SEL_INK)
        add Solid(RM_SEL_PAPER) pos (12, 12) xysize (1326, 732)
        fixed:
            pos (72,66)
            xysize RM_CARD_DETAIL
            use rm_card(rm_sel_place_card_data(place), detail=True)
        fixed:
            pos (560,66)
            xysize (714,624)
            add Solid(RM_SEL_YELLOW) xysize (220,58)
            text ("外出" + rm_outing_title(place) if round_trip else "本轮到访") style "rm_sel_label" size 36 color RM_CARD_INK xcenter 110 ycenter 29
            if not round_trip:
                text ("%d / %d 家" % (len(summary["visited"]),summary["limit"])) style "rm_sel_label" size 36 color RM_CARD_INK xalign 1.0 ycenter 29
            vbox:
                ypos 92
                spacing 10
                for i, stop in enumerate(summary["visited"]):
                    text ("%02d    %s" % (i+1, RM_PLACES[stop]["name"])) style "rm_sel_label" size 34 color RM_CARD_INK
            add Solid("#a9aaa5") ypos 308 xysize (714,2)
            text ("诊疗项目尚未开放。本次行程结束后自动回家。" if place in rm_outing.HOSPITALS else "参观结束后自动回家。" if round_trip else "商品购买尚未开放。可以继续逛店，也可以现在回家。" if more else "本轮逛店次数已用完。下一轮从这里出发。") style "rm_sel_copy" size 31 xsize 700 ypos 342
            if more:
                use rm_sel_cta("继续逛店", Return("continue"), 0, 536)
                button:
                    id "outing_home"
                    style "rm_sel_control"
                    pos (452,536)
                    xysize (262,77)
                    background Frame(rm_sel_image("pill-ink"),36,36)
                    hover_background Frame(rm_sel_image("pill-cyan"),36,36)
                    action Return("home")
                    text "回家" style "rm_sel_label" hover_color RM_SEL_INK size 32 align (.5,.5)
            else:
                use rm_sel_cta("结束本轮", Return("done"), 0, 536)

label rm_outing_flow(origin, destination):
    $ rm_outing_start(origin, destination)
    while True:
        $ rm_outing_view = rm_outing_summary()
        call screen rm_outing_receipt(rm_outing_view)
        $ rm_outing_choice = _return
        if rm_outing_choice == "continue" and rm_outing_view["can_continue"]:
            call screen rm_test_schedule_select(outing=True)
            if _return:
                $ rm_outing_visit(_return)
        elif rm_outing_choice == "home":
            $ rm_outing_return_home()
            return rm_outing_state["current_place"]
        else:
            return rm_outing_state["current_place"]
