# Reusable Win7 medical system shell for opening screens.

define opening_color_desktop = "#6f8078"
define opening_color_phosphor = "#a8c7aa"
define opening_color_action = "#15588f"
define opening_color_action_hover = "#217fc0"
define opening_color_ivory = "#f4f2e8"
define opening_page_names = {
    "opening_loading_body": "系统启动",
    "opening_records_body": "档案读取",
    "opening_notice_body": "系统通知",
    "opening_consent_body": "术前须知",
    "opening_identity_preview_body": "资料核对",
    "opening_verification_body": "签名核验",
}
define opening_page_paths = {
    "opening_loading_body": "Default",
    "opening_records_body": "Records",
    "opening_notice_body": "Notice",
    "opening_consent_body": "Consent",
    "opening_identity_preview_body": "Patient",
    "opening_verification_body": "Verify",
}
define opening_document_font = rememorial_ui_font


init python:
    import math
    import os

    # Use installed Windows typefaces without bundling OS files.
    def opening_local_font(filename):
        path = os.path.join(os.environ.get("WINDIR", ""), "Fonts", filename).replace("\\", "/")
        if renpy.windows and renpy.loadable(path):
            return path
        return "SourceHanSansLite.ttf"

    opening_windows_font = (FontGroup()
        .add(opening_local_font("segoeui.ttf"), 0, 255)
        .add(opening_local_font("msyh.ttc"), None, None))

    renpy.music.register_channel("opening_foley", mixer="sfx", loop=False)

    class OpeningSignatureRing(renpy.Displayable):
        def __init__(self, fraction, face):
            super(OpeningSignatureRing, self).__init__()
            self.fraction = fraction
            self.face = face

        def render(self, width, height, st, at):
            # Render the circular edges at 3× for a smooth downsample.
            scale = 3
            center = 64 * scale
            radius = 58 * scale
            result = renpy.Render(128 * scale, 128 * scale)
            canvas = result.canvas()
            canvas.circle("#b6cbdc", (center, center), radius + 4 * scale, 8 * scale)
            canvas.circle("#34608b", (center, center), 49 * scale)
            canvas.circle(self.face, (center, center), 47 * scale)
            if self.fraction > 0:
                sweep = math.tau * self.fraction
                steps = max(1, math.ceil(96 * self.fraction))
                points = [
                    (round(center + radius * math.sin(sweep * i / steps)),
                     round(center - radius * math.cos(sweep * i / steps)))
                    for i in range(steps + 1)
                ]
                canvas.lines("#006bc8", False, points, 8 * scale)
                for point in (points[0], points[-1]):
                    canvas.circle("#006bc8", point, 4 * scale)
            return result

    def opening_terminal_hue_strength(trans, st, at):
        trans.u_hue_separation_pixels = max(0.0, hue_separation_pixels - 4.0) * 0.14
        return 0.05

    def opening_progress_readout(st, at, meter, text_style):
        value = meter.adjustment.value if meter.adjustment is not None else meter.value
        return Text("%d%%" % round(value), style=text_style), 0.033

    def opening_loading_text(st, at, target, delay):
        # Resolve each line once without advancing the story RNG.
        phase = max(0.0, st - delay)
        resolved = min(len(target), max(0, int(phase * 9)))
        symbols = "0123456789ABCDEF/+-"
        tick = int(st * 12)
        scrambled = "".join(
            char if i < resolved or char.isspace()
            else symbols[(i * 7 + tick * 3 + int(delay * 31)) % len(symbols)]
            for i, char in enumerate(target)
        )
        return Text(scrambled, style="opening_loading_body_text"), (None if resolved == len(target) else 0.083)

    # Start both logs on page entry, independent of desktop uptime.
    opening_archive_font = (FontGroup()
        .add("fonts/ibm-plex-mono/IBMPlexMono-Regular.ttf", 0, 127)
        .add(opening_local_font("msyh.ttc"), None, None))

    # Timed keystrokes never rewrite earlier characters. A new line pushes the
    # top of the terminal out of the viewport once the page fills.
    def opening_typed(text, phase):
        if phase >= 1:
            return text
        # Alternating short runs and hesitations, including before Enter.
        keys = (.12, .68, .32, .84, .55, .08, .49, .21, .65)
        n = int(phase * len(text))
        if phase * len(text) - n >= keys[n % len(keys)]:
            n += 1
        return text[:n] + "_"

    def opening_archive_rows():
        paper, dim, amber = "#f5ebd8", "#abb8ab", "#ffd17a"
        rows = [
            (0.00, .42, "01  患者资料    弗洛    男    24 岁", paper),
            (0.53, .38, "02  病历号      ████████", dim),
            (1.06, .26, "03  急救通话", dim),
            (1.43, .93, "    现场安全，患者雄性，意识模糊——", paper),
            (2.65, .47, "04  记忆缓冲区    0x01A0", dim),
        ]
        # UTF-8 read as GBK bleeds into the hex dump in short bursts.
        fragments = ("寮楁礇锛", "鍚屾涪", "娲涒", "斺 00 FF", "锟斤拷", "00 00", "绱㈠紩")
        for i in range(36):
            if i == 8:
                rows.append((4.33, .52, "    弗洛，弗洛——", amber))
            start = 3.26 + i * .125 if i < 8 else 5.04 + (i - 8) * .09
            dump = " ".join("%02X" % ((i * 71 + j * 37 + i * j) % 256) for j in range(8))
            line = "%08X  %s   %s" % (0x01A0 + i * 8, dump, fragments[i % len(fragments)])
            rows.append((start, .08, line, dim if i % 4 else paper))
        rows.append((7.67, .18, "    [EOF]", amber))
        return rows

    opening_record_lines = opening_archive_rows()

    def opening_records_matrix(st, at, started):
        elapsed = renpy.display.core.get_time() - started
        rows = [row for row in opening_record_lines if row[0] <= elapsed]
        parts = []
        for i, (start, duration, line, color) in enumerate(rows[-10:]):
            visible = opening_typed(line, (elapsed - start) / duration)
            parts.append(Text(visible, style="opening_records_matrix_text", color=color,
                              xpos=8, ypos=i * 52, substitute=False))
        return Fixed(*parts, xysize=(1110, 528)), (0.033 if elapsed < 7.86 else None)

    def opening_records_popup_text(st, at, started):
        t = renpy.display.core.get_time() - started - 2.45
        command = r"C:\Windows\system32>" + opening_typed("ArchiveReader /read", max(0, t - .16) / 1.29)
        lines = ["Microsoft Windows [版本 6.1.7601]", "版权所有 (c) 2009 Microsoft Corporation。保留所有权利。", "", command]
        for at_time, output in (
            (1.53, "正在打开归档卷 ..."),
            (1.65, "访问方式      只读"),
            (1.76, "文件头        41 52 43 00"),
            (1.85, "索引表        12 项"),
            (1.92, "扇区大小      512 字节"),
            (1.99, "有效范围      0000 - 17FF"),
            (2.06, "校验偏移      1800"),
            (2.12, "预期长度      512"),
            (2.20, "实际返回      0"),
            (2.27, "尝试恢复上一个扇区 ..."),
            (2.36, "I/O ERROR     0x00000017"),
            (2.80, "进程已退出。"),
        ):
            if t >= at_time:
                lines.append(output)
        return Text("\n".join(lines[-11:]), style="opening_records_code_text",
                    substitute=False), (0.033 if t < 2.81 else None)

    def opening_scope_vital(st, at, metric):
        if metric == "heart_rate":
            value = round(72 + 2.016 * math.cos(st * 0.42))
        elif metric == "oxygen":
            value = round(98 + 0.9 * math.sin(st * 0.18))
        else:
            systolic = round(120 + 2 * math.sin(st * 0.11))
            diastolic = round(80 + math.sin(st * 0.13))
            value = "%d/%d" % (systolic, diastolic)
        return Text(str(value), style="opening_shell_scope_value_text"), 0.25

    class OpeningScopeWave(renpy.Displayable):
        @staticmethod
        def sample(time):
            rhythm = time * 1.2 + 0.08 * math.sin(time * 0.42)
            phase = rhythm % 1.0
            beat = math.floor(rhythm)
            def peak(center, span, amplitude):
                return amplitude * max(0.0, 1.0 - abs(phase - center) / span)
            signal = (peak(0.16, 0.06, 6) - peak(0.30, 0.025, 7)
                      + peak(0.34, 0.025, 45) - peak(0.38, 0.03, 12)
                      + peak(0.62, 0.10, 10))
            return int(78 - signal * (1.0 + 0.07 * math.sin(beat * 1.3))
                       - 1.2 * math.sin(time * 0.7))

        def render(self, width, height, st, at):
            result = renpy.Render(600, 136)
            points = []
            # Rewrite the previous sweep in place, leaving an erase gap ahead.
            sweep = (st * 150.0) % 600
            for x in range(0, 601, 3):
                if 0 < (x - sweep) % 600 < 24:
                    if len(points) > 1:
                        result.canvas().lines("#69bf86", False, points, 3)
                    points = []
                    continue
                sample_time = st - ((sweep - x) % 600) / 150.0
                points.append((x, self.sample(sample_time)))
            if len(points) > 1:
                result.canvas().lines("#69bf86", False, points, 3)
            # A fresh trace is luminous, then fades behind the moving beam.
            if persistent.crt_effect_enabled:
                for offset, color in ((105, "#86e591"), (48, "#d0ffac")):
                    trace = [(int(sweep) - dx, self.sample(st - dx / 150.0))
                             for dx in range(offset, -1, -3)]
                    for shift in (0, 600):
                        result.canvas().lines(color, False, [(x + shift, y) for x, y in trace], 4)
            result.canvas().circle("#f7ffd0", (int(sweep), self.sample(st)), 5)
            renpy.redraw(self, 1.0 / 30.0)
            return result

    def opening_play_sound(path, channel="sound", loop=False):
        if renpy.loadable(path):
            renpy.music.play(path, channel=channel, loop=loop)

    def opening_consent_at_bottom(adjustment):
        return (
            getattr(adjustment, "_opening_range_measured", False)
            and (
                adjustment.range <= 0
                or adjustment.value >= adjustment.range - 4
            )
        )

    def opening_consent_adjustment_ranged(adjustment):
        was_measured = getattr(adjustment, "_opening_range_measured", False)
        was_at_bottom = getattr(adjustment, "_opening_was_at_bottom", None)
        at_bottom = (
            adjustment.range <= 0
            or adjustment.value >= adjustment.range - 4
        )
        adjustment._opening_range_measured = True
        adjustment._opening_was_at_bottom = at_bottom
        if not was_measured or at_bottom != was_at_bottom:
            renpy.restart_interaction()
        return None

    def opening_consent_adjustment_changed(adjustment, value):
        at_bottom = adjustment.range <= 0 or value >= adjustment.range - 4
        was_at_bottom = getattr(adjustment, "_opening_was_at_bottom", False)
        if at_bottom != was_at_bottom:
            adjustment._opening_was_at_bottom = at_bottom
            renpy.restart_interaction()
        return None

    def opening_signature_update(press=None):
        # Integrate to the event time before changing direction. Re-pressing
        # during the return stroke resumes at the current position.
        scope = renpy.current_screen().scope
        if scope["signature_complete"]:
            return
        # Game runtime updates after the interaction and can include pre-press idle time.
        now = renpy.display.core.get_time()
        then = scope["signature_started_at"]
        # A release outside the game window may never reach the screen.
        held = scope["signature_holding"] and renpy.display.interface.keyboard_focused
        value = scope["signature_progress"]
        if then is not None:
            value += max(0.0, now - then) * (1.0 if held else -1.65)
        if not opening_stats_complete():
            held = False
            value = 0.0
        elif held and value >= 1.5:
            scope["signature_complete"] = True
            held = False
        elif press is not None:
            held = press
        scope["signature_progress"] = min(1.5, max(0.0, value))
        scope["signature_holding"] = held
        scope["signature_started_at"] = now if held or (0.0 < value < 1.5) else None


