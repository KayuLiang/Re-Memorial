# Story HUD entry points and shared data. Sticker artwork uses native 2560x1440 pixels.
define RM_HUD_LEFT = 64
define RM_HUD_RIGHT = 2496
define RM_HUD_TOP = 43
define RM_HUD_METERS_X = 576
define RM_HUD_TRACK_X = 640
define RM_HUD_TRACK_WIDTH = 720
define RM_HUD_ENERGY_WIDTH = 480
define RM_HUD_NAV_X = 2000
define RM_HUD_NAV_STEP = 112
define RM_HUD_SIDE_Y = 363
define RM_HUD_DIALOGUE_Y = 1067
define RM_HUD_IVORY = "#f3eee3"
define RM_HUD_INK = "#292923"

# Presentation inputs only. The story owns content; absent data stays absent.
default story_hud_date_text = ""
default story_hud_weekday_text = ""
default story_hud_hidden = False
default story_hud_quests = []
default story_hud_effects = []

init python:
    import re as rm_hud_re
    import math as rm_hud_math

    class RMHealthRing(renpy.Displayable):
        """Progress stroke only; keep the approved library heart and 85px bounds."""
        def __init__(self, fraction, **kwargs):
            super(RMHealthRing, self).__init__(**kwargs)
            self.fraction = fraction

        def render(self, width, height, st, at):
            result = renpy.Render(85, 85)
            canvas = result.canvas()
            if self.fraction > 0:
                steps = max(2, int(160 * self.fraction))
                radius = 29 * 85 / 64.0
                points = [(42.5 + radius * rm_hud_math.sin(2 * rm_hud_math.pi * self.fraction * i / steps),
                           42.5 - radius * rm_hud_math.cos(2 * rm_hud_math.pi * self.fraction * i / steps))
                          for i in range(steps + 1)]
                canvas.lines("#f3eee3", False, points, 3)
            return result

    def rm_hud_visible():
        return not (main_menu or opening_active or story_hud_hidden or rm_ui_test_skin_active or renpy.get_screen([
            "character_panel", "inventory_panel", "medicine_panel", "phone_panel",
            "phone_panel_background", "rm_test_console", "rm_hud_details",
            "attribute_check_roll_animation",
            "attribute_check_result", "story_centered_mask", "story_centered_say",
            "rm_test_pending_die_choice", "rm_test_pending_card_choice", "rm_test_pending_face_choice",
        ]) or (not rm_check_plan_hud_active and renpy.get_screen("attribute_dice_select")))

    def rm_hud_sync_story_time(time_text):
        # Read the timestamp already authored by the story; no invented calendar.
        match = rm_hud_re.search(r"(\d+)月(\d+)日\s+星期([一二三四五六日天]).*?(\d{1,2})[：:](\d{2})", time_text)
        if match:
            month, day, weekday, hour, minute = match.groups()
            store.story_hud_date_text = "{}月{}日".format(int(month), int(day))
            store.story_hud_weekday_text = "周" + weekday
            store.current_time_minutes = int(hour) * 60 + int(minute)

    def rm_hud_clock_data():
        player = rm_ensure_player()
        if rm_test_flow_active:
            count, index = rm_core.action_clock_progress(player)
            return ("", "周" + "一二三四五六日"[(player.weekday - 1) % 7], rm_test_day,
                    count, index)
        # Punched holes count action rounds only; meals/decisions are given by dialogue.
        count, index = rm_core.action_clock_progress(player) if player.current_time_slot is not None else (0, 0)
        return (story_hud_date_text, story_hud_weekday_text, player.day, count, index)

    def rm_hud_fraction(value, maximum):
        return max(0.0, min(1.0, float(value) / maximum)) if maximum > 0 else 0.0

    def rm_sticker_flag(slot, suffix=""):
        # Extend the fabric above the emblem and below the caption independently.
        art = rm_sticker_art("flag-{}{}".format(slot, suffix), 96, 147)
        return Composite((96, 192),
            (0, 0), Transform(Crop((0, 0, 96, 2), art), xysize=(96, 139)),
            (0, 21), Crop((0, 0, 96, 93), art),
            (0, 138), Crop((0, 93, 96, 54), art))

screen rm_flat_status():
    if rm_hud_visible() and story_hud_status_unlocked:
        add Solid("#ffe34d") xysize (2560, 128)
        use rm_sticker_meters


