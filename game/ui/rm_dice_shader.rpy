init -7 python:
    def rm_dice_gl_vec(vector):
        return "vec3("+",".join("%.8f" % v for v in vector)+")"

    # Convex ray/plane intersection uses only public Model/shader APIs. The
    # constants come from our existing Blender meshes; numbers stay live text.
    for _sides, _model in RM_REALTIME_MODELS.items():
        _planes = []
        _edges = []
        _bevels = []
        for _i,_face in enumerate(_model['faces']):
            _n = rm_dice_gl_vec(_face['normal'])
            _d = rm_dice_motion.dot(_face['normal'],_face['center'])
            _planes.append("""
                {
                    vec3 planeN = %s;
                    float denom = dot(planeN, rd);
                    float gap = %.8f - dot(planeN, ro);
                    if (abs(denom) < 0.00001) {
                        if (gap < 0.0) discard;
                    } else {
                        float t = gap / denom;
                        if (denom < 0.0 && t > nearT) {
                            nearT = t; faceId = %.1f; N = planeN;
                            C = %s; R = %s; U = %s;
                        }
                        if (denom > 0.0) farT = min(farT,t);
                    }
                }
            """ % (_n,_d,float(_i),rm_dice_gl_vec(_face['center']),rm_dice_gl_vec(_face['right']),rm_dice_gl_vec(_face['up'])))
            _edges.append("if (faceId != %.1f) edge = min(edge, %.8f-dot(%s,hit));" % (float(_i),_d,_n))
            _bevels.append("""
                if (faceId != %.1f) {
                    vec3 n = %s;
                    float d = dot(n,hit)-%.8f;
                    float t = clamp(.5+.5*(d-field)/radius,0.0,1.0);
                    field = mix(field,d,t)+radius*t*(1.0-t);
                    gradient = mix(gradient,n,t);
                }""" % (float(_i),_n,_d))
        _glyphs = []
        for _i,_face in enumerate(_model['faces']):
            _glyphs.append("if (faceId == %.1f) {" % _i)
            _right,_up = rm_resin_axes(int(_sides),_face)
            _glyphs.append("if (radius > 0.0) { R = %s; U = %s; }" % (rm_dice_gl_vec(_right),rm_dice_gl_vec(_up)))
            # D4 has a single identifying number in the shot, but uses three
            # vertex labels on the playable die to preserve top-corner readout.
            for _label in [dict(_face,slot=_i)] + _face.get('labels',[]):
                _corner = 'labels' in _face and 'labels' not in _label
                if 'labels' in _face:
                    _glyphs.append("if (!photo)" if _corner else "if (photo)")
                _glyphs.append("""{
                    vec3 local = hit-%s;
                    vec2 glyph = vec2(dot(local,%s),-dot(local,%s))/%.8f+0.5;
                    if (glyph.x>0.02 && glyph.x<0.98 && glyph.y>0.02 && glyph.y<0.98)
                        printed = max(printed,texture2D(tex0,vec2((%.1f+glyph.x)/%s.0,glyph.y)).a);
                }""" % (rm_dice_gl_vec(_label['center']),rm_dice_gl_vec(_label['right']) if _corner else 'R',
                    rm_dice_gl_vec(_label['up']) if _corner else 'U',_label['span'],float(_label['slot']),_sides))
            _glyphs.append("}")
        renpy.register_shader("rm.live_die_"+_sides,variables="""
            attribute vec2 a_tex_coord;
            varying vec2 v_tex_coord;
            uniform sampler2D tex0;
            uniform sampler2D tex1;
            uniform vec4 u_dice_q;
            uniform vec4 u_resin;
            uniform vec3 u_plate;
            uniform vec3 u_dice_view;
            uniform vec3 u_dice_up;
            uniform vec3 u_dice_position;
            uniform float u_dice_scale;
        """,vertex_300="v_tex_coord = a_tex_coord;",fragment_functions="""
            vec3 rm_qrot(vec4 q, vec3 v) {
                return v + 2.0*cross(q.yzw,cross(q.yzw,v)+q.x*v);
            }
        """,fragment_300="""
            vec3 view = u_dice_view;
            vec3 up = u_dice_up;
            bool photo = u_plate.z > 0.0;
            vec2 xy = (v_tex_coord-0.5)*vec2(1.0,-1.0)*(photo ? u_plate.z : 240.0/u_dice_scale)+u_plate.xy;
            vec3 rayOrigin = vec3(xy.x,0.0,0.0)+up*xy.y+view*3.0;
            vec4 inverseQ = vec4(u_dice_q.x,-u_dice_q.yzw);
            vec3 ro = rm_qrot(inverseQ,rayOrigin);
            vec3 rd = rm_qrot(inverseQ,-view);
            float nearT = -1000.0;
            float farT = 1000.0;
            float faceId = -1.0;
            vec3 N = vec3(0.0);
            vec3 C = vec3(0.0);
            vec3 R = vec3(0.0);
            vec3 U = vec3(0.0);
        """+"\n".join(_planes)+"""
            if (nearT > farT || faceId < 0.0) discard;
            vec3 hit = ro+rd*nearT;
            float edge = 1.0;
        """+"\n".join(_edges)+"""
            // Round the edge between adjacent planes. Intersect the inset
            // surface itself so the outline and depth follow the bevel.
            float radius = u_resin.a;
            if (!photo && radius > 0.0 && edge < radius) {
                for (int stepIndex=0; stepIndex<4; ++stepIndex) {
                    vec3 gradient = N;
                    float field = dot(hit-C,N);
        """+"\n".join(_bevels)+"""
                    if (field < .00025) {
                        N = normalize(gradient);
                        break;
                    }
                    float slope = -dot(gradient,rd);
                    if (slope <= .0001 || stepIndex == 3) discard;
                    nearT += field/slope;
                    if (nearT > farT) discard;
                    hit = ro+rd*nearT;
                }
            }
            gl_FragDepth = 0.5-0.01*dot(u_dice_position+rm_qrot(u_dice_q,hit),view);
            vec3 worldN = normalize(rm_qrot(u_dice_q,N));
            vec3 light = normalize(vec3(-0.5,-0.7,1.0));
            float diffuse = max(0.0,dot(worldN,light));
            float aa = max(fwidth(edge)*.70,.001);
            vec3 material;
            vec3 ink;
            float alpha = 1.0;
            // Match the card renders on both light and dark dice.
            ink = """+("vec3(26.0/255.0)" if int(_sides)>=12 else "vec3(230.0/255.0)")+""";
            if (photo) {
                vec4 shot = texture2D(tex1,v_tex_coord);
                material = shot.rgb;
                alpha = shot.a;
                ink *= alpha;
            } else if (radius > 0.0) {
                // Broad warm key, cool side strip, and the reflection of the
                // softboxes in the clear coat on the injection-moulded shell.
                vec3 normal = vec3(worldN.x,dot(worldN,up),dot(worldN,view));
                vec3 key = normalize(vec3(-3.0,4.0,4.0));
                vec3 side = normalize(vec3(3.0,1.0,-1.0));
                vec3 refl = reflect(vec3(0.0,0.0,-1.0),normal);
                float lit = max(0.0,dot(normal,key));
                float fill = max(0.0,dot(normal,side));
                float top = max(0.0,dot(normal,normalize(vec3(0.0,4.0,-2.0))));
                material = u_resin.rgb*(.54+.50*lit+.29*fill+.23*top);
                vec3 spec = vec3(1.0,.93,.79)*pow(max(0.0,dot(refl,key)),37.0);
                spec += vec3(.43,.53,.69)*pow(max(0.0,dot(refl,normalize(vec3(.9,-.38,-.1)))),15.0);
                spec += vec3(.72,.91,1.0)*pow(max(0.0,dot(refl,side)),26.0);
                spec += vec3(.57,.63,.69)*pow(max(0.0,dot(refl,normalize(vec3(0.0,4.0,-2.0)))),35.0);
                material += .81*spec+.10*pow(clamp(1.0-normal.z,0.0,1.0),3.0);
                ink *= .82+.18*lit;
            } else {
                vec2 uv = .5 + .52*vec2(dot(hit-C,R),dot(hit-C,U)) + .06*vec2(sin(faceId),cos(faceId));
                float fibres = texture2D(tex1,uv).r - .5;
                float fill = max(0.0,dot(worldN,normalize(vec3(.7,.35,.65))));
                material = mix(vec3(.35,.47,.56),vec3(.66,.765,.82),diffuse)
                    + .045*fill + fibres*.16;
                float nib = .0085 + .0020*sin(dot(hit,vec3(7.0,11.0,17.0)));
                float seam = 1.0-smoothstep(nib-aa,nib+aa,edge);
                float crease = 1.0-smoothstep(.014,.039,edge);
                material = mix(material,vec3(.77,.81,.79),crease*(.22+.14*diffuse+.20*fibres));
                material = mix(material,vec3(.065,.095,.13),seam);
                ink = vec3(.055,.115,.17)+diffuse*.025;
            }
            float printed = 0.0;
        """+"\n".join(_glyphs)+"""
            gl_FragColor = vec4(mix(material,ink,printed),alpha);
        """)