init python:
    # Preserve low-level phosphor detail. The warm glass rolls off the whites
    # of the hospital pages most strongly near the edge of the tube.
    renpy.register_shader("rememorial.opening_glass",
        variables="""
            varying vec2 v_tex_coord;
            attribute vec2 a_tex_coord;
        """,
        vertex_300="""
            v_tex_coord = a_tex_coord;
        """,
        fragment_350="""
            vec2 p = v_tex_coord * 2.0 - 1.0;
            float falloff = 1.0 - 0.19 * dot(p * p, p * p);
            float white = smoothstep(0.32, 0.97, min(gl_FragColor.r, min(gl_FragColor.g, gl_FragColor.b)));
            vec3 glass = mix(vec3(0.97, 0.91, 0.77), vec3(0.81, 0.74, 0.58), white);
            gl_FragColor.rgb *= glass * falloff;
        """,
    )


transform opening_ui_dimmed:
    mesh True
    shader "rememorial.opening_glass"


transform opening_tube_start:
    align (0.5, 0.5)
    transform_anchor True
    alpha 0.0
    yzoom 0.006
    pause 0.76
    linear 0.06 alpha 0.86
    pause 0.15
    easeout 0.31 yzoom 1.0 alpha 1.0


transform opening_beam:
    alpha 0.0
    xzoom 0.01
    pause 0.69
    easeout 0.13 xzoom 1.0 alpha 0.95
    pause 0.13
    linear 0.10 alpha 0.0


transform opening_lamp_start:
    alpha 0.0
    pause 0.10
    linear 0.08 alpha 0.78
    linear 0.10 alpha 0.10
    pause 0.14
    easeout 0.32 alpha 1.0


transform opening_cabinet_start:
    alpha 0.0
    easeout 0.65 alpha 1.0


transform opening_lamp_fault:
    alpha 1.0
    pause 3.24
    linear 0.07 alpha 0.24
    easeout 0.28 alpha 0.93
    pause 1.81
    linear 0.09 alpha 0.0
    pause 0.31
    easeout 0.19 alpha 0.68
    linear 0.11 alpha 0.22
    easeout 0.62 alpha 1.0


transform opening_terminal_hue:
    mesh True
    shader "rememorial.hue_separation"
    function opening_terminal_hue_strength


transform opening_browser_launch:
    alpha 0.0
    pause 1.56
    align (0.5, 0.5)
    zoom 0.965
    easeout 0.18 zoom 1.0 alpha 1.0


transform opening_link_scan:
    ypos 1
    xpos -256
    linear 2.2 xpos 1043
    repeat


# This desktop stays up behind the following memory. Play the fault only once.


transform opening_archive_code_event:
    alpha 0.0
    pause 2.45
    alpha 1.0
    pause 5.18
    linear 0.08 alpha 0.0


transform opening_archive_error_event(start, end):
    alpha 0.0
    pause start
    alpha 1.0
    pause (end - start)
    linear 0.07 alpha 0.0


transform opening_archive_blackout:
    alpha 0.0
    pause 5.28
    linear 0.18 alpha 0.04
    pause 1.42
    linear 0.20 alpha 0.22
    pause 1.0
    linear 0.08 alpha 0.0


screen opening_icon(name, px, py, length):
    add ("gui/opening/oxygen/" + name + ".png") pos (px, py) xysize (length, length)


# All live layers share the same mapping into the Blender bezel aperture.
transform opening_monitor_content:
    pos (167, 125)
    anchor (0, 0)
    zoom 0.79


init python:
    def opening_press_scale():
        # Read the same reversible clock for the cabinet, form and scanlines.
        doc = renpy.get_screen("opening_identity_document")
        if not (doc and persistent.crt_effect_enabled and _preferences.transitions):
            return 1.0
        p = doc.scope.get("signature_progress", 0.0) / 1.5
        return 1.0 + 0.65 * p * p * (3.0 - 2.0 * p)


