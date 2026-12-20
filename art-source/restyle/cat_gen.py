# -*- coding: utf-8 -*-
"""Procedural Tsitsila the cat (4 poses) in the approved style. Uses primitives from icons_gen."""
import os, sys, math, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
try:
    import icons_gen as ic
except ImportError:
    import icons as ic
from PIL import Image
# set canvas 220x200
ic.S=4; ic.CW=220; ic.CH=200; ic.W=ic.CW*ic.S; ic.H=ic.CH*ic.S
INK=ic.INK; ORANGE=(226,143,82); ORANGE_D=(184,98,55); ORANGE_L=(243,190,132); CREAM=(250,231,200)
STRIPE=(139,72,43); PINK=(223,128,112); PINK_D=(150,63,57); GREEN=(118,131,70); ROSE=(179,63,71)
GOLD=ic.GOLD
def layer(): return Image.new("RGBA",(ic.W,ic.H),(0,0,0,0))
def use(img):
    ic.CUR=img; ic.DRAW=ic.ImageDraw.Draw(img,"RGBA")
def comp(base,layer_img): base.alpha_composite(layer_img); return base
def with_layer(base, fn, rotate=0.0, center=(110,150)):
    lay=layer(); use(lay); fn()
    if rotate:
        lay=lay.rotate(rotate, resample=Image.BICUBIC, center=(center[0]*ic.S, center[1]*ic.S))
    base.alpha_composite(lay); use(base)
def finish(img,seed=1):
    return ic.finish(img,seed)
def shadow(y=190,rx=72,ry=10,cx=110):
    ic.blob(cx,y,rx,ry,(30,15,10,85))
def collar():
    ic.line([(78,112),(110,123),(142,112)],(118,31,35),7.0,iters=2)
    ic.line([(78,112),(110,123),(142,112)],INK,9.0,iters=2)
    ic.line([(79,112),(110,122),(141,112)],(139,37,41),4.6,iters=2)
    ic.blob(110,125,8.0,8.0,GOLD,INK,3.2)
    ic.blob(110,125,3.0,3.0,ic.GOLD_L,outline=None)
    ic.line([(107,128),(113,128)],INK,1.8)
def eyes_neutral(lx=91,rx=131,cy=84):
    # small amber-green eyes with dark pupils, no giant whites
    for x in (lx,rx):
        ic.blob(x,cy,7.0,8.0,GREEN,INK,2.8)
        ic.blob(x,cy+0.5,3.2,6.2,INK,outline=None)
        ic.blob(x-1.8,cy-3.2,1.7,1.7,ic.LIGHT,outline=None)
def eyes_wide(lx=91,rx=131,cy=84):
    for x in (lx,rx):
        ic.blob(x,cy,8.8,10.0,ic.LIGHT,INK,2.8)
        ic.blob(x,cy+1.0,4.2,7.0,GREEN,outline=None)
        ic.blob(x,cy+1.0,2.0,5.0,INK,outline=None)
        ic.blob(x-1.5,cy-3.5,1.7,1.7,ic.LIGHT,outline=None)
def eyes_closed(cy=84,lx=91,rx=131,lashes=True):
    ic.line([(lx-9,cy+1),(lx,cy-6),(lx+9,cy+1)],INK,3.6,iters=2)
    ic.line([(rx-9,cy+1),(rx,cy-6),(rx+9,cy+1)],INK,3.6,iters=2)
    if lashes:
        ic.line([(lx-9,cy+1),(lx-13,cy+4)],INK,2.0)
        ic.line([(rx+9,cy+1),(rx+13,cy+4)],INK,2.0)
