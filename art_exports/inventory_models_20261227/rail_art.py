"""Print-safe vector drawing of the authored city transit diagram.

The source map is deliberately kept as SVG so that a fold-out print can crop
and enlarge the network without rasterising labels or route lines.  This file
is a small SVG subset renderer for the specific, authored ``transit.svg``.
It intentionally excludes the source map's title bars, page number, legend and
other production notes.  Covers and print-panel copy belong to the caller.
"""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from functools import lru_cache
from pathlib import Path

from reportlab.graphics.svgpath import SvgPath


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "docs" / "map-study-20261213" / "spreli-v15" / "transit.svg"

# Print palette. Values are RGB hex for convenient source review.  Every value
# is converted to DeviceCMYK before drawing, including map text and linework.
ROUTES = {
    "S1": "04835e", "S2": "c55528", "S3": "0079b7", "S4": "68923d",
    "U1": "ce8418", "U2": "59589e", "U3": "e03630", "U4A": "155eae",
    "U4B": "487bb2", "U5": "b84665", "U6": "087b79", "R": "67493c",
}

PAPER = "faf6ef"
INK = "26363d"

# Original SVG colour -> restrained coated-paper colour. Route colours are
# deliberately high-chroma enough to survive a small folded-map panel.
PALETTE = {
    "1c1e23": "e8e4dc", "393e45": "f3f0e9", "14181e": "fcf9f1",
    "2c3337": "e5e7de", "293034": "dfe5d9", "272f32": "d9e1d5",
    "252d30": "d3ded1", "232b2e": "cddacc", "222a2d": "c7d6c9",
    "20282b": "c3d4c6", "a0b7b4": "8daba1", "394d48": "aecdb3",
    "151e20": "789989", "a4bdb1": PAPER, "becfc6": "406556",
    "637f98": "b3d6e8", "3b566e": "acd1e5", "969d9a": "8bb4c5",
    "5a6364": "a1bbca", "928b78": "c8c9ba", "8999a8": "776f67",
    "dce0e4": "948c82", "293845": "829ca0", "2b3949": "7899a4",
    "1c1e22": "d6d1c8", "141519": "bcb7ad", "b4b5ba": "fcfaf4",
    "22252a": "d0cbc2", "d8dadd": "e3ded5", "ecebed": "f5f2eb",
    "171c23": PAPER, "f9f9fa": INK, "e7ebef": "4a5458", "d5dce2": INK,
    "ced0d5": "5b6467", "ffede0": ROUTES["R"], "ed5c43": ROUTES["R"],
    "e34f39": ROUTES["R"], "4ce6a6": ROUTES["S1"], "f19557": ROUTES["S2"],
    "38c9f3": ROUTES["S3"], "c6e670": ROUTES["S4"], "ffce49": ROUTES["U1"],
    "b495ff": ROUTES["U2"], "fd6b89": ROUTES["U3"], "7aa4ff": ROUTES["U4A"],
    "c3abff": ROUTES["U4B"], "f48bcd": ROUTES["U5"], "48d6cc": ROUTES["U6"],
}

NS = "{http://www.w3.org/2000/svg}"
DRAW_GROUPS = {
    "terrain", "base", "landforms", "contours", "botanic", "water",
    "secondary", "arterial", "rail", "serviceG", "serviceS1", "serviceS2",
    "serviceS3", "serviceS4", "serviceU1", "serviceU2", "serviceU3",
    "serviceU4A", "serviceU4B", "serviceU5", "serviceU6", "netnodes", "nettags",
}

