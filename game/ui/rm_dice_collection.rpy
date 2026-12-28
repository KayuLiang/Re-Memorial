# 骰组 — approved ivory / obsidian / gold composition, QHD authoring canvas.
init -9 python:
    import json
    import time
    from game.systems import rm_dice_view

    RM_DICE_PAPER = "#f0ede4"
    # Shared card palette.  Keep the original paper grain while avoiding
    # absolute black against the warm white surfaces.
    RM_DICE_INK = RM_CARD_INK
    RM_DICE_GOLD = "#ffda48"
    RM_DICE_STAGE = (405,420,860)
    # The animated launch card follows the shared 2:3 hand card.  Its live
    # die has a 91 px edge and is centred at (104, 156).
    RM_DICE_CARD_SIZE = RM_CARD_HAND
    RM_DICE_CARD_ART = (59,111,91)
    RM_DICE_MOON_HIT_ALPHA = .6
    RM_DICE_PAGES = {}
    for _sides in (4, 6, 8, 10, 12, 20):
        with renpy.file("gui/dice_obsidian/d%d-page.json" % _sides) as _file:
            RM_DICE_PAGES[_sides] = json.load(_file)

    def rm_dice_ease(t):
        t = max(0.0,min(1.0,t))
        return t*t*(3-2*t)

    def rm_dice_elapsed(start,now=None):
        elapsed = (time.monotonic() if now is None else now)-start
        # Screen scope can be saved. After an OS reboot, a saved monotonic
        # timestamp can be in the future: restore the settled view, not a wait.
        return 2.0 if elapsed<0 else elapsed

    def rm_dice_grid_pos(index):
        return (319+index%3*410, 372+index//3*422)

    def rm_dice_open(dice_id):
        get = lambda key: renpy.get_screen_variable(key,"character_panel")
        pool = rm_dice_view.rows(rm_player,get("dice_filter"),get("dice_order"),get("dice_enchantment"))
        index = next(i for i,d in enumerate(pool) if d['id']==dice_id)%6
        now = time.monotonic()
        for key,value in (("dice_selected",dice_id),("dice_mode","expanded"),
                ("dice_face",0),("dice_rotation",None),("dice_offset",0),("dice_opened",now),
                ("dice_origin",rm_dice_grid_pos(index)),
                ("dice_scroll",(0.0,0.0,now))):
            renpy.set_screen_variable(key,value,"character_panel")
        renpy.restart_interaction()

    def rm_dice_reset_filter(attribute="all"):
        renpy.set_screen_variable("dice_filter", attribute, "character_panel")
        renpy.set_screen_variable("dice_page", 0, "character_panel")
        renpy.set_screen_variable("dice_selected", None, "character_panel")

    def rm_dice_choose(dice_id):
        selected = renpy.get_screen_variable("dice_selected", "character_panel")
        renpy.set_screen_variable("dice_selected", dice_id, "character_panel")
        if selected == dice_id:
            rm_dice_open(dice_id)
        renpy.restart_interaction()

    def rm_dice_scroll_position(scroll, now):
        start,target,began = scroll
        return start+(target-start)*rm_dice_ease(rm_dice_elapsed(began,now)/.42)

    def rm_dice_turn(offset, maximum, screen_name="character_panel", choose_face=True):
        offset = max(0,min(maximum,offset))
        scroll = renpy.get_screen_variable("dice_scroll",screen_name)
        now = time.monotonic()
        position = rm_dice_scroll_position(scroll,now)
        renpy.set_screen_variable("dice_scroll",(position,float(offset),now),screen_name)
        renpy.set_screen_variable("dice_offset", offset, screen_name)
        if choose_face:
            selected = renpy.get_screen_variable("dice_face",screen_name)
            next_face = max(offset,min(selected,offset+8))
            if selected != next_face:
                rm_dice_select_face(next_face,maximum+9,screen_name)
        renpy.restart_interaction()

    def rm_dice_entry_rotation(sides,face,opened):
        target = rm_resin_rest(sides,face if face is not None else 0)
        start = rm_printed_pose(sides)
        return start,target,opened,.42

    def rm_dice_orientation(rotation):
        start,target,began,duration = rotation
        progress = rm_dice_ease(rm_dice_elapsed(began)/duration) if _preferences.transitions else 1.0
        return rm_dice_motion.blend(start,target,progress) if progress<1 else target

    def rm_dice_select_face(index,sides,screen_name):
        key = "dice_face" if screen_name=="character_panel" else "selected_face"
        selected = renpy.get_screen_variable(key,screen_name)
        if selected == index:
            return
        rotation = renpy.get_screen_variable("dice_rotation",screen_name) if selected is not None else None
        if rotation is None:
            rotation = rm_dice_entry_rotation(sides,selected,renpy.get_screen_variable("dice_opened",screen_name))
        target = rm_resin_rest(sides,index)
        renpy.set_screen_variable("dice_rotation",(rm_dice_orientation(rotation),target,time.monotonic(),.24),screen_name)
        renpy.set_screen_variable(key,index,screen_name)

    def RMDiceMoon(index,count,size=96,selected=False):
        # Vector assets keep small circles smooth at every physical window size.
        return Transform("gui/dice_obsidian/moon-%d-%d%s.svg" %
            (count,index,"-selected" if selected else ""),xysize=(size,size))

    class RMDiceArt(renpy.Displayable):
        """The same coloured resin and live face values as the check display."""
        def __init__(self, faces, size=400, opened=None, roll_value=None, roll_delay=0, **kwargs):
            super(RMDiceArt, self).__init__(**kwargs)
            self.faces, self.size, self.opened = tuple(faces), size, opened
            self.roll_value, self.roll_delay = roll_value, roll_delay
            self.atlas = rm_live_atlas(self.faces)

        def render(self, width, height, st, at):
            # Displayables restored from the former baked renderer have no atlas.
            if not hasattr(self,"atlas"):
                self.atlas = rm_live_atlas(self.faces)
            value = getattr(self,"roll_value",None)
            index = self.faces.index(value) if value is not None else 0
            pose = rm_resin_rest(len(self.faces),index)
            if self.opened is not None and _preferences.transitions:
                duration = 1.4 if value is not None else 1.2
                elapsed = max(0,rm_dice_elapsed(self.opened)-.12-getattr(self,"roll_delay",0))
                t = rm_dice_ease(elapsed/duration)
                if t < 1:
                    pose = rm_dice_motion.multiply(rm_dice_motion.axis_angle((.3,1,.1),(t-1)*math.tau),pose)
                    renpy.redraw(self,0)
            die = rm_dice_face_art(self.faces,self.atlas,pose,self.size)
            return renpy.render(die,self.size,self.size,st,at)

    def rm_dice_page_motion(sides,origin,card_size,opened,trans,st,at):
        t = rm_dice_ease(rm_dice_elapsed(opened)/.36) if _preferences.transitions else 1.0
        x,y = origin
        cw,ch = card_size
        start = ((x,y),(x+cw,y),(x+cw,y+ch),(x,y+ch))
        sx,sy,size = RM_DICE_STAGE
        target = [(sx+px*size/800,sy+py*size/800) for px,py in RM_DICE_PAGES[sides]]
        points = [(x+(tx-x)*t,y+(ty-y)*t) for (x,y),(tx,ty) in zip(start,target)]
        tl,tr,br,bl = points
        trans.matrixtransform = Matrix([(tr[0]-tl[0])/cw,(bl[0]-tl[0])/ch,
                                        (tr[1]-tl[1])/cw,(bl[1]-tl[1])/ch])
        trans.xpos = absolute((tl[0]+br[0])/2)
        trans.ypos = absolute((tl[1]+br[1])/2)
        return 0 if t<1 else None

    def rm_dice_materialize_motion(origin,initial_size,opened,trans,st,at):
        t = rm_dice_ease(rm_dice_elapsed(opened)/.42) if _preferences.transitions else 1.0
        sx,sy,size = RM_DICE_STAGE
        trans.zoom = (initial_size+(size-initial_size)*t)/size
        trans.xpos = absolute(origin[0]+(sx-origin[0])*t)
        trans.ypos = absolute(origin[1]+(sy-origin[1])*t-32*math.sin(math.pi*t))
        return 0 if t<1 else None

    def rm_dice_face_art(faces,atlas,pose,size,lift=1.0):
        # D4 is read at the top vertex. Other dice show the selected face
        # upright with two or more neighbouring facets still visible.
        camera_progress = .58
        if len(faces)==4:
            # Show both faces adjoining the chosen top corner.
            camera_progress = .12
        elif len(faces)==6:
            # Expose the third face of the cube without changing the upper value.
            camera_progress = .52
            pose = rm_dice_motion.multiply(rm_dice_motion.axis_angle((0,0,1),math.radians(-19)*lift),pose)
        elif len(faces)==8:
            camera_progress = .75
            pose = rm_dice_motion.multiply(rm_dice_motion.axis_angle((0,1,0),math.radians(-22)*lift),pose)
        camera = rm_dice_motion.camera(camera_progress*lift)
        if lift < 1.0:
            camera['scale'] = (1.0-lift)*240.0/RM_DIE_FRAMING[len(faces)][2] + lift*camera['scale']
        return rm_live_stone(faces,atlas,pose,camera,size)

    def rm_dice_lift_frame(st,at,faces,opened,printed,atlas,rotation):
        elapsed = rm_dice_elapsed(opened) if _preferences.transitions else .42
        t = rm_dice_ease(elapsed/.16)
        size = RM_DICE_STAGE[2]
        live = rm_dice_face_art(faces,atlas,rm_dice_orientation(rotation),size,rm_dice_ease(elapsed/.42))
        if t == 1:
            moving = _preferences.transitions and (elapsed<.42 or rm_dice_elapsed(rotation[2])<rotation[3])
            return live, 0 if moving else None
        return Fixed(Transform(printed,zoom=float(size)/RM_DICE_CARD_ART[2],alpha=1-t),
                     Transform(live,alpha=t),xysize=(size,size)),0

    def rm_dice_moon_pose(index,count,opened,scroll,now):
        position = rm_dice_scroll_position(scroll,now) if _preferences.transitions else scroll[1]
        slot = index-position
        delay = .125 + .012 * max(0,min(slot,count-1))
        arrival = rm_dice_ease((rm_dice_elapsed(opened,now)-delay)/.22) if _preferences.transitions else 1.0
        angle = math.pi*(.98-.96*slot/max(1,count-1)) - .055*(1-arrival)
        edge = max(0,min(1,(slot+.65)/.65,(count-.35-slot)/.65))
        return angle, arrival*edge, arrival<1

    def rm_dice_arc_motion(index,count,opened,scroll,trans,st,at):
        now = time.monotonic()
        angle,alpha,entering = rm_dice_moon_pose(index,count,opened,scroll,now)
        trans.xpos = absolute(834+674*math.cos(angle))
        trans.ypos = absolute(946-602*math.sin(angle))
        trans.alpha = alpha
        trans.events = alpha >= RM_DICE_MOON_HIT_ALPHA
        if entering or (_preferences.transitions and rm_dice_elapsed(scroll[2],now)<.42):
            return 0

    def rm_dice_moon_text(index,count):
        phase = .12+.76*index/max(1,count-1)
        return RM_DICE_INK if math.cos(math.tau*phase)<0 else RM_DICE_PAPER

transform rm_dice_page(sides,origin,card_size,opened):
    anchor (.5,.5)
    subpixel True
    function renpy.curry(rm_dice_page_motion)(sides,origin,card_size,opened)

transform rm_dice_materialize(origin,initial_size,opened):
    subpixel True
    function renpy.curry(rm_dice_materialize_motion)(origin,initial_size,opened)

transform rm_dice_arc_enter(index,count,opened,scroll):
    subpixel True
    function renpy.curry(rm_dice_arc_motion)(index,count,opened,scroll)

screen rm_dice_content(dice_mode, dice_filter, dice_order, dice_enchantment, dice_selected, dice_page, dice_face, dice_offset, dice_menu, dice_growth_attribute, dice_opened, dice_origin, dice_scroll, dice_rotation=None):
    style_prefix "rm_dice"
    $ character = rm_player
    $ pool = rm_dice_view.rows(character, dice_filter, dice_order, dice_enchantment) if character else []
    $ page_count = max(1, (len(pool)+5)//6)
    $ page = min(dice_page, page_count-1)
    $ visible = pool[page*6:page*6+6]
    $ selected = next((d for d in pool if d['id'] == dice_selected), None)
    $ shown_die = selected or (visible[0] if visible else None)
    use rm_reward_paper()
    text "骰组" xpos 68 ypos 0 size 96 color RM_DICE_INK
    button:
        id "dice_close"
        alt "关闭骰组"
        xpos 2420 ypos 20 xysize (100,100)
        action Hide("character_panel")
        add RMCaseMark("close",RM_DICE_INK) align (.5,.5)
    add Solid(RM_DICE_INK) xpos 24 ypos 124 xysize (2508 if dice_mode == "growth" else 1626,2)

    if dice_mode == "expanded" and selected:
        text ("/  " + selected['label']) xpos 326 ypos 36 size 54
        textbutton "‹  返回陈列":
            id "dice_back"
            xpos 588 ypos 38
            action SetScreenVariable("dice_mode", "collection")
        key "game_menu" action SetScreenVariable("dice_mode", "collection")
        use rm_dice_expanded(selected, dice_face, dice_offset, dice_opened, dice_origin, dice_scroll, rotation=dice_rotation)
    else:
        for index, (mode, label) in enumerate((("collection","陈列"),("growth","成长"))):
            button:
                id ("dice_tab_"+mode)
                xpos (338+index*226) ypos 28 xysize (176,80)
                background (RM_DICE_INK if dice_mode == mode else None)
                action [SetScreenVariable("dice_mode",mode), SetScreenVariable("dice_menu",None)]
                text label align (.5,.5) size 48 color (RM_DICE_PAPER if dice_mode == mode else RM_DICE_INK)
        if dice_mode == "growth":
            use rm_dice_growth(character, selected, dice_growth_attribute)
        else:
            for index, (key, label) in enumerate((("all","全部"),)+tuple((a,rm_dice_view.LABELS[a]) for a in rm_dice_view.ORDER)):
                button:
                    id ("dice_filter_"+key)
                    xpos (70+index*153) ypos 162 xysize (134,64)
                    background (RM_DICE_INK if dice_filter == key else None)
                    action Function(rm_dice_reset_filter,key)
                    text label align (.5,.5) size 35 color (RM_DICE_PAPER if dice_filter == key else RM_DICE_INK)
            text ("%d 枚" % len(pool)) xpos 1012 ypos 174 size 32
            textbutton ("排序："+{"attribute":"属性","sides":"面数","mean":"均值"}[dice_order]+" ↓"):
                id "dice_sort"
                xpos 1140 ypos 168
                action ToggleScreenVariable("dice_menu", "sort", None)
            textbutton ("附魔"+{"all":" ↓","enchanted":"：有 ↓","plain":"：无 ↓"}[dice_enchantment]):
                id "dice_enchantment"
                xpos 1440 ypos 168
                action ToggleScreenVariable("dice_menu", "enchant", None)

            add Frame(RM_CARD_ROOT+"tag.png",8,8) pos (68,267) xysize (1536,944)
            for index, die in enumerate(visible):
                button:
                    id ("dice_card_"+str(index))
                    alt ("%s D%d 第%d枚" % (die['label'],die['sides'],die['serial']))
                    pos rm_dice_grid_pos(index) xysize RM_CARD_HAND
                    background None
                    hover_foreground Frame(RM_CARD_ROOT+"focus.png",20,20)
                    action Function(rm_dice_choose,die['id'])
                    fixed:
                        xysize RM_CARD_HAND
                        use rm_dice_card(die, interactive=False)
                        if shown_die and die['id'] == shown_die['id']:
                            add Frame(RM_CARD_ROOT+"focus.png",20,20) pos (-4,-4) xysize (216,320)
            if not visible:
                text "暂无骰子" id "dice_empty" xpos 675 ypos 650 size 52 color "#77786f"
            text ("%d / %d" % (page+1,page_count)) xpos 835 ypos 1250 xanchor .5 size 37
            textbutton "‹":
                id "dice_page_prev"
                xpos 705 ypos 1232 xysize (72,80)
                sensitive page > 0
                action [SetScreenVariable("dice_page",page-1),SetScreenVariable("dice_selected",None)]
            textbutton "›":
                id "dice_page_next"
                xpos 910 ypos 1232 xysize (72,80)
                sensitive page+1 < page_count
                action [SetScreenVariable("dice_page",page+1),SetScreenVariable("dice_selected",None)]
            text "点击手牌查看详情，再点一次检视骰子。点击详情中的面值可展开全部骰面。" xcenter 835 ypos 1343 size 27 color RM_DICE_INK
            if shown_die:
                fixed:
                    xpos 1890 ypos 208 xysize RM_CARD_DETAIL
                    use rm_dice_card(shown_die, detail=True, interactive=True)
                use rm_dice_distribution(shown_die, y=1004)
                button:
                    id "dice_expand"
                    xpos 1890 ypos 852 xysize (416,74)
                    background Frame(rm_sel_image("pill-yellow"),36,36)
                    hover_background Frame(rm_sel_image("pill-cream"),36,36)
                    action Function(rm_dice_open,shown_die['id'])
                    text "检视骰子" align (.5,.5) size 32 font RM_CARD_HEAVY color RM_DICE_INK
            else:
                text "选择一枚骰子" xpos 1890 ypos 520 size 54 color RM_CARD_INK
            if dice_menu:
                frame:
                    xpos (1140 if dice_menu == "sort" else 1400) ypos 232 xsize 250
                    background RM_DICE_INK padding (12,12)
                    vbox:
                        for key, label in ((("attribute","按属性"),("sides","按面数"),("mean","按平均面值")) if dice_menu == "sort" else (("all","全部"),("enchanted","有附魔"),("plain","无附魔"))):
                            textbutton label:
                                id ("dice_option_"+key)
                                xsize 226 ysize 64 text_color RM_DICE_PAPER
                                action [SetScreenVariable("dice_order" if dice_menu == "sort" else "dice_enchantment",key), SetScreenVariable("dice_menu",None), SetScreenVariable("dice_page",0), SetScreenVariable("dice_selected",None)]

screen rm_dice_distribution(die, y=794):
    style_prefix "rm_dice"
    text "面值分布" id "dice_distribution" xpos 1756 ypos y size 39 color RM_DICE_INK
    text "面数" xpos 2448 xanchor 1.0 ypos (y+8) size 26 color RM_CARD_INK
    $ dist = rm_dice_view.distribution(die['faces'])
    $ step = 690.0/max(1,len(dist))
    $ peak = max(row[1] for row in dist)
    add Solid("#858a86") xpos 1756 ypos (y+255) xysize (692,1)
    for i, (value, count, probability) in enumerate(dist):
        $ bx = int(1756+step*i+step*.15)
        $ bw = max(8,int(step*.7))
        $ bh = int(128*count/peak)
        add Solid(RM_DICE_GOLD) xpos bx ypos (y+254-bh) xysize (bw,bh)
        text str(count) pos (int(bx+bw/2),int(y+232-bh)) anchor (.5,.5) size 26 color RM_DICE_INK
        $ label_y = y+284+(34 if len(dist)>12 and i%2 else 0)
        if len(dist)>12:
            add Solid("#737973") xpos int(bx+bw/2) ypos (y+256) xysize (1,42 if i%2 else 9)
        text str(value) pos (int(bx+bw/2),int(label_y)) anchor (.5,.5) size (26 if len(dist)>12 else 29) color RM_DICE_INK

screen rm_dice_detail(die, expanded=False, dice_face=0):
    style_prefix "rm_dice"
    add Solid("#faf4e6") xpos 1682 ypos 110 xysize (878,1330)
    add Solid(RM_CARD_RULE) xpos 1682 ypos 110 xysize (878,3)
    if die:
        text ("骰面" if expanded else die['label']) xpos 1756 ypos 176 size 108 color RM_DICE_INK
        text ("%02d / %02d" % (dice_face+1,die['sides']) if expanded else "D%d · %02d" % (die['sides'],die['serial'])) xpos 1760 ypos 320 size 52 color RM_DICE_INK
        add Solid("#b8b9af") xpos 1756 ypos 428 xysize (692,2)
        if expanded:
            text "面值" xpos 1756 ypos 462 size 35 color RM_DICE_INK
            text str(die['faces'][dice_face]) xpos 1750 ypos 494 size 120 color RM_DICE_INK
            text "单面概率" xpos 2116 ypos 462 size 35 color RM_DICE_INK
            text (("%.2f" % (100.0/die['sides'])).rstrip('0').rstrip('.')+"%") xpos 2110 ypos 526 size 66 color RM_DICE_INK
        else:
            text "平均面值" xpos 1756 ypos 462 size 35 color RM_DICE_INK
            text die['expectation_text'] xpos 1750 ypos 516 size 84 color RM_DICE_INK
            add Solid("#b8b9af") xpos 2084 ypos 471 xysize (1,124)
            text "面值范围" xpos 2160 ypos 462 size 35 color RM_DICE_INK
            text ("%s–%s" % (die['minimum'],die['maximum'])) xpos 2154 ypos 516 size 77 color RM_DICE_INK
        add Solid("#b8b9af") xpos 1756 ypos 644 xysize (692,2)
        text "附魔" xpos 1756 ypos 680 size 35 color RM_DICE_INK
        text die['enchantment_label'] xpos 1920 ypos 672 size 48 color RM_DICE_INK
        if die['temporary']:
            text "临时" xpos 2448 xanchor 1.0 ypos 680 size 35 color "#dac799"
        use rm_dice_distribution(die)
        button:
            id ("dice_expand" if not expanded else "dice_collapse")
            xpos 1756 ypos 1230 xysize (692,110)
            background RM_DICE_PAPER hover_background "#ded3b3"
            action (Function(rm_dice_open,die['id']) if not expanded else SetScreenVariable("dice_mode","collection"))
            text ("收起骰面  ←" if expanded else "展开骰面  →") align (.5,.5) size 51
    else:
        text "选择一枚骰子" xpos 1756 ypos 230 size 74 color RM_DICE_INK

screen rm_dice_expanded(die, dice_face, dice_offset, dice_opened, dice_origin, dice_scroll, picker=False, allowed_faces=None, rotation=None):
    style_prefix "rm_dice"
    text ("D%d" % die['sides']) xpos 68 ypos 151 size 192
    $ names = {4:"四面骰",6:"六面骰",8:"八面骰",10:"十面骰",12:"十二面骰",20:"二十面骰"}
    text names[die['sides']] xpos 76 ypos 365 size 45
    add Solid(RM_DICE_INK) xpos 76 ypos 450 xysize (72,4)
    $ card_size = RM_DICE_CARD_SIZE
    $ card_origin = dice_origin
    $ art_x,art_y,art_size = RM_DICE_CARD_ART
    $ art_origin = (card_origin[0]+art_x,card_origin[1]+art_y)
    fixed:
        xysize card_size
        at rm_dice_page(die['sides'],card_origin,card_size,dice_opened)
        use rm_dice_card(die, interactive=False, show_model=False)

    $ values = tuple(die['faces'])
    $ printed = rm_card_die_art(values,art_size)
    $ pose = rotation if rotation is not None and dice_face is not None else rm_dice_entry_rotation(die['sides'],dice_face,dice_opened)
    add DynamicDisplayable(rm_dice_lift_frame,values,dice_opened,printed,rm_live_atlas(values),pose) at rm_dice_materialize(art_origin,art_size,dice_opened)
    $ faces = rm_dice_view.visible_faces(die['faces'],dice_offset)
    $ scroll_screen = "rm_test_pending_face_choice" if picker else "character_panel"
    $ token_size = 108 if die['sides']>=10 and die['sides']<=12 else 154
    $ moon_now = time.monotonic()
    $ ready_faces = [i for i in faces if rm_dice_moon_pose(i,len(faces),dice_opened,dice_scroll,moon_now)[1] >= RM_DICE_MOON_HIT_ALPHA]
    # Button sensitivity also controls keyboard focus. Refresh only until the
    # incoming faces have become readable, including after a D20 scroll.
    if len(ready_faces) < len(faces):
        timer .032 repeat True action Function(renpy.restart_interaction)
    for physical_index in range(die['sides']):
        button:
            id (("growth_face_" if picker else "dice_face_")+str(physical_index))
            alt ("第%d面，面值%s" % (physical_index+1,die['faces'][physical_index]))
            anchor (.5,.5) xysize (token_size,token_size)
            background None
            hover_background None
            hover_foreground Transform("gui/dice_obsidian/moon-focus.svg",xysize=(token_size,token_size))
            at rm_dice_arc_enter(physical_index,len(faces),dice_opened,dice_scroll)
            sensitive physical_index in ready_faces and (allowed_faces is None or physical_index in allowed_faces)
            action Function(rm_dice_select_face,physical_index,die['sides'],scroll_screen)
            add RMDiceMoon(physical_index,die['sides'],token_size,physical_index==dice_face)
            text str(die['faces'][physical_index]) align (.5,.45) size (57 if token_size==108 else 82) color rm_dice_moon_text(physical_index,die['sides'])
            if picker:
                text ("第%d面" % (physical_index+1)) xalign .5 ypos (token_size+5) size 24
                if physical_index not in allowed_faces:
                    add Solid("#f0ede4aa") xysize (token_size,token_size)
    if die['sides'] > 12:
        key "mousedown_4" action Function(rm_dice_turn,dice_offset-1,die['sides']-len(faces),scroll_screen,not picker)
        key "mousedown_5" action Function(rm_dice_turn,dice_offset+1,die['sides']-len(faces),scroll_screen,not picker)
        key "K_LEFT" action Function(rm_dice_turn,dice_offset-1,die['sides']-len(faces),scroll_screen,not picker)
        key "K_RIGHT" action Function(rm_dice_turn,dice_offset+1,die['sides']-len(faces),scroll_screen,not picker)
        key "K_HOME" action Function(rm_dice_turn,0,die['sides']-len(faces),scroll_screen,not picker)
        key "K_END" action Function(rm_dice_turn,die['sides']-len(faces),die['sides']-len(faces),scroll_screen,not picker)
        textbutton "‹":
            id "dice_arc_prev"
            xpos 74 ypos 1200 xysize (90,85)
            sensitive dice_offset > 0
            action Function(rm_dice_turn,dice_offset-1,die['sides']-len(faces),scroll_screen,not picker)
        textbutton "›":
            id "dice_arc_next"
            xpos 1480 ypos 1200 xysize (90,85)
            sensitive dice_offset+len(faces)<die['sides']
            action Function(rm_dice_turn,dice_offset+1,die['sides']-len(faces),scroll_screen,not picker)
        text ("%02d–%02d / %02d" % (faces[0]+1,faces[-1]+1,die['sides'])) xpos 825 ypos 1390 xanchor .5 size 31
    if not picker:
        use rm_dice_detail(die,True,dice_face)

screen rm_dice_growth(character, selected, dice_growth_attribute):
    style_prefix "rm_dice"
    $ attribute = dice_growth_attribute
    $ owned = rm_dice_view.rows(character, attribute) if character else []
    add Solid(RM_DICE_INK) xpos 52 ypos 160 xysize (810,1220)
    text rm_dice_view.LABELS[attribute] xpos 116 ypos 240 size 108 color RM_DICE_PAPER
    if owned:
        $ die = owned[0]
        text ("D%d" % die['sides']) xpos 118 ypos 396 size 62 color RM_DICE_PAPER
        add RMDiceArt(die['faces'],940) xpos -15 ypos 465
    else:
        text "暂无骰子" xpos 118 ypos 600 size 44 color RM_DICE_PAPER
    text "每累计 18 点，小休时转为一次待选奖励" xpos 938 ypos 174 size 32
    for i, (key,label,progress,pending) in enumerate(rm_dice_view.growth(character) if character else []):
        $ y = 262+i*197
        button:
            id ("dice_growth_"+key)
            xpos 938 ypos y xysize (1570,190)
            background ("#e6e1d4" if key==attribute else None)
            action SetScreenVariable("dice_growth_attribute",key)
            if key==attribute:
                add Solid(RM_DICE_GOLD) xsize 10
            add Solid("#b5b4aa") ypos 1 xysize (1570,2)
            text label xpos 38 ypos 36 size 88
            for j in range(6):
                add Solid(RM_DICE_INK if j<min(progress//3,6) else "#a4a59c") xpos (382+j*132) ypos 52 xysize (86,86)
                if j>=min(progress//3,6):
                    add Solid(RM_DICE_PAPER) xpos (385+j*132) ypos 55 xysize (80,80)
            text ("%d / 18" % progress) xpos 1270 ypos 39 size 77
            if pending:
                text ("待结算 %d 次" % pending) xpos 1200 ypos 135 size 30
    use rm_reward_button("处理奖励", "dice_growth_rewards", Call("rm_reward_from_collection"), x=1290, y=1340, width=510, enabled=bool(character and rm_core.pending_growth_reward_attrs(character)))
    button:
        id "dice_growth_view"
        xpos 1920 ypos 1290 xysize (580,100)
        background RM_DICE_INK
        action [Function(rm_dice_reset_filter,attribute), SetScreenVariable("dice_mode","collection")]
        text "查看骰子  →" align (.5,.5) size 50 color RM_DICE_PAPER

style rm_dice_text is gui_text:
    font rememorial_ui_font
    color "#11191d"
    size 36
    outlines []
style rm_dice_button is button:
    padding (0,0)
    background None
    hover_background "#b6945222"
    keyboard_focus True
style rm_dice_button_text is rm_dice_text:
    size 35
    hover_color "#977331"
    insensitive_color "#a6a69d"
    yalign .5
style rm_dice_frame is frame:
    padding (0,0)
label rm_reward_from_collection:
    hide screen character_panel
    call rm_test_resolve_pending_cards(True)
    show screen character_panel(start_tab="dice")
    return

