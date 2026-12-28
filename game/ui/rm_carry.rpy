# The inventory and prescription share navigation, detail and action positions.
define RM_CARRY_INK = "#1c2028"
define RM_CARRY_PAPER = "#f8f4e9"
define RM_CARRY_GOLD = "#ffdf51"
define RM_CARRY_CYAN = "#74efe1"
define RM_CARRY_NUMBER = "gui/hud_sticker/fonts/BarlowCondensed-BlackItalic.ttf"

define RM_CARRY_BG = "#d8ebd2"
define RM_CARRY_TILE = "#f8f4e9"
define RM_CARRY_FOCUS = "#caebe4"

style rm_carry_label is default:
    font RM_STICKER_BLACK
    size 50
    bold False
    color RM_CARRY_PAPER
    outlines []
    line_spacing 0

style rm_carry_copy is rm_carry_label:
    font RM_STICKER_BOLD
    size 40
    line_spacing 6

style rm_carry_body is rm_carry_copy:
    color RM_CARRY_INK
    line_spacing 10

style rm_carry_control is button:
    padding (0,0)
    background None
    hover_background None
    insensitive_background None

style rm_carry_button is rm_carry_control:
    background Frame(rm_sel_image("change-yellow"),20,20)
    hover_background Frame(rm_sel_image("change-cyan"),20,20)
    insensitive_background Frame(Transform(rm_sel_image("change-cream"),alpha=.22),20,20)
    xysize (320,96)

style rm_carry_button_text is rm_carry_label:
    align (.5,.5)
    color RM_CARRY_INK
    insensitive_color "#cbcacf"
    size 44

style rm_carry_back is rm_carry_button:
    pos (2232,78)
    xysize (232,76)
    idle_background Frame(rm_sel_image("change-cream"),20,20)

style rm_carry_back_text is rm_carry_button_text:
    size 40

init -16 python:
    renpy.register_shader("rememorial.carry_gradient",
        variables="""
            uniform sampler2D tex0;
            attribute vec2 a_tex_coord;
            varying vec2 v_tex_coord;
        """,
        vertex_300="""
            v_tex_coord = a_tex_coord;
        """,
        fragment_300="""
            float t = clamp(v_tex_coord.x * 0.82 + (1.0 - v_tex_coord.y) * 0.12, 0.0, 1.0);
            vec3 cyan = vec3(0.42, 0.79, 0.78);
            vec3 yellow = vec3(0.91, 0.89, 0.59);
            gl_FragColor = vec4(mix(cyan, yellow, smoothstep(0.0, 1.0, t)), 1.0);
        """,
    )

transform rm_carry_gradient:
    mesh True
    shader "rememorial.carry_gradient"

screen rm_carry_stage(title, glyph):
    add Solid("#ffffff") at rm_carry_gradient
    add ("gui/hud_flat/"+glyph+"_ink.svg") pos (92,96) xysize (86,86)
    text title style "rm_carry_label" size 84 color RM_CARRY_INK pos (210,138) yanchor .5

screen rm_carry_detail(caption, widget_id, category, art, quantity):
    fixed:
        pos (92,304) xysize (804,874)
        add Solid("#c8eee8") xysize (804,542)
        add Solid(RM_CARRY_PAPER) ypos 530 xysize (804,344)
        add Solid(RM_CARRY_GOLD) pos (-22,482) xysize (530,112)
        text caption id widget_id style "rm_carry_label" size 56 color RM_CARRY_INK pos (42,538) yanchor .5 xmaximum 444
        if art is not None:
            add art pos (402,256) anchor (.5,.5)
        else:
            text "图片待补" style "rm_carry_copy" pos (402,256) anchor (.5,.5)
        text category style "rm_carry_copy" color "#24544e" pos (50,644) size 38
        text quantity style "rm_carry_label" color "#24544e" pos (752,672) anchor (1.0,1.0) size 42