def nose_mouth(nose_y=96,mood="neutral"):
    # nose triangle
    ic.shape([(102,nose_y),(118,nose_y),(110,nose_y+8)],PINK,INK,2.6,True,1)
    ic.line([(110,nose_y+8),(110,nose_y+14)],INK,2.4)
    if mood=="happy":
        ic.line([(94,nose_y+15),(101,nose_y+21),(110,nose_y+15),(119,nose_y+21),(126,nose_y+15)],INK,3.0,iters=2)
        ic.shape([(101,nose_y+19),(110,nose_y+24),(119,nose_y+19),(114,nose_y+27),(106,nose_y+27)],(202,88,79),INK,2.2,True,1)
    elif mood=="curious":
        ic.line([(95,nose_y+15),(102,nose_y+21),(110,nose_y+15),(118,nose_y+21),(125,nose_y+15)],INK,2.8,iters=2)
        ic.line([(110,nose_y+16),(110,nose_y+24)],INK,2.0)
    else:
        ic.line([(95,nose_y+15),(102,nose_y+21),(110,nose_y+15),(118,nose_y+21),(125,nose_y+15)],INK,2.8,iters=2)
    # whiskers
    for s in (-1,1):
        bx=110+s*22; by=nose_y+13
        for k,(dy,ex) in enumerate([(-5,42),(2,46),(9,40)]):
            ic.line([(bx,by+dy),(bx+s*ex,by+dy*0.6+ (k-1)*4)],INK,1.8)
def head_base():
    # ears behind head
    for s in (-1,1):
        cx=110+s*35
        ear=smooth_tri([(cx-22,63),(cx+(-6 if s<0 else 6),24),(cx+22,58)]) if False else None
    ic.shape([(62,66),(74,27),(95,54)],ORANGE,INK,5.2,True,2)
    ic.shape([(158,66),(146,27),(125,54)],ORANGE,INK,5.2,True,2)
    ic.shape([(70,58),(77,36),(89,53)],PINK,INK,2.6,True,2)
    ic.shape([(150,58),(143,36),(131,53)],PINK,INK,2.6,True,2)
    # head
    hd=ic.smooth([(58,82),(64,65),(82,55),(110,51),(138,55),(156,65),(162,83),(160,102),(146,118),(110,127),(74,118),(60,102)],True,3)
    ic.shape(hd,ORANGE,INK,5.8,True)
    # cream muzzle/cheeks
    ic.blob(91,106,18,13,CREAM,outline=None); ic.blob(129,106,18,13,CREAM,outline=None)
    ic.blob(110,112,15,10,CREAM,outline=None)
    # forehead stripes
    for (x0,y0,x1,y1) in [(100,54,102,67),(110,51,110,66),(120,54,118,67)]:
        ic.line([(x0,y0),(x1,y1)],STRIPE,2.8,iters=1)
    # side stripes
    for s in (-1,1):
        for (y0,y1,xoff) in [(78,74,62),(87,84,58),(96,94,59)]:
            ic.line([(110+s*xoff,y0),(110+s*(xoff+10),y0-2)],STRIPE,2.6,iters=1)
    # tiny blush
    ic.blob(76,104,9,5,(232,150,124),outline=None); ic.blob(144,104,9,5,(232,150,124),outline=None)
def head_sit(mood="neutral"):
    head_base(); collar()
    if mood=="happy": eyes_closed()
    else: eyes_neutral()
    nose_mouth(96,mood)
    # little extra forehead fur patch
    ic.blob(110,68,7,4,ORANGE_L,outline=None)
def tail_curve(up=False, curled=False):
    if curled:
        pts=[(160,176),(186,164),(192,140),(184,124),(176,138),(186,152),(200,156)]
    elif up:
        pts=[(150,174),(186,170),(196,148),(188,122),(174,112),(176,130),(190,148),(188,164)]
    else:
        pts=[(152,178),(184,174),(198,158),(194,144),(186,152),(190,168),(172,184)]
    ic.line(pts,INK,17.0,iters=2)
    ic.line(pts,ORANGE,11.0,iters=2)
    # tail tip cream and stripes
    ic.line(pts[-3:],CREAM,10.0,iters=2)
    ic.line(pts[-3:],INK,1.8,iters=2)
def paws(x1,y1,x2,y2):
    ic.blob(x1,y1,13,8,ORANGE,INK,3.4); ic.blob(x2,y2,13,8,ORANGE,INK,3.4)
    ic.blob(x1-1,y1+1,8,5,CREAM,outline=None); ic.blob(x2+1,y2+1,8,5,CREAM,outline=None)
    ic.line([(x1-5,y1+3),(x1-4,y1+7)],INK,1.8); ic.line([(x2+4,y2+3),(x2+3,y2+7)],INK,1.8)

