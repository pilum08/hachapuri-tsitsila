# -*- coding: utf-8 -*-
"""Procedural hand-drawn caricature sprites in the approved style (v1.2.0)."""
import math, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
S=4; CW=360; CH=450; W=CW*S; H=CH*S
INK=(42,20,14); INK2=(29,13,8); CREAM=(242,214,179); CREAM_L=(247,229,203)
SKIN=(242,154,98); SKIN_SH=(211,110,63); NOSE=(219,105,55); BLUSH=(228,94,58)
BURG=(122,30,27); BURG_D=(79,20,21); BURG_L=(162,52,44)
GOLD=(217,164,65); GOLD_L=(239,205,122); CHAR=(61,43,39); CHAR_L=(94,71,60)
WHITE=(247,233,214); TROUSER=(47,42,51); BOOT=(78,42,28); BOOT_L=(110,64,42)
def c(pt): return (int(round(pt[0]*S)), int(round(pt[1]*S)))
def rgb(col): return tuple(int(x) for x in col)
def rgba(col, a=255):
    col=tuple(int(x) for x in col)
    return col if len(col)==4 else col+(a,)
def smooth(points, closed=True, iters=2):
    pts=[(float(x),float(y)) for x,y in points]
    for _ in range(iters):
        out=[]
        n=len(pts)
        rng=range(n) if closed else range(n-1)
        if not closed: out.append(pts[0])
        for i in rng:
            a=pts[i]; b=pts[(i+1)%n]
            q=(0.75*a[0]+0.25*b[0], 0.75*a[1]+0.25*b[1])
            r=(0.25*a[0]+0.75*b[0], 0.25*a[1]+0.75*b[1])
            out.extend([q,r])
        if not closed: out.append(pts[-1])
        pts=out
    return pts
def ellipse_pts(cx,cy,rx,ry,n=48,rot=0.0):
    out=[]
    for i in range(n):
        a=2*math.pi*i/n
        x=rx*math.cos(a); y=ry*math.sin(a)
        if rot:
            xr=x*math.cos(rot)-y*math.sin(rot); yr=x*math.sin(rot)+y*math.cos(rot)
            x,y=xr,yr
        out.append((cx+x,cy+y))
    return out
def blob(cx,cy,rx,ry,fill,outline=INK,outline_w=5.0,rot=0.0,n=48,canvas=None,draw=None):
    pts=ellipse_pts(cx,cy,rx,ry,n,rot)
    shape(pts,fill,outline,outline_w,True,canvas,draw)
def shape(points, fill=None, outline=None, width=5.0, closed=True, canvas=None, draw=None, smooth_iters=0, raw=False):
    if smooth_iters and not raw: points=smooth(points,closed,smooth_iters)
    pts=[c(p) for p in points]
    if canvas is None: canvas=CUR; draw=DRAW
    if fill is not None:
        draw.polygon(pts, fill=rgba(fill))
    if outline is not None and width>0:
        if closed: pts=pts+[pts[0]]
        brush(points, outline, width, closed, canvas, draw)
def brush(points, color, width, closed=False, canvas=None, draw=None, taper=False, jitter=0.0):
    """Thick hand-drawn stroke with rounded joins; optionally slightly varying width."""
    if canvas is None: canvas=CUR; draw=DRAW
    pts=[c(p) for p in points]
    n=len(pts)
    if n<2: return
    nn=n if closed else n-1
    for i in range(nn):
        x0,y0=pts[i]; x1,y1=pts[(i+1)%n]
        w=width*S
        if taper:
            t=i/max(1,nn-1)
            w=width*S*(0.72+0.35*math.sin(math.pi*t))
        elif jitter>0:
            w=width*S*(1.0+jitter*math.sin(i*1.7+0.4))
        wi=max(1,int(round(w)))
        draw.line([(x0,y0),(x1,y1)], fill=rgba(color), width=wi)
        r=wi/2.0
        draw.ellipse([x0-r,y0-r,x0+r,y0+r], fill=rgba(color))
    # round caps at ends
    if not closed:
        r=width*S/2.0
        for x,y in (pts[0], pts[-1]):
            draw.ellipse([x-r,y-r,x+r,y+r], fill=rgba(color))
def line(points, color, width, canvas=None, draw=None, taper=False, closed=False, smooth_iters=0, raw=False):
    if smooth_iters and not raw: points=smooth(points,closed,smooth_iters)
    brush(points,color,width,closed,canvas,draw,taper)
def limb(points, width, fill, outline_w=5.0, closed=False, smooth_iters=2, taper=False):
    """Rounded capsule-like limb: ink outline + flat fill along a smoothed path."""
    if smooth_iters: points=smooth(points,closed,smooth_iters)
    line(points,INK,width+2*outline_w,closed=closed,taper=taper,raw=True)
    line(points,fill,width,closed=closed,taper=taper,raw=True)
def new_layer(): 
    return Image.new("RGBA",(W,H),(0,0,0,0))
