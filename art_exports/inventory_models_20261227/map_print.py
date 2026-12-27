"""Retail concertina artwork. Dimensions in millimetres from the top left of trim."""
from pathlib import Path
import csv
import subprocess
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
pdfmetrics.registerFont(TTFont('SansBold',str(FONTS / 'NotoSansSC-Black.ttf')))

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
sky=(87,37,0,0)
cyan=(61,12,4,0)
pale=(30,0,6,0)
salmon=(0,77,80,2)
gold=(0,28,100,0)
sunlit=(0,10,58,0)
teal=(91,24,38,12)

def rect(x,y,w,h,col,rad=0):
    c.setFillColor(color(col))
    if rad: c.roundRect(x,y,w,h,rad,stroke=0,fill=1)
    else: c.rect(x,y,w,h,stroke=0,fill=1)

def clip(x,y,w,h):
    p=c.beginPath()
    p.rect(x,y,w,h)
    c.clipPath(p,stroke=0,fill=0)

def poly(col,*xy):
    p=c.beginPath()
    p.moveTo(*xy[:2])
    for i in range(2,len(xy),2):
        p.lineTo(*xy[i:i+2])
    p.close()
    c.setFillColor(color(col))
    c.drawPath(p,stroke=0,fill=1)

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

def skyline():
    # A river port, warehouses, clock tower and long-distance broadcasting mast.
    rect(-3,-3,99,217,blue)
    poly(sky,-3,68,95,38,95,160,-3,160)
    poly(cyan,-3,94,95,65,95,137,-3,137)
    poly(pale,-3,101,95,80,95,143,-3,143)
    poly(cream,-3,91,8,88,13,83,18,82,23,78,31,77,36,78,45,76,34,79,29,80,16,88,-3,95)
    poly(cream,95,56,80,60,77,58,71,59,66,63,60,64,52,68,95,60)
    poly(cream,56,85,73,81,79,77,83,77,90,73,96,74,96,79)
    poly(sunlit,-3,121,94,94,94,151,-3,151)
    for x,w,y in [(-2,11,101),(8,9,97),(16,10,103),(25,5,90),(30,7,97),(36,7,101),
                  (42,8,95),(50,8,99),(58,6,96),(62,9,90),(71,5,94),(76,9,99),(84,12,85)]:
        rect(x,y,w,40,cyan)
        rect(x+1,y-1.1,w*.5,1.15,cyan)
        rect(x+w*.73,y,w*.27,38,sky)
    # Needle and observation deck in two colours.
    poly(blue,29.1,120,31.65,64,32.55,64,35.4,120)
    poly(cream,29.1,120,31.65,64,32,64,31.8,120)
    rect(31.86,51,.49,15,navy)
    for y in (54,57,60):rect(31.74,y,.73,1.8,cream)
    rect(31.42,61.5,1.32,7.7,navy)
    c.setFillColor(color(cream)); c.ellipse(27.1,66.2,37.05,76.1,fill=1,stroke=0)
    c.setFillColor(color(blue)); c.wedge(27.1,66.2,37.05,76.1,-14,176,stroke=0,fill=1)
    rect(26.95,70.25,10.25,1.3,navy)
    rect(29.8,75.4,4.5,1.0,navy)
    for x,h,w in [(4,104,7),(13,103,5),(51,96,5),(71,94,7),(82,91,6)]:
        rect(x,h,w,32,blue)
        poly(blue,x,h,x+w*.48,h-8,x+w,h)
        poly(navy,x+w*.48,h-8,x+w,h,x+w*.56,h)
        rect(x+w*.45,h-10,.4,4,navy)
    for x,y,w in [(-4,110,16),(13,111,7),(20,102,8),(28,111,14),(42,108,7),(49,104,9),(58,107,10),(68,100,14),(82,99,14)]:
        rect(x,y,w,36,blue)
        poly(blue,x-1,y,x+2,y-3,x+w-1,y-3,x+w+1,y)
        rect(x,y,w*.3,36,navy)
        for j in range(4):
            for i in range(int(w*.31)):
                rect(x+w*.4+i*1.8,y+1.4+j*3,.84,1.7,sunlit if (i+j)%4==2 else cyan)
    rect(-3,135,99,61,teal)
    poly(cyan,-3,141,95,135,95,158,-3,166)
    poly(pale,2,153,48,147,29,153,86,149,55,158,-3,161)
    poly(blue,45,173,97,144,97,186,2,186)