# Keep the fingerprint still under the pointer, even on a partial release.
transform opening_press_view(scale, glass=False):
    subpixel True
    anchor (0, 0)
    pos (int(1199 + ((167 if glass else 0) - 1199) * scale), int(928 + ((125 if glass else 0) - 928) * scale))
    zoom (scale * (0.79 if glass else 1.0))


screen opening_system_desktop(body_screen, body_args=None, shutting_down=False):
    zorder -10
    $ body_args = tuple(body_args or ())
    $ terminal_transforms = [opening_ui_dimmed]
    $ animated = persistent.crt_effect_enabled and _preferences.transitions
    $ booting = body_screen == "opening_loading_body" and animated
    if booting:
        $ terminal_transforms.append(opening_tube_start)
    if hue_separation_active and persistent.hue_separation_enabled:
        $ terminal_transforms.append(opening_terminal_hue)

    if shutting_down:
        # The verification bar fills just before the first cut.
        default verification_step = 0
        timer 0.26 action SetScreenVariable("verification_step", 1)
        timer 0.52 action SetScreenVariable("verification_step", 2)
        $ body_args = body_args[verification_step]

    fixed:
        xysize (2560, 1440)
        if shutting_down and animated:
            at opening_breach_clock
        elif body_screen == "opening_identity_preview_body":
            at opening_press_view(opening_press_scale())

        add Solid("#04090b")
        fixed:
            xysize (2560, 1440)
            at opening_monitor_content
            frame:
                style "opening_shell_desktop_frame"
                at terminal_transforms
                add "gui/opening/meadow.png" xysize (2560, 1440)
                for index, (symbol, caption) in enumerate((
                        ("computer", "计算机"), ("user-trash", "回收站"),
                        ("inode-directory", "病历"), ("applications-internet", "院内网"))):
                    fixed:
                        pos (0, 17 + index * 153)
                        xysize (148, 130)
                        use opening_icon(symbol, 31, 0, 86)
                        text caption style "opening_desktop_label" xalign 0.5 ypos 91

                fixed:
                    if booting:
                        at opening_browser_launch
                    use opening_window_frame("市立精神卫生中心服务系统", body_screen, body_args=body_args)

                frame:
                    style "opening_shell_taskbar_frame"
                    add Solid("#d4efff") xpos 0 ypos 0 xsize config.screen_width ysize 3
                    fixed:
                        pos (19, 1)
                        xysize (69, 69)
                        add "gui/opening/start.svg"
                        text "开始" style "opening_desktop_label" size 22 align (0.5, 0.48)
                    add "gui/opening/task-app.svg" pos (109, 3)
                    use opening_icon("applications-internet", 132, 6, 60)
                    use opening_icon("inode-directory", 241, 6, 60)
                    if body_screen == "opening_records_body":
                        fixed:
                            pos (325, 3)
                            xysize (106, 68)
                            at opening_archive_code_event
                            add "gui/opening/task-app.svg"
                            use opening_icon("utilities-terminal", 23, 5, 59)
                    text "CH" style "opening_desktop_label" pos (2076, 21)
                    add "gui/phone_modern/phosphor/caret-down-fill.svg" pos (2140, 26) xysize (21, 21) rotate 180 matrixcolor ColorizeMatrix("#fff", "#fff")
                    use opening_icon("flag-green", 2186, 20, 32)
                    use opening_icon("network-wired", 2232, 20, 32)
                    use opening_icon("audio-volume-high", 2276, 20, 32)
                    text "13:30\n2026/6/19" style "opening_desktop_label" size 22 text_align 0.5 align (0.97, 0.5)
                    add "gui/opening/system.svg" pos (2531, 2) xysize (29, 70) alpha 0.62

                if body_screen == "opening_records_body":
                    use opening_archive_events
        if booting:
            add Solid("#ffe199") pos (1178, 694) anchor (0.5, 0.5) xysize (1990, 5) at opening_beam
            add "gui/opening/monitor-off.png" at opening_cabinet_start
            add "gui/opening/monitor.png" at opening_lamp_start
        elif body_screen == "opening_records_body" and animated:
            add "gui/opening/monitor-off.png"
            add "gui/opening/monitor.png" at opening_lamp_fault
        else:
            add "gui/opening/monitor.png"


screen opening_window_buttons(inactive=False):
    hbox:
        id "opening_window_controls"
        spacing -2
        for mark in ("—", "□", "×"):
            fixed:
                xysize ((82 if mark == "×" else 48), 34)
                if mark == "×":
                    add ("gui/opening/system.svg" if inactive else "gui/opening/close.svg") xysize (82, 34)
                else:
                    add "gui/opening/system.svg"
                text mark style "opening_desktop_label" size 26 bold True align (0.5, 0.18)


screen opening_ie_dropdown(x, y):
    add "gui/phone_modern/phosphor/caret-down-fill.svg" pos (x, y) xysize (17, 17)


screen opening_window_frame(title, body_screen, body_args=None):
    $ body_args = tuple(body_args or ())
    $ page = opening_page_names[body_screen]
    $ location = "http://intranet/medical/" + opening_page_paths[body_screen] + ".aspx"

    # Browser frame and web content share a fixed origin with the live form overlay.
    add "gui/opening/browser-shadow.svg" pos (140, -20)
    fixed:
        pos (180, 20)
        xysize (2120, 1190)
        add "gui/opening/browser.svg"
        use opening_icon("applications-internet", 14, 10, 30)
        text "[page] - [title] - Windows Internet Explorer" style "opening_glass_title" pos (52, 5)
        fixed:
            pos (1931, 1)
            xysize (174, 34)
            use opening_window_buttons
            if body_screen == "opening_records_body":
                fixed:
                    xysize (174, 34)
                    at opening_fault_focus(2.45, 5.72)
                    use opening_window_buttons(inactive=True)

        # IE8 puts the navigation row in the glass, above Favorites and the tab strip.
        for i, arrow in enumerate(("go-previous", "go-next")):
            fixed:
                pos (16 + 51 * i, 49)
                xysize (48, 48)
                add "gui/opening/back.svg"
                add ("gui/opening/oxygen/" + arrow + ".png") align (0.5, 0.5) xysize (34, 34) matrixcolor ColorizeMatrix("#ffffff", "#ffffff")
                if i == 1:
                    add "gui/opening/back.svg" alpha 0.56
        use opening_ie_dropdown(124, 66)
        add Frame("gui/opening/well.svg", 6, 6) pos (155, 52) xysize (1455, 42)
        use opening_icon("application-x-mswinurl", 162, 58, 30)
        text location style "opening_aero_text" pos (202, 56)
        use opening_ie_dropdown(1451, 65)
        for i, symbol in enumerate(("text-plain", "view-refresh", "edit-delete")):
            add Frame("gui/opening/cell.svg", 4, 4) pos (1478 + i * 43, 52) xysize (44, 42)
            use opening_icon(symbol, 1486 + i * 43, 59, 28)
        add Frame("gui/opening/well.svg", 6, 6) pos (1620, 52) xysize (486, 42)
        text "Bing" style "opening_aero_text" pos (1647, 57) italic True color "#4d5b67"
        use opening_icon("edit-find", 2038, 59, 28)
        use opening_ie_dropdown(2080, 65)

        add "gui/opening/bar.svg" pos (13, 103)
        use opening_icon("rating", 29, 116, 28)
        text "收藏夹" style "opening_aero_text" pos (66, 114)
        add Solid("#8c9db0") pos (157, 111) xysize (2, 35)
        use opening_icon("bookmark-new", 172, 114, 31)
        use opening_icon("application-x-mswinurl", 217, 115, 29)
        text "建议网站" style "opening_aero_text" pos (254, 114)
        use opening_ie_dropdown(360, 122)
        use opening_icon("application-x-mswinurl", 401, 115, 29)
        text "网页快讯库" style "opening_aero_text" pos (438, 114) color "#536170"
        use opening_ie_dropdown(568, 122)

        add "gui/opening/tab.svg" pos (26, 157)
        use opening_icon("application-x-mswinurl", 38, 165, 31)
        text "[page] - 市立精神卫生中心" style "opening_aero_text" pos (79, 164)
        add "gui/phone_modern/phosphor/x.svg" pos (429, 169) xysize (22, 22)
        add Frame("gui/opening/cell.svg", 5, 5) pos (474, 163) xysize (55, 40)
        for i, symbol in enumerate(("go-home", "akregator", "mail-message-new", "document-print")):
            use opening_icon(symbol, 1404 + 72 * i, 167, 30)
            if i != 2:
                use opening_ie_dropdown(1444 + 72 * i, 174)
        for i, command in enumerate(("页面(P)", "安全(S)", "工具(O)")):
            text command style "opening_aero_text" pos (1700 + 124 * i, 166)
            use opening_ie_dropdown(1788 + 124 * i, 174)

        frame:
            pos (15, 202)
            xysize (2090, 936)
            clipping True
            padding (14, 20)
            background Solid("#e3edf7")
            use expression body_screen pass (*body_args)

        add "gui/opening/toolbar.svg" pos (13, 1138) xysize (2094, 39)
        for boundary in (1016, 1072, 1128, 1184, 1240, 1854, 1910):
            add Solid("#bfc5cc") pos (boundary, 1140) xysize (2, 34)
        if body_screen == "opening_records_body":
            fixed:
                pos (19, 1140)
                xysize (920, 35)
                at opening_ie_fault
                use opening_icon("dialog-warning", 1, 3, 28)
                text "已完毕，但网页上有错误。" style "opening_aero_text" pos (38, 1)
        else:
            text ("正在加载..." if body_screen == "opening_loading_body" else "已完毕") style "opening_aero_text" pos (22, 1141)
        use opening_icon("applications-internet", 1251, 1143, 28)
        text "本地 Intranet  |  保护模式: 关闭" style "opening_aero_text" pos (1289, 1141)
        use opening_icon("edit-find", 1925, 1143, 28)
        text "100%" style "opening_aero_text" pos (1965, 1141)
        use opening_ie_dropdown(2041, 1150)