# Centre and baseline in the original 2400 x 1440 coordinates. The print
# edition labels minor stops as well as interchanges, clear of the three folds.
LABELS = {
    "西站": (102,875), "白鹿桥": (139,712), "磨坊桥": (234,491),
    "北门口": (440,519), "行会街": (622,553), "中心站": (971,755),
    "市政桥": (1298,650), "第十二街": (1430,502), "展览馆": (1772,419),
    "东站": (1800,134), "油坊街": (210,92), "北港": (412,46),
    "铁匠巷": (643,98), "旧染坊": (739,251), "老码头": (619,377),
    "钟楼": (526,672), "鼓楼": (671,788), "南门口": (707,931),
    "铸铁桥": (777,982), "体育场": (926,1119), "学院桥": (1143,1111),
    "机车厂": (1418,1007), "机械厂": (1610,1094), "斯普利港": (1916,1000),
    "修船厂": (2001,1062), "新船坞": (2169,1207), "老港桥": (1094,454),
    "市美术馆": (1260,303), "河湾": (1369,246), "苏河大道": (1508,232),
    "杉树林": (1989,222), "天鹅湖": (2079,466), "第三街": (1900,630),
    "滨水路": (1783,745), "海关仓库": (1669,1147), "新港公路": (1728,1377),
    "白鹿堡路": (207,1015), "白鹿林入口": (471,1023), "植物园路": (687,1150),
    "图书馆路": (1144,980), "大学城": (1029,866), "岛心广场": (945,444),
    "博物馆岛": (1110,319), "博物馆大道": (935,103), "纸坊": (1080,48),
    "老城广场": (508,847), "东门口": (762,780), "大学路": (919,879),
    "市政厅": (1288,698), "苏活": (1575,683), "第六街": (1776,705),
    "第一街": (2285,663), "柳树街": (2345,760), "沃尔夫巷": (101,64),
    "制革坊": (425,199), "皮革街": (622,296), "关税楼": (923,532),
    "中央广场": (1139,763), "河滨公园": (1433,739), "花市": (1652,826),
    "棕榈街": (2089,787), "渡轮码头": (2267,940), "牧场": (75,808),
    "亚麻街": (130,610), "河谷路": (148,537), "古渡口": (209,395),
    "第一医院": (396,377), "盐仓": (812,361), "跨河大道": (1529,418),
    "旧电厂": (1613,890), "工人俱乐部": (1703,949), "货场路": (1915,1230),
    "老城市场": (491,923), "大教堂": (518,624), "贝尔巷": (509,228),
    "白桦大道": (836,191), "百合园": (1148,98), "榆树园": (1376,95),
    "梧桐街": (1608,115), "翠鸟滩": (2240,360), "芦苇街": (2255,571),
    "白鸥街": (2292,821), "钟表街": (1896,107), "白帆湾": (2047,56),
    "长堤": (2265,89), "天鹅湖公园": (2201,234), "西门口": (389,730),
    "石匠街": (764,738), "站前街": (824,657), "国会大厦": (1325,930),
    "铸造厂": (1491,1195), "大剧院": (897,932), "公馆街": (1121,626),
    "纺织会馆": (1304,503), "社区街": (1652,547), "展览广场": (1920,425),
}


def _hex(value: str | None, fallback: str | None = None) -> str | None:
    if value in (None, "none", "transparent"):
        return fallback
    value = value.lstrip("#").lower()
    return PALETTE.get(value, value if len(value) == 6 else fallback)