def train():
    # The bridge and the three-quarter view of the train share a vanishing point.
    for x,b in [(3,10),(37,16),(82,22)]:
        poly(navy,x,137,x+b,138,x+b,167,x+b-3,171,x-2,172)
        poly(blue,x,141,x+b*.45,146,x+b*.4,168,x,171)
        poly(sky,x-2,170,x+b+2,166,x+b-2,170,x-3,174)
    poly(navy,-3,130,94,146,94,159,-3,137)
    poly(blue,-3,132,94,150,94,156,-3,136)
    poly(cream,-3,131,94,147,94,148,-3,131.6)
    poly(salmon,-3,135,94,154,94,156,-3,136)
    poly(navy,-3,129,94,144,94,147,-3,131)
    # Lit window band and double doors, projected onto the receding side.
    def side(x0,x1,top,bot,col):
        def p(x,t):return (x,126+(x+23)/68*(t-126))
        poly(col,*p(x0,top),*p(x1,top),*p(x1,bot),*p(x0,bot))
    side(-4,47,102,144,navy)
    side(-4,47,98,138,salmon)
    side(-4,47,98,102,cream)
    side(-4,47,103,136,gold)
    side(-4,47,108,125,navy)
    for x1,x2 in [(-3,1),(1.7,5.7),(8,11.4),(12,15.5),(16.2,19.5),(24,29),(30,35),(36,41)]:
        side(x1,x2,109.5,123,blue)
        side(x1,x2,109.5,114.3,cyan)
        side(x1,x1+.5,109.5,123,cream)
    for x,w in [(5.9,1.8),(19.9,3.6),(41.6,4)]:
        side(x,x+w,103,137,salmon)
        side(x+.28,x+w-.28,104,136,gold)
        side(x+.40,x+w-.40,109,124,navy)
        side(x+w*.5-.15,x+w*.5+.15,104,136,salmon)
    for x in [1.4,16]:
        side(x,x+.55,99,139,navy)
    side(-4,46,105,106,sunlit)
    side(-4,46,136,137,cream)
    # Roof, heading display, streamlined cab and underframe.
    poly(navy,38,106,47,96,71,94,77,96,80,101,81,139,76,144,50,143,43,139)
    poly(cream,39,103,46,96,51,95,72,93.8,77,95.4,79,98,51,101.8)
    poly(gold,42,104,47,98,73,95,77,96,79.6,101,81,133,78,138,48,137,43,134)
    poly(salmon,42,104,47,98,51,98,49,108,50,134,46,136,43,133)
    poly(navy,45.8,122,46.8,105,50,100,53,98.7,74.4,97.1,78.1,100,79.5,121.2,78.3,123.8,48.2,124.1)
    poly(blue,48.5,120,49.5,106,61.5,105.5,61.7,120)
    poly(blue,63.4,105.4,76,104.7,76.8,120,63.9,120)
    poly(cyan,48.7,115,49.5,106,61.5,105.5,61.6,107.1)
    poly(cyan,63.5,114,63.4,105.4,76,104.7,76.3,108.8)
    poly(sky,50,116,61.5,109,61.55,111,50,118)
    poly(sky,66,120,76.3,112,76.5,114.3,70,120)
    line(navy,.6,54,120,59.4,113)
    line(navy,.6,68,120,74,112)
    label('S1  东站',63,103.55,4.15,sunlit,'SC',15.4,'center')
    poly(sunlit,46.7,124.2,79.9,123.9,80,125.4,46.7,126)
    poly(salmon,44.4,134.1,81,134,78,139,48,138)
    for x in [48.2,72]:
        rect(x,127.4,5.6,3.75,navy,.8)
        rect(x+.55,127.9,4.4,2.55,cream,.55)
    rect(57,137,12,4,navy,.8)
    rect(59,138,8,1.1,blue)
    label('西 铁',63,130.7,2.9,navy,'SC',7.4,'center')
    for x in (51,72):
        rect(x,141.3,5.1,3.7,navy,.8)
    poly(navy,0,180,90,169,96,179,93,215,-3,215)
    poly(teal,0,178,94,161,94,171,0,181)

def cover():
    c.saveState()
    c.translate(270,0)
    clip(0,-3,93,216)
    skyline()
    train()
    label('柏林',45,41.5,39.7,cream,fit=79.6,align='center',tracking=-.7)
    label('线路图',5.9,191.5,13.5,cream,tracking=.12)
    label('西  铁',83.3,191.1,5.5,cream,align='right')
    label('城际线　市域通勤线　地铁',6.6,202.0,4.45,gold,tracking=.17)
    c.restoreState()

def start(filename):
    global c
    c=Canvas(str(filename),pagesize=(366*mm,216*mm),pageCompression=1,initialFontName='SC',
             trimBox=(3*mm,3*mm,363*mm,213*mm),bleedBox=(0,0,366*mm,216*mm))
    c.setTitle('柏林线路图')
    c.setAuthor('')
    c.setCreator('')
    c.setSubject('西铁')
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
    start(OUT/'柏林线路图-双面印刷.pdf')
    outside()
    inside()
    c.save()

    # Sample the trim area at 12 pixels/mm. The two sides keep the same UV scale.
    for n,stem in enumerate(('transit-cover','transit-paper'),1):
        subprocess.run(['pdftoppm','-png','-singlefile','-r','304.8','-f',str(n),'-l',str(n),
                        '-x','36','-y','36','-W','4320','-H','2520',
                        str(OUT/'柏林线路图-双面印刷.pdf'),str(OUT/stem)],check=True)
