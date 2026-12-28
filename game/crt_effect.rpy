# Reusable CRT filter. Call with:
# show screen crt_effect
# hide screen crt_effect

default persistent.crt_effect_enabled = True

define crt_scroll_speed = 18.0
define crt_overscan = 32
define crt_mode_settings = {
    "subtle": {
        "scanline": 0.24,
        "noise": 0.18,
        "flicker": 0.012,
        "jitter": 0,
    },
    "interference": {
        "scanline": 0.46,
        "noise": 0.34,
        "flicker": 0.045,
        "jitter": 11,
    },
    "shutdown": {
        "scanline": 0.82,
        "noise": 0.80,
        "flicker": 0.18,
        "jitter": 29,
    },
}

init python:
    def set_crt_effect_enabled(enabled):
        persistent.crt_effect_enabled = bool(enabled)
        renpy.restart_interaction()

image crt_noise_cycle:
    "images/effects/crt_noise_01.png"
    pause 0.09
    "images/effects/crt_noise_02.png"
    pause 0.08
    "images/effects/crt_noise_03.png"
    pause 0.11
    repeat

transform crt_scanline_scroll(speed=18.0):
    subpixel True
    ypos -config.screen_height
    linear speed ypos 0
    repeat

transform crt_flicker(strength=0.025):
    alpha 0.0
    pause 0.70
    linear 0.04 alpha strength
    linear 0.08 alpha 0.0
    pause 1.15
    linear 0.03 alpha strength * 0.6
    linear 0.06 alpha 0.0
    repeat

transform crt_horizontal_jitter(amount=0):
    xoffset 0
    choice:
        pause 0.08
        linear 0.02 xoffset amount
        linear 0.03 xoffset -amount
        linear 0.02 xoffset 0
    choice:
        pause 0.18
    repeat

# The scanlines belong to the glass. Lose them as the print leaves the tube.
transform opening_crt_release:
    pos (0, 0)
    zoom 1.0
    alpha 1.0
    pause 0.54
    linear 0.52 alpha 0.0


screen crt_effect(mode="subtle"):
    modal False
    # Cover the documents (20), leaving memories (30) and dialogue (100) clear.
    zorder (21 if opening_active else 1000)

    $ settings = crt_mode_settings.get(mode, crt_mode_settings["subtle"])

    if opening_active and mode != "shutdown":
        # The source bars are only 14% opaque. Use dark scanlines on the tube.
        $ settings = dict(settings, scanline=0.62 if mode == "subtle" else 0.84)

    if persistent.crt_effect_enabled:
        fixed:
            if opening_active:
                if mode == "shutdown":
                    at opening_crt_release
                elif renpy.get_screen("opening_identity_document"):
                    at opening_press_view(opening_press_scale(), glass=True)
                else:
                    at opening_monitor_content
            xsize config.screen_width
            ysize config.screen_height
            clipping True

            fixed:
                xsize config.screen_width + crt_overscan * 2
                ysize config.screen_height
                xpos -crt_overscan
                at crt_horizontal_jitter(settings["jitter"])

                add "images/effects/crt_scanlines.png":
                    xsize config.screen_width + crt_overscan * 2
                    ysize config.screen_height * 2
                    alpha settings["scanline"]
                    at crt_scanline_scroll(crt_scroll_speed)
                    if opening_active:
                        matrixcolor TintMatrix("#100c08")

                add "crt_noise_cycle":
                    xsize config.screen_width + crt_overscan * 2
                    ysize config.screen_height
                    alpha settings["noise"]

                add Solid("#ffffff"):
                    xsize config.screen_width + crt_overscan * 2
                    ysize config.screen_height
                    at crt_flicker(settings["flicker"])
                    if opening_active:
                        matrixcolor TintMatrix("#23170b")
