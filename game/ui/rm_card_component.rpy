# All selectable cards share one native 2:3 frame. Card data only lives in
# screen scope. Selection, confirmation, dragging and settlement stay with callers.
init -15 python:
    import json
    import re
    from functools import lru_cache

    RM_CARD_HAND = (208, 312)
    RM_CARD_DETAIL = (416, 624)
    RM_CARD_ROOT = "gui/card_component/"
    RM_CARD_MIST = "#e6e6e6"
    RM_CARD_RULE = "#b3b3b3"
    RM_CARD_EDGE = "#808080"
    RM_CARD_INK = "#4d4d4d"
    RM_CARD_DEEP = "#1a1a1a"
    RM_CARD_GOLD = "#ffda48"
    RM_CARD_HEAVY = "gui/hud_sticker/fonts/NotoSansSC-Black.ttf"
    RM_CARD_BODY = "gui/hud_sticker/fonts/NotoSansSC-Bold.otf"
    RM_CARD_ITALIC = "gui/hud_sticker/fonts/BarlowCondensed-BlackItalic.ttf"
    RM_CARD_TYPES = dict(action="行动", place="地点", item="道具", person="人物",
                         dice="骰子", reward="奖励", penalty="惩罚")

    with renpy.file(RM_CARD_ROOT + "layout.json") as _card_layout_file:
        RM_CARD_LAYOUT = json.load(_card_layout_file)

    # Corresponding Blender renders for common face lists. Upgraded dice use
    # the blank version of the very same model and a live glyph atlas.
    RM_CARD_PRINTS = {
        (1, 1, 2, 2): "d4-pair",
        (1, 3, 4, 4, 6, 6): "d6-str",
        (2, 2, 3, 5, 6, 6): "d6-dex",
        (1, 4, 3, 4, 6, 6): "d6-int",
        tuple(v for v in range(1, 11) for _ in range(2)): "d20-pair",
    }

    def rm_card_die_art(faces, size=91):
        faces = tuple(faces)
        sides = len(faces)
        model = "d%d" % sides if faces == tuple(range(1, sides+1)) else RM_CARD_PRINTS.get(faces)
        if model:
            src = RM_CARD_ROOT + "%s-%d.png" % (model, 91 if size <= 91 else 182)
            side = int(round(size*1.25))
            art = Transform(src, xysize=(side, side), align=(.5,.5))
        else:
            printed = rm_live_stone(faces, rm_live_atlas(faces, toy=True), rm_card_pose(sides),
                                    rm_dice_motion.camera(0), size*2, toy=True, plate=True)
            art = Transform(printed, zoom=.5, rotate=15 if sides==6 else 0, align=(.5,.5))
        return Fixed(art, xysize=(size,size))

    def rm_card_die_data(die):
        attr = die["attribute"]
        label = rm_core.ATTRIBUTE_LABELS[attr]
        serial = die.get("serial")
        return dict(kind="dice", die=die, title="%s · D%d" % (label, len(die["faces"])),
                    code=attr.upper(), note="编号 %02d" % serial if serial else "")

    def rm_card_mean(die):
        values = die["faces"]
        hundredths = (sum(values)*200+len(values))//(2*len(values))
        return ("%d.%02d" % divmod(hundredths,100)).rstrip("0").rstrip(".")

    # Glyph extents of the project's Phosphor originals inside their viewBoxes.
    RM_CARD_ICON_SIZES = {"barbell":160, "broom":229, "book-open":193, "bed":176,
                          "armchair":184, "television":201, "person-simple-tai-chi":209}

    def rm_card_picture(data, large):
        art = data["art"]
        h = 166 if large else 83
        if data["kind"] == "place":
            return Transform(art, xysize=(h*5//2,h), fit="contain")
        if data["kind"] == "person":
            return Crop((int(h*.72), int(h*.48), h, int(h*.95)),
                        Transform(art, xysize=(int(h*2.1), int(h*2.1*3840/2160))))
        name = art.split("/")[-1].split("-fill.")[0]
        span = int(round(h*256.0/RM_CARD_ICON_SIZES.get(name, 224)))
        return Transform(art, xysize=(span,span), matrixcolor=ColorizeMatrix(RM_CARD_INK, RM_CARD_INK))

    # Wrap the Chinese copy on real glyph widths, keeping key terms, signed
    # values and their units together. The highlight sits under the baseline.
    RM_CARD_TERMS = re.compile(r"指定|选定|随机|力量|灵巧|智力|智识|体质|意志|STR|DEX|INT|CON|POW")
    RM_CARD_TOKENS = re.compile(RM_CARD_TERMS.pattern + r"|[+−-]?\d+(?:\.\d+)?%?|[A-Za-z]+\d*|.", re.S)

    def rm_card_text(value, size, font=RM_CARD_HEAVY, color=RM_CARD_INK):
        return Text(value, font=font, size=size, color=color, outlines=[], bold=False,
                    substitute=False, layout="nobreak", language="unicode")

    @lru_cache(maxsize=1536)
    def rm_card_width(value, size, font):
        if not value:
            return 0
        return int(round(renpy.render(rm_card_text(value,size,font),4096,512,0,0).get_size()[0]))

    @lru_cache(maxsize=384)
    def rm_card_lines(value, size, font, width):
        lines, line = [], ""
        for token in RM_CARD_TOKENS.findall(value):
            if token == "\n":
                lines.append(line.rstrip())
                line = ""
                continue
            if line and rm_card_width(line+token,size,font)>width:
                # Keep closing punctuation with the preceding glyph.
                if token in "。！？，、）》：；”" and len(line)>1:
                    prev = RM_CARD_TOKENS.findall(line)[-1]
                    lines.append(line[:-len(prev)].rstrip())
                    line = prev
                else:
                    lines.append(line.rstrip())
                    line = ""
            line += token if line else token.lstrip()
        if line:
            lines.append(line.rstrip())
        return tuple(lines)

    def rm_card_copy(value, width, height, size, centered=False, heavy=False, rows=0, color=RM_CARD_INK):
        value = str(value or "")
        font = RM_CARD_HEAVY if heavy else RM_CARD_BODY
        while True:
            lines = rm_card_lines(value,size,font,width)
            leading = int(round(size*(1.12 if heavy else 1.2 if size==21 and height==126 else 1.33)))
            if (len(lines)*leading <= height and (not rows or len(lines)<=rows)) or size<=14:
                break
            size -= 1
        parts = []
        for index,line in enumerate(lines):
            x = (width-rm_card_width(line,size,font))//2 if centered else 0
            y = int(round(height*.5+(index-(len(lines)-1)*.5)*leading))
            for match in RM_CARD_TERMS.finditer(line):
                dx = rm_card_width(line[:match.start()],size,font)
                span = rm_card_width(match.group(),size,font)
                parts.append(Transform(Solid(RM_CARD_GOLD), pos=(x+dx-1,y+1), xysize=(span+2,size//2)))
            parts.append(Transform(rm_card_text(line,size,font,color), xpos=x, ycenter=y))
        return Fixed(*parts, xysize=(width,height))

    def rm_card_stamp(word, size, width, color="#e4d2ac", stretch=1.0):
        extent = rm_card_width(word,size,RM_CARD_ITALIC)
        return Transform(rm_card_text(word,size,RM_CARD_ITALIC,color),
                         xzoom=min(stretch,width/float(max(1,extent))))

screen rm_card_title(data, large, effect):
    $ cw = RM_CARD_DETAIL[0] if large else RM_CARD_HAND[0]
    $ cy = (187 if large else 93) if effect else (347 if large else 49)
    $ backing = data.get("code") or data.get("word")
    if backing:
        $ em = (149 if large else 107) if effect else (90 if large else 81)
        add rm_card_stamp(backing, em, cw-24) xcenter (cw//2) ycenter cy
    $ available = 346 if large else 174
    $ bh = (148 if large else 72) if effect else (65 if large else 85)
    $ title = data["title"]
    if not large and len(title) in (6,7) and rm_card_width(title,32,RM_CARD_HEAVY)>available:
        $ split_at = 3 if RM_CARD_TERMS.match(title,3) else 4
        $ title = title[:split_at]+"\n"+title[split_at:]
    add rm_card_copy(title,available,bh,43 if large else 32,True,True,1 if large else 2,color=RM_CARD_DEEP) xcenter (cw//2) ycenter cy

screen rm_card_effect(data, large):
    $ label = RM_CARD_TYPES[data["kind"]]
    $ copy = data["body"] if large else data.get("short") or data["body"]
    if large:
        add rm_card_text(label,32) xcenter 208 ycenter 51
        add rm_card_copy(copy,300,225,32) xcenter 208 ycenter 407
    else:
        add rm_card_text(label,21) xcenter 104 ycenter 25
        add rm_card_copy(copy,150,115,21) xcenter 104 ycenter 205

screen rm_card_hand_fields(data):
    if data["kind"] == "dice":
        $ die = data["die"]
        $ mean = rm_card_mean(die)
        add rm_card_stamp("EXP",29,54,"#c09a33") xcenter 160 ycenter 224
        add rm_card_text(mean, 32 if len(mean)<=2 else 21 if len(mean)<=4 else 18, color=RM_CARD_DEEP) xcenter 160 ycenter 237
        add rm_card_text("附魔：" + die["enchantment_label"],21) xcenter 104 ycenter 284
    else:
        $ group = data["group"]
        $ chip_width = rm_card_width(group,21,RM_CARD_HEAVY)+27
        add Frame(RM_CARD_ROOT+"tag.png",8,8) xpos 17 ycenter 243 xysize (chip_width,33)
        add rm_card_text(group,21) xcenter (17+chip_width//2) ycenter 243
        if data["kind"] == "action" and data.get("code"):
            add (RM_CARD_ROOT+"strip.png") pos (17,268)
            add rm_card_text("需求属性",21,RM_CARD_BODY) xpos 30 ycenter 284
            add rm_card_copy(data["code"],64,32,21,True,True) xcenter 153 ycenter 284
        elif data["kind"] != "place" and data.get("short"):
            add (RM_CARD_ROOT+"strip.png") pos (17,268)
            add rm_card_copy(data["short"],163,32,21,True,True,1) xcenter 104 ycenter 284

screen rm_card_faces(die, interactive):
    $ values = die["faces"]
    $ layout = RM_CARD_LAYOUT[str(len(values))]
    $ indices = rm_dice_view.preview_indices(values)
    add (RM_CARD_ROOT+"row-%d.png" % len(values)) ypos 399
    for index, (fx,fy) in zip(indices,layout["cells"]):
        $ face = "…" if index is None else str(values[index])
        $ shrink = .70 if len(face)>1 and len(values)!=6 else 1.
        add Transform(rm_card_text(face,32), xzoom=shrink) xcenter fx ycenter fy
    if interactive:
        button:
            id "rm_dice_faces"
            alt "展开全部骰面"
            pos (23,397) xysize (370,82)
            background None hover_background None padding (0,0)
            action Show("rm_dice_net",die=die,owner=renpy.current_screen().screen_name[0])
    for name, stat, cx in (("MAX",str(max(values)),92),("MIN",str(min(values)),208),("EXP",rm_card_mean(die),324)):
        add rm_card_stamp(name,53,110) xcenter cx ycenter 504
        add rm_card_stamp(stat,53,111,RM_CARD_DEEP,1.0 if len(stat)>4 else 1.2) xcenter cx ycenter 523
    add rm_card_text("附魔：" + die["enchantment_label"],21) xpos 35 ycenter 581

screen rm_card(data, detail=False, interactive=True, show_model=True):
    $ kind = data["kind"]
    $ effect = kind in ("reward","penalty")
    $ variant = ("detail" if detail else "hand") + ("-effect" if effect else "-"+kind if kind in ("dice", "place") else "")
    fixed:
        xysize (RM_CARD_DETAIL if detail else RM_CARD_HAND)
        add (RM_CARD_ROOT + variant + ".png")
        use rm_card_title(data, detail, effect)
        if effect:
            use rm_card_effect(data, detail)
        else:
            if kind == "dice":
                if show_model:
                    add rm_card_die_art(data["die"]["faces"], 182 if detail else 91) xcenter (208 if detail else 104) ycenter (184 if detail else 156)
            elif data.get("art"):
                add rm_card_picture(data, detail) xcenter (208 if detail else 104) ycenter (184 if detail else 156)
            if detail:
                $ heading = RM_CARD_TYPES[kind] + "·" + (data["code"] if kind=="dice" else data["group"])
                add rm_card_copy(heading,190,34,21,False,True,1) xpos 35 ycenter 35
                if data.get("note"):
                    add rm_card_text(data["note"],21,RM_CARD_BODY) xpos 381 xanchor 1.0 ycenter 35
                if kind == "dice":
                    use rm_card_faces(data["die"],interactive)
                else:
                    add rm_card_copy(data.get("caption"),346,46,21,rows=1) xpos 35 ycenter 419
                    add rm_card_copy(data.get("body"),312,126,21) xpos 52 ycenter 519
            else:
                use rm_card_hand_fields(data)

screen rm_dice_card(die, detail=False, interactive=True, show_model=True):
    use rm_card(rm_card_die_data(die), detail, interactive, show_model)

# Full-screen, read-only inspection. Dismiss the overlay without returning
# from the caller or altering its selection, target face or reward order.
screen rm_dice_net(die, owner):
    modal True
    zorder 600
    $ values = die["faces"]
    $ layout = RM_CARD_LAYOUT[str(len(values))]
    $ code = die["attribute"].upper()
    $ title = rm_core.ATTRIBUTE_LABELS[die["attribute"]] + " · {color=#ffda48}D%d{/color}" % len(values)
    $ close_net = [Hide("rm_dice_net"), Function(renpy.set_focus, owner, "rm_dice_faces")]
    add Solid(RM_CARD_DEEP+"dc")
    add rm_card_stamp(code,187,500,RM_CARD_INK) xcenter 1280 ycenter layout["title"]
    add rm_card_text(title,67,color="#faf4e6") xcenter 1280 ycenter layout["title"]
    add (RM_CARD_ROOT+"net-%d.png" % len(values))
    for value, (fx,fy) in zip(values,layout["centers"]):
        add rm_card_text(str(value),layout["size"]) xcenter fx ycenter fy
    button:
        id "rm_dice_net_close"
        alt "收起骰面"
        xfill True yfill True
        background None hover_background None
        action close_net
    key "game_menu" action close_net