transform opening_ie_fault:
    alpha 0.0
    pause 5.30
    alpha 1.0


style opening_aero_text is gui_text:
    font opening_windows_font
    size 23
    color "#070c12"
    bold False

style opening_glass_title is opening_aero_text:
    size 24
    outlines [(8, "#ffffff32", 0, 0), (5, "#ffffff68", 0, 0), (2, "#ffffffaa", 0, 0)]

style opening_desktop_label is opening_aero_text:
    color "#ffffff"
    outlines [(3, "#06142960", 0, 1), (1, "#09152bbb", 0, 2)]


screen opening_oscilloscope():
    frame:
        style "opening_shell_scope_panel_frame"
        add Frame("gui/opening/group.svg", 5, 5) xysize (817, 59)
        text "生命体征监护" style "opening_loading_heading_text" pos (25, 8)
        add Solid("#091814") pos (14, 73) xysize (789, 809)

        fixed:
            xysize (648, 712)
            xalign 0.5
            ypos 101
            clipping True
            at Transform(zoom=1.08)

            text "BIO-SIGNAL MONITOR" style "opening_shell_scope_title_text" xpos 24 ypos 0

            for x in range(24, 625, 30):
                add Solid(opening_color_phosphor + "24") xpos x ypos 60 xsize 1 ysize 210
            for y in range(60, 271, 30):
                add Solid(opening_color_phosphor + "24") xpos 24 ypos y xsize 600 ysize 1

            add OpeningScopeWave() xpos 24 ypos 93

            vbox:
                pos (24, 302)
                xsize 600
                spacing 0

                add Solid("#719f8d70") xysize (600, 2)
                fixed:
                    xysize (600, 122)
                    text "HR / bpm" style "opening_shell_scope_metric_text" yalign 0.5
                    add DynamicDisplayable(opening_scope_vital, "heart_rate") align (1.0, 0.5)

                add Solid("#719f8d70") xysize (600, 2)
                fixed:
                    xysize (600, 122)
                    text "SpO2 / %" style "opening_shell_scope_metric_text" yalign 0.5
                    add DynamicDisplayable(opening_scope_vital, "oxygen") align (1.0, 0.5)

                add Solid("#719f8d70") xysize (600, 2)
                fixed:
                    xysize (600, 122)
                    text "SYS / DIA  mmHg" style "opening_shell_scope_metric_text" yalign 0.5
                    add DynamicDisplayable(opening_scope_vital, "blood_pressure") align (1.0, 0.5)


style opening_shell_desktop_frame is frame:
    xfill True
    yfill True
    background Solid(opening_color_desktop)
    padding (0, 0)


style opening_shell_scope_panel_frame is frame:
    xfill True
    yfill True
    padding (0, 0)
    background Solid("#a5b8c9")

style opening_shell_scope_title_text is gui_text:
    size 26
    font "fonts/ibm-plex-mono/IBMPlexMono-Regular.ttf"
    kerning 0
    color "#bcecd7"
    bold False

style opening_shell_scope_metric_text is gui_text:
    size 28
    font "fonts/ibm-plex-mono/IBMPlexMono-Regular.ttf"
    color "#9ccabb"

style opening_shell_scope_value_text is gui_text:
    size 61
    font "fonts/share-tech-mono/ShareTechMono-Regular.ttf"
    color "#b9ffcf"

style opening_shell_taskbar_frame is frame:
    xpos 0
    ypos 1368
    xsize 2560
    ysize 72
    padding (0, 0)
    background "gui/opening/task.svg"


transform opening_prompt_blink:
    alpha 0.28
    linear 0.56 alpha 1.0
    linear 0.56 alpha 0.28
    repeat


transform opening_loading_soft_pulse(delay=0.0):
    alpha 0.2
    pause delay
    linear 0.24 alpha 1.0
    linear 0.44 alpha 0.2
    pause 0.24
    repeat


transform opening_drop_fall:
    xalign 0.5
    ypos -96
    alpha 0.0
    linear 0.08 alpha 1.0
    linear 0.48 ypos 645
    linear 0.06 alpha 0.0


screen opening_disclaimer_one():
    modal True

    add Solid("#000000")

    vbox:
        xalign 0.5
        yalign 0.5
        xsize 1840
        spacing 56

        text (
            "【免责声明】\n\n"
            "本作品为虚构故事。作品中的人物、团体、事件、医疗与心理描写均经过艺术加工；若与现实相似，均属巧合。\n\n"
            "本作品涉及精神疾病、创伤记忆、失忆、血腥暴力、自伤意念、死亡及其他可能引起不适的内容。相关描写不构成医学、心理、法律或其他专业建议，也不应在现实中模仿或尝试。\n\n"
            "本作品包含闪烁画面、快速转场、画面抖动、强对比图像等视觉刺激。若您曾有癫痫、晕厥、光敏反应或相关病史，请在游玩前咨询专业医师。游玩中如出现头晕、恶心、视物异常、抽搐、意识模糊或其他不适，请立即停止游玩并寻求帮助。\n\n"
            "继续游玩即表示您已阅读并理解以上内容。"
        ) style "opening_disclaimer_text"

        hbox:
            xalign 0.5
            spacing 37

            textbutton "是":
                style "opening_disclaimer_button"
                action Return(True)

            textbutton "否":
                style "opening_disclaimer_button"
                action [SetVariable("opening_active", False), MainMenu(confirm=False)]


