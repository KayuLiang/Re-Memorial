init -8 python:
    import pygame
    from functools import lru_cache
    from game.systems import rm_dice_motion, rm_ink_flow

    with renpy.file("gui/dice_obsidian/realtime.json") as _file:
        RM_REALTIME_MODELS = json.load(_file)
    with renpy.file("gui/action_selector/dice/framing.json") as _file:
        RM_DIE_FRAMING = {int(n):tuple(frame) for n,frame in json.load(_file).items()}
    # CC0 paper scan: ambientCG Paper002, also used by the Blender cardstock study.
    RM_DICE_FIBRES = "gui/dice_obsidian/paper-fibres.webp"

    # The same Blender mesh and camera angles as destination/dice/render.py.
    # Resin tint, XYZ rotation, bevel.
    RM_ROLL_FINISH = {
        4:  ((.77,.55,1.0), (18,-43,-8), .056),
        6:  ((1.0,.345,.038), (24,-29,-12), .107),
        8:  ((.01,.82,.94), (8,8,9), .077),
        10: ((1.0,.22,.54), (12,-14,-7), .055),
        12: ((.84,.97,.035), (9,-19,-10), .057),
        20: ((1.0,.76,.025), (4,-7,12), .040),
    }

    def rm_live_atlas(faces,toy=True):
        parts = []
        for index,value in enumerate(faces):
            digits = len(str(value))
            if toy:
                font = "gui/hud_sticker/fonts/BarlowCondensed-BlackItalic.ttf"
                size = min(138,244//digits)
            else:
                font = "fonts/source-han-serif/SourceHanSerifSC-SemiBold.otf"
                size = min(112 if len(faces)==4 else 94,180//digits)
            glyph = Fixed(Text(str(value),font=font,size=size,color="#ffffff",
                xalign=.5,yalign=.5,yoffset=-6 if toy else -5,layout="nobreak"),xysize=(128,128))
            parts.extend(((index*128,0),glyph))
        return Composite((128*len(faces),128),*parts)

    def rm_live_stone(faces,atlas,pose,cam,resolution=240,position=(0,0,0),toy=True,plate=False):
        sides = len(faces)
        tint,_,bevel = RM_ROLL_FINISH[sides]
        surface = rm_sel_image("dice/toy-d%d-blank" % sides) if plate else RM_DICE_FIBRES
        return (Model(size=(resolution,resolution)).texture(atlas).texture(surface).shader("rm.live_die_"+str(sides))
            .uniform("u_plate",RM_DIE_FRAMING[sides] if plate else (0.0,0.0,0.0))
            .uniform("u_resin",tint+(bevel if toy else 0.0,))
            .uniform("u_dice_q",pose).uniform("u_dice_view",cam['view'])
            .uniform("u_dice_up",cam['up']).uniform("u_dice_scale",cam['scale'])
            .uniform("u_dice_position",tuple(position)))

    def rm_resin_up(sides,face):
        # The mould is aligned to an edge on D6 and a corner on the other solids.
        verts = RM_REALTIME_MODELS[str(sides)]["vertices"]
        a,b = (verts[i] for i in face["vertices"][:2])
        return rm_dice_motion.unit([(x+y)/2-z if sides==6 else x-z for x,y,z in zip(a,b,face["center"])])

    @lru_cache(maxsize=6)
    def rm_card_pose(sides):
        # Match the identifying face in the Blender photograph before orbiting.
        m = rm_dice_motion
        model = RM_REALTIME_MODELS[str(sides)]
        face = model["faces"][-1]
        up = rm_resin_up(sides,face)
        q = m.align(face["normal"], (0,0,1))
        u = m.rotate(q,up)
        q = m.multiply(m.axis_angle((0,0,1),math.atan2(u[0],u[1])),q)
        for axis,degrees in zip(((1,0,0),(0,1,0),(0,0,1)),RM_ROLL_FINISH[sides][1]):
            q = m.multiply(m.axis_angle(axis,math.radians(degrees)),q)
        return m.multiply(m.axis_angle((1,0,0),math.radians(68)),q)

    @lru_cache(maxsize=6)
    def rm_printed_pose(sides):
        # The shared hand card rotates the D6 photo clockwise in screen space.
        pose = rm_card_pose(sides)
        if sides == 6:
            turn = rm_dice_motion.axis_angle(rm_dice_motion.camera(0)['view'],math.radians(-15))
            pose = rm_dice_motion.multiply(turn,pose)
        return pose

    def rm_resin_axes(sides,face):
        # Choose the most legible in-plane orientation from the card camera.
        m = rm_dice_motion
        up = rm_resin_up(sides,face)
        q = rm_card_pose(sides)
        camera = m.camera(0)
        def upright(u):
            r = m.cross(u,face["normal"])
            return m.dot(m.rotate(q,u),camera["up"])+m.rotate(q,r)[0]
        count = len(face["vertices"])
        options = [m.rotate(m.axis_angle(face["normal"],i*math.tau/count),up) for i in range(count)]
        up = max(options,key=upright)
        return m.cross(up,face["normal"]),up

    @lru_cache(maxsize=60)
    def rm_resin_rest(sides,index=0):
        # Align the selected numeral with the reader without changing the top face.
        m = rm_dice_motion
        model = RM_REALTIME_MODELS[str(sides)]
        pose = m.landing_pose(model,index)
        if sides == 4:
            yaw = .78  # Expose both facets sharing the top vertex.
        else:
            up = m.rotate(pose,rm_resin_axes(sides,model["faces"][index])[1])
            yaw = math.atan2(up[0],up[1])
        return m.multiply(m.axis_angle((0,0,1),yaw),pose)

    class RMRealtimeDice(renpy.Displayable):
        """Resin dice and drag input on the check's animated ink field."""
        def __init__(self, rows, selection=False, **kwargs):
            super(RMRealtimeDice, self).__init__(**kwargs)
            self.selection = selection
            self.signature = None
            self.rows = []
            self.world = dict(bodies=[])
            self.camera_elapsed = 0.0
            self.snap_elapsed = 0.0
            self.atlases = []
            self.sync(rows)
            self.drag_origin = None
            self.drag_tip = None
            self.last_st = None
            self.needs_refresh = False

        card_slots = ()

        def sync(self,rows):
            signature = tuple((r.get('die_id',str(i)),tuple(r['faces'])) for i,r in enumerate(rows))
            if signature == self.signature:
                return
            previous = {r.get('die_id',str(i)):body for i,(r,body) in enumerate(zip(self.rows,self.world['bodies']))}
            self.world = rm_dice_motion.make_world(rows,RM_REALTIME_MODELS)
            for i,(row,body) in enumerate(zip(rows,self.world['bodies'])):
                body['q'] = rm_resin_rest(len(body['faces']))
                body['p'] = [(i-(len(rows)-1)/2)*2.5,0,rm_dice_motion.floor_height(body)]
                body['snap_to'] = list(body['p'])
                old = previous.get(row.get('die_id',str(i)))
                body['snap_from'] = list(old['p']) if old else [body['p'][0],-1.4,body['p'][2]+.3]
                if self.selection:
                    body['p'] = list(body['snap_from'])
            self.rows = list(rows)
            self.signature = signature
            self.atlases = [rm_live_atlas(r['faces'],toy=True) for r in rows]
            self.snap_elapsed = 0
            renpy.redraw(self,0)

        def launch(self, dx=0, dy=-240):
            if rm_dice_motion.throw(self.world,dx,dy,not _preferences.transitions):
                self.drag_origin = self.drag_tip = None
                self.last_st = None
                renpy.redraw(self,0)
                renpy.restart_interaction()

        def per_interact(self):
            # Resume smoothly after a menu. Native loading re-enters call
            # screen and builds a ready table for the same saved check result.
            # Ordinary UI refreshes also call this hook. Resetting last_st here
            # drops a frame on every refresh and can stall a roll under load.
            renpy.redraw(self,0)

        def render(self,width,height,st,at):
            was_rolling = self.world['phase'] == 'rolling'
            dt = max(0,min(.1,st-self.last_st)) if self.last_st is not None else 0
            self.last_st = st
            if self.selection:
                self.snap_elapsed += dt
                t = rm_dice_ease(self.snap_elapsed/.32) if _preferences.transitions else 1
                for body in self.world['bodies']:
                    body['p'] = [a+(b-a)*t for a,b in zip(body['snap_from'],body['snap_to'])]
                cam = rm_dice_motion.camera(0,selection=True)
            else:
                before = self.camera_elapsed
                self.camera_elapsed = self.camera_elapsed+dt if _preferences.transitions else .8
                cam = rm_dice_motion.camera(self.camera_elapsed/.8,pitch_end=68)
                # Early input may queue a throw, but motion starts after the orbit.
                rm_dice_motion.advance(self.world,max(0,self.camera_elapsed-.8)-max(0,before-.8))
            stage_height = 320 if self.selection else 690
            w,h = (1936,320) if self.selection else (config.screen_width,config.screen_height)
            ox,oy = (w-1936)//2,(h-stage_height)//2
            result = renpy.Render(w,h)
            stage = renpy.Render(1936,stage_height)
            stage.add_property("gl_depth",True)
            iw,ih = RM_SELECTION_INK.size if self.selection else (w,h)
            animate_ink = bool(_preferences.transitions) and not self.showing_result
            if not self.showing_result:
                self.ink_time = st if animate_ink else 0.0
                ink = self.ink_surface()
                result.blit(renpy.render(ink,iw,ih,st,at),((w-iw)//2,0))
            blend = 1.0-rm_dice_ease(self.camera_elapsed/.8) if self.card_slots else 0.0
            for index,body in sorted(enumerate(self.world['bodies']),key=lambda item:rm_dice_motion.dot(item[1]['p'],cam['view'])):
                x,y,z = body['p']
                lift = max(0.0,z-rm_dice_motion.floor_height(body))
                sx,sy = rm_dice_motion.project((x+.23*z,y+.34*z,0),cam)
                cx,cy = rm_dice_motion.project(body['p'],cam)
                if blend:
                    # The action desk and roll share the card's exact model centre.
                    dx = (400+rm_check_slot_x(self.card_slots[index])+104-ox-cx)*blend
                    dy = (267+111+156-oy-cy)*blend
                    cx,cy,sx,sy = cx+dx,cy+dy,sx+dx,sy+dy
                shadow = Transform(RM_PAPER_SHADOW,zoom=1.0+.24*lift,yzoom=.48+.52*cam['view'][2],alpha=.80*(1.0-blend)/(1.0+lift))
                stamp = renpy.render(shadow,240,240,st,at)
                sw,sh = stamp.get_size()
                result.blit(stamp,(ox+int(sx-sw*.5),oy+int(sy-sh*.5)))
                pose,die_cam = body['q'],cam
                if blend:
                    sides = len(body['faces'])
                    pose = rm_dice_motion.blend(pose,rm_printed_pose(sides),blend)
                    offset_x,offset_y,span = RM_DIE_FRAMING[sides]
                    scale = 91.0/span
                    cx,cy = cx-offset_x*scale*blend,cy+offset_y*scale*blend
                    die_cam = dict(cam,scale=cam['scale']+(scale-cam['scale'])*blend)
                die = rm_live_stone(body['faces'],self.atlases[index],pose,die_cam,position=body['p'],toy=True)
                drawn = renpy.render(die,240,240,st,at)
                stage.blit(drawn,(cx-120,cy-120))
            result.blit(stage,(ox,oy))
            # The photograph yields to the live markings as the dice lift off.
            if blend and self.camera_elapsed < .18:
                opacity = 1.0-rm_dice_ease(self.camera_elapsed/.18)
                for index,slot in enumerate(self.card_slots):
                    photo = Transform(rm_card_die_art(self.rows[index]['faces']),alpha=opacity)
                    result.blit(renpy.render(photo,91,91,st,at),(459+rm_check_slot_x(slot),489))
            if self.drag_origin:
                guide = renpy.Render(w,h)
                ink = guide.canvas()
                ink.line("#ddbf79",self.drag_origin,self.drag_tip,5)
                ink.circle("#ddbf79",self.drag_origin,12,2)
                ink.circle("#f3ddb0",self.drag_tip,8)
                power = min(1,math.dist(self.drag_origin,self.drag_tip)/520)
                ink.rect("#555744",(ox+768,oy+644,400,7))
                ink.rect("#ddbf79",(ox+768,oy+644,int(400*power),7))
                result.blit(guide,(0,0))
            if was_rolling and self.world['phase'] == 'settled':
                self.needs_refresh = True
                renpy.timeout(0)
            spreading = animate_ink and not self.selection and self.ink_time < RM_ROLL_INK_DURATION
            if spreading or self.world['phase'] == 'rolling' or (self.selection and self.snap_elapsed < .32) or (not self.selection and self.camera_elapsed < .8):
                renpy.redraw(self,0)
            elif animate_ink and (self.selection or self.rows):
                renpy.redraw(self,1.0/24)
            return result

        def result_ink_motion(self,trans,st,at):
            # The dice fade independently. Continue from the last displayed ink frame.
            trans.u_roll_clock = rm_roll_ink_clock(self.ink_time+st)
            return 1.0/24

        def ink_surface(self):
            animate = bool(_preferences.transitions)
            if self.selection:
                scale = .40+.60*rm_dice_ease(self.ink_time/.32) if animate else 1.0
                return Transform(RM_SELECTION_INK,u_case_ink_clock=self.ink_time,
                    u_case_ink_bounds=(.425*scale,.401*scale))
            seed = getattr(self,'ink_seed',self.world['seed'])
            # An unavailable check has no throw. Match the result paper on its first frame.
            animate = animate and bool(self.rows)
            elapsed = self.ink_time if animate else RM_ROLL_INK_DURATION
            progress = min(1.0,elapsed/RM_ROLL_INK_DURATION)
            pan = 1.0-rm_dice_ease(self.camera_elapsed/.8) if animate else 0.0
            return Transform(rm_roll_ink_model(seed),u_roll_fill=progress,u_roll_clock=rm_roll_ink_clock(elapsed),u_roll_pan=pan,
                function=self.result_ink_motion if self.showing_result and animate else None,
                u_card_origin=(((504+sum(rm_check_slot_x(i) for i in self.card_slots)/len(self.card_slots))/config.screen_width,534.0/config.screen_height)
                               if self.card_slots else (.5,512.0/config.screen_height)))

        def event(self,ev,x,y,st):
            if self.selection:
                return
            if self.needs_refresh:
                self.needs_refresh = False
                renpy.restart_interaction()
            if self.world['phase'] == 'settled':
                return
            if self.world['phase'] != 'ready':
                return
            w,h = config.screen_width,config.screen_height
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                if not (0 <= x < w and 0 <= y < h):
                    return
                # The GL model has no source alpha mask. Sample its rendered ink at press time.
                ink = renpy.render(self.ink_surface(),w,h,st,st)
                left,top = min(w-8,max(0,int(x)-4)), min(h-8,max(0,int(y)-4))
                patch = ink.subsurface((left,top,8,8))
                if renpy.render_to_surface(patch,resize=True).get_at((int(x)-left,int(y)-top))[3] < 128:
                    return
                self.drag_origin = self.drag_tip = (x,y)
                renpy.redraw(self,0)
                raise renpy.IgnoreEvent()
            if self.drag_origin and ev.type == pygame.MOUSEMOTION:
                self.drag_tip = (max(0,min(w-1,x)),max(0,min(h-1,y)))
                renpy.redraw(self,0)
                raise renpy.IgnoreEvent()
            if self.drag_origin and ev.type == pygame.MOUSEBUTTONUP and ev.button == 1:
                dx,dy = x-self.drag_origin[0],y-self.drag_origin[1]
                self.launch(dx,dy)
                raise renpy.IgnoreEvent()
            if self.drag_origin and ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE:
                self.drag_origin = self.drag_tip = None
                renpy.redraw(self,0)
                raise renpy.IgnoreEvent()

        def visit(self):
            return self.atlases

        showing_result = False
        ink_time = 0.0

init -1 python:
    def rm_check_ink_model(size, scale):
        s = RM_CASE_INK_SETTINGS
        return (Model(size=size).grid_mesh(2,2).shader("rm.case_ink_divider")
            .uniform("u_case_ink_header",-2.0).uniform("u_case_ink_paper_limit",-1.0)
            .uniform("u_case_ink_shape",(s['amplitude']*scale,s['feature_size']*scale,s['speed']*scale,s['cohesion']))
            .uniform("u_case_ink_material",(s['core_opacity'],s['wash_opacity'],s['wash_spread']*scale,s['pigment']))
            .uniform("u_case_ink_roughness",s['roughness'])
            .uniform("u_case_ink_flow",(s['flow_length']*scale,s['dissolve_start']*scale,s['erosion']))
            .uniform("u_case_ink_lifecycle",(s['travel_width'],s['bubble_width'],s['bubble_density'])))

    RM_SELECTION_INK = rm_check_ink_model((1040,252),.30)
    RM_ROLL_INK_DURATION = 1.20

    def rm_roll_ink_clock(elapsed):
        # Only the wetted area stops growing. Ease the moving rim down to half speed.
        speed = 1.5/RM_ROLL_INK_DURATION
        tail = elapsed - RM_ROLL_INK_DURATION
        if tail <= 0:
            return speed*elapsed
        return 1.5 + .5*speed*(tail + .4*(1.0-math.exp(-tail/.4)))

    @lru_cache(maxsize=4)
    def rm_roll_ink_model(seed):
        data,(left,top,right,bottom) = rm_ink_flow.spread(seed)
        size = rm_ink_flow.SIZE
        texture = im.Data(("P6\n%d %d\n255\n" % (size,size)).encode("ascii") + data,"wicking.ppm")
        # Frame the deposited ink only after transport. No screen contour feeds the solver.
        width,height = right-left,bottom-top
        margin = max(1.025,math.sqrt(rm_ink_flow.WET_CELLS/(.812*width*height)))
        span_x,span_y = width*margin,height*margin
        window = ((left+right-span_x)*.5,(top+bottom-span_y)*.5,span_x,span_y)
        # Keep the seed on the selected group until the camera reaches the tabletop.
        # Moving the sampling window also keeps the drag hit test in sync.
        center = size//2 + .5
        start = (center - (left+right)*.5, center - (top+bottom)*.5)
        s = RM_CASE_INK_SETTINGS
        return (Model(size=(config.screen_width,config.screen_height)).grid_mesh(2,2)
            .texture(texture).shader("rm.wicking_ink").uniform("u_roll_window",window)
            .uniform("u_roll_grid",float(size)).uniform("u_roll_start",start)
            .uniform("u_roll_shape",(s['amplitude']*.36,s['feature_size']*.90,s['speed']*.45,s['cohesion']))
            .uniform("u_roll_flow",(s['flow_length']*.65,s['dissolve_start']*.55,s['erosion']*.70))
            .uniform("u_roll_lifecycle",(s['travel_width'],s['bubble_width'],s['bubble_density']*.65))
            .uniform("u_roll_roughness",s['roughness']))

    renpy.register_shader("rm.wicking_ink",variables="""
        attribute vec2 a_tex_coord;
        varying vec2 v_roll_uv;
        uniform sampler2D tex0;
        uniform vec4 u_roll_window;
        uniform float u_roll_grid;
        uniform vec2 u_roll_start;
        uniform vec2 u_card_origin;
        uniform float u_roll_pan;
        uniform float u_roll_fill;
        uniform float u_roll_clock;
        uniform vec4 u_roll_shape;
        uniform vec3 u_roll_flow;
        uniform vec3 u_roll_lifecycle;
        uniform float u_roll_roughness;
    """,vertex_300="v_roll_uv = a_tex_coord;",fragment_functions=RM_INK_FRAGMENT_FUNCTIONS,fragment_300="""
        vec2 p = u_roll_window.xy + v_roll_uv*u_roll_window.zw + (u_roll_start+(.5-u_card_origin)*u_roll_window.zw)*u_roll_pan;
        p += .25*vec2(sin(.43*p.y+.14*p.x+u_roll_clock*.84),
                      sin(.41*p.x-.12*p.y-u_roll_clock*.68));
        p += .08*vec2(sin(.94*p.y-.50*p.x+u_roll_clock),cos(.85*p.x+.40*p.y-u_roll_clock));
        // Four bilinear taps reconstruct a smooth cubic B-spline from the wetting grid.
        vec2 base = floor(p-.5), f = p-.5-base, g = 1.0-f;
        vec2 w0 = g*g*g/6.0, w3 = f*f*f/6.0;
        vec2 w1 = (4.0-6.0*f*f+3.0*f*f*f)/6.0;
        vec2 w2 = 1.0-w0-w1-w3, low = w0+w1, high = w2+w3;
        vec2 a = (base-.5+w1/low)/u_roll_grid;
        vec2 b = (base+1.5+w3/high)/u_roll_grid;
        vec3 sheet = mix(mix(texture2D(tex0,a).rgb,texture2D(tex0,vec2(b.x,a.y)).rgb,high.x),
                         mix(texture2D(tex0,vec2(a.x,b.y)).rgb,texture2D(tex0,b).rgb,high.x),high.y);
        float arrival = dot(sheet.rg,vec2(65280.0,255.0))/32768.0;
        float supply = mix(.012,1.0,smoothstep(0.0,1.0,u_roll_fill));
        float slope = max(length(vec2(dFdx(arrival),dFdy(arrival))),.00001);
        float dist = (supply-arrival)/slope;
        float height = 1.0/max(fwidth(v_roll_uv.y),.0001);
        // The rim erodes late in the spread, on the original 1.5-unit material clock.
        float growth = smoothstep(.75,1.25,u_roll_clock);
        float inside = dist*1440.0/height;
        float field = inside;
        if (growth > 0.0 && abs(inside) < 144.0) {
            // The archive's wet rim follows the contour reached by the advancing ink.
            vec2 q = (v_roll_uv-.5)*vec2(1.777778,1.0);
            float along = mod((atan(q.y,q.x)+3.141593)*1100.0+inside*1.1,6911.504);
            float edge = rm_ink_density(vec2(inside,along),u_roll_clock,u_roll_shape,
                                       u_roll_roughness,u_roll_flow,u_roll_lifecycle);
            if (along > 6220.0) {
                float wrap = rm_ink_density(vec2(inside,along-6911.504),u_roll_clock,u_roll_shape,
                                           u_roll_roughness,u_roll_flow,u_roll_lifecycle);
                edge = mix(edge,wrap,smoothstep(6220.0,6911.504,along));
            }
            float extension = edge*u_roll_lifecycle.x/.65-inside;
            // Keep long ink tips and open notches instead of rounding both back into the pool.
            float reach = extension > 0.0 ? 64.0 : 72.0;
            extension /= sqrt(1.0+(extension/reach)*(extension/reach));
            vec2 margin = min(v_roll_uv,1.0-v_roll_uv)*vec2(2560.0,1440.0);
            float blend = growth*(1.0-smoothstep(96.0,144.0,abs(inside)));
            blend *= smoothstep(12.0,60.0,min(margin.x,margin.y));
            field += extension*blend;
        }
        float edgeDistance = field/max(length(vec2(dFdx(field),dFdy(field))),.0001);
        dist = mix(dist,edgeDistance,1.0-smoothstep(96.0,144.0,abs(inside)));
        float core = smoothstep(-.65,.65,dist);
        float wash = .19*sheet.b*smoothstep(-height*(.002+.004*sheet.b),0.0,dist);
        float alpha = core+(1.0-core)*wash;
        float wet = 1.0-smoothstep(0.0,.032*height,dist);
        vec3 pigment = vec3(32.0,34.0,37.0)/255.0 + wet*(.014+.055*(sheet.b-.5));
        gl_FragColor = vec4(pigment*alpha,alpha);
    """)
    renpy.register_shader("rm.paper_contact",variables="""
        attribute vec2 a_tex_coord;
        varying vec2 v_paper_uv;
    """,vertex_300="v_paper_uv = a_tex_coord;",fragment_300="""
        float radius = length(v_paper_uv*2.0-1.0);
        gl_FragColor = vec4(0.0,0.0,0.0,1.0-smoothstep(.16,1.0,radius));
    """)
    RM_PAPER_SHADOW = Model(size=(174,148)).grid_mesh(2,2).shader("rm.paper_contact")
