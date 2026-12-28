# Standalone ink divider. Text and controls belong above this shader layer.
init -7 python:
    # Design pixels at 2560 x 1440. Adjust these, then restart the preview.
    RM_CASE_INK_SETTINGS = dict(
        amplitude=150.0,       # 整条边缘的外移、形变强度；另有限幅避免长尖舌
        feature_size=125.0,    # 消解孔洞的尺度，越大越缓慢厚重
        speed=40.0,            # 墨体与孔洞向空白区流动的设计像素 / 秒
        travel_width=1.50,     # 生命周期行程倍率；不缩放气泡形状或移送速度
        bubble_width=.90,     # 气泡横向尺寸，1为原尺寸，.9略微收窄
        bubble_density=.90,   # 二维出生点的启用比例；原版为.78
        cohesion=.50,          # 同一墨体的弯曲、粘连程度（0～1）
        roughness=.20,         # 小尺度起伏相对强度（0～1）
        flow_length=125.0,     # 新生裂口长至完整尺寸所需的外移距离
        dissolve_start=125.0,  # 出生深度的中心；实际在其两侧错开出生
        erosion=1.00,          # 侵蚀深度，越大越容易扩口、切断墨颈
        core_opacity=.995,     # 连通墨体与分离墨块保持同样的实黑
        wash_opacity=.15,      # 单层窄灰缘的不透明度
        wash_spread=6.0,       # 灰缘宽度，设计像素
        pigment=.025,          # 固定在纸面上的轻微颗粒
    )
    RM_CASE_INK_PAGES = (
        ("reference", "参考", (-.12, .62)),
        ("summary", "概览", (.65, 1.12)),
        ("attributes", "属性", (.035, 1.12)),
        ("statuses", "状态", (.92, 1.12)),
    )

    class RMCaseInkMotion:
        def __init__(self):
            self.page = "reference"
            self.position = self.origin = self.target = RM_CASE_INK_PAGES[0][2]
            self.progress = 1.0
            self.clock = 0.0
            self.paused = False
            self.last_st = None
            self.paper_limit = None

        def select(self, page):
            self.origin = self.position
            self.target = next(row[2] for row in RM_CASE_INK_PAGES if row[0] == page)
            self.progress = 0.0
            self.page = page

        def __call__(self, trans, st, at):
            # Native ATL callback: retain the current position when retargeted.
            dt = max(0.0, st - self.last_st) if self.last_st is not None else 0.0
            self.last_st = st
            if not self.paused:
                self.clock += dt
            self.progress = min(1.0, self.progress + dt / .55)
            ease = 1.0 - (1.0 - self.progress) ** 3
            self.position = self.target if self.progress == 1.0 else tuple(a + (b - a) * ease for a, b in zip(self.origin, self.target))
            return self.sample(trans, st, at)

        def sample(self, trans, st, at):
            # Secondary passes read the paint state without advancing its clock.
            trans.u_case_ink_bounds = self.position
            trans.u_case_ink_clock = self.clock
            # Prototype-only paper reserve. It travels with the divider while
            # switching to/from attributes, rather than snapping on by tab name.
            coverage = max(0.0, min(1.0, (self.position[0] - .08) / (.65 - .08)))
            trans.u_case_ink_paper_limit = -1.0 if self.paper_limit is None else -.5 + (self.paper_limit + .5) * coverage
            s = RM_CASE_INK_SETTINGS
            trans.u_case_ink_shape = (s['amplitude'], s['feature_size'], s['speed'], s['cohesion'])
            trans.u_case_ink_material = (s['core_opacity'], s['wash_opacity'], s['wash_spread'], s['pigment'])
            trans.u_case_ink_roughness = s['roughness']
            trans.u_case_ink_flow = (s['flow_length'], s['dissolve_start'], s['erosion'])
            trans.u_case_ink_lifecycle = (s['travel_width'], s['bubble_width'], s['bubble_density'])
            return 0.0

    RM_INK_FRAGMENT_FUNCTIONS = """
        float rm_ink_random(vec3 p) {
            return fract(sin(dot(p, vec3(127.1, 311.7, 74.7))) * 43758.5453);
        }
        float rm_ink_noise(vec3 p) {
            vec3 i = floor(p);
            vec3 f = fract(p);
            f = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
            return mix(
                mix(mix(rm_ink_random(i), rm_ink_random(i + vec3(1,0,0)), f.x),
                    mix(rm_ink_random(i + vec3(0,1,0)), rm_ink_random(i + vec3(1,1,0)), f.x), f.y),
                mix(mix(rm_ink_random(i + vec3(0,0,1)), rm_ink_random(i + vec3(1,0,1)), f.x),
                    mix(rm_ink_random(i + vec3(0,1,1)), rm_ink_random(i + vec3(1,1,1)), f.x), f.y), f.z);
        }
        float rm_ink_density(vec2 p, float t, vec4 shape, float roughness, vec3 flow, vec3 lifecycle) {
            // Every noise scale travels through the SAME outward coordinate.
            // Since inside is positive in the black area, +time sampling moves
            // actual ink features toward negative inside (into the blank area).
            vec2 q = vec2((p.x + t * shape.z) / shape.y,
                          p.y / (shape.y * 1.15));
            vec2 warp = vec2(rm_ink_noise(vec3(q * .55 + vec2(13.0, 7.0), 0.0)),
                             rm_ink_noise(vec3(q * .55 + vec2(41.0, 29.0), 0.0))) * 2.0 - 1.0;
            vec2 w = q + warp * shape.w;
            float carrier = rm_ink_noise(vec3(w, 3.0)) * 2.0 - 1.0;
            float above = rm_ink_noise(vec3(w + vec2(0.0, 1.5), 3.0)) * 2.0 - 1.0;
            float below = rm_ink_noise(vec3(w - vec2(0.0, 1.5), 3.0)) * 2.0 - 1.0;
            // Remove the broad vertical trend instead of letting the lower
            // lobes inherit an ever larger displacement from the carrier.
            float balanced = .5 * (carrier - .5 * (above + below));
            float shoulders = rm_ink_noise(vec3(q * 2.4 + warp * .7 + vec2(11.0, 23.0), 5.0)) * 2.0 - 1.0;
            float detail = rm_ink_noise(vec3(q * 4.2 + warp + vec2(37.0, 51.0), 9.0)) * 2.0 - 1.0;
            float ink = shape.x * (.75 * balanced + .40 * shoulders + roughness * .18 * detail);
            ink /= sqrt(1.0 + (ink / 105.0) * (ink / 105.0));
            // In material coordinates all geometry is stationary. Along an
            // outward trajectory, the reservoir only thins and cuts only grow:
            // a remnant can detach/dissolve, never respawn as a separate drop.
            float cut = 0.0;
            vec2 cell = floor(w);
            for (int j = -1; j <= 1; j++) {
                for (int i = -1; i <= 1; i++) {
                    vec2 tile = cell + vec2(float(i), float(j));
                    float rx = rm_ink_random(vec3(tile, 17.0));
                    float ry = rm_ink_random(vec3(tile, 31.0));
                    float life = rm_ink_random(vec3(tile, 53.0));
                    if (life > 1.0 - lifecycle.z) {
                        vec2 seed = tile + .15 + .70 * vec2(rx, ry);
                        float centerX = seed.x * shape.y - t * shape.z;
                        float birthDepth = flow.y * lifecycle.x + shape.y * .74 * (life - .5);
                        float travel = max(0.0, birthDepth - centerX);
                        float growth = smoothstep(0.0, flow.x * lifecycle.x, travel);
                        float radius = shape.y * (.55 + .18 * rx) * growth;
                        // The shared material warp bends every growing gap;
                        // jittered 2D seeds have no common row or birth line.
                        vec2 delta = (w - seed) * vec2(1.0 / lifecycle.y, 1.15);
                        float damage = max(0.0, radius - length(delta) * shape.y);
                        cut = sqrt(cut * cut + damage * damage);
                    }
                }
            }
            // Widen the erosion band independently of the material coordinates.
            // Cells retain their size and speed; their growth takes more travel.
            return .65 * p.x / lifecycle.x + ink - flow.z * cut;
        }
    """

    renpy.register_shader("rm.case_ink_divider", variables="""
        attribute vec2 a_tex_coord;
        varying vec2 v_case_ink_uv;
        uniform vec2 u_model_size;
        uniform vec2 u_drawable_size;
        uniform vec2 u_case_ink_bounds;
        uniform float u_case_ink_clock;
        uniform vec4 u_case_ink_shape;
        uniform vec4 u_case_ink_material;
        uniform float u_case_ink_roughness;
        uniform vec3 u_case_ink_flow;
        uniform vec3 u_case_ink_lifecycle;
        uniform float u_case_ink_header;
        uniform float u_case_ink_paper_limit;
    """, vertex_300="""
        v_case_ink_uv = a_tex_coord;
    """, fragment_functions=RM_INK_FRAGMENT_FUNCTIONS, fragment_300="""
        vec2 pixel = v_case_ink_uv * u_model_size;
        vec2 bounds = u_case_ink_bounds;
        if (u_case_ink_header >= 0.0) {
            // Bend the actual contour offscreen above the content; do not clip
            // its alpha along a horizontal line or add a navigation backplate.
            vec2 headerBounds = u_case_ink_header > .5 ? vec2(-1.5, 2.5) : vec2(2.5, 2.6);
            bounds = mix(headerBounds, bounds, smoothstep(224.0, 320.0, pixel.y));
        }
        float inside = min(pixel.x - bounds.x * u_model_size.x,
                           bounds.y * u_model_size.x - pixel.x);
        // The check uses the same moving, eroding ink along a closed contour.
        bool pool = u_case_ink_header < -1.5;
        float along = pixel.y;
        float perimeter = 1.0;
        if (pool) {
            vec2 axes = bounds * u_model_size;
            vec2 q = (pixel - u_model_size * 0.5) / axes;
            float angle = atan(q.y, q.x + 0.000001);
            float radius = 1.0 + .047*sin(3.0*angle+.4) + .037*cos(5.0*angle-.8);
            vec2 v = abs(q);
            float r = pow(pow(v.x,2.55)+pow(v.y,2.55),1.0/2.55);
            vec2 grad = pow(v / max(r,.001),vec2(1.55)) / axes;
            inside = (radius-r) / max(length(grad),1.0/max(axes.x,axes.y));
            perimeter = 3.141593 * (axes.x + axes.y);
            along = (angle/6.283185 + .5) * perimeter;
        }
        float field = .8 * inside;
        // Bound the outward reservoir and the deepest possible growing cut.
        float band = ((105.0 + u_case_ink_flow.z * u_case_ink_shape.y * .73 * 3.0) / .65 + 32.0) * u_case_ink_lifecycle.x;
        if (abs(inside) < band) {
            float density = rm_ink_density(vec2(inside, along), u_case_ink_clock, u_case_ink_shape, u_case_ink_roughness, u_case_ink_flow, u_case_ink_lifecycle);
            if (pool && along > .90*perimeter) {
                float wrap = rm_ink_density(vec2(inside,along-perimeter), u_case_ink_clock, u_case_ink_shape, u_case_ink_roughness, u_case_ink_flow, u_case_ink_lifecycle);
                density = mix(density,wrap,smoothstep(.90*perimeter,perimeter,along));
            } else if (!pool) {
                density = mix(.8*inside,density,smoothstep(0.0,56.0,along)*(1.0-smoothstep(u_model_size.y-56.0,u_model_size.y,along)));
            }
            // Outside all possible contours, join the analytic interior with
            // matching derivatives. A hard branch creates a false vertical rim.
            float blend = 1.0 - smoothstep(band - 16.0, band, abs(inside));
            if (pool) {
                vec2 margin = min(pixel,u_model_size-pixel);
                blend *= smoothstep(8.0,54.0,min(margin.x,margin.y));
            }
            field = mix(field, density, blend);
        }
        if (u_case_ink_paper_limit >= 0.0) {
            // Smoothly intersect the material with a narrow organic reserve.
            // The slight irregular inset avoids a straight clipped ink wall.
            float inset = 14.0 + 16.0 * rm_ink_noise(vec3(pixel.y * .007, u_case_ink_clock * .08, 57.0));
            float reserve = .8 * (pixel.x - u_case_ink_paper_limit * u_model_size.x - inset);
            float rounding = max(20.0 - abs(field - reserve), 0.0) / 20.0;
            field = min(field, reserve) - rounding * rounding * 5.0;
        }
        // Convert density to approximate physical-pixel distance so a flat
        // density gradient cannot turn the gray rim into a broad cloudy halo.
        float gradient = length(vec2(dFdx(field), dFdy(field)));
        float distance = field / max(gradient, .0001);
        float core = smoothstep(-.75, .75, distance);
        float cloud = rm_ink_noise(vec3(pixel * .016, 0.0));
        float fibre = rm_ink_noise(vec3(pixel * .13 + 71.0, 0.0));
        float speckle = rm_ink_random(vec3(floor(pixel * .7), 12.0));
        float pigment = u_case_ink_material.w * (.2 + .55 * cloud + .25 * fibre + .2 * speckle);
        float rimWidth = u_case_ink_material.z * u_drawable_size.x / u_model_size.x;
        float rim = smoothstep(-rimWidth, 0.0, distance) * (1.0 - core);
        float aRim = rim * u_case_ink_material.y * (.65 + .35 * fibre);
        float aCore = core * u_case_ink_material.x;
        vec4 paint = vec4(vec3(.08 + pigment) * aRim, aRim);
        vec3 stock = pool ? vec3(.095,.102,.112) + .034*cloud : vec3(.006);
        gl_FragColor = vec4((stock + pigment) * aCore, aCore) + paint * (1.0 - aCore);
        if (u_case_ink_paper_limit >= 0.0) {
            // Includes the translucent wash and antialiasing, not just the core.
            gl_FragColor *= smoothstep(u_case_ink_paper_limit * u_model_size.x,
                                      u_case_ink_paper_limit * u_model_size.x + 2.0, pixel.x);
        }
    """)

    renpy.register_shader("rm.case_ink_marks", variables="""
        uniform sampler2D tex0;
        varying vec2 v_case_ink_uv;
    """, fragment_250="""
        vec4 caseMark = texture2D(tex0, v_case_ink_uv);
        if (caseMark.a < .001) discard;
    """, fragment_400="""
        vec3 markColor = caseMark.rgb / max(caseMark.a, .001);
        // Only dark linework changes polarity. Red selection and its ivory
        // lettering keep their semantic colors on both materials.
        float darkMark = 1.0 - smoothstep(.18, .22, max(max(markColor.r, markColor.g), markColor.b));
        markColor = mix(markColor, vec3(.9412, .8980, .8157), gl_FragColor.a * darkMark);
        gl_FragColor = vec4(markColor * caseMark.a, caseMark.a);
    """)