screen opening_disclaimer_two():
    modal True

    add Solid("#000000")

    vbox:
        xalign 0.5
        yalign 0.5
        xsize 1760
        spacing 56

        text (
            "本作品包含闪烁画面、快速转场、画面抖动、强对比图像等视觉刺激。若您曾有癫痫、晕厥、光敏反应或相关病史，请在游玩前咨询专业医师。游玩中如出现头晕、恶心、视物异常、抽搐、意识模糊或其他不适，请立即停止游玩并寻求帮助。\n\n"
            "继续游玩即表示您已阅读并理解以上内容。"
        ) style "opening_disclaimer_text"

        hbox:
            xalign 0.5
            spacing 37

            textbutton "是":
                style "opening_disclaimer_button"
                action Return(True)

            textbutton "否":
                style "opening_disclaimer_button"
                action [SetVariable("opening_active", False), MainMenu(confirm=False)]


screen opening_tap_to_start():
    modal True
    add Solid("#000000")
    text "TAP TO START" style "opening_tap_prompt_text" at opening_prompt_blink

    button:
        style "opening_clear_fullscreen_button"
        action Return()

    key "dismiss" action Return()


screen opening_water_wait():
    modal True

    add Solid("#000000")

    button:
        style "opening_clear_fullscreen_button"
        action Return()

    key "dismiss" action Return()


screen opening_water_drop(auto=True):
    modal True

    add Solid("#000000")

    if auto:
        timer 1.10 action Return()
    else:
        button:
            style "opening_clear_fullscreen_button"
            action Return()
        key "dismiss" action Return()

    text "●" at opening_drop_fall:
        style "opening_water_drop_text"


screen opening_flash_once():
    zorder 25
    if persistent.crt_effect_enabled and _preferences.transitions:
        add Solid("#f2d69844", xysize=(2560, 1440)) at opening_monitor_content


screen opening_memory_overlay(lines):
    zorder 30

    add Solid("#00000080")
    add "gui/opening/memory.svg" yalign 0.5 xysize (2560, 460 + 100 * len(lines))

    vbox:
        xalign 0.5
        yalign 0.5
        xsize 1707
        spacing 24

        for line in lines:
            text line style "opening_memory_text"


screen opening_dialogue_strip(who, what):
    if what:
        frame:
            id "opening_dialogue_panel"
            pos (0, 1069)
            xysize (2560, 371)
            padding (0, 0)
            background "gui/opening/shade.svg"

            fixed:
                text (who or "旁白"):
                    pos (160, 69)
                    font opening_document_font
                    size 40
                    color "#e6e9e3"
                text what:
                    id "what"
                    pos (160, 145)
                    anchor (0, 0)
                    xsize 2240
                    font "fonts/source-han-serif/SourceHanSerifSC-Regular.otf"
                    size 44
                    color "#ffffff"
    else:
        text what id "what"


screen opening_terminal_say(who, what):
    zorder 100
    use opening_dialogue_strip(who, what)


screen opening_web_header(current):
    add "gui/opening/mast.svg"
    fixed:
        xysize (1213, 122)
        clipping True
        add "gui/opening/meadow.png" xysize (1213, 682) ypos -268 alpha 0.33
    add "gui/opening/phosphor/hospital-fill.svg" pos (32, 23) xysize (74, 74) matrixcolor ColorizeMatrix("#07548f", "#07548f")
    text "市立精神卫生中心" pos (123, 23) size 48 font opening_document_font color "#073e7b" outlines [(2, "#ffffffbb", 1, 2)]
    text "特殊治疗管理系统" pos (890, 45) size 31 font opening_windows_font color "#144576"
    add "gui/opening/nav.svg" ypos 122
    for i, caption in enumerate(("系统启动", "系统通知", "档案读取", "术前须知", "资料核对", "签名核验")):
        fixed:
            pos (i * 202, 122)
            xysize (202, 54)
            if caption == current:
                add Frame("gui/opening/group.svg", 4, 4)
            else:
                add Solid("#ffffff55") xysize (2, 54)
            text caption style "opening_aero_text" size 26 color ("#133e78" if caption == current else "#ffffff") align (0.5, 0.5)


screen opening_web_table(heading):
    fixed:
        pos (31, 214)
        xysize (1151, 612)
        add Solid("#93afd0")
        add Solid("#ffffff") pos (2, 2) xysize (1147, 608)
        add Frame("gui/opening/group.svg", 5, 5) xysize (1151, 60)
        text heading style "opening_loading_heading_text" pos (25, 9)
        text "2026-06-19  13:30" style "opening_aero_text" align (0.975, 0.02) color "#304e77"



screen opening_web_progress():
    fixed:
        pos (86, 699)
        xysize (1042, 29)
        clipping True
        add Frame("gui/opening/well.svg", 6, 6)
        add "gui/opening/progress.svg" ysize 27 at opening_link_scan


screen opening_loading_body():
    hbox:
        spacing 32
        frame:
            style "opening_loading_panel_frame"
            fixed:
                use opening_web_header("系统启动")
                use opening_web_table("设备自检")
                for row, (caption, status) in enumerate((
                        ("神经恢复链路", "连接中…"),
                        ("基础生命体征", "同步中…"),
                        ("记忆缓冲区", "已分配"))):
                    fixed:
                        pos (74, 325 + 82 * row)
                        xysize (1065, 82)
                        add Solid("#acbfd4")
                        add Solid("#ffffff") pos (2, 2) xysize (1061, 78)
                        add Solid("#edf5fe") pos (2, 2) xysize (303, 78)
                        text caption style "opening_aero_text" size 28 pos (28, 20) color "#264269"
                        add DynamicDisplayable(opening_loading_text, status, row * 0.4) pos (341, 17)
                text "连接院内网…" style "opening_loading_body_text" pos (86, 627)
                use opening_web_progress
        use opening_oscilloscope


screen opening_records_body(progress=None, status_text=None):
    default archive_started = renpy.display.core.get_time()
    hbox:
        spacing 32
        frame:
            style "opening_loading_panel_frame"
            fixed:
                use opening_web_header("档案读取")
                use opening_web_table("病历摘要")
                fixed:
                    pos (33, 275)
                    xysize (1147, 549)
                    clipping True
                    add Solid("#081226")
                    add DynamicDisplayable(opening_records_matrix, archive_started) pos (18, 9)
        use opening_oscilloscope


transform opening_fault_focus(start, duration):
    alpha 0.0
    pause start
    alpha 1.0
    pause duration
    alpha 0.0


