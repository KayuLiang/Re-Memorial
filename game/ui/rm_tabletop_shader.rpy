init -7 python:
    # Applied Blender geometry in Z-up coordinates, sharing depth with the dice.
    renpy.register_shader("rm.check_table",variables="""
        attribute vec4 a_position;
        attribute vec3 a_normal;
        uniform mat4 u_transform;
        uniform vec3 u_table_up;
        uniform vec3 u_table_view;
        uniform vec3 u_table_projection;
        uniform vec4 u_table_shadow0;
        uniform vec4 u_table_shadow1;
        uniform vec4 u_table_shadow2;
        uniform float u_table_surface;
        uniform vec2 u_table_inner;
        uniform vec3 u_table_color;
        uniform float u_table_roughness;
        uniform float u_table_metallic;
        varying vec3 v_table_position;
        varying vec3 v_table_normal;
    """,vertex_300="""
        v_table_position = a_position.xyz;
        v_table_normal = a_normal;
        vec3 p = a_position.xyz;
        vec4 projected = vec4(u_table_projection.x+p.x*u_table_projection.z,
            -u_table_projection.y+dot(p,u_table_up)*u_table_projection.z,0.0,1.0);
        gl_Position = u_transform * projected;
        gl_Position.z = -0.02*dot(p,u_table_view)*gl_Position.w;
    """,fragment_functions="""
        float rm_table_shadow(vec3 p,vec4 body) {
            vec2 offset = p.xy-body.xy-vec2(0.23,0.15)*body.z;
            float radius = 0.64+max(0.0,body.z-0.45)*0.15;
            float d = length(offset)/radius;
            return (1.0-smoothstep(0.48,1.35,d))*0.40*body.w/(1.0+body.z*0.3);
        }
    """,fragment_300="""
        vec3 n = normalize(v_table_normal);
        if (dot(n,u_table_view) <= 0.0001) discard;
        vec3 p = v_table_position;
        vec3 light = normalize(vec3(-0.5,-0.7,1.0));
        float diffuse = max(0.0,dot(n,light));
        float fill = max(0.0,dot(n,normalize(vec3(0.8,0.5,0.6))));
        float tone = 0.38+0.60*diffuse+0.22*fill;
        float exponent = mix(70.0,7.0,u_table_roughness);
        float highlight = pow(max(0.0,dot(n,normalize(light+u_table_view))),exponent);
        vec3 specular = mix(vec3(0.04),u_table_color,u_table_metallic);
        vec3 color = u_table_color*tone+specular*highlight*(1.0-u_table_roughness)*0.8;
        if (u_table_surface < 0.5) {
            float edgeDistance = min(u_table_inner.x-abs(p.x),u_table_inner.y-abs(p.y));
            float occlusion = (1.0-smoothstep(0.0,0.16,edgeDistance))*0.32;
            float shadow = rm_table_shadow(p,u_table_shadow0)+rm_table_shadow(p,u_table_shadow1)+rm_table_shadow(p,u_table_shadow2);
            color *= 1.0-min(0.65,shadow+occlusion);
        }
        // Blender material colors are linear; Ren'Py's output is display RGB.
        gl_FragColor = vec4(pow(max(color,vec3(0.0)),vec3(1.0/2.2)),1.0);
    """)