def cat_base_sit(mood="neutral", layer_head=None, up_tail=False, raised_paw=False, curled_tail=False, hearts=False, question=False, sleepy=False):
    img=layer(); use(img)
    shadow(190,72,10)
    tail_curve(up=up_tail, curled=curled_tail)
    # body
    body=ic.smooth([(76,120),(90,111),(110,112),(130,111),(145,121),(159,145),(162,169),(147,186),(110,191),(73,186),(58,169),(61,145)],True,3)
    ic.shape(body,ORANGE,INK,5.6,True)
    # belly patch
    ic.shape(ic.smooth([(90,133),(111,126),(131,133),(139,160),(132,183),(110,189),(88,183),(81,160)],True,3),CREAM,outline=None)
    # stripes on sides
    for s in (-1,1):
        for (y0,xoff) in [(148,47),(160,43),(172,45)]:
            ic.line([(110+s*xoff,y0),(110+s*(xoff+11),y0+2)],STRIPE,2.8,iters=1)
    ic.line([(75,150),(70,169)],INK,2.2,iters=2); ic.line([(145,150),(150,169)],INK,2.2,iters=2)
    # legs/paws
    if raised_paw:
        # left paw planted, right paw raised waving
        ic.line([(92,166),(94,181)],INK,18); ic.line([(92,166),(94,181)],ORANGE,13)
        ic.blob(94,184,14,9,CREAM,INK,3.4); ic.line([(88,184),(89,190)],INK,1.8); ic.line([(97,184),(98,190)],INK,1.8)
        ic.line([(137,152),(153,135)],INK,17); ic.line([(137,152),(153,135)],ORANGE,12)
        ic.blob(156,130,12,12,ORANGE,INK,3.4); ic.blob(164,123,8,7,CREAM,INK,3.0)
        ic.line([(158,128),(155,134)],INK,1.8); ic.line([(163,132),(160,137)],INK,1.8)
    else:
        paws(89,185,131,185)
        ic.line([(95,150),(92,180)],INK,20); ic.line([(125,150),(128,180)],INK,20)
        ic.line([(95,152),(92,179)],ORANGE,14); ic.line([(125,152),(128,179)],ORANGE,14)
    # head (on separate layer for tilt if requested)
    if layer_head is None:
        use(img); head_sit(mood)
    else:
        with_layer(img, lambda: (use_layer_head(mood)), rotate=layer_head, center=(110,116))
    # extras
    use(img)
    if hearts:
        for (hx,hy,s) in [(58,62,0.8),(165,68,0.65),(146,36,0.5)]:
            draw_heart(hx,hy,s)
    if question:
        qpts=[(161,47),(165,36),(177,32),(187,39),(186,50),(176,57),(175,58)]
        ic.line(qpts,(112,31,38),6.4,iters=2)
        ic.line(qpts,INK,2.4,iters=2)
        ic.blob(175,70,4.6,4.6,(112,31,38),INK,2.6)
    if sleepy:
        pass
    finish(img, seed=hash(mood)%9999)
    return img.resize((220,200),Image.LANCZOS)
def use_layer_head(mood):
    # draw head onto currently active canvas (already set by with_layer)
    head_base(); collar()
    if mood=="happy": eyes_closed()
    elif mood=="curious": eyes_wide()
    else: eyes_neutral()
    nose_mouth(96, mood)
def draw_heart(x,y,s):
    # heart icon with ink outline
    r=11*s
    pts=[(x-r,y),(x,y-r*0.55),(x+r,y),(x+r*0.8,y+r*0.7),(x,y+r*1.25),(x-r*0.8,y+r*0.7)]
    ic.shape(pts,(195,66,78),INK,2.8*s,True,2)
    ic.blob(x-r*0.25,y+r*0.1,r*0.22,r*0.22,(240,160,150),outline=None)
def cat_curious():
    # head tilted: rotate head layer -10 deg, wide eyes, question mark, tail raised
    return cat_base_sit("curious", layer_head=-11, up_tail=True, question=True)
def cat_sit():
    return cat_base_sit("neutral")