screen opening_archive_events():
    default archive_started = renpy.display.core.get_time()
    fixed:
        xfill True
        yfill True
        clipping True

        fixed:
            pos (1324, 298)
            xysize (1152, 538)
            at opening_archive_code_event
            add "gui/opening/console-shadow.svg" pos (-40, -40)
            add "gui/opening/console.svg"
            use opening_icon("utilities-terminal", 15, 10, 32)
            text "C:\\Windows\\system32\\cmd.exe" style "opening_glass_title" pos (58, 5)
            fixed:
                pos (963, 1)
                xysize (174, 34)
                use opening_window_buttons
            add Solid("#000000") pos (13, 51) xysize (1126, 474)
            add Frame("gui/opening/rail.svg", 5, 5) pos (1107, 51) xysize (32, 474)
            add Frame("gui/opening/track.svg", 5, 5) pos (1108, 83) xysize (30, 76)
            add "gui/phone_modern/phosphor/caret-down-fill.svg" pos (1113, 58) rotate 180 xysize (19, 19)
            add "gui/phone_modern/phosphor/caret-down-fill.svg" pos (1113, 500) xysize (19, 19)
            add DynamicDisplayable(opening_records_popup_text, archive_started) pos (18, 55)

        add Solid("#0c2345") at opening_archive_blackout

        # New errors take focus while earlier copies stay open underneath.
        $ faults = (
            (965, 460, 5.30, "ArchiveReader.exe", "数据错误（循环冗余检查）。"),
            (1013, 508, 6.10, "文件系统", "文件或目录损坏，无法读取。"),
            (1061, 556, 6.33, "Internet Explorer", "网页上的脚本发生错误。"),
            (446, 305, 6.47, "Windows", "无法写入缓存。"),
            (494, 353, 6.57, "Windows 资源管理器", "指定的路径不存在。"),
            (1516, 680, 6.64, "应用程序错误", '该内存不能为“read”。'),
            (1564, 728, 6.69, "Windows 错误报告", "无法发送错误报告。"),
            (1026, 549, 6.74, "Microsoft Windows", "程序已停止工作。"),
        ) if persistent.crt_effect_enabled and _preferences.transitions else (
            (1026, 549, 5.30, "ArchiveReader.exe", "数据错误（循环冗余检查）。"),
        )

        for index, (x, y, start, title, message) in enumerate(faults):
            $ last = index == len(faults) - 1
            $ focus_end = 8.13 if last else faults[index + 1][2]
            fixed:
                pos (x, y)
                xysize (508, 254)
                at opening_archive_error_event(start, 8.06 if last else 7.24)
                add "gui/opening/dialog-shadow.svg" pos (-40, -40)
                add "gui/opening/unfocused.svg"
                add "gui/opening/system.svg" pos (412, 1) xysize (82, 34) alpha 0.56
                fixed:
                    xysize (508, 254)
                    at opening_fault_focus(start, focus_end - start)
                    add "gui/opening/dialog.svg"
                    add "gui/opening/close.svg" pos (412, 1)
                text title style "opening_glass_title" pos (18, 6)
                add "gui/phone_modern/phosphor/x.svg" pos (439, 4) xysize (28, 28) matrixcolor ColorizeMatrix("#ffffff", "#ffffff")
                add "gui/opening/oxygen/dialog-close.png" pos (40, 78) xysize (62, 62)
                text message style "opening_win7_message_text" xmaximum 356 pos (126, 107) yanchor 0.5
                add Solid("#dfdfdf") pos (13, 166) xysize (482, 2)
                add Solid("#f0f0f0") pos (13, 168) xysize (482, 73)
                fixed:
                    pos (339, 183)
                    xysize (136, 42)
                    add "gui/opening/inactive.svg"
                    add "gui/opening/action.svg" at opening_fault_focus(start, focus_end - start)
                    text "确定" style "opening_win7_button_text"


screen opening_notice_body(message=None):
    hbox:
        spacing 32
        frame:
            style "opening_loading_panel_frame"
            fixed:
                use opening_web_header("系统通知")
                use opening_web_table("院内消息")
                if message == "consent":
                    text "请仔细阅读术前须知。" style "opening_loading_body_text" pos (86, 377)
                    add Solid("#d8e4f2") pos (86, 473) xysize (1042, 2)
                    use opening_icon("text-plain", 86, 504, 38)
                    text "特殊治疗知情同意书" style "opening_aero_text" pos (135, 501) size 30 color "#003fa2" underline True
                else:
                    text "正在调取病历摘要…" style "opening_loading_body_text" pos (86, 377)
                    use opening_web_progress
        use opening_oscilloscope


screen opening_verification_body(status_text, progress):
    $ meter = AnimatedValue(progress, 100.0, delay=0.22)
    hbox:
        spacing 32
        frame:
            style "opening_loading_panel_frame"
            fixed:
                use opening_web_header("签名核验")
                use opening_web_table("处理进度")
                text status_text style "opening_loading_body_text" pos (86, 416)
                bar value meter style "opening_verification_progress_bar" pos (86, 510) xsize 1042
                add DynamicDisplayable(opening_progress_readout, meter, "opening_verification_percent_text") pos (1128, 565) xanchor 1.0
        use opening_oscilloscope


screen opening_countdown(number):
    zorder 200
    $ animated = persistent.crt_effect_enabled and _preferences.transitions
    fixed:
        if animated and number == 1:
            at opening_montage_power
        add Solid("#000000")
        if animated:
            if number == 3:
                add "opening_montage_three"
            elif number == 2:
                add "opening_montage_two"
            else:
                add "opening_montage_one"

        fixed:
            if animated:
                at opening_montage_card
            add Solid("#000000")
            text "[number]":
                align (0.5, 0.5)
                color "#ffffff"
                if animated:
                    font opening_local_font("ariblk.ttf")
                    size 672
                    outlines [(9, "#ffffff", 0, 0)]
                else:
                    size 192
                    bold True


screen opening_consent_body():
    hbox:
        xfill True
        yfill True
        spacing 32

        frame:
            style "opening_consent_preview_frame"

            vbox:
                xfill True
                yfill True
                spacing 19

                text "市立精神卫生中心" style "opening_consent_center_text"
                text "特殊治疗知情同意书" style "opening_consent_title_text"
                add Solid("#6d98bb") xsize 1101 ysize 3 xalign 0.5
                text "姓名：弗洛　性别：男　年龄：24" style "opening_consent_preview_text"
                text "病历号：████████" style "opening_consent_preview_text"

        use opening_oscilloscope


screen opening_consent_document(adjustment=None, dialogue_mode=False, wait_to_bottom=False):
    modal False
    zorder 20
    style_prefix "opening_consent"
    default local_adjustment = ui.adjustment(raw_changed=opening_consent_adjustment_changed, ranged=opening_consent_adjustment_ranged)
    $ consent_adjustment = adjustment if adjustment is not None else local_adjustment

    if wait_to_bottom:
        timer 0.05 repeat True action If(opening_consent_at_bottom(consent_adjustment), Return(), NullAction())

    fixed:
        xysize (2560, 1440)
        at opening_ui_dimmed, opening_monitor_content
        frame:
            style "opening_consent_dialog_frame"

            vbox:
                xfill True
                yfill True
                spacing 16

                viewport:
                    xfill True
                    ysize 763
                    yadjustment consent_adjustment
                    mousewheel not dialogue_mode
                    draggable not dialogue_mode
                    scrollbars (None if dialogue_mode else "vertical")

                    vbox:
                        xsize 1080
                        spacing 19

                        text "市立精神卫生中心" style "opening_consent_center_text"
                        text "特殊治疗知情同意书" style "opening_consent_title_text"
                        text "姓名：弗洛；性别：男；年龄：24；病历号：████████；诊断：█████████████████；拟行治疗：███████；治疗日期：████年██月██日" style "opening_consent_document_text"

                        text "一、治疗目的" style "opening_consent_section_text"
                        text "因患者目前存在████、████、████及████能力下降等情况，拟实施本次治疗，以稳定精神状态、降低风险，并协助患者恢复基本生活与认知功能。" style "opening_consent_document_text"

                        text "二、治疗方式" style "opening_consent_section_text"
                        text "治疗过程中可能使用镇静、监测、████、精神状态校准及必要的辅助药物。具体方案将由医师根据患者情况调整。" style "opening_consent_document_text"

                        text "三、可能风险" style "opening_consent_section_text"
                        text "本治疗可能出现以下情况：" style "opening_consent_document_text"
                        text "头痛、恶心、乏力、嗜睡；" style "opening_consent_document_text"
                        text "短暂████或███障碍；" style "opening_consent_document_text"
                        text "近期或远期████；" style "opening_consent_document_text"
                        text "情绪波动、焦虑、恐惧或抑郁加重；" style "opening_consent_document_text"
                        text "对████、████或████产生混淆；" style "opening_consent_document_text"
                        text "治疗效果不佳，需追加治疗或调整方案；" style "opening_consent_document_text"
                        text "极少数情况下可能发生严重不良反应，甚至危及生命。" style "opening_consent_document_text"

                        text "四、替代方案" style "opening_consent_section_text"
                        text "患者及家属已知悉可选择药物治疗、心理治疗、观察治疗、转院治疗或暂缓治疗。但延误治疗可能导致病情加重或出现其他风险。" style "opening_consent_document_text"

                        text "五、信息核对" style "opening_consent_section_text"
                        text "患者确认，已如实提供并核对个人信息、病史资料、诊断信息、拟行治疗项目及初始评估结果。" style "opening_consent_document_text"
                        text "上述信息一经签署，将作为本次治疗及后续系统评估的依据。如有遗漏、错误或隐瞒，患者及家属/监护人已知悉可能产生相应风险。" style "opening_consent_document_text"
                        text "姓名：弗洛；性别：男；年龄：24；ID：██████████████████" style "opening_consent_document_text"
                        text "初始属性" style "opening_consent_document_text"
                        text "力量 灵巧 体质 智识 意志" style "opening_consent_document_text"
                        text "患者已知悉并理解以上信息。" style "opening_consent_note_text"
                        text "请核对个人信息。" style "opening_consent_note_text"

                        text "六、患者声明" style "opening_consent_section_text"
                        text "本人已阅读并理解以上内容。医务人员已向本人说明治疗目的、方式、风险、替代方案及可能后果。本人知悉本治疗不保证██████，不保证完全消除症状。" style "opening_consent_document_text"
                        text "本人自愿接受本次治疗。" style "opening_consent_document_text"
                        text "患者签名：______________；家属/监护人签名：______________；医师签名：______________；日期：████年██月██日" style "opening_consent_document_text"
                        text "请确认签署。" style "opening_consent_note_text"

                use opening_page_pager(1, can_next=(not dialogue_mode and not wait_to_bottom and opening_consent_at_bottom(consent_adjustment)))


