# V18 city-model archive. These render assets are informational only. Travel,
# action availability, and story unlocks remain owned by the action selector.
define RM_CITY_MODEL_DIR = "gui/city_models/"
define RM_CITY_MODEL_INK = "#14262d"
define RM_CITY_MODEL_PAPER = "#f8f4e9"
define RM_CITY_MODEL_YELLOW = "#ffdf51"
define RM_CITY_MODEL_CYAN = "#73efe1"
define RM_CITY_MODEL_MUTED = "#69737b"

init python:
    RM_CITY_MODEL_REGIONS = (
        ("berlin", "全城", "01_Berlin.png", "斯普利河畔", "全城白模与主要地标。"),
        ("campus", "大学城", "02_University.png", "大学城", "教学楼、图书馆、艺术中心与体育设施。"),
        ("twelfth", "第十二街", "03_Twelfth.png", "第十二街", "家、便利店、内院与南园湖。"),
        ("soho", "苏活", "04_Soho.png", "苏活商店街", "超市、三层室内集市与步行街。"),
    )
    RM_CITY_MODEL_FEATURES = {
        "berlin": (
            ("fair", "白鸥湾游乐园", "01_Berlin_fair.png", "河湾游乐园与园区配套。"),
            ("island", "博物馆岛", "01_Berlin_island.png", "展馆群与附近轨道站。"),
            ("rest", "芦苇湾疗养院", "01_Berlin_rest.png", "主楼与七栋山居。"),
            ("theatre", "大剧院", "01_Berlin_theatre.png", "U6 大剧院站附近的独立建筑。"),
        ),
        "campus": (("art", "大学艺术中心", "02_University_art.png", "礼堂、办公室、排练厅与琴房。"),),
        "twelfth": (),
        "soho": (
            ("floor1", "室内集市 · 1F", "04_Soho_floor1.png", "一层选店视图。"),
            ("floor2", "室内集市 · 2F", "04_Soho_floor2.png", "二层选店视图。"),
            ("floor3", "室内集市 · 3F", "04_Soho_floor3.png", "三层选店视图。"),
        ),
    }
    RM_CITY_MODEL_PLACE_REGION = {
        "家": "twelfth", "第十二街": "twelfth", "十二号公园": "twelfth",
        "大学城": "campus", "市立图书馆": "campus", "教学楼": "campus", "大学艺术中心": "campus",
        "苏活商店街": "soho", "苏活室内集市": "soho", "超市": "soho",
    }

    def rm_city_model_region_for_place(place):
        return RM_CITY_MODEL_PLACE_REGION.get(place, "berlin")

    def rm_city_model_region(region_id):
        return next((row for row in RM_CITY_MODEL_REGIONS if row[0] == region_id), RM_CITY_MODEL_REGIONS[0])

    def rm_city_model_feature(region_id, feature_id):
        return next((row for row in RM_CITY_MODEL_FEATURES.get(region_id, ()) if row[0] == feature_id), None)

screen rm_city_models(place="家", close=Return()):
    zorder 290
    modal True
    default region_id = rm_city_model_region_for_place(place)
    default feature_id = None

    $ region = rm_city_model_region(region_id)
    $ feature = rm_city_model_feature(region_id, feature_id)
    $ image_name = feature[2] if feature else region[2]
    $ heading = feature[1] if feature else region[3]
    $ description = feature[3] if feature else region[4]

    key "K_ESCAPE" action close
    key "game_menu" action close
    add Solid("#101a20d9")
    frame:
        pos (120, 76)
        xysize (2320, 1288)
        background Solid(RM_CITY_MODEL_PAPER)
        padding (0, 0)
        fixed:
            add Solid(RM_CITY_MODEL_INK) xysize (2320, 116)
            text "城市模型档案" id "city_models_title" color RM_CITY_MODEL_PAPER size 44 xpos 70 ycenter 58
            text "所选地点  [place]" id "city_models_place" color "#cdd6d2" size 24 xpos 440 ycenter 58
            textbutton "关闭" id "city_models_close" style "rm_sel_control" pos (2110, 24) xysize (140, 68) action close background Solid(RM_CITY_MODEL_YELLOW) hover_background Solid(RM_CITY_MODEL_CYAN) text_color RM_CITY_MODEL_INK text_size 28 text_xalign .5 text_yalign .5

            hbox:
                pos (70, 150)
                spacing 16
                for tab_id, tab_label, tab_image, tab_heading, tab_description in RM_CITY_MODEL_REGIONS:
                    $ selected = tab_id == region_id
                    textbutton tab_label:
                        style "rm_sel_control"
                        id ("city_models_region_" + tab_id)
                        xysize (220, 64)
                        action [SetScreenVariable("region_id", tab_id), SetScreenVariable("feature_id", None)]
                        background Solid(RM_CITY_MODEL_YELLOW if selected else "#d9ddd5")
                        hover_background Solid(RM_CITY_MODEL_CYAN)
                        text_color RM_CITY_MODEL_INK
                        text_size 28
                        text_xalign .5
                        text_yalign .5

            frame:
                pos (70, 244)
                xysize (1510, 850)
                background Solid("#dce0d8")
                padding (0, 0)
                add RM_CITY_MODEL_DIR + image_name xalign .5 yalign .5 fit "contain"

            fixed:
                pos (1640, 244)
                xysize (610, 850)
                add Solid("#edf0e8") xysize (610, 850)
                text heading id "city_models_heading" color RM_CITY_MODEL_INK size 40 xpos 36 ypos 36
                text description id "city_models_description" color RM_CITY_MODEL_MUTED size 27 xsize 538 xpos 36 ypos 108
                add Solid("#a7afa9") pos (36, 196) xysize (538, 2)
                text "模型视图" color RM_CITY_MODEL_INK size 28 xpos 36 ypos 230
                vbox:
                    pos (36, 280)
                    spacing 14
                    textbutton "区域总览":
                        style "rm_sel_control"
                        ysize 68
                        id "city_models_overview"
                        xsize 538
                        action SetScreenVariable("feature_id", None)
                        background Solid(RM_CITY_MODEL_YELLOW if feature is None else "#ffffff")
                        hover_background Solid(RM_CITY_MODEL_CYAN)
                        text_color RM_CITY_MODEL_INK
                        text_size 26
                        text_xpos 22
                        text_yalign .5
                    for detail_id, detail_label, detail_image, detail_description in RM_CITY_MODEL_FEATURES.get(region_id, ()):
                        textbutton detail_label:
                            style "rm_sel_control"
                            ysize 68
                            id ("city_models_feature_" + detail_id)
                            xsize 538
                            action SetScreenVariable("feature_id", detail_id)
                            background Solid(RM_CITY_MODEL_YELLOW if detail_id == feature_id else "#ffffff")
                            hover_background Solid(RM_CITY_MODEL_CYAN)
                            text_color RM_CITY_MODEL_INK
                            text_size 26
                            text_xpos 22
                            text_yalign .5
                text "模型仅供查看，不改变地点、时间或行动。" color RM_CITY_MODEL_MUTED size 21 xsize 538 xpos 36 ypos 770