screen rm_top_cassette():
    # Only the cassette crosses the blank left end of the desk header.
    zorder (231 if rm_check_plan_hud_active else 191)
    if rm_hud_visible() and story_hud_status_unlocked:
        $ date_text, weekday_text, day_number, round_count, round_index = rm_hud_clock_data()
        use rm_hud_clock(date_text, weekday_text, day_number, round_count, round_index)


screen rm_hud_clock(date_text, weekday_text, day_number, round_count, round_index):
    use rm_sticker_clock(date_text, weekday_text, day_number, round_count, round_index)


screen rm_flat_navigation():
    if rm_hud_visible():
        # Fixed slots unlock from right to left as the story progresses.
        if "手机" in inventory:
            use rm_hud_nav_item(0, "device-mobile", "手机", Show("phone_panel"))
        elif story_hud_status_unlocked:
            use rm_hud_locked_nav_item(0, "device-mobile")
        if story_hud_medicine_unlocked:
            use rm_hud_nav_item(1, "pill", "药盒", Show("medicine_panel"))
        elif story_hud_status_unlocked:
            use rm_hud_locked_nav_item(1, "pill")
        if story_hud_inventory_unlocked:
            use rm_hud_nav_item(2, "backpack", "背包", Show("inventory_panel"))
        elif story_hud_status_unlocked:
            use rm_hud_locked_nav_item(2, "backpack")
        if story_hud_character_panel_unlocked:
            use rm_hud_nav_item(3, "dice-five", "骰组", Show("character_panel", start_tab="dice"))
            use rm_hud_nav_item(4, "user-square", "人物", Show("character_panel"))
        elif story_hud_status_unlocked:
            use rm_hud_locked_nav_item(3, "dice-five")
            use rm_hud_locked_nav_item(4, "user-square")
        $ selector = renpy.get_screen("rm_test_schedule_select")
        if rm_test_flow_active and (not selector or selector.scope.get("folded")):
            textbutton "操作台" pos (1684, 240) style "rm_hud_text_button" action Show("rm_test_console")


screen rm_hud_nav_item(slot, icon, caption, target):
    imagebutton:
        id ("hud_nav_" + icon)
        pos (RM_HUD_NAV_X + slot * RM_HUD_NAV_STEP, 0)
        xysize (96, 192)
        idle rm_sticker_flag(slot)
        hover rm_sticker_flag(slot, "-hover")
        action target
        alt caption


screen rm_hud_locked_nav_item(slot, icon):
    # Static artwork: locked slots have no action and cannot receive focus.
    fixed:
        id ("hud_locked_" + icon)
        pos (RM_HUD_NAV_X + slot * RM_HUD_NAV_STEP, 0)
        xysize (96, 192)
        add rm_sticker_flag(slot, "-locked")
        add rm_sticker_art("lock-flag", 123, 76) xcenter 48 ycenter 58


screen rm_flat_sides():
    if rm_hud_visible() and story_hud_status_unlocked:
        use rm_sticker_quests
        use rm_sticker_status


screen rm_hud_details(title, rows):
    modal True
    zorder 210
    key "game_menu" action Hide("rm_hud_details")
    use modal_dim_background
    frame:
        xalign .5
        yalign .5
        xysize (1013, 880)
        background RM_HUD_IVORY
        padding (43, 37)
        vbox:
            spacing 32
            hbox:
                xfill True
                text title size 43 color RM_HUD_INK
                textbutton "关闭" text_size 32 xalign 1.0 action Hide("rm_hud_details")
            viewport:
                ysize 693
                xfill True
                mousewheel True
                draggable True
                scrollbars "vertical"
                vbox:
                    spacing 32
                    for row in rows:
                        text row.get('title', row.get('label', '')) size 32 color RM_HUD_INK
                        text row.get('tooltip', row.get('description', '')) size 21 color RM_HUD_INK


style rm_hud_white_text is gui_text:
    size 35
    color "#f3eee3"
    outlines [(1, "#292923c0", 0, 1)]

style rm_hud_text_button is button:
    background None
    hover_background None
    padding (0, 5)
    yminimum 53

style rm_hud_text_button_text is rm_hud_white_text:
    hover_color "#d9c991"
    size 32
