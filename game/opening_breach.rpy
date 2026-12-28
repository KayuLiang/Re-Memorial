# Signal failure on the verification page, before the black leader.
init python:
    renpy.register_shader("rememorial.breach",
        variables="""
            uniform sampler2D tex0;
            uniform float u_breach_time;
            attribute vec2 a_tex_coord;
            varying vec2 v_tex_coord;
        """,
        vertex_300="""
            v_tex_coord = a_tex_coord;
        """,
        fragment_functions="""
            float inkSeed(float n) {
                float h = fract(n * 0.1031);
                h *= h + 33.33;
                return fract(h * (h + h));
            }
            float breachPeak(float x, float width) {
                return max(0.0, 1.0 - abs(x) / width);
            }
            float breachECG(float x) {
                float phase = mod(x, 190.0);
                return 9.0 * breachPeak(phase - 28.0, 10.0)
                     - 14.0 * breachPeak(phase - 60.0, 6.0)
                     + 80.0 * breachPeak(phase - 69.0, 10.0)
                     - 22.0 * breachPeak(phase - 80.0, 7.0)
                     + 15.0 * breachPeak(phase - 127.0, 18.0);
            }
            // A few voiced peaks with a quiet gap between them. Advance
            // along the strip, keeping each bar's amplitude stable in time.
            float inkVoice(float x) {
                float u = fract(x / 940.0);
                float loud = max(0.0, 1.0 - abs(u - 0.29) * 4.2);
                float soft = max(0.0, 1.0 - abs(u - 0.68) * 6.1);
                float hit = max(0.0, 1.0 - abs(u - 0.89) * 13.0);
                float accent = inkSeed(floor(x / 940.0) + 13.0);
                return 0.06 + (0.66 + 0.44 * accent) * loud * loud
                       + (0.82 - 0.52 * accent) * soft + 0.34 * hit;
            }
        """,
        fragment_300="""
            vec2 size = vec2(2560.0, 1440.0);
            float t = u_breach_time;
            float tremor = 6.0 + 11.0 * smoothstep(0.6, 1.64, t);
            vec2 shake = vec2(sin(t * 63.0) + 0.55 * sin(t * 121.0),
                              sin(t * 77.0) + 0.49 * sin(t * 42.0)) * tremor;
            vec2 p = v_tex_coord * size + shake;
            vec3 ink = vec3(0.008, 0.005, 0.022);
            vec3 violet = vec3(0.25, 0.024, 0.51);
            vec3 rose = vec3(0.94, 0.014, 0.275);
            vec3 fire = vec3(1.0, 0.28, 0.03);
            vec3 paper = vec3(1.0, 0.91, 0.75);

            // Rows of the live desktop lose sync independently. A bright
            // ECG trace gets ahead of the broken phosphor edge and the ink.
            vec2 pan = mix(vec2(-779.0, -603.0), vec2(-552.0, -425.0), smoothstep(0.0, 0.36, t));
            vec2 origin = vec2(1640.0, 540.0) * 1.65 + pan;
            vec2 signalDelta = p - origin;
            float row = floor(p.y / 13.0);
            float band = inkSeed(row + 3.0);
            float cell = inkSeed(floor(p.x / 51.0) + 97.0 * floor(p.y / 17.0));
            float tick = floor(t * 12.0);
            float tear = inkSeed(row + tick * 173.0);
            float lag = (band - 0.5) * 190.0 + (cell - 0.5) * 85.0;
            float travel = abs(signalDelta.x) + 0.22 * abs(signalDelta.y);
            float head = (t - 0.025) * 2230.0 - travel;
            float front = head - 525.0 - lag;
            float fringe = exp(-abs(front) * 0.022);
            float pulse = 0.42 + 0.58 * inkSeed(tick + 32.0);
            float fault = smoothstep(-310.0, 25.0, head - lag) * (1.0 - smoothstep(95.0, 370.0, front));
            float slip = (tear - 0.75) * step(0.77, tear) * 430.0;
            vec2 q = p + vec2((slip + (band - 0.5) * 24.0) * fault, 0.0);
            vec2 uv = (q - pan) / (size * 1.65);
            vec3 machine = texture2D(tex0, uv).rgb;
            float scan = 0.89 + 0.11 * sin(q.y * 1.24);
            vec2 echo = uv + vec2((125.0 * band - 185.0) / size.x, 0.0);
            vec3 spill = texture2D(tex0, echo).rgb;
            float pieces = smoothstep(0.38, 0.58, band * 0.75 + cell * 0.25);
            machine = mix(machine, spill * scan, pieces * fault * 0.54);
            machine.b += step(0.87, cell) * smoothstep(0.75, 0.95, tear) * fault * 0.48;

            float bleed = smoothstep(0.0, 155.0, front);
            float impact = smoothstep(0.45, 1.25, t);
            vec2 d = p - mix(origin, vec2(1550.0, 710.0), impact);
            float angle = 0.032 * impact;
            float x = d.x - angle * d.y;
            float y = d.y + angle * d.x;
            float spread = smoothstep(10.0, 150.0, head - 525.0);
            float gray = dot(machine, vec3(0.26, 0.62, 0.12));
            // Only the brightest parts of the old page survive the signal loss.
            vec3 remnant = (violet * 0.49 + rose * step(0.86, tear) * 0.32) * gray;
            vec3 color = mix(machine, ink + remnant, bleed);
            float sparks = step(0.42, band) * (0.50 + 0.50 * step(0.34, tear));
            float charge = exp(-abs(front) * 0.008) * (0.43 + 0.57 * band);
            color = mix(color, vec3(0.012, 0.104, 0.068), charge * (0.60 + 0.26 * scan));
            color += vec3(0.11, 1.13, 0.42) * fringe * sparks * pulse
                   + vec3(0.04, 0.28, 0.13) * charge * pulse;

            // The white-hot core and green spill are the old scope trace.
            // Let the flat orange voice print catch up to it on the next beat.
            float lead = smoothstep(-48.0, 48.0, head) * (1.0 - spread);
            float phase = x - 48.0 * t + 32.0;
            float lineY = y + breachECG(phase) * (0.62 + 0.55 * inkSeed(floor(phase / 190.0)));
            float wire = abs(lineY) / max(1.0, 0.76 * fwidth(lineY));
            float beam = 1.0 - smoothstep(1.0, 3.7, wire);
            float halo = exp(-0.069 * abs(lineY)) + 0.30 * exp(-0.012 * abs(lineY));
            float scope = (1.0 - smoothstep(14.0, 154.0, abs(y) + lag * 0.26))
                        * smoothstep(-68.0, 170.0, head - lag) * (1.0 - spread);
            vec2 lines = abs(fract(vec2(x, y) / 26.0 + 0.5) - 0.5) * 26.0;
            float grid = 1.0 - smoothstep(0.4, 1.45, min(lines.x, lines.y));
            color = mix(color, vec3(0.028, 0.095, 0.075) + grid * vec3(0.05, 0.19, 0.14), scope * 0.74);
            color += (vec3(0.68, 1.0, 0.74) * beam + vec3(0.10, 0.62, 0.31) * halo)
                     * lead * (0.77 + 0.65 * pulse);

            // Fine spectral bars take over from the green trace.
            float bx = (x + 360.0 * t + (band - 0.5) * 2.3) / 5.0;
            float amp = inkVoice(floor(bx) * 5.0) * (0.24 + 1.3 * inkSeed(floor(bx)));
            float h = abs(y);
            float stripe = (1.0 - smoothstep(0.24, 0.49, abs(fract(bx) - 0.5)));
            float envelope = max(0.0, 1.0 - h / (4.0 + amp * 285.0));
            vec3 spectrum = mix(violet, rose, smoothstep(0.05, 0.55, envelope));
            spectrum = mix(spectrum, fire, smoothstep(0.60, 0.92, envelope));
            color += spread * (spectrum * envelope * (0.33 + 0.82 * stripe)
                   + fire * 0.36 * exp(-0.014 * h) + paper * exp(-0.33 * h));
            gl_FragColor = vec4(color, 1.0);
        """,
    )

    # This pass covers the entire final image, including the reflected CRT.
    renpy.register_shader("rememorial.tube_cut",
        variables="""
            uniform sampler2D tex0;
            uniform float u_cut_time;
            attribute vec2 a_tex_coord;
            varying vec2 v_tex_coord;
        """,
        vertex_300="""
            v_tex_coord = a_tex_coord;
        """,
        fragment_300="""
            vec2 size = vec2(2560.0, 1440.0);
            vec2 offset = (v_tex_coord - 0.5) * size;
            float t = u_cut_time;
            float shut = t - 0.995;
            float squash = mix(1.0, 0.014, smoothstep(0.095, 0.255, shut));
            offset.y /= squash;
            float kick = -14.0 * smoothstep(0.0, 0.045, shut)
                         + 22.0 * smoothstep(0.045, 0.095, shut)
                         - 8.0 * smoothstep(0.095, 0.255, shut);
            float rush = smoothstep(0.88, 1.12, t);
            vec2 uv = 0.5 + (offset + vec2(kick, 0.0)) / (size * (1.0 + 4.8 * rush * rush));
            vec3 color = texture2D(tex0, clamp(uv, 0.0, 1.0)).rgb;
            float dropout = smoothstep(0.925, 0.951, t) - smoothstep(0.96, 0.99, t)
                          + smoothstep(1.01, 1.04, t) - smoothstep(1.05, 1.08, t);
            float gate = 1.0 - smoothstep(719.0, 722.0, abs(offset.y));
            float ember = smoothstep(0.17, 0.26, shut);
            color = mix(color * (1.0 - 0.79 * dropout), vec3(1.0, 0.91, 0.75), ember * 0.88);
            color *= gate * (1.0 - smoothstep(0.255, 0.365, shut));
            gl_FragColor = vec4(color, 1.0);
        """,
    )