screen opening_page_pager(page, can_back=False, can_next=False):
    hbox:
        xalign 0.5
        spacing 12

        button:
            id "opening_page_previous"
            style "opening_arrow_button"
            sensitive can_back
            action Return("previous")
            add "gui/phone_modern/phosphor/caret-left-fill.svg":
                xysize (40, 40)
                align (0.5, 0.5)
                matrixcolor ColorizeMatrix(("#15588f" if can_back else "#aabbca"), ("#15588f" if can_back else "#aabbca"))

        text ("01 / 02" if page == 1 else "02 / 02") style "opening_page_number_text" yalign 0.5

        button:
            id "opening_consent_next"
            style "opening_arrow_button"
            sensitive can_next
            action Return()
            add "gui/phone_modern/phosphor/caret-right-fill.svg":
                xysize (40, 40)
                align (0.5, 0.5)
                matrixcolor ColorizeMatrix(("#15588f" if can_next else "#aabbca"), ("#15588f" if can_next else "#aabbca"))


screen opening_identity_preview_body(show_attributes=False):
    hbox:
        xfill True
        yfill True
        spacing 32

        frame:
            style "opening_identity_preview_frame"
            use opening_identity_body(False, 0.0, preview=True, show_attributes=show_attributes)

        use opening_oscilloscope


screen opening_name_insert():
    modal True
    zorder 50

    add Solid("#000000")

    timer 0.8 action Return()

    button:
        style "opening_clear_fullscreen_button"
        action Return()

    key "dismiss" action Return()

    text "弗洛":
        xalign 0.5
        yalign 0.5
        size 77
        color "#ffffff"


screen opening_date_insert():
    modal True
    zorder 50

    add Solid("#000000")

    timer 0.8 action Return()

    button:
        style "opening_clear_fullscreen_button"
        action Return()

    key "dismiss" action Return()

    frame:
        xalign 0.5
        yalign 0.5
        xsize 200
        ysize 200
        background Solid("#ffffff")
        padding (7, 7, 7, 7)

        frame:
            xfill True
            yfill True
            background Solid("#000000")
            padding (0, 0, 0, 0)


screen opening_stat_row(label_text, stat_name, value, locked=False, preview=False):
    frame:
        style "opening_stat_row_frame"

        fixed:
            xfill True
            yfill True

            text label_text style "opening_stat_label_text"
            text "[value]" style "opening_stat_value_text" xpos 270

            if locked:
                text "固定" style "opening_stat_locked_text" xalign 1.0
            elif not preview:
                $ can_decrease = opening_can_adjust_stat(stat_name, -1)
                $ can_increase = opening_can_adjust_stat(stat_name, 1)
                button:
                    style "opening_arrow_button"
                    xpos 205
                    yalign 0.5
                    sensitive can_decrease
                    action Function(opening_adjust_stat, stat_name, -1)
                    add "gui/phone_modern/phosphor/caret-left-fill.svg":
                        xysize (40, 40)
                        align (0.5, 0.5)
                        matrixcolor ColorizeMatrix(("#15588f" if can_decrease else "#aabbca"), ("#15588f" if can_decrease else "#aabbca"))

                button:
                    style "opening_arrow_button"
                    xpos 350
                    yalign 0.5
                    sensitive can_increase
                    action Function(opening_adjust_stat, stat_name, 1)
                    add "gui/phone_modern/phosphor/caret-right-fill.svg":
                        xysize (40, 40)
                        align (0.5, 0.5)
                        matrixcolor ColorizeMatrix(("#15588f" if can_increase else "#aabbca"), ("#15588f" if can_increase else "#aabbca"))


screen opening_identity_body(signature_hovered, signature_progress, preview=False, show_attributes=True):
    hbox:
        xfill True
        yfill True
        spacing 40

        vbox:
            xsize 410
            spacing 20

            text "个人信息核对" style "opening_consent_title_text"
            add Solid("#6d98bb") xsize 398 ysize 3 xalign 0.5
            text "姓名：弗洛" style "opening_identity_field_text"
            text "性别：男" style "opening_identity_field_text"
            text "年龄：24" style "opening_identity_field_text"
            text "ID：████████" style "opening_identity_field_text"

            hbox:
                spacing 24
                text "治疗日期：" style "opening_identity_field_text" yalign 0.5
                frame:
                    background Solid("#7a96ad")
                    padding (4, 4, 4, 4)

                    frame:
                        xsize 227
                        ysize 56
                        background Solid("#fcfdff")
                        padding (0, 0, 0, 0)

            null height 0 yfill True
            if show_attributes:
                text "确认后，初始属性无法更改。" style "opening_consent_note_text"

        if show_attributes:
          vbox:
            xfill True
            yfill True
            spacing 12

            text "初始属性" style "opening_consent_section_text"
            use opening_stat_row("体质", "con", rm_opening_attribute_value("con"), locked=True, preview=preview)
            use opening_stat_row("力量", "str", rm_opening_attribute_value("str"), preview=preview)
            use opening_stat_row("灵巧", "dex", rm_opening_attribute_value("dex"), preview=preview)
            use opening_stat_row("智识", "int", rm_opening_attribute_value("int"), preview=preview)
            use opening_stat_row("意志", "pow", rm_opening_attribute_value("pow"), locked=True, preview=preview)
            if not preview:
                text "剩余可分配点数：[opening_stat_points_remaining()]" style "opening_identity_remaining_text"

            if not preview:
              frame:
                style "opening_signature_frame"
                $ signature_ready = opening_stats_complete()
                $ signature_raised = signature_progress > 0.0
                $ signature_face = "#b1c1d0"
                $ fingerprint_color = "#486688"
                $ fingerprint_relief = "#dfebf6"
                if signature_ready:
                    $ signature_face = opening_color_action_hover if signature_hovered else opening_color_action
                    $ fingerprint_color = "#e9f7ff"
                    $ fingerprint_relief = "#193e62"
                    if signature_raised:
                        $ signature_face = "#3181b4"
                        $ fingerprint_color = opening_color_ivory
                        $ fingerprint_relief = "#2e5982"

                fixed:
                    xfill True
                    yfill True

                    text ("按住确认 1.5 秒完成签名" if signature_ready else "请先分配全部属性点"):
                        style "opening_signature_text"
                        xalign 1.0
                        xoffset -159
                        yalign 0.5

                    fixed:
                        xysize (128, 128)
                        align (1.0, 0.5)
                        add OpeningSignatureRing(signature_progress / 1.5, signature_face) xysize (128, 128)
                        add "gui/hud_flat/source/fingerprint-fill.svg":
                            xysize (64, 64)
                            align (0.5, 0.5)
                            yoffset 2
                            matrixcolor ColorizeMatrix(fingerprint_relief, fingerprint_relief)
                        add "gui/hud_flat/source/fingerprint-fill.svg":
                            xysize (64, 64)
                            align (0.5, 0.5)
                            matrixcolor ColorizeMatrix(fingerprint_color, fingerprint_color)

                        mousearea:
                            area (0, 0, 1.0, 1.0)
                            hovered SetScreenVariable("signature_hovered", True)
                            unhovered [
                                SetScreenVariable("signature_hovered", False),
                                Function(opening_signature_update, False),
                            ]


