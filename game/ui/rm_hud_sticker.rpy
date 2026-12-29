# Approved 2560x1440 HUD: native text, actions and live values over exported art.
define RM_STICKER = "gui/hud_sticker/"
define RM_STICKER_BOLD = "gui/hud_sticker/fonts/NotoSansSC-Bold.otf"
define RM_STICKER_BLACK = "gui/hud_sticker/fonts/NotoSansSC-Black.ttf"
define RM_STICKER_DATE = "gui/hud_sticker/fonts/ReMemorialDateStudy-Regular.ttf"
define RM_STICKER_NUMBER = "gui/hud_sticker/fonts/BarlowCondensed-BlackItalic.ttf"
default story_hud_end_time_text = ""

init python:
    def rm_sticker_art(name, width, height):
        return Transform(RM_STICKER + name + ".png", xysize=(width, height))

    def rm_sticker_number(value):
        return "{:g}".format(value)

    # The A+B gauges use 1920-design coordinates. Render the moving ink at
    # 3x before fitting it into the 2560-wide game canvas.
    def rm_sticker_mood_x(value):
        return 214 * (max(-100, min(100, value)) + 100) / 200.0

    def rm_dash_signal(canvas, value):
        x = rm_sticker_mood_x(value)
        rate = max(0, min(1, (x - 107 + 8.5) / 17.0))
        share = rate * rate * (3 - 2 * rate)
        points = [(3, 78)]
        for origin, intensity in ((x - 56, share), (x + 56, 1 - share)):
            if intensity <= 0:
                continue
            amp = (11 + abs(value) * .04) * intensity
            for dx, dy in ((-43,0), (-32,-.17), (-22,.14), (-16,.14), (-6,-1.54),
                           (5,.63), (14,-.43), (25,0), (40,0)):
                points.append((round(3 * (origin + dx + 4)), round(3 * (26 + dy * amp))))
        points.append((663, 78))
        for ink, width in (("#ff3023", 33), ("#75fbe2", 12)):
            canvas.lines(ink, False, points, width)
            for p in points[1:-1]:
                canvas.circle(ink, p, width // 2)

    def rm_dash_energy(canvas, value, cap, locked):
        # Tilt the wells and cells together, leaving the lock upright.
        def well(x, width, h, radius, ink):
            points = []
            for cx, cy, angle in ((x + width - radius, -h + radius, -90),
                                  (x + width - radius, h - radius, 0),
                                  (x + radius, h - radius, 90), (x + radius, -h + radius, 180)):
                for i in range(5):
                    a = rm_hud_math.radians(angle + i * 22.5)
                    dy = cy + radius * rm_hud_math.sin(a)
                    dx = cx + radius * rm_hud_math.cos(a)
                    points.append((round(3 * (dx + 4 - .3 * dy)), round(3 * (dy + 26))))
            canvas.polygon(ink, points)

        if locked:
            well(214 - locked, locked, 12, 4, "#53555e")
        if not cap:
            return
        active = 214 - (locked + 4 if locked else 0)
        well(0, active, 12, 4, "#c0c2c6")
        well(1.75, active - 3.5, 10.25, 2.5, "#17171b")
        gap = min(2 if locked else 3, (active - 6.5) / (2 * cap))
        step = (active - 6.5 + gap) / cap
        for i in range(cap):
            well(3.25 + i * step, step - gap, 8.75, 0, "#8be459" if i < value else "#60636c")

    class RMDashboardTrack(renpy.Displayable):
        def __init__(self, draw, *values):
            super(RMDashboardTrack, self).__init__()
            self.draw_track, self.values = draw, values

        def render(self, width, height, st, at):
            result = renpy.Render(666, 132)
            self.draw_track(result.canvas(), *self.values)
            return result

    def rm_sticker_date(date_text, weekday_text):
        weekdays = dict(zip("一二三四五六日天", ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun", "Sun")))
        weekday = weekdays.get(weekday_text[-1:], "")
        match = rm_hud_re.search(r"(\d+)月(\d+)日", date_text)
        if not match:
            return date_text or weekday
        month, day = map(int, match.groups())
        months = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
        return "{} {} 20xx {}".format(day, months[month - 1], weekday)

    def rm_sticker_location():
        if rm_test_flow_active and rm_action_location:
            return RM_PLACES[rm_action_location]["name"]
        if story_hud_location_text:
            return story_hud_location_text
        explicit = next((row.get('display_name', row.get('label', '')) for row in story_hud_effects
                         if row.get('category') == 'location' or row.get('id') == 'location'), '')
        if explicit:
            return explicit
        return next((rm_hud_status.LOCATIONS[attr] for attr in (renpy.get_attributes("bg") or ())
                     if attr in rm_hud_status.LOCATIONS), "")

    def rm_sticker_weather():
        player = rm_ensure_player()
        base, extras = player.current_weather, list(player.weather_overlays)
        if base == "fog":
            base, extras = "cloudy", extras + ["fog"]
        elif base == "thunderstorm":
            base, extras = "heavy_rain", extras + ["thunder"]
        icons = dict(sunny="sun", cloudy="sun-cloudy", overcast="clouds", light_rain="rain",
                     heavy_rain="heavy-rain", storm="rainstorm", light_snow="light-snow",
                     heavy_snow="heavy-snow", blizzard="snowstorm")
        overlay_icons = dict(fog="fog", wind="wind", thunder="lightning")
        return icons.get(base), [overlay_icons[key] for key in dict.fromkeys(extras) if key in overlay_icons]

    def rm_sticker_day_layout(day):
        digits = str(max(1, int(day)))
        ratios = (132/243.,107/270.,150/253.,149/255.,155/265.,157/267.,141/251.,156/260.,156/262.,149/256.)
        gap = 1.1 if len(digits) > 1 else 0
        height = min(44 if len(digits) == 1 else 38 if len(digits) == 2 else 30,
                     (48 - gap * (len(digits) - 1)) / sum(ratios[int(d)] for d in digits))
        width = sum(ratios[int(d)] * height for d in digits) + gap * (len(digits) - 1)
        x = (69 - width) / 2 - (.5 if len(digits) == 1 else 0)
        result = []
        for digit in digits:
            w = height * ratios[int(digit)]
            result.append((digit, x, 69 * (.54 if len(digits) >= 3 else .52) - height/2, w, height))
            x += w + gap
        return result

    def rm_sticker_status_rows():
        groups = rm_hud_status.snapshot(rm_ensure_player(), story_hud_effects)
        return [item for group in groups for item in group['items']]


screen rm_sticker_meters(magic_locked=True):
    default meter_tip = None
    $ mood = rm_status_mood_value()
    $ energy = rm_status_energy_points()
    $ energy_max = rm_status_energy_max()
    $ health, health_max = rm_status_health()
    # Fatigue is the existing reduction in energy_max. Do not invent a fixed cap.
    $ lost = max(0, getattr(rm_ensure_player(), "fatigue_layers", 0))
    $ locked = 214 if not energy_max else min(166, 22 + 5 * (lost - 1)) if lost else 0
    $ mood_int = round(mood)
    $ mood_value = ("+" if mood_int > 0 else "−" if mood_int < 0 else "") + str(abs(mood_int))
    $ energy_value = rm_sticker_number(energy) + " / " + rm_sticker_number(energy_max)
    for base, kind, label, ink, value in ((560, "mood", "MOOD", "#75fbe2", mood_value), (1136, "energy", "精力", "#8be459", energy_value)):
        fixed:
            pos (base - 48, 0)
            xysize (608, 128)
            add rm_sticker_art("dash-" + kind + ("-empty" if kind == "energy" and not energy else ""), 608, 128)
            text label style "rm_sticker_body" font RM_STICKER_BLACK size 32 color ink xcenter 192 ycenter 43
            text value:
                id ("hud_" + kind + "_value")
                style "rm_sticker_meter_value"
                xcenter 185 ycenter 81
            if kind == "mood":
                add RMDashboardTrack(rm_dash_signal, mood) pos (273, 29) xysize (296, 59)
                add rm_sticker_art("dash-pin", 40, 56):
                    xcenter (279 + round(rm_sticker_mood_x(mood) * 4 / 3))
                    ypos 12
            else:
                add RMDashboardTrack(rm_dash_energy, energy, energy_max, locked) pos (273, 29) xysize (296, 59)
                if locked:
                    add rm_sticker_art("dash-lock", 24, 24) xcenter (564 - round(locked * 2 / 3)) ycenter 64
    for kind, cx in (("health", 1744), ("balance", 1840), ("magic", 1936)):
        fixed:
            pos (cx - 38, 18)
            xysize (76, 101)
            if kind == "magic" and magic_locked:
                add rm_sticker_art("magic-locked", 76, 101)
                add rm_sticker_art("lock-magic", 76, 76) id "hud_magic_lock"
            else:
                add rm_sticker_art(kind + "-empty", 76, 101) id ("hud_" + kind + "_slot")
            if kind == "health":
                $ level = round((11 if health >= health_max else 87 - rm_hud_fraction(health, health_max) * 72) * 76 / 104)
                if health > 0:
                    add Crop((0, level, 76, 76 - level), rm_sticker_art("health-fill", 76, 101)) ypos level
                add rm_sticker_art("health-icon", 76, 101)
                text rm_sticker_number(health) + " / " + rm_sticker_number(health_max):
                    id "hud_health_value"
                    style "rm_sticker_resource_value"
                    xcenter 38 ycenter 90
    for x, w, tip in ((512, 608, rm_status_mood_tooltip()), (1120, 576, rm_status_energy_tooltip()), (1696, 96, rm_status_health_tooltip()), (1792, 96, "余额：预留，数值规则尚未启用。"), (1888, 96, "魔力：预留，数值规则尚未启用。")):
        button:
            pos (x, 0)
            xysize (w, 128)
            background None
            padding (0, 0)
            alt tip
            action SetLocalVariable("meter_tip", (x, tip))
            hovered SetLocalVariable("meter_tip", (x, tip))
            unhovered SetLocalVariable("meter_tip", None)
    if meter_tip:
        frame:
            pos (min(1640, meter_tip[0]), 146)
            xmaximum 800
            padding (21, 16)
            background "#292923f2"
            text meter_tip[1] id "hud_meter_tip" style "rm_sticker_body" size 21

screen rm_sticker_clock(date_text, weekday_text, day_number, round_count, round_index):
    default clock_tip = False
    $ minutes = current_time_minutes % 1440
    $ place = rm_sticker_location()
    $ next_clock = story_hud_end_time_text or "--:--"
    if rm_test_flow_active and 0 <= round_index < len(RM_TEST_TURNS) - 1:
        $ next_minutes = RM_TEST_TURNS[round_index + 1][1]
        $ next_clock = "{:02d}:{:02d}".format(next_minutes // 60, next_minutes % 60)
    $ weather, overlays = rm_sticker_weather()
    fixed:
        pos (8, 4)
        xysize (485, 338)
        add rm_sticker_art("clock", 485, 338)
        fixed:
            pos (absolute(245.648), absolute(177.621))
            anchor (.5, .5)
            xysize (372, 240)
            at Transform(rotate=-5.5)
            text rm_sticker_date(date_text, weekday_text):
                pos (6, 3)
                font RM_STICKER_DATE
                size 21
                color "#202424"
                outlines []
            text (place if len(place) <= 4 else place[:3] + "…"):
                id "hud_location"
                style "rm_sticker_clock_text"
                pos (361, 0)
                xanchor 1.0
                size (32 if len(place) <= 3 else 21)
            text "{:02d}:{:02d}".format(minutes // 60, minutes % 60):
                id "hud_clock_now"
                style "rm_sticker_clock_text"
                pos (5, 201)
            text next_clock:
                style "rm_sticker_clock_text"
                pos (364, 201)
                xanchor 1.0
        fixed:
            pos (absolute(144.5), absolute(161.5))
            anchor (.5, .5)
            xysize (69, 69)
            at Transform(rotate=-5.5)
            add rm_sticker_art("day-back-" + ("long" if day_number >= 100 else "short"), 69, 69)
            for digit, x, y, w, h in rm_sticker_day_layout(day_number):
                add (RM_STICKER + "day-digits/digit-" + digit + ".png"):
                    pos (absolute(x), absolute(y))
                    xysize (absolute(w), absolute(h))
                    matrixcolor TintMatrix("#000000")
        if weather:
            fixed:
                pos (absolute(335.5), absolute(145.5))
                anchor (.5, .5)
                xysize (69, 69)
                at Transform(rotate=-5.5)
                add (RM_STICKER + "weather-" + weather + ".svg") pos (absolute(10.5), absolute(10.5)) xysize (48, 48)
                for i, overlay in enumerate(overlays):
                    $ bx, by = ((51, 46) if len(overlays) == 1 else ((33, 54), (54, 35 if len(overlays) == 2 else 39), (55, 14))[i])
                    add rm_sticker_art("weather-badge", 24, 24) pos (bx, by)
                    add (RM_STICKER + "weather-" + overlay + ".svg") pos (absolute(bx+3.5), absolute(by+3.5)) xysize (17, 17)
        button:
            xysize (485, 338)
            padding (0, 0)
            background None
            alt "{}，第{}天，{}".format(place, day_number, "{:02d}:{:02d}".format(minutes // 60, minutes % 60))
            action SetLocalVariable("clock_tip", True)
            hovered SetLocalVariable("clock_tip", True)
            unhovered SetLocalVariable("clock_tip", False)
        if clock_tip and (place or round_count):
            frame:
                pos (30, 340)
                padding (16, 10)
                background "#292923f2"
                text (place + (" · 行动 {}/{}".format(min(round_index + 1, round_count), round_count) if round_count else "")) style "rm_sticker_body" size 21

style rm_sticker_body is gui_text:
    font RM_STICKER_BOLD
    size 32
    color "#fff7de"
    bold False
    outlines []

style rm_sticker_meter_value is rm_sticker_body:
    font RM_STICKER_NUMBER
    size 43
    color "#fff9e6"
    layout "nobreak"

style rm_sticker_resource_value is rm_sticker_meter_value:
    size 32
    outlines [(3, "#202020", 0, 0)]

style rm_sticker_clock_text is rm_sticker_body:
    font RM_STICKER_BLACK
    size 32
    color "#202424"
    outlines [(2, "#fff8e9", 0, 0)]
