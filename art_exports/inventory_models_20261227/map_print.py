"""Retail concertina artwork. Dimensions in millimetres from the top left of trim."""
from pathlib import Path
import csv
import subprocess
from reportlab import rl_config
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.units import mm
from reportlab.lib.colors import CMYKColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
ATLAS = ROOT / 'docs/map-study-20261213/spreli-v15'
FONTS = ROOT / 'game/gui/hud_sticker/fonts'
pdfmetrics.registerFont(TTFont('SC',str(FONTS / 'NotoSansSC-Black.ttf')))

def color(key):
    if isinstance(key,tuple):
        return CMYKColor(*(p*.01 for p in key))
    r,g,b=bytes.fromhex(key.lstrip('#'))
    v=max(r,g,b)
    return CMYKColor(1-r/v,1-g/v,1-b/v,1-v/255)

white=(0,0,0,0)
cream=(0,3,12,0)
black=(0,0,0,94)
navy=(97,70,38,47)
blue=(100,62,8,8)

def rect(x,y,w,h,col,rad=0):
    c.setFillColor(color(col))
    if rad: c.roundRect(x,y,w,h,rad,stroke=0,fill=1)
    else: c.rect(x,y,w,h,stroke=0,fill=1)

def clip(x,y,w,h):
    p=c.beginPath()
    p.rect(x,y,w,h)
    c.clipPath(p,stroke=0,fill=0)

def line(col,width,*xy):
    c.setStrokeColor(color(col))
    c.setLineWidth(width)
    c.line(*xy)

def label(s,x,y,em,ink=navy,font='SC',fit=None,align='left',tracking=0,slant=0):
    w=pdfmetrics.stringWidth(s,font,em)+(len(s)-1)*tracking
    x-=dict(left=0,right=1,center=.5)[align]*(fit or w)
    c.saveState()
    c.translate(x,y)
    c.transform((fit or w)/w,0,slant,-1,0,0)
    c.setFillColor(color(ink))
    t=c.beginText()
    t.setFont(font,em)
    t.setCharSpace(tracking)
    t.textOut(s)
    t.setCharSpace(0)
    c.drawText(t)
    c.restoreState()

def cover():
    c.saveState()
    c.translate(270,0)
    clip(0,-3,93,216)
    rect(0,-3,93,70,(100,70,22,22))
    label('柏林',45,41.5,39.7,cream,fit=79.6,align='center',tracking=-.7)
    label('交通旅游图',45,59.3,11.5,(0,18,85,0),fit=77.3,align='center',tracking=4.9)
    # The artwork is laid out from the top left. Restore a Y-up axis for the photo.
    c.translate(0,213)
    c.scale(1,-1)
    c.drawImage(str(OUT/'cover-photo.jpg'),0,0,93,147)
    c.restoreState()

def start(filename):
    global c
    c=Canvas(str(filename),pagesize=(366*mm,216*mm),pageCompression=1,initialFontName='SC',
             trimBox=(3*mm,3*mm,363*mm,213*mm),bleedBox=(0,0,366*mm,216*mm))
    c.setTitle('柏林交通旅游图')
    c.setAuthor('')
    c.setCreator('')
    c.setSubject('柏林交通旅游图')
    page()

def page():
    c.translate(3*mm,213*mm)
    c.scale(mm,-mm)
    rect(-3,-3,366,216,cream)

def index():
    rows={}
    with (ATLAS/'lines.csv').open(encoding='utf-8-sig') as f:
        for row in csv.reader(f):
            if row[0]=='线路':continue
            code='R' if row[0]=='G' else row[0]
            rows.setdefault(code,[row[1],row[4],None])[2]=row[4]
    rect(-3,-3,93,216,(0,2,7,0))
    rect(-3,-3,93,26,blue)
    label('线路索引',6,16,9.8,cream,tracking=.16)
    y=33
    for title,services in [
        ('市域通勤线',('S1','S2','S3','S4')),
        ('地铁',('U1','U2','U3','U4A','U4B','U5','U6')),
        ('城际线',('R',)),
    ]:
        label(title,6,y,4.65,blue)
        line(blue,.38,6,y+2.5,84,y+2.5)
        for code in services:
            y+=11.8
            name,a,b=rows[code]
            if code=='R': name='经中心站'
            rect(6,y-6.6,14,7.6,ROUTES[code],.9)
            label(code,13,y-1.35,3.95,white,align='center')
            label(name,23,y-1.65,3.4,black)
            label(a+' — '+b,84,y-1.65,3.05,black,align='right')
        y+=13.4

def outside():
    index()
    draw_network(c,90,-3,180,216,view=(694,175,1012,1214.4))
    cover()
    c.showPage()

def inside():
    page()
    rect(-3,-3,366,216,(0,2,7,0))
    draw_network(c,10,5,340,200)
    c.showPage()

if __name__=='__main__':
    from rail_art import draw_network,ROUTES
    rl_config.useA85 = 0  # Embed the CMYK JPEG as a binary stream.
    start(OUT/'柏林线路图-双面印刷.pdf')
    outside()
    inside()
    c.save()

    # Sample the trim area at 12 pixels/mm. The two sides keep the same UV scale.
    for n,stem in enumerate(('transit-cover','transit-paper'),1):
        subprocess.run(['pdftoppm','-png','-singlefile','-r','304.8','-f',str(n),'-l',str(n),
                        '-x','36','-y','36','-W','4320','-H','2520',
                        str(OUT/'柏林线路图-双面印刷.pdf'),str(OUT/stem)],check=True)