screen opening_identity_document():
    modal True
    zorder 20
    default signature_hovered = False
    default signature_holding = False
    default signature_progress = 0.0
    default signature_complete = False
    default signature_started_at = None

    key "mousedown_1" action If(
        signature_hovered and opening_stats_complete() and not signature_complete,
        Function(opening_signature_update, True), NullAction())
    key "mouseup_1" action If(
        signature_holding, Function(opening_signature_update, False), NullAction())

    if not signature_complete and (signature_holding or signature_progress > 0.0):
        timer 0.025 repeat True action Function(opening_signature_update)

    if signature_complete:
        timer 0.12 action Return()

    fixed:
        xysize (2560, 1440)
        at opening_ui_dimmed, opening_press_view(opening_press_scale(), glass=True)
        frame:
            style "opening_identity_document_frame"

            fixed:
                xfill True
                yfill True
                use opening_identity_body(signature_hovered, (1.5 if signature_complete else signature_progress))
                fixed:
                    xfill True
                    ysize 56
                    yalign 1.0
                    use opening_page_pager(2, can_back=True)


style opening_disclaimer_text is gui_text:
    xalign 0.0
    text_align 0.0
    size 40
    color "#f2f2f2"
    line_spacing 13
    xfill True
    outlines [(3, "#000000", 0, 0)]

style opening_disclaimer_button is button:
    background Solid("#1f1f1f")
    hover_background Solid("#343434")
    xminimum 240
    yminimum 83
    padding (32, 16, 32, 16)

style opening_disclaimer_button_text is gui_text:
    size 37
    color "#f8f8f8"
    xalign 0.5
    yalign 0.5

style opening_clear_fullscreen_button is button:
    background None
    hover_background None
    xfill True
    yfill True
    padding (0, 0, 0, 0)

style opening_tap_prompt_text is gui_text:
    xalign 0.5
    yalign 0.5
    color "#ddcfae"
    font "SourceHanSansLite.ttf"
    kerning 5
    size 43
    bold False
    outlines []

style opening_water_drop_text is gui_text:
    size 64
    color "#f1f1f1"
    outlines [(3, "#000000", 0, 0)]

# The project layered Ming font does not include a true handwritten style, so this
# uses italic + wider kerning and a softened gray-white color.
# and a softened gray-white color to approximate a drifting memory script.
style opening_memory_text is gui_text:
    size 44
    color "#f4f5ef"
    italic True
    kerning 3
    text_align 0.5
    xalign 0.5
    outlines [(3, "#00000060", 0, 0)]

style opening_loading_panel_frame is frame:
    xsize 1213
    yfill True
    background Solid("#ffffff")
    padding (0, 0)

style opening_loading_heading_text is opening_aero_text:
    size 29
    color "#153c72"
    bold True

style opening_loading_body_text is opening_aero_text:
    size 32
    color "#111820"


style opening_records_matrix_text is gui_text:
    font opening_archive_font
    size 34
    color "#d5d8de"

style opening_records_code_text is gui_text:
    font opening_archive_font
    size 29
    line_spacing 1
    color "#f0ede5"

style opening_win7_message_text is opening_aero_text:
    size 26
    color "#000000"

style opening_win7_button_text is opening_aero_text:
    color "#000000"
    xalign 0.5
    yalign 0.5
    size 24


style opening_verification_progress_bar is bar:
    xfill True
    left_bar Frame("gui/opening/progress.svg", 6, 6)
    right_bar Frame("gui/opening/well.svg", 6, 6)
    ysize 36

style opening_verification_percent_text is opening_aero_text:
    size 30


style opening_consent_preview_frame is frame:
    xsize 1213
    yfill True
    background Solid("#fcfdff")
    padding (56, 40, 56, 40)

style opening_consent_side_frame is frame:
    xfill True
    yfill True
    background Solid("#5f6f68")
    padding (27, 27, 27, 27)

style opening_consent_dialog_frame is frame:
    xpos 209
    ypos 242
    xsize 1213
    ysize 896
    background Solid("#fcfdff")
    padding (45, 32, 45, 32)

style opening_consent_vscrollbar is vscrollbar:
    xsize 24
    base_bar Solid("#4d5a52")
    thumb Solid("#617e6d")

style opening_consent_center_text is gui_text:
    size 31
    color "#214c74"
    bold True
    xalign 0.5
    text_align 0.5

style opening_consent_title_text is gui_text:
    size 45
    color "#214c74"
    bold True
    xalign 0.5
    text_align 0.5

style opening_consent_preview_text is gui_text:
    font opening_document_font
    size 29
    color "#263c4d"

style opening_consent_section_text is gui_text:
    size 33
    color "#214c74"
    bold True
    top_margin 11

style opening_consent_document_text is gui_text:
    font opening_document_font
    color "#263c4d"
    xsize 1080
    size 29
    line_spacing 9

style opening_consent_note_text is gui_text:
    size 25
    color "#263c4d"
    italic False

style opening_consent_next_button is button:
    xalign 1.0
    xminimum 240
    yminimum 64
    background Solid(opening_color_action)
    hover_background Solid(opening_color_action_hover)
    insensitive_background Solid("#bdc6bd")
    padding (32, 12, 32, 12)

style opening_consent_next_button_text is gui_text:
    size 31
    color "#f4f2e8"
    insensitive_color "#566359"
    xalign 0.5
    yalign 0.5

style opening_identity_preview_frame is frame:
    xsize 1213
    yfill True
    background Solid("#fcfdff")
    padding (51, 40, 51, 40)

style opening_identity_document_frame is frame:
    xpos 209
    ypos 242
    xsize 1213
    ysize 896
    background Solid("#fcfdff")
    padding (51, 40, 51, 40)

style opening_identity_field_text is gui_text:
    font opening_document_font
    size 33
    color "#263c4d"

style opening_stat_row_frame is frame:
    xfill True
    ysize 76
    background Solid("#e4eff9")
    padding (21, 9, 21, 9)

style opening_stat_label_text is gui_text:
    xsize 123
    size 31
    color "#405248"
    bold True
    yalign 0.5

style opening_stat_value_text is gui_text:
    xsize 77
    size 33
    color "#233f5e"
    bold True
    text_align 0.5
    yalign 0.5

style opening_stat_locked_text is gui_text:
    xsize 176
    size 27
    color "#536578"
    text_align 0.5
    yalign 0.5

style opening_arrow_button is button:
    xsize 56
    ysize 56
    padding (0, 0, 0, 0)
    background Frame("gui/opening/inactive.svg", 7, 7)
    hover_background Frame("gui/opening/action.svg", 7, 7)
    insensitive_background Solid("#edf2f7")

style opening_page_number_text is gui_text:
    font opening_document_font
    size 26
    color "#496582"

style opening_stat_button is button:
    xsize 83
    ysize 56
    background Solid(opening_color_action)
    hover_background Solid(opening_color_action_hover)
    insensitive_background Solid("#bdc6bd")
    padding (11, 4, 11, 4)

style opening_stat_button_text is gui_text:
    size 39
    color "#f4f2e8"
    insensitive_color "#566359"
    xalign 0.5
    yalign 0.5

style opening_identity_remaining_text is gui_text:
    size 29
    color "#214c74"
    bold True
    xalign 1.0

style opening_signature_frame is frame:
    xfill True
    ysize 131
    background None
    padding (0, 0, 0, 0)

style opening_signature_text is gui_text:
    size 29
    color "#214c74"