transform opening_breach_clock:
    pos (0, 0)
    anchor (0, 0)
    zoom 1.0
    mesh True
    shader "rememorial.breach"
    u_breach_time 0.0
    linear 0.78 u_breach_time 0.78


transform opening_montage_power:
    mesh True
    shader "rememorial.tube_cut"
    u_cut_time 0.0
    linear 1.4 u_cut_time 1.4


# Each illustration is already behind the black card when it cuts away.
transform opening_montage_card:
    alpha 1.0
    pause 0.25
    alpha 0.0


image opening_montage_three:
    "gui/opening/montage/rupture.png"
    xysize (2560, 1440)
    align (0.5, 0.5)
    pause 0.25
    zoom 1.045 xoffset -20
    linear 0.065 zoom 1.0 xoffset 0
    pause 0.33
    zoom 1.69 xoffset 316 yoffset -11


image opening_montage_two:
    "gui/opening/montage/scatter.png"
    xysize (2560, 1440)
    align (0.5, 0.5)
    pause 0.25
    zoom 1.04 xoffset 18
    linear 0.08 zoom 1.0 xoffset 0
    pause 0.30
    zoom 2.15 xoffset 225 yoffset 128


image opening_montage_one:
    "gui/opening/montage/fall.png"
    xysize (2560, 1440)
    align (0.5, 0.5)
    pause 0.25
    zoom 1.16 yoffset -106
    easein 0.14 yoffset 82
    "gui/opening/montage/impact.png"
    zoom 1.055 yoffset 16
    linear 0.05 zoom 1.0 yoffset 0
    pause 0.20
    "gui/opening/montage/scatter.png"
    zoom 2.5 xoffset 296 yoffset 132
    pause 0.075
    "gui/opening/montage/iris.png"
    zoom 1.0 xoffset 0 yoffset 0