def cat_happy():
    return cat_base_sit("happy", raised_paw=True, hearts=True, up_tail=True)
def cat_sleep():
    img=layer(); use(img); shadow(186,84,9)
    # curled body
    body=ic.smooth([(45,160),(52,134),(73,120),(105,116),(140,120),(164,135),(175,158),(166,178),(136,186),(98,186),(64,180),(48,174)],True,3)
    ic.shape(body,ORANGE,INK,5.6,True)
    # cream belly patch visible at lower-left/front
    ic.blob(88,170,44,13,CREAM,outline=None)
    # stripes along back
    for (x0,y0,x1,y1) in [(100,122,100,137),(116,122,117,136),(132,125,133,139),(147,131,148,145)]:
        ic.line([(x0,y0),(x1,y1)],STRIPE,2.8)
    # tail curled along front
    pts=[(168,166),(182,178),(158,184),(122,187),(96,184),(78,176)]
    ic.line(pts,INK,17,iters=2); ic.line(pts,ORANGE,11,iters=2)
    ic.line(pts[:4],CREAM,10,iters=2); ic.line(pts[:4],INK,1.8,iters=2)
    # head resting on paws at left
    hd=ic.smooth([(25,148),(30,128),(47,118),(69,116),(87,125),(94,143),(89,162),(70,174),(45,172),(29,162)],True,3)
    ic.shape(hd,ORANGE,INK,5.6,True)
    # ears
    ic.shape([(32,132),(30,103),(51,120)],ORANGE,INK,4.8,True,2)
    ic.shape([(80,126),(87,101),(98,124)],ORANGE,INK,4.8,True,2)
    ic.shape([(36,127),(36,112),(46,121)],PINK,INK,2.4,True,2)
    ic.shape([(85,124),(88,110),(94,122)],PINK,INK,2.4,True,2)
    # closed eyes
    ic.line([(42,145),(50,139),(58,145)],INK,3.4,iters=2)
    ic.line([(68,146),(76,140),(84,146)],INK,3.4,iters=2)
    # muzzle + nose
    ic.blob(53,160,15,10,CREAM,outline=None); ic.blob(77,160,15,10,CREAM,outline=None)
    ic.shape([(59,154),(71,154),(65,161)],PINK,INK,2.4,True,1)
    ic.line([(65,161),(65,166)],INK,2.0); ic.line([(55,164),(60,169),(65,164),(70,169),(76,164)],INK,2.4,iters=2)
    # whiskers
    for s in (-1,1):
        bx=65+s*15; by=160
        for dy in (-3,3,9):
            ic.line([(bx,by+dy),(bx+s*22,by+dy*0.7)],INK,1.7)
    # paws tucked under head
    ic.blob(40,171,15,9,ORANGE,INK,3.2); ic.blob(77,173,15,9,ORANGE,INK,3.2)
    ic.blob(40,173,9,5,CREAM,outline=None); ic.blob(77,175,9,5,CREAM,outline=None)
    ic.line([(36,172),(34,177)],INK,1.8); ic.line([(82,173),(84,178)],INK,1.8)
    # forehead stripes
    for (x,y) in [(46,126),(55,122),(64,123)]:
        ic.line([(x,y),(x+2,134)],STRIPE,2.6)
    # zzz
    for (zx,zy,s) in [(118,76,1.0),(139,56,0.75),(155,40,0.55)]:
        pts=[(zx-9*s,zy-8*s),(zx+9*s,zy-8*s),(zx-9*s,zy+8*s),(zx+9*s,zy+8*s)]
        ic.line(pts,CREAM,7.0*s,iters=0)
        ic.line(pts,INK,2.6*s,iters=0)
    finish(img,seed=77)
    return img.resize((220,200),Image.LANCZOS)
def main():
    out=os.path.join(os.path.dirname(__file__),"out"); os.makedirs(out,exist_ok=True)
    for name,fn in [("sit",cat_sit),("curious",cat_curious),("happy",cat_happy),("sleep",cat_sleep)]:
        img=fn(); img.save(os.path.join(out,"cat_"+name+".png"))
    print("cats done")
if __name__=="__main__": main()