def texture_finish(img, seed=7, wash=0.035, grain=0.045):
    """watercolour mottling, paper grain and slight ink softening on painted pixels"""
    arr=np.array(img).astype(np.float32)
    h,w=arr.shape[:2]; rng=np.random.default_rng(seed)
    low=cv2.resize(rng.normal(0,1,(max(2,h//50),max(2,w//50))).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)
    low=cv2.GaussianBlur(low,(0,0),S*7); low/=low.std()+1e-6
    fine=cv2.GaussianBlur(rng.normal(0,1,(h,w)).astype(np.float32),(0,0),0.7)
    # only modulate inside alpha; also soften mottling on very dark ink (keep lines rich)
    lum=arr[...,:3].mean(axis=2,keepdims=True)/255.0
    factor=1+(low[...,None]*wash+fine[...,None]*grain)*(0.35+0.65*lum)
    arr[...,:3]=np.clip(arr[...,:3]*factor,0,255)
    return Image.fromarray(arr.astype(np.uint8),"RGBA")
import cv2
# global current canvas/draw (set per character)
CUR=None; DRAW=None
def set_canvas(img):
    global CUR, DRAW
    CUR=img; DRAW=ImageDraw.Draw(img,"RGBA")
def layer_from(fn):
    global CUR,DRAW
    img=new_layer(); CUR=img; DRAW=ImageDraw.Draw(img,"RGBA"); fn(); return img
# ---------------- Gia ----------------
def gia_body():
    # ground shadow
    blob(180,432,96,15,(38,20,13,95),outline=None)
    # legs / trousers
    shape([(145,320),(169,321),(168,398),(139,400),(132,360)],(47,42,51),INK,5,True,smooth_iters=2)
    shape([(192,321),(216,319),(224,359),(217,399),(188,398),(193,360)],(47,42,51),INK,5,True,smooth_iters=2)
    # trouser highlights/folds
    line([(143,340),(140,372),(143,394)],(77,70,82),2.2,smooth_iters=2)
    line([(212,342),(217,374),(214,395)],(77,70,82),2.2,smooth_iters=2)
    # boots
    shape([(126,396),(162,395),(170,416),(173,431),(112,433),(110,420)],BOOT,INK,5.5,True,smooth_iters=2)
    shape([(189,396),(224,395),(236,414),(241,432),(181,433),(184,414)],BOOT,INK,5.5,True,smooth_iters=2)
    line([(124,422),(160,420),(170,423)],BOOT_L,2.5)
    line([(188,422),(224,421),(236,424)],BOOT_L,2.5)
    line([(124,428),(169,427)],INK2,3.2); line([(188,428),(237,428)],INK2,3.2)
    # chokha coat back/silhouette
    shape([(127,193),(108,228),(100,284),(93,340),(116,358),(146,349),(160,318),(180,335),(200,318),(214,349),(244,358),(267,340),(260,284),(252,228),(233,193),(210,180),(150,180)],BURG,INK,5.5,True,smooth_iters=3)
    # coat inner shadow and folds
    shape([(194,196),(228,204),(247,240),(256,302),(254,342),(238,350),(216,318),(202,282),(196,237)],BURG_D,outline=None,smooth_iters=2)
    line([(126,238),(121,291),(119,331)],BURG_L,3.0,smooth_iters=2)
    line([(236,238),(245,286),(246,329)],BURG_L,2.6,smooth_iters=2)
    line([(152,319),(160,338)],INK,2.8); line([(208,319),(201,340)],INK,2.8)
    # coat opening / shirt
    shape([(164,186),(198,186),(207,224),(212,284),(209,330),(184,343),(156,330),(155,280),(160,224)],CREAM,INK,4.2,True,smooth_iters=2)
    shape([(182,190),(194,190),(198,234),(196,286),(188,342),(176,330),(168,282),(171,228)],CREAM_L,outline=None,smooth_iters=2)
    # shirt collar
    shape([(166,183),(178,199),(185,192),(192,200),(201,181),(196,172),(168,172)],WHITE,INK,4,True,smooth_iters=2)
    line([(176,198),(186,192),(195,198)],INK,2.6)
    # buttons
    for i,yy in enumerate([260,284,308]):
        blob(182,yy+ (i%2)*1.5,3.2,3.2,GOLD,INK,1.8)
    # belt
    shape([(143,292),(218,290),(220,310),(144,312)],(65,32,23),INK,3.6,True,smooth_iters=2)
    shape([(170,291),(197,290),(199,311),(170,311)],(92,48,33),INK,3.2,True,smooth_iters=2)
    shape([(178,294),(191,294),(191,306),(178,306)],GOLD,INK,2.6,True)
    blob(184,300,4.2,4.2,GOLD_L,INK,2.0)
    # arms: left arm (viewer's left) bent, hand on hip
    shape([(128,199),(109,224),(95,264),(101,287),(121,294),(135,273),(129,239),(146,216)],BURG,INK,5.2,True,smooth_iters=3)
    line([(116,238),(108,263)],BURG_L,2.4,smooth_iters=2)
    # left hand on hip
    shape([(100,281),(115,273),(128,282),(132,299),(121,314),(103,310),(93,299)],SKIN,INK,4.8,True,smooth_iters=2)
    line([(107,292),(118,298)],SKIN_SH,2.3); line([(104,301),(114,305)],SKIN_SH,2.2)
    # right arm
    shape([(232,199),(251,222),(264,260),(258,284),(239,293),(225,275),(228,243),(213,217)],BURG,INK,5.2,True,smooth_iters=3)
    line([(247,239),(256,259)],BURG_L,2.4,smooth_iters=2)
    # right hand
    shape([(257,277),(244,272),(231,280),(226,297),(236,311),(253,309),(266,298),(264,285)],SKIN,INK,4.8,True,smooth_iters=2)
    line([(249,286),(239,292)],SKIN_SH,2.3); line([(253,296),(243,301)],SKIN_SH,2.2)
    # gazyrs - left
    for i in range(4):
        gx=152+i*11.5; gy=224-(i*4.5)
        shape([(gx-4,gy),(gx+4,gy-1.5),(gx+5,gy+28),(gx-3,gy+29)],(69,33,24),INK,2.2,True,smooth_iters=1)
        shape([(gx-3,gy+2),(gx+3,gy+1),(gx+4,gy+13),(gx-3,gy+14)],GOLD,INK,1.8,True)
        blob(gx,gy+4,2.6,2.2,GOLD_L,INK,1.4)
    for i in range(4):
        gx=217-i*11.5; gy=224-(i*4.5)
        shape([(gx-4,gy),(gx+4,gy-1.5),(gx+5,gy+28),(gx-3,gy+29)],(69,33,24),INK,2.2,True,smooth_iters=1)
        shape([(gx-3,gy+2),(gx+3,gy+1),(gx+4,gy+13),(gx-3,gy+14)],GOLD,INK,1.8,True)
        blob(gx,gy+4,2.6,2.2,GOLD_L,INK,1.4)
    # neck
    shape([(164,170),(200,170),(197,197),(178,203),(160,195)],SKIN_SH,INK,4.2,True,smooth_iters=2)
def gia_head(mood="neutral"):
    # ears
    blob(129,133,14,17,SKIN,INK,4.4,rot=-0.15)
    blob(231,132,14,17,SKIN,INK,4.4,rot=0.15)
    line([(124,127),(126,136),(132,141)],SKIN_SH,2.6,smooth_iters=2)
    line([(236,126),(234,136),(228,141)],SKIN_SH,2.6,smooth_iters=2)
    # papakha fur
    fur=[
        (111,99),(104,78),(110,57),(124,42),(144,31),(165,23),(188,23),(211,29),(230,41),(242,59),(246,78),(243,96),
        (236,106),(227,98),(217,103),(206,97),(195,104),(183,98),(170,104),(158,98),(146,104),(135,98),(124,105),(118,98)
    ]
    shape(fur,CHAR,INK,6.0,True,smooth_iters=2)
    for i,(fx,fy,fr) in enumerate([(126,63,12),(147,47,13),(171,39,12),(195,39,12),(217,48,12),(233,66,10),(116,84,9),(239,86,9),(158,76,8),(204,77,8),(181,60,10)]):
        arc=[(fx-fr,fy+fr*0.4),(fx-fr*0.6,fy-fr*0.6),(fx+fr*0.1,fy-fr*0.9),(fx+fr*0.8,fy-fr*0.35)]
        line(arc,CHAR_L,2.4,smooth_iters=2)
    line([(122,56),(141,37),(163,28)],CHAR_L,3.0,smooth_iters=2)
    # face
    face=smooth([(133,110),(151,100),(181,95),(210,101),(228,113),(237,136),(234,160),(222,178),(203,190),(180,196),(157,190),(138,179),(126,160),(122,136)],True,3)
    shape(face,SKIN,INK,5.4,True)
    # shading
    shape([(211,112),(227,126),(232,149),(224,168),(214,152),(218,133)],SKIN_SH,outline=None,smooth_iters=2)
    shape([(130,135),(149,128),(157,148),(143,163),(127,154)],SKIN_SH,outline=None,smooth_iters=2)
    blob(151,154,16,11,BLUSH,outline=None,rot=-0.1); blob(211,153,16,11,BLUSH,outline=None,rot=0.1)
    # nose
    shape(smooth([(171,126),(179,118),(190,120),(201,130),(201,146),(190,159),(177,160),(166,151),(166,138)],True,2),(214,104,53),INK,4.8,True)
    blob(183,137,8,6,(242,154,98),outline=None,rot=-0.2)
    line([(168,145),(172,154),(180,159)],(150,62,34),2.8,smooth_iters=2)
    line([(171,126),(176,131)],(150,62,34),2.3,smooth_iters=2)
    # eyebrows
    if mood=="angry":
        line([(144,123),(158,124),(170,132)],INK,5.2,smooth_iters=2,taper=True)
        line([(217,122),(203,124),(190,132)],INK,5.2,smooth_iters=2,taper=True)
    elif mood=="happy":
        line([(145,128),(157,118),(171,121)],INK,4.8,smooth_iters=2,taper=True)
        line([(216,127),(204,118),(190,121)],INK,4.8,smooth_iters=2,taper=True)
    else:
        line([(146,128),(157,121),(170,124)],INK,4.4,smooth_iters=2,taper=True)
        line([(215,127),(205,121),(192,124)],INK,4.4,smooth_iters=2,taper=True)
    # eyes
    if mood=="happy":
        line([(148,150),(157,143),(166,150)],INK,4.2,smooth_iters=2,taper=True)
        line([(197,150),(207,143),(216,150)],INK,4.2,smooth_iters=2,taper=True)
        line([(145,151),(141,155)],INK,2.2,taper=True); line([(219,151),(223,155)],INK,2.2,taper=True)
    elif mood=="angry":
        shape([(148,142),(163,143),(170,151),(160,155),(148,153)],WHITE,INK,2.8,True,smooth_iters=2)
        shape([(198,142),(213,141),(216,150),(206,154),(196,150)],WHITE,INK,2.8,True,smooth_iters=2)
        blob(157,148,3.6,3.6,INK,outline=None); blob(206,148,3.6,3.6,INK,outline=None)
        line([(146,138),(167,145)],INK,3.2,smooth_iters=2); line([(215,137),(196,144)],INK,3.2,smooth_iters=2)
    else:
        shape([(150,143),(163,140),(170,146),(162,152),(150,151)],WHITE,INK,2.6,True,smooth_iters=2)
        shape([(197,143),(211,140),(216,147),(207,152),(196,151)],WHITE,INK,2.6,True,smooth_iters=2)
        blob(159,146,4.2,4.8,INK,outline=None); blob(205,146,4.2,4.8,INK,outline=None)
        blob(161,144,1.4,1.5,CREAM_L,outline=None); blob(207,144,1.4,1.5,CREAM_L,outline=None)
        line([(158,155),(166,157)],SKIN_SH,2.0,smooth_iters=2); line([(204,155),(212,157)],SKIN_SH,2.0,smooth_iters=2)
    # mustache: two curved strokes with a slight center overlap
    if mood=="angry":
        line([(177,163),(164,168),(150,170),(137,165)],(33,20,15),8.2,smooth_iters=3,taper=True)
        line([(184,163),(198,168),(213,170),(227,165)],(33,20,15),8.2,smooth_iters=3,taper=True)
        line([(138,165),(131,159)],(33,20,15),5.0,taper=True); line([(226,165),(233,159)],(33,20,15),5.0,taper=True)
    else:
        line([(177,163),(164,169),(150,170),(136,163),(130,153)],(33,20,15),8.5,smooth_iters=3,taper=True)
        line([(184,163),(198,169),(213,170),(227,163),(233,153)],(33,20,15),8.5,smooth_iters=3,taper=True)
    # mouth
    if mood=="happy":
        shape([(165,180),(180,184),(197,179),(193,193),(180,199),(168,193)],(86,30,25),INK,3.6,True,smooth_iters=2)
        shape([(171,188),(180,191),(190,188),(186,195),(181,197),(176,194)],(201,84,74),outline=None,smooth_iters=2)
        line([(173,181),(187,180)],CREAM_L,2.2,smooth_iters=2)
    elif mood=="angry":
        line([(164,187),(178,181),(194,185),(200,190)],INK,4.4,smooth_iters=2)
        line([(176,193),(185,190)],SKIN_SH,2.2,smooth_iters=2)
    else:
        line([(166,185),(175,190),(186,190),(197,184)],INK,3.2,smooth_iters=2)
        line([(176,194),(184,195)],SKIN_SH,2.2,smooth_iters=2)
    # small smile creases
    line([(140,171),(135,175)],SKIN_SH,2.0,smooth_iters=1); line([(223,170),(230,174)],SKIN_SH,2.0,smooth_iters=1)
    if mood=="happy":
        line([(137,158),(132,155)],SKIN_SH,2.0); line([(225,157),(230,154)],SKIN_SH,2.0)
def draw_gia(mood="neutral"):
    img=new_layer(); set_canvas(img)
    # shadow + body then head
    gia_body(); gia_head(mood)
    # subtle warm lamp light overlay & finish
    img=texture_finish(img, seed=hash(mood)%9999, wash=0.05, grain=0.055)
    return img
# ---------------- Tamara ----------------
def tamara_body():
    blob(180,433,99,15,(38,20,13,95),outline=None)
    # stockings
    limb([(158,372),(155,414)],24,(220,204,180))
    limb([(202,372),(205,414)],24,(220,204,180))
    # shoes
    shape([(136,409),(174,409),(180,424),(181,433),(126,434),(128,423)],BOOT,INK,5.5,True,smooth_iters=2)
    shape([(186,409),(224,409),(232,423),(234,434),(179,433),(180,424)],BOOT,INK,5.5,True,smooth_iters=2)
    line([(135,426),(179,426)],INK2,3.0); line([(186,426),(230,426)],INK2,3.0)
    # skirt (burgundy A-line)
    shape([(133,272),(228,272),(243,304),(256,352),(252,383),(215,392),(180,386),(143,393),(108,383),(106,352),(117,304)],BURG_D,INK,5.5,True,smooth_iters=3)
    shape([(140,274),(221,274),(238,310),(247,354),(243,379),(214,386),(180,380),(144,387),(117,378),(114,354),(124,310)],BURG,outline=None,smooth_iters=3)
    # dress folds and skirt shadow
    shape([(213,300),(236,340),(244,373),(223,384),(203,342)],BURG_D,outline=None,smooth_iters=2)
    line([(155,300),(140,360),(134,380)],BURG_L,3.2,smooth_iters=2)
    line([(186,300),(180,354),(182,383)],BURG_L,2.6,smooth_iters=2)
    line([(228,341),(239,369)],INK,2.4,smooth_iters=1)
    # bodice
    shape([(139,205),(221,205),(231,244),(224,276),(136,276),(129,244)],BURG,INK,5.5,True,smooth_iters=3)
    shape([(198,207),(221,207),(228,244),(220,271),(204,250)],BURG_D,outline=None,smooth_iters=2)
    # neckline blouse
    shape([(158,196),(202,196),(207,216),(190,224),(172,224),(153,216)],CREAM,INK,4.0,True,smooth_iters=2)
    line([(180,197),(180,222)],INK,2.4)
    for yy in [205,214]:
        blob(180,yy,2.4,2.4,GOLD,INK,1.6)
    # apron
    shape([(151,231),(210,231),(224,350),(221,378),(140,378),(137,350)],CREAM,INK,4.4,True,smooth_iters=2)
    shape([(194,234),(208,234),(219,348),(216,372),(201,372),(198,344)],(230,201,164),outline=None,smooth_iters=2)
    shape([(155,320),(205,320),(207,361),(155,362)],(247,228,198),INK,2.6,True,smooth_iters=2)
    line([(179,232),(176,320)],(190,155,118),2.2,smooth_iters=2)
    # embroidered flower on pocket
    for i in range(5):
        a=-math.pi/2+i*2*math.pi/5
        blob(181+math.cos(a)*5.2,341+math.sin(a)*5.2,3.4,3.4,(178,46,38),outline=None)
    blob(181,341,3.2,3.2,GOLD,outline=None)
    line([(171,349),(166,356),(173,358)],(95,116,53),2.4,smooth_iters=2)
    line([(190,348),(196,355),(188,357)],(95,116,53),2.4,smooth_iters=2)
    # apron waist ties
    shape([(131,266),(149,267),(143,279),(126,277)],(232,205,170),INK,3.0,True,smooth_iters=2)
    shape([(222,267),(206,267),(211,279),(229,277)],(232,205,170),INK,3.0,True,smooth_iters=2)
    # arms: burgundy sleeves, hands clasped in front
    limb([(137,228),(112,278),(142,314)],30,BURG,5.0,smooth_iters=3)
    limb([(223,228),(247,278),(217,314)],30,BURG,5.0,smooth_iters=3)
    line([(121,258),(123,283)],BURG_L,2.6,smooth_iters=2)
    line([(238,258),(236,283)],BURG_L,2.6,smooth_iters=2)
    # hands
    shape([(142,307),(161,303),(175,313),(179,328),(166,340),(145,338),(134,326),(135,315)],SKIN,INK,4.6,True,smooth_iters=2)
    shape([(216,307),(198,303),(184,313),(181,328),(194,339),(214,338),(226,326),(224,315)],SKIN,INK,4.6,True,smooth_iters=2)
    line([(164,314),(169,325),(166,334)],SKIN_SH,2.2,smooth_iters=2)
    line([(194,314),(189,325),(192,334)],SKIN_SH,2.2,smooth_iters=2)
    # cuffs
    line([(132,300),(151,310)],(232,205,170),6.0,smooth_iters=1,raw=True)
    line([(227,300),(208,310)],(232,205,170),6.0,smooth_iters=1,raw=True)
def tamara_head(mood="neutral"):
    # neck
    shape([(163,183),(199,183),(197,205),(179,211),(161,203)],SKIN_SH,INK,4.0,True,smooth_iters=2)
    # scarf back
    scarf_back=smooth([(119,118),(115,94),(122,69),(140,49),(162,37),(183,34),(207,40),(228,53),(241,75),(245,99),(242,123),(236,144),(224,163),(213,176)],True,3)
    shape(scarf_back,(179,45,36),INK,5.6,True)
    # scarf folds
    line([(134,54),(155,42),(183,39)],(213,78,62),3.0,smooth_iters=2)
    line([(224,70),(235,92),(236,112)],(134,28,26),3.0,smooth_iters=2)
    line([(129,79),(121,103),(123,124)],(134,28,26),2.8,smooth_iters=2)
    # ears (mostly hidden) and face
    blob(130,138,11,15,SKIN,INK,4.0,rot=-0.1); blob(230,137,11,15,SKIN,INK,4.0,rot=0.1)
    face=smooth([(134,112),(149,96),(171,87),(195,88),(218,96),(233,113),(239,139),(236,163),(223,184),(203,199),(180,204),(157,198),(139,183),(126,161),(122,137)],True,3)
    shape(face,SKIN,INK,5.2,True)
    # cheeks, age shading
    shape([(212,119),(229,133),(233,153),(223,169),(214,154),(218,137)],SKIN_SH,outline=None,smooth_iters=2)
    blob(151,164,18,12,BLUSH,outline=None,rot=-0.1); blob(211,163,18,12,BLUSH,outline=None,rot=0.1)
    line([(132,155),(137,169)],SKIN_SH,2.2,smooth_iters=2); line([(228,154),(224,168)],SKIN_SH,2.2,smooth_iters=2)
    # grey curls at temples under scarf
    for (cx,cy,rx,ry) in [(132,112,17,13),(229,110,17,13),(128,145,7,14),(234,144,7,14)]:
        blob(cx,cy,rx,ry,(201,187,168),INK,3.0,rot=0.2 if cx>180 else -0.2)
    line([(122,109),(127,120),(124,130)],(159,143,122),2.1,smooth_iters=2)
    line([(236,108),(232,119),(236,129)],(159,143,122),2.1,smooth_iters=2)
    # forehead scarf band
    shape([(126,108),(143,94),(171,86),(199,87),(222,95),(238,111),(236,123),(224,109),(200,101),(180,99),(158,102),(137,112),(127,120)],(179,45,36),INK,4.4,True,smooth_iters=2)
    # polka dots on scarf
    rngd=np.random.default_rng(44)
    def clip_dots(polys):
        for _ in range(46):
            x=rngd.uniform(118,242); y=rngd.uniform(36,172)
            inside=False
            for poly in polys:
                # ray casting
                cnt=0; n=len(poly)
                for i in range(n):
                    x1,y1=poly[i]; x2,y2=poly[(i+1)%n]
                    if ((y1>y)!=(y2>y)) and (x < (x2-x1)*(y-y1)/(y2-y1+1e-9)+x1): cnt+=1
                if cnt%2==1: inside=True; break
            if inside: blob(x,y,3.6,3.6,CREAM,outline=None)
    # dots for back & band: approximate y ranges with polygons
    poly_back=smooth([(119,118),(115,94),(122,69),(140,49),(162,37),(183,34),(207,40),(228,53),(241,75),(245,99),(242,123),(236,144),(224,163),(213,176)],True,2)
    # only draw dots in band and outer visible scarf zones (avoid face): use mask-like check with face rough polygon
    face_poly=smooth([(134,112),(149,96),(171,87),(195,88),(218,96),(233,113),(239,139),(236,163),(223,184),(203,199),(180,204),(157,198),(139,183),(126,161),(122,137)],True,1)
    def inside(poly,x,y):
        cnt=0; n=len(poly)
        for i in range(n):
            x1,y1=poly[i]; x2,y2=poly[(i+1)%n]
            if ((y1>y)!=(y2>y)) and (x < (x2-x1)*(y-y1)/(y2-y1+1e-9)+x1): cnt+=1
        return cnt%2==1
    for _ in range(60):
        x=rngd.uniform(121,241); y=rngd.uniform(36,182)
        if inside(poly_back,x,y) and (y<102 or not inside(face_poly,x,y)):
            blob(x,y,3.6,3.6,CREAM,outline=None)
    band_poly=smooth([(126,108),(143,94),(171,86),(199,87),(222,95),(238,111),(236,123),(224,109),(200,101),(180,99),(158,102),(137,112),(127,120)],True,1)
    for _ in range(18):
        x=rngd.uniform(127,238); y=rngd.uniform(88,122)
        if inside(band_poly,x,y) and not inside(face_poly,x,y):
            blob(x,y,3.4,3.4,CREAM,outline=None)
        elif inside(band_poly,x,y) and y<108:
            blob(x,y,3.2,3.2,CREAM,outline=None)
    # scarf knot under chin
    blob(180,205,15,11,(179,45,36),INK,4.0)
    shape([(168,209),(155,225),(147,234),(159,237),(176,219)],(179,45,36),INK,3.8,True,smooth_iters=2)
    shape([(191,208),(205,224),(214,232),(203,237),(186,218)],(179,45,36),INK,3.8,True,smooth_iters=2)
    blob(180,205,5,5,(213,78,62),outline=None)
    # eyebrows (soft grey)
    if mood=="angry":
        line([(147,127),(160,131),(172,138)],(133,118,100),4.0,smooth_iters=2,taper=True)
        line([(214,126),(201,131),(190,138)],(133,118,100),4.0,smooth_iters=2,taper=True)
    else:
        line([(146,133),(160,126),(173,127)],(133,118,100),3.8,smooth_iters=2,taper=True)
        line([(215,132),(202,126),(190,127)],(133,118,100),3.8,smooth_iters=2,taper=True)
    # nose: soft round grandma nose
    shape(smooth([(171,138),(177,130),(188,130),(198,138),(199,153),(190,163),(178,165),(167,157),(165,146)],True,2),(222,120,76),INK,4.4,True)
    blob(182,143,7,5,(244,164,118),outline=None,rot=-0.2)
    line([(168,151),(173,159),(181,162)],(154,70,44),2.4,smooth_iters=2)
    # glasses + small eyes
    for cx in (156,206):
        lens=ellipse_pts(cx,149,15,14)
        shape(lens,(247,228,199), (110,55,34), 3.8, True)
    line([(170,148),(192,147)],(110,55,34),3.2,smooth_iters=2)
    line([(136,143),(142,146)],(110,55,34),2.8,smooth_iters=2); line([(226,143),(220,146)],(110,55,34),2.8,smooth_iters=2)
    # warm reflections in the lenses
    line([(146,143),(153,139),(160,141)],(255,246,224,150),2.0,smooth_iters=2,raw=True)
    line([(197,141),(204,139),(211,142)],(255,246,224,150),2.0,smooth_iters=2,raw=True)
    if mood=="happy":
        line([(150,150),(157,144),(164,150)],INK,3.5,smooth_iters=2,taper=True)
        line([(198,150),(205,144),(212,150)],INK,3.5,smooth_iters=2,taper=True)
    elif mood=="angry":
        line([(150,145),(165,151)],INK,3.4,smooth_iters=1,taper=True); line([(212,145),(198,151)],INK,3.4,smooth_iters=1,taper=True)
        blob(157,149,3.2,3.4,INK,outline=None); blob(205,149,3.2,3.4,INK,outline=None)
    else:
        blob(157,149,3.2,3.7,INK,outline=None); blob(205,148,3.2,3.7,INK,outline=None)
        blob(158,147,1.1,1.2,CREAM_L,outline=None); blob(206,146,1.1,1.2,CREAM_L,outline=None)
    # crow's feet / under-eye lines
    line([(141,155),(136,160),(143,162)],SKIN_SH,1.8,smooth_iters=2); line([(223,154),(228,160),(221,162)],SKIN_SH,1.8,smooth_iters=2)
    # mouth
    if mood=="happy":
        shape([(163,174),(180,179),(198,173),(194,186),(181,191),(168,187)],(100,37,31),INK,3.2,True,smooth_iters=2)
        line([(172,182),(188,180)],CREAM_L,2.2,smooth_iters=2)
    elif mood=="angry":
        line([(164,184),(177,179),(191,182),(198,187)],INK,3.8,smooth_iters=2)
        line([(170,190),(177,192)],SKIN_SH,1.9,smooth_iters=1)
    else:
        line([(164,178),(177,184),(190,184),(200,177)],INK,3.2,smooth_iters=2)
    line([(158,167),(153,173)],SKIN_SH,1.9,smooth_iters=1); line([(207,167),(213,172)],SKIN_SH,1.9,smooth_iters=1)
    line([(173,190),(188,190)],SKIN_SH,1.9,smooth_iters=1)
def draw_tamara(mood="neutral"):
    img=layer_from(tamara_body)
    img.alpha_composite(layer_from(lambda: tamara_head(mood)))
    img=texture_finish(img,seed=301+(hash(mood)%97),wash=0.05,grain=0.055)
    return img
# ---------------- Luka ----------------
LUKA_SKIN=(247,176,122); LUKA_SH=(213,126,77); LUKA_HAIR=(52,29,20); LUKA_ORANGE=(201,99,52); LUKA_ORANGE_D=(155,67,37); LUKA_ORANGE_L=(229,128,76)
LUKA_TEE=(244,227,199); LUKA_JEANS=(65,70,84); LUKA_JEANS_L=(92,97,111); LUKA_PACK=(117,67,41); LUKA_PACK_D=(82,43,27)
def luka_body():
    blob(180,433,88,14,(38,20,13,95),outline=None)
    # backpack behind
    shape([(126,203),(113,247),(113,302),(124,333),(137,337),(232,337),(245,326),(253,291),(252,241),(238,203),(214,190),(148,190)],LUKA_PACK,INK,5.6,True,smooth_iters=3)
    shape([(222,210),(243,225),(248,270),(241,312),(226,329),(215,290),(218,248)],LUKA_PACK_D,outline=None,smooth_iters=2)
    line([(129,248),(127,289)],(151,95,62),2.6,smooth_iters=2)
    # legs
    limb([(160,333),(151,392)],29,LUKA_JEANS,5.0)
    limb([(200,333),(211,392)],29,LUKA_JEANS,5.0)
    line([(158,345),(152,380)],LUKA_JEANS_L,2.4,smooth_iters=2); line([(205,345),(210,380)],LUKA_JEANS_L,2.4,smooth_iters=2)
    line([(153,392),(150,400)],INK,3.2,smooth_iters=1); line([(211,392),(214,400)],INK,3.2,smooth_iters=1)
    # sneakers
    shape([(126,398),(166,399),(174,416),(176,431),(118,433),(117,418)],(233,220,200),INK,5.4,True,smooth_iters=2)
    shape([(190,399),(226,398),(238,416),(241,432),(182,433),(184,416)],(233,220,200),INK,5.4,True,smooth_iters=2)
    shape([(117,424),(175,422),(175,433),(118,433)],(154,99,63),INK,3.4,True,smooth_iters=1)
    shape([(183,424),(240,424),(240,433),(183,433)],(154,99,63),INK,3.4,True,smooth_iters=1)
    line([(133,409),(154,409)],(192,126,80),2.2); line([(137,415),(155,415)],(192,126,80),2.2)
    line([(197,409),(220,409)],(192,126,80),2.2); line([(198,415),(218,415)],(192,126,80),2.2)
    # T-shirt
    shape([(146,208),(216,208),(225,258),(221,320),(201,338),(180,340),(158,335),(138,318),(135,258)],LUKA_TEE,INK,5.4,True,smooth_iters=3)
    shape([(202,214),(220,218),(225,258),(221,316),(205,332),(201,290),(206,250)],(222,198,163),outline=None,smooth_iters=2)
    line([(152,250),(149,300)],(224,200,165),2.4,smooth_iters=2)
    # small stain
    blob(164,300,9,6,(214,155,74),outline=None,rot=0.4)
    blob(171,296,5,4,(231,174,92),outline=None)
    # overshirt panels
    shape([(142,206),(164,213),(161,251),(168,308),(161,333),(138,319),(132,266),(132,233)],LUKA_ORANGE,INK,5.2,True,smooth_iters=3)
    shape([(218,206),(198,213),(200,251),(193,308),(200,333),(222,318),(228,267),(227,233)],LUKA_ORANGE,INK,5.2,True,smooth_iters=3)
    shape([(145,211),(159,216),(156,247),(151,262),(142,253),(138,232)],LUKA_ORANGE_L,outline=None,smooth_iters=2)
    shape([(218,211),(204,216),(207,247),(212,262),(222,253),(224,232)],LUKA_ORANGE_D,outline=None,smooth_iters=2)
    # shirt collar
    shape([(164,199),(180,215),(194,199),(202,210),(181,228),(158,210)],WHITE,INK,3.8,True,smooth_iters=2)
    line([(170,207),(180,217),(190,207)],LUKA_SH,2.2,smooth_iters=2)
    # backpack straps over shirt
    for sx in (153,207):
        shape([(sx-7,206),(sx+7,206),(sx+9,330),(sx-4,337),(sx-10,268)],LUKA_PACK,INK,3.8,True,smooth_iters=2)
        shape([(sx-2,239),(sx+5,239),(sx+6,257),(sx-1,257)],(197,146,79),INK,2.2,True,smooth_iters=1)
    # arms: rolled sleeves, hands gripping straps
    limb([(145,226),(118,273),(147,270)],27,LUKA_ORANGE,5.0,smooth_iters=3)
    limb([(117,275),(146,271)],18,LUKA_SKIN,4.2,smooth_iters=2)
    limb([(215,226),(242,273),(213,270)],27,LUKA_ORANGE,5.0,smooth_iters=3)
    limb([(243,275),(214,271)],18,LUKA_SKIN,4.2,smooth_iters=2)
    # rolled cuffs
    line([(114,268),(127,274)],(232,176,122),5.0,smooth_iters=1,raw=True); line([(246,268),(233,274)],(232,176,122),5.0,smooth_iters=1,raw=True)
    # hands
    blob(153,270,14,16,LUKA_SKIN,INK,4.3,rot=0.2); blob(207,270,14,16,LUKA_SKIN,INK,4.3,rot=-0.2)
    line([(148,263),(149,274)],LUKA_SH,2.0,smooth_iters=1); line([(156,262),(156,275)],LUKA_SH,2.0,smooth_iters=1)
    line([(202,262),(202,275)],LUKA_SH,2.0,smooth_iters=1); line([(210,263),(209,274)],LUKA_SH,2.0,smooth_iters=1)
def luka_head(mood="neutral"):
    # neck
    shape([(166,182),(197,182),(200,207),(181,216),(161,207)],LUKA_SH,INK,4.0,True,smooth_iters=2)
    # hair cloud back
    hair=smooth([(127,111),(118,94),(122,77),(133,66),(131,50),(145,40),(159,41),(169,27),(187,23),(200,30),(214,27),(227,36),(235,48),(247,55),(250,71),(247,85),(253,99),(246,113),(237,121),(231,136),(221,128),(211,138),(199,127),(188,138),(176,127),(164,138),(153,127),(142,137),(136,123),(127,125)],True,2)
    shape(hair,LUKA_HAIR,INK,5.4,True)
    # curls inside
    for (cx,cy,r) in [(137,61,15),(159,46,14),(185,38,14),(211,45,14),(233,65,13),(243,92,11),(129,91,11),(151,92,9),(199,92,10),(223,106,10)]:
        line([(cx-r,cy+2),(cx-r*0.4,cy-r*0.75),(cx+r*0.45,cy-r*0.45),(cx+r*0.8,cy+r*0.3)],(92,53,34),2.2,smooth_iters=2)
    # ears
    blob(128,142,13,17,LUKA_SKIN,INK,4.2,rot=-0.1); blob(232,141,13,17,LUKA_SKIN,INK,4.2,rot=0.1)
    line([(124,137),(126,147),(132,151)],LUKA_SH,2.2,smooth_iters=2); line([(236,136),(233,146),(228,151)],LUKA_SH,2.2,smooth_iters=2)
    # face
    face=smooth([(137,118),(153,103),(178,96),(203,100),(224,112),(234,133),(236,157),(226,178),(208,193),(184,200),(161,195),(142,181),(129,160),(126,137)],True,3)
    shape(face,LUKA_SKIN,INK,5.2,True)
    # shading + blush
    shape([(212,116),(228,131),(233,151),(225,169),(215,153),(217,134)],LUKA_SH,outline=None,smooth_iters=2)
    blob(153,164,14,9,BLUSH,outline=None,rot=-0.1); blob(211,163,14,9,(235,124,92),outline=None,rot=0.1)
    # stubble dots along jaw
    rngd=np.random.default_rng(77)
    for (bx,by) in [(150,180),(157,188),(166,192),(176,196),(186,196),(196,193),(205,189),(213,182),(143,171),(218,173)]:
        blob(bx,by,1.5,1.5,(95,70,52),outline=None)
    # hairline / loose curls over forehead
    shape([(137,120),(141,105),(155,98),(169,103),(176,99),(160,94),(145,97),(131,109),(127,129),(132,136)],LUKA_HAIR,outline=None,smooth_iters=2)
    line([(134,116),(132,129)],(92,53,34),2.2,smooth_iters=2)
    # eyebrows
    if mood=="angry":
        line([(148,135),(160,137),(169,144)],LUKA_HAIR,4.4,smooth_iters=2,taper=True)
        line([(212,133),(200,137),(191,143)],LUKA_HAIR,4.4,smooth_iters=2,taper=True)
    elif mood=="happy":
        line([(148,137),(160,128),(171,131)],LUKA_HAIR,4.0,smooth_iters=2,taper=True)
        line([(212,136),(200,128),(190,131)],LUKA_HAIR,4.0,smooth_iters=2,taper=True)
    else:
        line([(148,135),(159,129),(170,133)],LUKA_HAIR,4.0,smooth_iters=2,taper=True)
        line([(212,135),(201,129),(191,133)],LUKA_HAIR,4.0,smooth_iters=2,taper=True)
    # glasses
    for cx in (156,205):
        shape(ellipse_pts(cx,151,16,15),(246,225,192),(54,42,26),3.8,True)
    line([(172,150),(189,149)],(54,42,26),3.0,smooth_iters=2)
    line([(137,146),(140,150)],(54,42,26),2.6,smooth_iters=2); line([(221,146),(218,150)],(54,42,26),2.6,smooth_iters=2)
    # eyes
    if mood=="happy":
        line([(151,152),(157,146),(164,152)],INK,3.4,smooth_iters=2,taper=True)
        line([(197,152),(204,146),(211,152)],INK,3.4,smooth_iters=2,taper=True)
    elif mood=="angry":
        line([(150,147),(164,153)],INK,3.4,smooth_iters=1,taper=True); line([(212,147),(198,153)],INK,3.4,smooth_iters=1,taper=True)
        blob(158,150,3.4,3.6,INK,outline=None); blob(204,150,3.4,3.6,INK,outline=None)
    else:
        blob(158,151,3.8,4.2,INK,outline=None); blob(204,150,3.8,4.2,INK,outline=None)
        blob(159,149,1.2,1.3,CREAM_L,outline=None); blob(205,148,1.2,1.3,CREAM_L,outline=None)
    # long funny nose
    shape(smooth([(176,135),(181,128),(187,132),(193,146),(199,155),(194,162),(181,165),(173,158),(172,148)],True,2),(219,114,69),INK,4.2,True)
    line([(171,153),(176,161)],(150,70,44),2.2,smooth_iters=2)
    blob(182,143,5,4,(247,181,128),outline=None,rot=-0.2)
    # mouth
    if mood=="happy":
        shape([(162,174),(180,176),(200,171),(198,188),(184,195),(169,191),(162,183)],(91,32,27),INK,3.3,True,smooth_iters=2)
        line([(169,180),(178,182),(191,180)],CREAM_L,2.6,smooth_iters=2)
        shape([(173,190),(182,193),(192,189),(188,195),(180,197),(175,194)],(200,84,74),outline=None,smooth_iters=2)
    elif mood=="angry":
        line([(163,185),(177,178),(193,182),(200,188)],INK,3.8,smooth_iters=2)
    else:
        line([(164,180),(175,187),(190,187),(201,178)],INK,3.2,smooth_iters=2)
    line([(203,182),(208,187)],LUKA_SH,1.9,smooth_iters=1)
    # little ear-level hair tufts
    for (x,y) in [(131,118),(233,118)]:
        line([(x-4,y+3),(x+2,y-4),(x+7,y+1),(x+1,y+7)],LUKA_HAIR,2.4,smooth_iters=2)
def draw_luka(mood="neutral"):
    img=layer_from(luka_body)
    img.alpha_composite(layer_from(lambda: luka_head(mood)))
    img=texture_finish(img,seed=401+(hash(mood)%97),wash=0.05,grain=0.055)
    return img
# ---------------- Nino ----------------
NINO_SKIN=(247,181,128); NINO_SH=(211,126,80); NINO_HAIR=(42,22,17); NINO_HAIR_L=(92,50,32)
NINO_GREEN=(48,103,91); NINO_GREEN_D=(28,66,58); NINO_GREEN_L=(77,137,119)
def nino_body():
    blob(180,433,86,14,(38,20,13,95),outline=None)
    # legs and shoes
    limb([(161,371),(158,409)],15,NINO_SKIN,4.2,smooth_iters=2)
    limb([(199,371),(202,409)],15,NINO_SKIN,4.2,smooth_iters=2)
    shape([(139,406),(169,405),(177,420),(178,431),(144,435),(132,432),(127,424)],(108,47,37),INK,4.8,True,smooth_iters=2)
    shape([(191,405),(221,406),(234,422),(233,433),(188,435),(184,422)],(108,47,37),INK,4.8,True,smooth_iters=2)
    line([(138,426),(169,424)],(55,24,22),3.0); line([(188,426),(220,425)],(55,24,22),3.0)
    shape([(160,422),(170,422),(172,440),(159,440)],(74,31,26),INK,3.0,True,smooth_iters=1)
    shape([(190,422),(200,422),(203,440),(190,440)],(74,31,26),INK,3.0,True,smooth_iters=1)
    # skirt
    shape([(150,281),(211,281),(228,318),(244,363),(240,383),(213,389),(180,383),(147,390),(128,384),(118,366),(137,322)],NINO_GREEN_D,INK,5.4,True,smooth_iters=3)
    shape([(155,282),(208,282),(222,320),(236,364),(232,380),(211,384),(180,378),(149,385),(134,380),(126,364),(143,322)],NINO_GREEN,outline=None,smooth_iters=3)
    shape([(199,295),(220,320),(236,362),(230,378),(212,381),(203,345)],NINO_GREEN_D,outline=None,smooth_iters=2)
    line([(162,300),(141,356),(133,380)],NINO_GREEN_L,2.8,smooth_iters=2)
    line([(185,298),(183,348),(181,379)],NINO_GREEN_L,2.3,smooth_iters=2)
    line([(214,360),(225,374)],NINO_GREEN_L,2.2,smooth_iters=1)
    # hem gold trim
    line([(129,381),(147,387),(181,380),(213,386),(239,379)],(207,155,62),2.6,smooth_iters=2)
    # bodice
    shape([(143,204),(217,204),(226,245),(214,282),(147,282),(135,246)],NINO_GREEN,INK,5.4,True,smooth_iters=3)
    shape([(200,208),(217,208),(224,246),(213,277),(198,252)],NINO_GREEN_D,outline=None,smooth_iters=2)
    shape([(145,244),(155,236),(163,253),(151,266),(141,255)],NINO_GREEN_L,outline=None,smooth_iters=2)
    # neckline chest skin + gold necklace
    shape([(158,199),(180,219),(201,198),(211,210),(191,228),(180,232),(169,228),(149,210)],NINO_SKIN,INK,3.8,True,smooth_iters=2)
    for i in range(9):
        a=0.15+0.7*i/8
        bx=156+48*a; by=207+20*math.sin(math.pi*a)
        blob(bx,by,3.3,3.3,(247,226,196),INK,1.7)
    blob(180,229,5.5,5.5,GOLD,INK,2.2); blob(180,229,2.2,2.2,CREAM_L,outline=None)
    # belt
    shape([(139,265),(222,265),(224,286),(138,286)],(207,155,62),INK,3.8,True,smooth_iters=2)
    shape([(168,267),(192,267),(194,286),(167,286)],GOLD_L,INK,2.8,True,smooth_iters=1)
    blob(181,276,5.2,5.2,NINO_GREEN,INK,2.2); blob(181,276,2.2,2.2,GOLD_L,outline=None)
    # puff sleeves
    blob(134,227,19,22,NINO_GREEN,INK,5.0,rot=-0.2); blob(226,227,19,22,NINO_GREEN,INK,5.0,rot=0.2)
    line([(121,217),(131,213),(142,222)],NINO_GREEN_L,2.4,smooth_iters=2); line([(238,217),(228,213),(218,222)],NINO_GREEN_L,2.4,smooth_iters=2)
    # left arm hand on hip
    limb([(133,244),(112,278),(143,296)],18,NINO_SKIN,4.4,smooth_iters=3)
    blob(148,297,11,13,NINO_SKIN,INK,4.0,rot=-0.2)
    line([(114,276),(122,283)],(224,163,83),4.2,smooth_iters=1,raw=True)
    # right arm and wine glass
    limb([(227,244),(250,280),(246,300)],18,NINO_SKIN,4.4,smooth_iters=3)
    # glass: bowl, wine, stem, foot
    bowl=smooth([(270,249),(284,252),(288,266),(282,281),(268,287),(255,281),(248,267),(252,253)],True,2)
    shape(bowl,(248,232,202),INK,3.6,True)
    # wine in lower bowl (opaque flat red)
    wine=smooth([(253,266),(266,271),(281,266),(279,277),(267,284),(257,278)],True,2)
    shape(wine,(125,35,37),outline=None)
    line([(273,252),(281,255),(285,263)],(255,243,221),2.2,smooth_iters=2)
    line([(270,248),(263,249),(253,254)],INK,3.2,smooth_iters=1)
    line([(268,287),(263,301)],INK,3.4,smooth_iters=1); line([(255,304),(269,302)],INK,3.6,smooth_iters=1)
    # hand gripping stem
    blob(247,299,11,12,NINO_SKIN,INK,4.0,rot=0.4)
    line([(241,297),(247,303)],(224,163,83),3.8,smooth_iters=1,raw=True)
    line([(245,291),(250,297)],NINO_SH,2.0,smooth_iters=1)
def nino_head(mood="neutral"):
    # neck & back hair
    shape([(166,181),(198,181),(196,207),(181,215),(165,207)],NINO_SH,INK,4.0,True,smooth_iters=2)
    # big bun and back hair
    blob(181,42,35,33,NINO_HAIR,INK,5.2)
    shape([(135,91),(139,68),(159,51),(187,47),(214,55),(230,75),(234,94),(223,86),(201,77),(180,79),(158,86),(143,99)],NINO_HAIR,INK,4.6,True,smooth_iters=2)
    line([(158,40),(170,28),(190,29),(204,43)],NINO_HAIR_L,2.6,smooth_iters=2)
    line([(194,58),(211,48),(222,60)],NINO_HAIR_L,2.4,smooth_iters=2)
    # bun gold hairpin/flower
    for i in range(5):
        a=-math.pi/2+i*2*math.pi/5
        blob(198+math.cos(a)*6.5,58+math.sin(a)*6.5,4.4,4.0,GOLD,INK,1.8)
    blob(198,58,3.6,3.6,(174,45,38),outline=None)
    # ears + earrings
    blob(131,143,12,17,NINO_SKIN,INK,4.2,rot=-0.1); blob(229,142,12,17,NINO_SKIN,INK,4.2,rot=0.1)
    draw_arc_hoop(131,158,9,12); draw_arc_hoop(229,157,9,12)
    # face
    face=smooth([(139,117),(155,101),(180,94),(206,99),(224,112),(234,135),(232,158),(221,178),(202,192),(180,198),(158,192),(140,180),(128,159),(128,137)],True,3)
    shape(face,NINO_SKIN,INK,5.2,True)
    shape([(210,114),(226,129),(231,150),(222,169),(213,153),(217,133)],NINO_SH,outline=None,smooth_iters=2)
    shape([(133,129),(149,122),(157,138),(143,151),(130,144)],NINO_SH,outline=None,smooth_iters=2)
    blob(152,158,15,9,BLUSH,outline=None,rot=-0.2); blob(209,157,15,9,(230,115,87),outline=None,rot=0.2)
    # hairline sweep and side locks
    shape([(131,121),(136,101),(151,86),(176,80),(200,83),(219,94),(232,113),(223,102),(205,93),(181,91),(158,96),(142,109),(136,129)],NINO_HAIR,INK,3.6,True,smooth_iters=2)
    line([(136,124),(144,135),(143,148)],NINO_HAIR,6.0,smooth_iters=2)
    line([(226,122),(219,134),(220,147)],NINO_HAIR,6.0,smooth_iters=2)
    line([(146,95),(157,83),(175,78)],NINO_HAIR_L,2.3,smooth_iters=2)
    line([(207,87),(219,98)],NINO_HAIR_L,2.2,smooth_iters=2)
    # brows
    if mood=="angry":
        line([(145,127),(156,131),(169,139)],NINO_HAIR,3.8,smooth_iters=2,taper=True)
        line([(215,126),(203,130),(190,138)],NINO_HAIR,3.8,smooth_iters=2,taper=True)
    elif mood=="happy":
        line([(145,130),(156,122),(169,126)],NINO_HAIR,3.6,smooth_iters=2,taper=True)
        line([(215,129),(203,122),(190,126)],NINO_HAIR,3.6,smooth_iters=2,taper=True)
    else:
        line([(145,132),(157,123),(170,129)],NINO_HAIR,3.6,smooth_iters=2,taper=True)
        line([(215,131),(203,123),(190,129)],NINO_HAIR,3.6,smooth_iters=2,taper=True)
    # eyes with lashes (small, lively, no doll-like sclera)
    if mood=="happy":
        line([(148,150),(156,143),(165,149)],INK,3.6,smooth_iters=2,taper=True)
        line([(196,149),(205,142),(214,149)],INK,3.6,smooth_iters=2,taper=True)
        line([(145,149),(140,146)],INK,2.2,taper=True); line([(218,148),(223,145)],INK,2.2,taper=True)
    elif mood=="angry":
        line([(147,144),(161,146),(169,152)],INK,3.6,smooth_iters=2,taper=True)
        line([(214,143),(200,146),(192,152)],INK,3.6,smooth_iters=2,taper=True)
        blob(158,149,3.2,3.6,INK,outline=None); blob(205,149,3.2,3.6,INK,outline=None)
        line([(146,138),(167,145)],NINO_HAIR,3.0,smooth_iters=2); line([(215,138),(195,145)],NINO_HAIR,3.0,smooth_iters=2)
        line([(146,151),(140,154)],INK,2.0,taper=True); line([(216,148),(222,150)],INK,2.0,taper=True)
    else:
        # small almond eyes: mostly dark lash line + glossy dot
        shape([(147,146),(157,141),(168,145),(165,150),(155,152),(148,150)],INK,INK,2.2,True,smooth_iters=2)
        shape([(196,146),(207,141),(216,146),(214,151),(204,153),(195,151)],INK,INK,2.2,True,smooth_iters=2)
        # tiny warm glint
        blob(158,146,1.5,1.6,CREAM_L,outline=None); blob(205,146,1.5,1.6,CREAM_L,outline=None)
        line([(147,146),(143,141)],INK,2.2,taper=True); line([(216,146),(220,141)],INK,2.2,taper=True)
        line([(150,153),(160,155)],NINO_SH,1.8,smooth_iters=1); line([(202,154),(213,152)],NINO_SH,1.8,smooth_iters=1)
    # sculpted long nose
    shape(smooth([(173,134),(179,126),(187,129),(193,143),(197,153),(191,161),(180,164),(171,157),(170,147)],True,2),(217,113,69),INK,4.0,True)
    line([(170,153),(175,160),(181,163)],(149,65,41),2.2,smooth_iters=2)
    blob(183,140,5.5,4,(249,190,137),outline=None,rot=-0.2)
    # lips
    lip=(172,46,42)
    if mood=="happy":
        shape([(160,175),(180,179),(201,172),(198,187),(184,195),(169,190),(159,182)],(103,33,29),INK,3.2,True,smooth_iters=2)
        shape([(169,182),(180,180),(191,182),(187,178),(176,177)],(248,231,205),outline=None,smooth_iters=1)
        shape([(171,189),(181,193),(192,188),(188,195),(180,197),(173,194)],(202,88,77),outline=None,smooth_iters=2)
    elif mood=="angry":
        shape([(161,182),(178,177),(182,182),(195,177),(201,184),(188,185),(182,188),(176,185),(163,188)],lip,INK,2.8,True,smooth_iters=2)
        line([(179,189),(183,193)],NINO_SH,1.9,smooth_iters=1)
    else:
        shape([(162,178),(178,182),(181,184),(196,178),(198,184),(188,190),(179,192),(171,190),(163,185)],lip,INK,2.8,True,smooth_iters=2)
        line([(171,181),(180,183),(190,180)],(255,222,196),2.2,smooth_iters=2)
    # beauty mark
    blob(213,166,1.9,1.9,(61,27,22),outline=None)
def draw_arc_hoop(cx,cy,rx,ry):
    # gold hoop earring drawn as two arcs/ellipse ring
    pts=ellipse_pts(cx,cy,rx,ry,28)
    shape(pts,None,GOLD,4.6,True)
# Nino head needs draw_arc_hoop defined before use at runtime; function resolution is fine in Python.
def draw_nino(mood="neutral"):
    img=layer_from(nino_body)
    img.alpha_composite(layer_from(lambda: nino_head(mood)))
    img=texture_finish(img,seed=501+(hash(mood)%97),wash=0.05,grain=0.055)
    return img
# ---------------- Badri ----------------
BADRI_SKIN=(243,159,104); BADRI_SH=(207,111,69); BADRI_VEST=(60,94,108); BADRI_VEST_D=(39,66,80); BADRI_VEST_L=(103,139,150)
BADRI_HAIR=(60,38,27); BADRI_TROUSER=(61,51,47)
def badri_body():
    blob(180,434,108,16,(38,20,13,95),outline=None)
    # short legs, boots
    limb([(159,386),(157,407)],27,BADRI_TROUSER,5.0,smooth_iters=2)
    limb([(201,386),(203,407)],27,BADRI_TROUSER,5.0,smooth_iters=2)
    shape([(130,402),(170,402),(179,420),(181,433),(123,434),(124,422)],BOOT,INK,5.6,True,smooth_iters=2)
    shape([(190,402),(230,402),(238,421),(240,434),(183,433),(185,421)],BOOT,INK,5.6,True,smooth_iters=2)
    line([(127,426),(177,426)],INK2,3.0); line([(188,426),(236,426)],INK2,3.0)
    line([(136,411),(155,413)],BOOT_L,2.4); line([(199,412),(220,414)],BOOT_L,2.8)
    # big belly shirt
    belly=smooth([(125,200),(148,188),(210,188),(235,200),(258,246),(279,305),(270,360),(239,391),(180,401),(121,391),(90,360),(81,305),(103,246)],True,3)
    shape(belly,CREAM,INK,5.8,True)
    shape([(223,198),(248,225),(268,284),(267,345),(244,379),(218,360),(230,315),(225,260)],(226,199,163),outline=None,smooth_iters=3)
    # shirt folds and buttons
    line([(120,333),(143,350),(160,352)],(214,184,146),2.8,smooth_iters=2)
    line([(182,338),(183,378),(176,393)],(214,184,146),2.4,smooth_iters=2)
    line([(234,336),(219,356)],(214,184,146),2.4,smooth_iters=2)
    for yy in (341,361,381):
        blob(183,yy,3.0,3.0,(196,152,94),INK,1.7)
    # vest panels
    shape([(121,202),(160,213),(156,258),(151,306),(160,338),(132,332),(102,304),(108,250)],BADRI_VEST,INK,5.2,True,smooth_iters=3)
    shape([(239,202),(200,213),(204,258),(209,306),(200,338),(228,332),(258,304),(252,250)],BADRI_VEST,INK,5.2,True,smooth_iters=3)
    shape([(126,207),(151,215),(148,250),(142,270),(124,252),(118,229)],BADRI_VEST_L,outline=None,smooth_iters=2)
    shape([(234,207),(208,215),(211,250),(217,270),(236,252),(242,229)],BADRI_VEST_D,outline=None,smooth_iters=2)
    # vest buttons + watch chain
    for yy in (288,313):
        blob(145,yy,4.2,4.2,GOLD,INK,2.0); blob(216,yy,4.2,4.2,GOLD,INK,2.0)
    # pocket watch chain across belly
    line([(148,300),(170,318),(196,320),(214,305)],GOLD,3.0,smooth_iters=2)
    blob(214,305,5.0,6.0,GOLD,INK,2.0); blob(214,305,2.2,2.4,GOLD_L,outline=None)
    # collar (shirt wings)
    shape([(158,195),(180,214),(201,194),(211,206),(184,224),(154,206)],WHITE,INK,3.8,True,smooth_iters=2)
    # shirt sleeves + forearms, hands on belly
    limb([(125,223),(93,283),(115,305)],31,CREAM,5.2,smooth_iters=3)
    limb([(236,223),(268,283),(246,305)],31,CREAM,5.2,smooth_iters=3)
    line([(93,281),(118,295)],(215,184,146),5.0,smooth_iters=1,raw=True)
    line([(268,281),(243,295)],(215,184,146),5.0,smooth_iters=1,raw=True)
    limb([(115,305),(150,302)],20,BADRI_SKIN,4.4,smooth_iters=2)
    limb([(246,305),(211,302)],20,BADRI_SKIN,4.4,smooth_iters=2)
    # hands resting on belly
    shape([(140,290),(160,289),(173,299),(172,314),(158,322),(141,317),(132,306)],BADRI_SKIN,INK,4.3,True,smooth_iters=2)
    shape([(220,290),(201,289),(187,299),(187,314),(201,322),(218,317),(228,306)],BADRI_SKIN,INK,4.3,True,smooth_iters=2)
    line([(155,299),(159,311)],BADRI_SH,2.1,smooth_iters=1); line([(148,304),(152,315)],BADRI_SH,2.0,smooth_iters=1)
    line([(206,299),(202,311)],BADRI_SH,2.1,smooth_iters=1); line([(213,304),(209,315)],BADRI_SH,2.0,smooth_iters=1)
    # shine on sleeve
    line([(108,238),(101,259)],(255,241,216),2.4,smooth_iters=2)
def badri_head(mood="neutral"):
    # neck and double chin
    shape([(163,184),(197,184),(200,212),(181,222),(160,212)],BADRI_SH,INK,4.2,True,smooth_iters=2)
    blob(180,199,44,21,BADRI_SKIN,INK,4.6)
    line([(158,205),(178,212),(203,205)],BADRI_SH,2.4,smooth_iters=2)
    # side hair / fringe on bald head
    for (cx,cy,rx,ry,rot) in [(121,127,14,25,-0.12),(239,126,14,25,0.12),(128,102,10,13,-0.3),(232,101,10,13,0.3)]:
        blob(cx,cy,rx,ry,BADRI_HAIR,INK,3.4,rot=rot)
    line([(120,105),(126,116),(122,129)],(102,67,46),2.2,smooth_iters=2); line([(240,104),(234,116),(238,128)],(102,67,46),2.2,smooth_iters=2)
    # ears
    blob(130,142,14,18,BADRI_SKIN,INK,4.4,rot=-0.1); blob(230,141,14,18,BADRI_SKIN,INK,4.4,rot=0.1)
    line([(125,136),(127,147),(134,152)],BADRI_SH,2.2,smooth_iters=2); line([(236,135),(233,146),(227,151)],BADRI_SH,2.2,smooth_iters=2)
    # broad face
    face=smooth([(132,116),(147,99),(170,91),(196,92),(219,101),(234,118),(240,143),(234,167),(220,184),(199,197),(180,201),(158,197),(139,184),(126,166),(121,142)],True,3)
    shape(face,BADRI_SKIN,INK,5.4,True)
    shape([(211,111),(231,127),(237,149),(228,170),(215,155),(218,136)],BADRI_SH,outline=None,smooth_iters=2)
    shape([(127,137),(140,127),(153,138),(146,159),(130,155)],BADRI_SH,outline=None,smooth_iters=2)
    blob(151,160,19,12,BLUSH,outline=None,rot=-0.1); blob(211,159,18,12,BLUSH,outline=None,rot=0.1)
    # forehead wrinkles
    line([(158,121),(174,118),(194,121)],BADRI_SH,2.1,smooth_iters=2)
    line([(164,129),(179,127),(193,129)],BADRI_SH,1.8,smooth_iters=2)
    # eyebrows
    if mood=="angry":
        line([(144,130),(157,130),(171,139)],BADRI_HAIR,5.4,smooth_iters=2,taper=True)
        line([(216,129),(202,130),(190,139)],BADRI_HAIR,5.4,smooth_iters=2,taper=True)
    elif mood=="happy":
        line([(145,136),(157,125),(171,129)],BADRI_HAIR,4.8,smooth_iters=2,taper=True)
        line([(216,135),(203,125),(190,129)],BADRI_HAIR,4.8,smooth_iters=2,taper=True)
    else:
        line([(145,133),(157,126),(170,131)],BADRI_HAIR,4.6,smooth_iters=2,taper=True)
        line([(216,133),(203,126),(190,131)],BADRI_HAIR,4.6,smooth_iters=2,taper=True)
    # eyes
    if mood=="happy":
        line([(147,151),(156,143),(166,150)],INK,4.0,smooth_iters=2,taper=True)
        line([(195,150),(205,143),(214,150)],INK,4.0,smooth_iters=2,taper=True)
        line([(145,155),(139,151)],INK,2.2,taper=True); line([(217,154),(223,150)],INK,2.2,taper=True)
    elif mood=="angry":
        shape([(147,145),(162,146),(168,152),(158,155),(147,153)],WHITE,INK,2.5,True,smooth_iters=2)
        shape([(197,145),(212,145),(215,152),(206,155),(196,152)],WHITE,INK,2.5,True,smooth_iters=2)
        blob(156,150,3.2,3.4,INK,outline=None); blob(206,150,3.2,3.4,INK,outline=None)
        line([(146,140),(168,147)],INK,3.1); line([(215,140),(195,147)],INK,3.1)
    else:
        shape([(150,143),(162,140),(168,146),(161,152),(150,151)],WHITE,INK,2.4,True,smooth_iters=2)
        shape([(198,143),(211,140),(215,146),(207,152),(197,151)],WHITE,INK,2.4,True,smooth_iters=2)
        blob(158,146,3.6,3.8,INK,outline=None); blob(206,146,3.6,3.8,INK,outline=None)
        blob(160,144,1.2,1.2,CREAM_L,outline=None); blob(208,144,1.2,1.2,CREAM_L,outline=None)
        line([(148,154),(163,158)],BADRI_SH,2.0,smooth_iters=2); line([(199,158),(214,154)],BADRI_SH,2.0,smooth_iters=2)
    # big potato nose
    shape(smooth([(171,131),(179,122),(190,123),(201,133),(205,149),(197,163),(184,169),(171,163),(162,150),(163,138)],True,2),(216,108,58),INK,4.8,True)
    blob(182,139,9,7,(245,166,107),outline=None,rot=-0.2)
    line([(166,149),(171,158),(179,164)],(148,65,39),2.6,smooth_iters=2)
    # moustache: two bushy wings
    if mood=="angry":
        line([(175,172),(161,176),(147,174),(134,166)],(41,25,18),9.2,smooth_iters=2,taper=True)
        line([(185,172),(199,176),(213,174),(227,166)],(41,25,18),9.2,smooth_iters=2,taper=True)
        line([(135,166),(129,159)],(41,25,18),4.6,taper=True); line([(226,166),(232,159)],(41,25,18),4.6,taper=True)
    else:
        line([(175,172),(161,178),(147,177),(134,169),(127,159)],(41,25,18),9.6,smooth_iters=2,taper=True)
        line([(185,172),(199,178),(213,177),(227,169),(233,159)],(41,25,18),9.6,smooth_iters=2,taper=True)
    # mouth
    if mood=="happy":
        shape([(161,182),(180,185),(200,181),(197,197),(183,205),(168,201),(160,191)],(87,28,24),INK,3.8,True,smooth_iters=2)
        line([(169,187),(180,188),(192,186)],CREAM_L,3.0,smooth_iters=2)
        shape([(173,198),(181,201),(192,197),(188,204),(180,206),(174,203)],(202,91,79),outline=None,smooth_iters=2)
        line([(154,168),(150,174)],BADRI_SH,2.0); line([(207,168),(211,174)],BADRI_SH,2.0)
    elif mood=="angry":
        shape([(160,189),(178,183),(185,188),(196,183),(201,190),(187,190),(182,194),(175,190),(163,193)],(126,47,38),INK,3.0,True,smooth_iters=2)
        line([(177,198),(186,201)],BADRI_SH,2.2,smooth_iters=1)
    else:
        line([(159,185),(173,192),(187,193),(201,185)],INK,3.8,smooth_iters=2)
        line([(177,199),(187,198)],BADRI_SH,2.2,smooth_iters=1)
    line([(139,169),(134,174)],BADRI_SH,2.0,smooth_iters=1); line([(222,168),(228,173)],BADRI_SH,2.0,smooth_iters=1)
def draw_badri(mood="neutral"):
    img=layer_from(badri_body)
    img.alpha_composite(layer_from(lambda: badri_head(mood)))
    img=texture_finish(img,seed=601+(hash(mood)%97),wash=0.05,grain=0.055)
    return img
# ---------------- Manana ----------------
MANANA_SKIN=(246,175,121); MANANA_SH=(208,117,75); MANANA_HAIR=(41,23,19); MANANA_HAIR_L=(86,49,33)
MANANA_DRESS=(112,31,38); MANANA_DRESS_D=(70,18,25); MANANA_DRESS_L=(155,54,52)
MANANA_HAT=(112,31,40); MANANA_HAT_L=(153,60,54); MANANA_FEATHER=(88,41,71); MANANA_FEATHER_L=(143,86,115)
MANANA_GLOVE=(238,217,189)
def manana_body():
    blob(180,435,90,14,(38,20,13,95),outline=None)
    # shoes peeking under hem
    shape([(139,414),(169,414),(175,428),(175,435),(131,436),(133,425)],(70,35,28),INK,4.8,True,smooth_iters=2)
    shape([(190,414),(220,414),(231,426),(231,436),(186,436),(187,427)],(70,35,28),INK,4.8,True,smooth_iters=2)
    # floor-length gown
    shape([(151,278),(211,278),(232,316),(252,360),(267,398),(262,421),(238,430),(206,421),(181,430),(154,424),(124,432),(100,418),(105,394),(130,352),(143,316)],MANANA_DRESS_D,INK,5.6,True,smooth_iters=3)
    shape([(155,280),(208,280),(226,318),(245,360),(258,397),(255,416),(236,425),(207,416),(181,425),(155,420),(130,425),(111,415),(113,397),(137,355),(148,318)],MANANA_DRESS,outline=None,smooth_iters=3)
    shape([(205,288),(230,325),(248,365),(256,397),(252,414),(237,421),(222,382),(213,343),(203,312)],MANANA_DRESS_D,outline=None,smooth_iters=2)
    line([(163,300),(143,355),(127,397),(120,419)],MANANA_DRESS_L,2.9,smooth_iters=2)
    line([(187,302),(185,354),(183,396),(181,423)],MANANA_DRESS_L,2.4,smooth_iters=2)
    line([(221,369),(241,398),(248,415)],MANANA_DRESS_L,2.3,smooth_iters=2)
    line([(147,345),(163,368)],INK,2.3,smooth_iters=1)
    # gold hem trim
    line([(107,416),(127,428),(154,420),(181,426),(207,417),(237,426),(258,416)],GOLD,3.2,smooth_iters=2)
    # bodice
    shape([(144,203),(180,191),(216,203),(224,246),(208,282),(152,282),(136,246)],MANANA_DRESS,INK,5.4,True,smooth_iters=3)
    shape([(199,207),(216,207),(222,246),(208,278),(198,248)],MANANA_DRESS_D,outline=None,smooth_iters=2)
    line([(150,217),(147,256)],MANANA_DRESS_L,2.6,smooth_iters=2)
    # gold buttons
    for yy in (232,249,266):
        blob(181,yy,3.6,3.6,GOLD,INK,1.8)
    # lace collar / chest
    shape([(155,194),(180,207),(205,193),(214,205),(195,223),(181,231),(166,223),(146,205)],CREAM,INK,3.7,True,smooth_iters=2)
    # scalloped lace edge
    for i in range(5):
        a=0.2+0.6*i/4
        blob(153+56*a,209+17*math.sin(math.pi*a),5.0,4.2,CREAM,INK,2.2)
    # gold belt
    shape([(142,263),(220,263),(222,286),(139,286)],GOLD,INK,3.8,True,smooth_iters=2)
    shape([(169,265),(192,265),(194,286),(167,286)],GOLD_L,INK,2.8,True,smooth_iters=1)
    blob(180,275,5.2,5.2,MANANA_DRESS_D,INK,2.2); blob(180,275,2.2,2.2,GOLD_L,outline=None)
    # puff sleeves
    blob(134,229,18,21,MANANA_DRESS,INK,5.0,rot=-0.25); blob(226,228,18,21,MANANA_DRESS,INK,5.0,rot=0.25)
    line([(121,220),(131,215),(142,224)],MANANA_DRESS_L,2.4,smooth_iters=2); line([(238,220),(228,215),(217,224)],MANANA_DRESS_L,2.4,smooth_iters=2)
    # left arm: sleeve then long cream glove, hand on hip
    limb([(132,244),(108,279),(136,297)],17,MANANA_DRESS,4.3,smooth_iters=3)
    limb([(111,282),(139,298)],16,MANANA_GLOVE,4.2,smooth_iters=2)
    blob(144,299,10,12,MANANA_GLOVE,INK,4.0,rot=-0.2)
    # right arm: bent up holding fan
    limb([(228,246),(250,268),(246,251)],17,MANANA_DRESS,4.3,smooth_iters=3)
    limb([(250,268),(246,253)],16,MANANA_GLOVE,4.2,smooth_iters=2)
    # fan pivot at right hand
    fan_cx,fan_cy=244.0,249.0
    def fan_pt(r,a): return (fan_cx+r*math.cos(a), fan_cy+r*math.sin(a))
    angles=np.linspace(-2.35,-0.35,9)
    # fan base sector
    pts=[(fan_cx,fan_cy)]+[fan_pt(44,a) for a in angles]
    shape(pts,MANANA_DRESS_D,INK,4.2,True)
    # pleats alternating colours
    fan_cols=[CREAM,GOLD,MANANA_DRESS,CREAM,GOLD,MANANA_DRESS,CREAM,GOLD]
    for i in range(8):
        a0,a1=angles[i],angles[i+1]
        wedge=[(fan_cx,fan_cy),fan_pt(40,a0),fan_pt(40,a1)]
        shape(wedge,fan_cols[i],outline=None)
        line([fan_pt(40,a0),fan_pt(40,a1)],INK,3.6,raw=True)
    line([(fan_cx,fan_cy)]+[fan_pt(44,a) for a in angles]+[(fan_cx,fan_cy)],INK,4.4,smooth_iters=0,raw=True)
    # fan lace edge and gold hub
    for a in angles[1:-1]:
        ex,ey=fan_pt(40,(a+angles[list(angles).index(a)+1])/2) if False else fan_pt(38,(a+0.26))
    blob(fan_cx,fan_cy,6.0,6.0,GOLD_L,INK,2.4)
    # right hand on top of the fan handle
    blob(246,250,10,12,MANANA_GLOVE,INK,4.0,rot=0.4)
    line([(240,252),(248,257)],(199,160,122),2.1,smooth_iters=1)
def manana_head(mood="neutral"):
    # neck
    shape([(165,181),(197,181),(196,207),(180,216),(163,207)],MANANA_SH,INK,4.0,True,smooth_iters=2)
    # hair at the back/nape
    blob(185,54,31,28,MANANA_HAIR,INK,4.8)
    shape([(137,107),(143,83),(160,66),(184,62),(209,68),(228,85),(234,108),(224,99),(204,91),(181,92),(158,97),(143,107)],MANANA_HAIR,INK,4.4,True,smooth_iters=2)
    line([(155,55),(168,41),(188,40),(202,53)],MANANA_HAIR_L,2.4,smooth_iters=2)
    line([(198,62),(211,50),(224,58)],MANANA_HAIR_L,2.2,smooth_iters=2)
    # ears and earrings
    blob(130,145,12,17,MANANA_SKIN,INK,4.2,rot=-0.1); blob(230,144,12,17,MANANA_SKIN,INK,4.2,rot=0.1)
    draw_arc_hoop(130,161,9,12); draw_arc_hoop(230,160,9,12)
    # face (mature, high cheekbones)
    face=smooth([(137,120),(152,103),(177,95),(203,99),(223,111),(234,134),(233,158),(222,178),(203,193),(180,199),(158,193),(141,181),(128,160),(127,138)],True,3)
    shape(face,MANANA_SKIN,INK,5.2,True)
    shape([(211,112),(228,128),(233,150),(223,170),(214,155),(217,134)],MANANA_SH,outline=None,smooth_iters=2)
    shape([(132,135),(147,125),(155,139),(143,151),(130,148)],MANANA_SH,outline=None,smooth_iters=2)
    blob(151,160,15,8,(229,104,80),outline=None,rot=-0.2); blob(210,159,15,8,(226,99,78),outline=None,rot=0.2)
    # hairline and side curls
    shape([(129,121),(137,103),(154,90),(178,85),(203,88),(221,99),(231,116),(221,104),(203,97),(180,96),(157,101),(141,113),(135,127)],MANANA_HAIR,INK,3.6,True,smooth_iters=2)
    line([(136,124),(143,135),(141,149)],MANANA_HAIR,6.0,smooth_iters=2)
    line([(227,123),(220,134),(221,148)],MANANA_HAIR,6.0,smooth_iters=2)
    line([(148,98),(160,87),(176,83)],MANANA_HAIR_L,2.2,smooth_iters=2)
    # gold necklace at neckline
    for i in range(9):
        a=0.15+0.7*i/8
        bx=157+47*a; by=208+18*math.sin(math.pi*a)
        blob(bx,by,3.2,3.2,(247,228,198),INK,1.6)
    blob(180,227,5.0,5.0,GOLD,INK,2.0); blob(180,227,2.0,2.0,GOLD_L,outline=None)
    # feather behind hat (on the right)
    feather=smooth([(217,65),(229,43),(248,28),(270,19),(287,14),(291,20),(281,33),(268,45),(249,55),(231,65)],True,2)
    shape(feather,MANANA_FEATHER,INK,4.0,True)
    shape(smooth([(222,61),(236,43),(254,31),(273,23),(286,18),(274,32),(256,43),(238,54)],True,2),MANANA_FEATHER_L,outline=None,smooth_iters=2)
    line([(219,62),(251,43),(286,18)],INK,2.8,smooth_iters=2)
    for (x0,y0) in [(235,47),(246,36),(258,29),(270,23)]:
        line([(x0,y0),(x0+16,y0-4)],MANANA_FEATHER_L,2.0,smooth_iters=1)
    # hat brim and crown
    brim=smooth([(100,108),(113,96),(141,88),(177,86),(212,88),(242,95),(259,107),(254,118),(225,123),(190,127),(156,124),(122,122),(105,116)],True,3)
    shape(brim,MANANA_HAT,INK,5.4,True)
    shape([(109,109),(142,102),(180,101),(217,102),(248,109),(251,114),(226,118),(190,121),(155,119),(120,117)],MANANA_HAT_L,outline=None,smooth_iters=2)
    crown=smooth([(147,100),(150,76),(164,58),(186,52),(207,61),(218,79),(216,99),(219,105),(182,110),(147,105)],True,3)
    shape(crown,MANANA_HAT,INK,5.0,True)
    line([(155,79),(166,63),(185,58)],MANANA_HAT_L,2.6,smooth_iters=2)
    # gold hat band
    line([(147,96),(180,103),(216,97)],GOLD,7.0,smooth_iters=2,raw=True)
    line([(147,96),(180,103),(216,97)],INK,1.8,smooth_iters=2,raw=True)
    blob(195,97,5.5,4.5,GOLD_L,INK,2.0)
    # eyebrows
    if mood=="angry":
        line([(145,130),(158,133),(170,140)],MANANA_HAIR,3.8,smooth_iters=2,taper=True)
        line([(215,129),(202,132),(190,139)],MANANA_HAIR,3.8,smooth_iters=2,taper=True)
    elif mood=="happy":
        line([(145,134),(157,125),(170,129)],MANANA_HAIR,3.6,smooth_iters=2,taper=True)
        line([(215,133),(203,125),(190,129)],MANANA_HAIR,3.6,smooth_iters=2,taper=True)
    else:
        line([(145,135),(157,127),(170,132)],MANANA_HAIR,3.6,smooth_iters=2,taper=True)
        line([(215,134),(203,127),(190,132)],MANANA_HAIR,3.6,smooth_iters=2,taper=True)
    # eyes (glam, small, half-lidded)
    if mood=="happy":
        line([(148,151),(156,144),(165,150)],INK,3.5,smooth_iters=2,taper=True)
        line([(196,150),(205,143),(214,149)],INK,3.5,smooth_iters=2,taper=True)
        line([(145,150),(140,146)],INK,2.2,taper=True); line([(218,148),(223,144)],INK,2.2,taper=True)
    elif mood=="angry":
        line([(147,146),(162,148),(169,154)],INK,3.5,smooth_iters=2,taper=True)
        line([(214,145),(200,148),(192,153)],INK,3.5,smooth_iters=2,taper=True)
        blob(157,151,3.1,3.4,INK,outline=None); blob(205,151,3.1,3.4,INK,outline=None)
        line([(147,141),(167,147)],MANANA_HAIR,2.9,smooth_iters=2); line([(215,140),(196,146)],MANANA_HAIR,2.9,smooth_iters=2)
    else:
        # hooded lash line, iris dot
        shape([(148,146),(159,142),(169,147),(166,152),(155,153),(148,151)],INK,INK,2.0,True,smooth_iters=2)
        shape([(196,146),(206,142),(216,146),(214,151),(204,153),(195,151)],INK,INK,2.0,True,smooth_iters=2)
        blob(158,147,1.5,1.6,CREAM_L,outline=None); blob(205,146,1.5,1.6,CREAM_L,outline=None)
        line([(147,145),(142,140)],INK,2.2,taper=True); line([(216,145),(221,140)],INK,2.2,taper=True)
        line([(150,154),(160,156)],MANANA_SH,1.7,smooth_iters=1); line([(202,155),(213,153)],MANANA_SH,1.7,smooth_iters=1)
    # aquiline nose
    shape(smooth([(174,133),(180,124),(187,127),(191,142),(199,153),(195,162),(181,165),(171,157),(170,147)],True,2),(215,110,66),INK,4.0,True)
    line([(169,152),(175,160),(181,163)],(148,65,41),2.2,smooth_iters=2)
    blob(183,138,5.5,4.0,(248,188,132),outline=None,rot=-0.2)
    # lips
    lip=(152,35,40)
    if mood=="happy":
        shape([(160,174),(180,177),(200,171),(198,186),(185,194),(170,190),(160,182)],(99,30,28),INK,3.2,True,smooth_iters=2)
        shape([(170,177),(181,174),(189,178),(186,174),(176,172)],(248,231,205),outline=None,smooth_iters=1)
        shape([(171,189),(181,193),(192,187),(188,194),(180,197),(173,194)],(197,77,73),outline=None,smooth_iters=2)
    elif mood=="angry":
        shape([(161,183),(178,178),(182,183),(196,179),(201,184),(187,185),(182,188),(176,185),(162,188)],lip,INK,2.8,True,smooth_iters=2)
        line([(179,190),(185,193)],MANANA_SH,1.8,smooth_iters=1)
    else:
        shape([(162,178),(177,181),(181,184),(197,176),(200,183),(188,190),(179,192),(170,189),(163,184)],lip,INK,2.8,True,smooth_iters=2)
        line([(171,181),(181,184),(191,179)],(255,223,197),2.2,smooth_iters=2)
    blob(213,166,1.9,1.9,(55,25,21),outline=None)
    # laugh lines / cheek shadow
    line([(160,161),(155,168)],MANANA_SH,1.8,smooth_iters=1); line([(203,160),(208,168)],MANANA_SH,1.8,smooth_iters=1)
def draw_manana(mood="neutral"):
    img=layer_from(manana_body)
    img.alpha_composite(layer_from(lambda: manana_head(mood)))
    img=texture_finish(img,seed=701+(hash(mood)%97),wash=0.05,grain=0.055)
    return img
if __name__=="__main__":
    out=os.path.join(os.path.dirname(__file__),"out"); os.makedirs(out,exist_ok=True)
    for mood in ["neutral","happy","angry"]:
        for nm,fn in [("gia",draw_gia),("tamara",draw_tamara),("luka",draw_luka),("nino",draw_nino),("badri",draw_badri),("manana",draw_manana)]:
            img=fn(mood).resize((CW,CH),Image.LANCZOS)
            img.save(os.path.join(out,f"{nm}_{mood}.png"))
    print("ok")