def _muted(value: str, opacity: float) -> str:
    """Flatten SVG group opacity onto warm paper for print-only output."""
    if opacity >= .999:
        return value
    r, g, b = (int(value[i:i + 2], 16) / 255 for i in (0, 2, 4))
    pr, pg, pb = (int(PAPER[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return "".join(f"{round(255 * (a * opacity + b * (1 - opacity))):02x}"
                   for a, b in ((r, pr), (g, pg), (b, pb)))


def _cmyk(value: str) -> tuple[float, float, float, float]:
    r, g, b = (int(value[i:i + 2], 16) / 255 for i in (0, 2, 4))
    k = 1 - max(r, g, b)
    if k >= .999:
        return 0, 0, 0, 1
    return ((1 - r - k) / (1 - k), (1 - g - k) / (1 - k), (1 - b - k) / (1 - k), k)


def _paint(c, color: str | None, stroke: bool, opacity: float = 1) -> bool:
    if not color:
        return False
    args = _cmyk(_muted(color, opacity))
    if stroke:
        c.setStrokeColorCMYK(*args)
    else:
        c.setFillColorCMYK(*args)
    return True


def _attrs(element: ET.Element) -> dict[str, str]:
    attrs = dict(element.attrib)
    for part in attrs.get("style", "").split(";"):
        if ":" in part:
            key, value = part.split(":", 1)
            attrs.setdefault(key.strip(), value.strip())
    return attrs


def _number(value: str | None, default: float = 0) -> float:
    if value is None:
        return default
    match = re.search(r"[-+]?\d*\.?\d+", value)
    return float(match.group()) if match else default


def _path(c, d: str):
    source = SvgPath(d)
    path = c.beginPath()
    point = iter(source.points)
    for operator in source.operators:
        if operator == 0:
            path.moveTo(next(point), next(point))
        elif operator == 1:
            path.lineTo(next(point), next(point))
        elif operator == 2:
            path.curveTo(*(next(point) for _ in range(6)))
        elif operator == 3:
            path.close()
    return path


def _anchor(c, value: str, x: float, y: float, anchor: str) -> None:
    if anchor == "middle":
        c.drawCentredString(x, y, value)
    elif anchor == "end":
        c.drawRightString(x, y, value)
    else:
        c.drawString(x, y, value)


def _rotation(value: str | None) -> tuple[float, float, float]:
    if not value:
        return 0, 0, 0
    nums = [_number(number) for number in re.findall(r"[-+]?\d*\.?\d+", value)]
    return (nums + [0, 0, 0])[:3]  # angle, cx, cy


def _group_point(element: ET.Element) -> tuple[float, float] | None:
    """Return the visual station centre for a netnode group."""
    for child in element.iter(NS + "circle"):
        if child.get("fill") != "transparent":
            return _number(child.get("cx")), _number(child.get("cy"))
    return None


def _group_in_view(element: ET.Element, view: tuple[float, float, float, float]) -> bool:
    """Keep complete station/tag groups only, never a sliver at a fold edge."""
    left, top, width, height = view
    safe = 12
    if element.get("data-tstop"):
        point = _group_point(element)
        if point is None:
            return False
        x, y = point
        return left + safe <= x <= left + width - safe and top + safe <= y <= top + height - safe
    if element.get("data-tag"):
        rect = next(iter(element.iter(NS + "rect")), None)
        if rect is None:
            return False
        x, y = _number(rect.get("x")), _number(rect.get("y"))
        w, h = _number(rect.get("width")), _number(rect.get("height"))
        return (left + safe <= x and x + w <= left + width - safe and
                top + safe <= y and y + h <= top + height - safe)
    return True


def _station(c,name,view):
    x,y=LABELS[name]
    size=27 if name in ("中心站","西站","东站") else 21
    left,top,w,h=view
    half=size*len(name)/2
    if x-half<left+6 or x+half>left+w-6 or y-size<top+6 or y>top+h-6:
        return
    c.saveState()
    c.translate(x,y)
    c.scale(1,-1)
    c.setFont("SC",size)
    c.setFillColorCMYK(0,0,0,.9)
    c.drawCentredString(0,0,name)
    c.restoreState()


def _draw_element(c, element: ET.Element, parent: ET.Element | None = None,
                  opacity: float = 1, view: tuple[float, float, float, float] | None = None) -> None:
    tag = element.tag.removeprefix(NS)
    if tag == "title":
        return
    attrs = _attrs(element)
    opacity *= _number(attrs.get("opacity"), 1)
    if tag == "g":
        if view is not None and not _group_in_view(element, view):
            return
        for child in element:
            _draw_element(c, child, element, opacity, view)
        if attrs.get("data-tstop"):
            _station(c,attrs["data-tstop"],view)
        return
    if tag == "path":
        path = _path(c, attrs.get("d", ""))
        fill = _paint(c, _hex(attrs.get("fill")), False, opacity)
        stroke = _paint(c, _hex(attrs.get("stroke")), True, opacity)
        c.setLineWidth(_number(attrs.get("stroke-width"), 1))
        dash = [_number(part) for part in re.findall(r"[-+]?\d*\.?\d+", attrs.get("stroke-dasharray", ""))]
        c.setDash(dash or [])
        if attrs.get("stroke-linecap", "round") == "round":
            c.setLineCap(1)
        if attrs.get("stroke-linejoin", "round") == "round":
            c.setLineJoin(1)
        c.drawPath(path, fill=int(fill), stroke=int(stroke))
        c.setDash()
        c.setLineCap(0)
        c.setLineJoin(0)
        return
    if tag == "circle":
        if parent is not None and parent.get("data-tstop") and attrs.get("fill") == "#f9f9fa":
            # Interchanges use a paper-white core and a high-K outline.
            fill = _paint(c, PAPER, False, opacity)
            stroke = _paint(c, INK, True, opacity)
        else:
            fill = _paint(c, _hex(attrs.get("fill")), False, opacity)
            stroke = _paint(c, _hex(attrs.get("stroke")), True, opacity)
        c.setLineWidth(_number(attrs.get("stroke-width"), 1))
        c.circle(_number(attrs.get("cx")), _number(attrs.get("cy")), _number(attrs.get("r")), fill=int(fill), stroke=int(stroke))
        return
    if tag == "rect":
        fill = _paint(c, _hex(attrs.get("fill")), False, opacity)
        stroke = _paint(c, _hex(attrs.get("stroke")), True, opacity)
        c.setLineWidth(_number(attrs.get("stroke-width"), 1))
        x, y = _number(attrs.get("x")), _number(attrs.get("y"))
        width, height = _number(attrs.get("width")), _number(attrs.get("height"))
        radius = _number(attrs.get("rx"))
        if radius:
            c.roundRect(x, y, width, height, radius, fill=int(fill), stroke=int(stroke))
        else:
            c.rect(x, y, width, height, fill=int(fill), stroke=int(stroke))
        return
    if tag == "text" and parent is not None and (parent.get("data-tag") or parent.get("id")=="botanic"):
        text = (element.text or "").strip()
        if parent.get("id")=="botanic" and view[0]>0:
            return
        if text == "G":
            text = "R"
        # Station typography is intentionally single K. Route code lives on a
        # coloured tag and therefore remains paper-white for immediate reading.
        if parent is not None and parent.get("data-tag"):
            c.setFillColorCMYK(0, 0, 0, 0)
        else:
            c.setFillColorCMYK(0, 0, 0, .86)
        size = min(_number(attrs.get("font-size"), 20), 21)
        font = "SC" if any("YaHei" in value or "Noto" in value for value in attrs.values()) else "SansBold"
        c.setFont(font, size)
        angle, cx, cy = _rotation(attrs.get("transform"))
        x, y = _number(attrs.get("x")), _number(attrs.get("y"))
        anchor = attrs.get("text-anchor", "start")
        c.saveState()
        # Current coordinates are y-down. A local flip makes glyphs upright.
        c.translate(cx or x, cy or y)
        c.scale(1, -1)
        c.rotate(-angle)
        _anchor(c, text, x - (cx or x), -(y - (cy or y)), anchor)
        c.restoreState()


@lru_cache(maxsize=1)
def _layers() -> tuple[ET.Element, ...]:
    root = ET.parse(SOURCE).getroot()
    return tuple(group for group in root if group.get("id") in DRAW_GROUPS)


def draw_network(c, x: float, y: float, w: float, h: float,
                 view: tuple[float, float, float, float] = (0, 0, 2400, 1440)) -> None:
    """Draw a cropped, editable transit map into a top-left/y-down rectangle.

    ``view`` is measured in the authored SVG's 2400 × 1440 map coordinates.
    Callers are expected to have already installed a y-down page transform and
    to register the ``SC`` and ``SansBold`` fonts before calling this function.
    """
    left, top, source_w, source_h = view
    c.saveState()
    clip = c.beginPath()
    clip.rect(x, y, w, h)
    c.clipPath(clip, stroke=0, fill=0)
    c.translate(x - left * w / source_w, y - top * h / source_h)
    c.scale(w / source_w, h / source_h)
    for layer in _layers():
        _draw_element(c, layer, view=view)

    c.restoreState()