transform rm_case_ink_surface(motion, header=-1.0):
    mesh True
    shader "rm.case_ink_divider"
    u_case_ink_bounds (-.12, .62)
    u_case_ink_clock 0.0
    u_case_ink_shape (150.0, 125.0, 40.0, .50)
    u_case_ink_material (.995, .15, 6.0, .025)
    u_case_ink_roughness .20
    u_case_ink_flow (125.0, 125.0, 1.00)
    u_case_ink_lifecycle (1.50, .90, .90)
    u_case_ink_header header
    function motion

screen rm_case_ink_panel(motion, height=1440, header=-1.0):
    add Solid("#000", xysize=(config.screen_width, height)) at rm_case_ink_surface(motion, header):
        id "case_ink_surface"

screen rm_case_ink_preview():
    modal True
    zorder 250
    default motion = RMCaseInkMotion()
    add Solid("#eeeae1")
    use rm_case_ink_panel(motion, height=1280)

    # Preview controls are ordinary, stationary screen content above the ink.
    add Solid("#eeeae1") ypos 1280 ysize 160
    add Solid("#bcb7ac") ypos 1280 ysize 2
    text "墨液切页" id "case_ink_caption":
        pos (80, 1328)
        font "fonts/source-han-serif/SourceHanSerifSC-SemiBold.otf"
        size 50
        color "#171715"
    hbox:
        pos (440, 1312)
        spacing 22
        for key, caption, bounds in RM_CASE_INK_PAGES:
            textbutton caption:
                id ("case_ink_" + key)
                style "rm_case_ink_control"
                selected motion.page == key
                action Function(motion.select, key)
        textbutton ("继续流动" if motion.paused else "暂停流动"):
            id "case_ink_pause"
            style "rm_case_ink_control"
            xsize 250
            action ToggleField(motion, "paused")
        textbutton "返回":
            id "case_ink_close"
            style "rm_case_ink_control"
            action Return()
    key "game_menu" action Return()

style rm_case_ink_control is button:
    xysize (220, 96)
    padding (16, 10)
    background None
    hover_background "#ded8cb"
    selected_background "#191a17"

style rm_case_ink_control_text is button_text:
    font "fonts/source-han-serif/SourceHanSerifSC-Regular.otf"
    size 40
    color "#171715"
    selected_color "#eeeae1"
    align (.5, .5)

label rm_case_ink_demo:
    call screen rm_case_ink_preview
    return
