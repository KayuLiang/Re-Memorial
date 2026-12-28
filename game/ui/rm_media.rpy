# Content selection for reading and television.  This replaces the retired
# material-card slot.  Entries are data only: authored story content is added
# here once it exists, without changing the action selector.

default rm_media_material = None

init -8 python:
    # Deliberately empty until the story supplies a real book, tape, or program.
    # Each future entry uses `schedule`, `id`, `name`, `description`, and may use
    # `item_id` to require a matching item in the player's inventory.
    RM_MEDIA_LIBRARY = ()

    def rm_media_default(schedule):
        if schedule == "reading":
            return dict(schedule=schedule, id="free_reading", kind="review", name="自由阅读",
                        description="随手读点东西，进行一次智力检定。", mood_base=-5,
                        target_modifier=0, default=True)
        if schedule == "television":
            return dict(schedule=schedule, id="default_television", kind="program", name="普通电视节目",
                        description="随便看看电视，进行一次智力检定。", default=True)
        raise ValueError("Unknown media schedule: {!r}".format(schedule))

    def rm_media_options(schedule, inventory_items=None):
        inventory_items = set(inventory_items if inventory_items is not None
                              else getattr(renpy.store, "inventory", ()))
        rows = [rm_media_default(schedule)]
        for entry in RM_MEDIA_LIBRARY:
            if entry.get("schedule") != schedule:
                continue
            required = entry.get("item_id")
            if required and required not in inventory_items:
                continue
            rows.append(dict(entry))
        return rows

    def rm_media_icon(schedule):
        return "book-open" if schedule == "reading" else "television"

    def rm_media_action_name(schedule):
        return "阅读" if schedule == "reading" else "看电视"

    def rm_media_card_data(option, schedule):
        group = "阅读内容" if schedule == "reading" else "观看内容"
        return dict(kind="item", title=option.get("name") or option.get("title", "阅读材料"), code="", word=("READ" if schedule == "reading" else "WATCH"),
                    group=group, art=RM_SEL + "icons/" + rm_media_icon(schedule) + "-fill.svg",
                    caption="普通节目" if schedule=="television" else "阅读材料", body=option.get("description", ""),
                    short=("默认内容" if option.get("default") else "持有内容"), note="")

screen rm_media_picker(schedule):
    modal True
    zorder 610
    default picked = rm_media_material if (rm_media_material or {}).get("schedule") == schedule else rm_media_default(schedule)
    $ options = rm_media_options(schedule)
    $ choose = Return(picked)
    $ cancel = Return(False)
    key "game_menu" action cancel
    key "K_ESCAPE" action cancel
    add Solid("#17252be8")
    fixed:
        pos (544, 206)
        xysize (1472, 862)
        add rm_sel_image("window") pos (-8, -8) xysize (1488, 878)
        add rm_sel_image("title") pos (0, 0) xysize (576, 72)
        text ("选择" + rm_media_action_name(schedule) + "内容") style "rm_sel_label" size 40 xpos 56 ycenter 35
        text ("当前可用  %02d" % len(options)) style "rm_sel_copy" size 23 color RM_SEL_PAPER xanchor 1.0 xpos 1408 ycenter 37
        text ("选择已有的书，或自由阅读。" if schedule=="reading" else "选择已有的录像带，或观看普通节目。") style "rm_sel_copy" size 25 color RM_SEL_PAPER xpos 58 ypos 102
        viewport:
            pos (58, 184)
            xysize (816, 492)
            mousewheel True
            draggable True
            hbox:
                spacing 32
                pos (8,8)
                for option in options:
                    $ selected = picked and picked["id"] == option["id"]
                    button:
                        id ("media_option_" + option["id"])
                        style "rm_sel_control"
                        xysize RM_CARD_HAND
                        action SetScreenVariable("picked", dict(option))
                        fixed:
                            use rm_card(rm_media_card_data(option, schedule), detail=False)
                            if selected:
                                add Frame(RM_CARD_ROOT + "focus.png", 20, 20) pos (-4, -4) xysize (216, 320)
        fixed:
            pos (952, 92)
            xysize RM_CARD_DETAIL
            use rm_card(rm_media_card_data(picked, schedule), detail=True)
        button:
            id "media_cancel"
            style "rm_sel_control"
            pos (58, 734)
            xysize (264, 78)
            action cancel
            background Frame(rm_sel_image("pill-cream"), 40, 40)
            hover_background Frame(rm_sel_image("pill-cyan"), 40, 40)
            text "返回" style "rm_sel_label" size 30 color RM_SEL_INK align (.5, .5)
        button:
            id "media_confirm"
            style "rm_sel_control"
            pos (858, 734)
            xysize (556, 78)
            action choose
            background Frame(rm_sel_image("pill-yellow"), 40, 40)
            hover_background Frame(rm_sel_image("pill-cyan"), 40, 40)
            text "确认" style "rm_sel_label" size 32 color RM_SEL_INK align (.5, .5)
