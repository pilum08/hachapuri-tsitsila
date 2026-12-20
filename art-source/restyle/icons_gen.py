# -*- coding: utf-8 -*-
"""Ingredient icons and raw khinkali for «Хачапури Цицила», drawn procedurally in the approved style."""
import os, math, numpy as np, cv2
from PIL import Image, ImageDraw
S=4; CW=128; CH=128; W=CW*S; H=CH*S
INK=(42,20,14); INK2=(28,13,8); CREAM=(242,214,179); LIGHT=(249,232,205); GOLD=(217,164,65); GOLD_L=(240,206,126)
GREEN=(95,116,53); GREEN_D=(56,76,34); GREEN_L=(137,153,78); RED=(162,48,38); RED_D=(106,29,28); ROSE=(179,63,71)
BROWN=(121,68,42); BROWN_L=(164,102,64); BROWN_D=(80,43,27); GREY=(110,100,85); PURPLE=(75,38,70); PURPLE_L=(120,66,104)
YEL=(237,206,137); YEL_L=(249,232,186); YEL_D=(202,163,88)
CUR=None; DRAW=None
def c(pt): return (int(round(pt[0]*S)),int(round(pt[1]*S)))
def rgba(col,a=255):
    col=tuple(int(x) for x in col); return col if len(col)==4 else col+(a,)
def smooth(points, closed=True, iters=2):
    pts=[(float(x),float(y)) for x,y in points]
    for _ in range(iters):
        out=[]; n=len(pts)
        if not closed: out.append(pts[0])
        for i,(range_n) in enumerate([range(n) if closed else range(n-1)]):
            pass
        rng=range(n) if closed else range(n-1)
        for i in rng:
            a=pts[i]; b=pts[(i+1)%n]
            out.extend([(0.75*a[0]+0.25*b[0],0.75*a[1]+0.25*b[1]),(0.25*a[0]+0.75*b[0],0.25*a[1]+0.75*b[1])])
        if not closed: out.append(pts[-1])
        pts=out
    return pts
def ell(cx,cy,rx,ry,n=36,rot=0.0):
    out=[]
    for i in range(n):
        a=2*math.pi*i/n; x=rx*math.cos(a); y=ry*math.sin(a)
        if rot:
            x,y=x*math.cos(rot)-y*math.sin(rot),x*math.sin(rot)+y*math.cos(rot)
        out.append((cx+x,cy+y))
    return out
def brush(points,color,width,closed=False):
    pts=[c(p) for p in points]
    if len(pts)<2: return
    nn=len(pts) if closed else len(pts)-1
    w=max(1,int(round(width*S)))
    for i in range(nn):
        x0,y0=pts[i]; x1,y1=pts[(i+1)%len(pts)]
        DRAW.line([(x0,y0),(x1,y1)],fill=rgba(color),width=w)
        r=w/2
        DRAW.ellipse([x0-r,y0-r,x0+r,y0+r],fill=rgba(color))
    if not closed:
        r=w/2
        for x,y in (pts[0],pts[-1]): DRAW.ellipse([x-r,y-r,x+r,y+r],fill=rgba(color))
def shape(points,fill=None,outline=None,width=4.0,closed=True,iters=0):
    if iters: points=smooth(points,closed,iters)
    if fill is not None: DRAW.polygon([c(p) for p in points],fill=rgba(fill))
    if outline is not None and width>0: brush(points,outline,width,closed)
def blob(cx,cy,rx,ry,fill,outline=None,width=4.0,rot=0.0):
    shape(ell(cx,cy,rx,ry,rot=rot),fill,outline,width,True)
def line(points,color,width,closed=False,iters=0):
    if iters: points=smooth(points,closed,iters)
    brush(points,color,width,closed)
def shadow(cx=64,cy=113,rx=44,ry=8):
    blob(cx,cy,rx,ry,(30,15,10,85))
def bowl(cx,cy,w,h,sauce_col,sauce_top=None):
    # clay bowl seen from slightly above, with contents
    bw=w; bh=h
    body=smooth([(cx-bw,cy-6),(cx+bw,cy-6),(cx+bw*0.82,cy+bh*0.55),(cx+bw*0.48,cy+bh*0.86),(cx,cy+bh*0.94),(cx-bw*0.48,cy+bh*0.86),(cx-bw*0.82,cy+bh*0.55)],True,2)
    shape(body,BROWN,INK,4.2)
    shape(smooth([(cx-bw*0.86,cy+bh*0.2),(cx-bw*0.4,cy+bh*0.7),(cx+bw*0.3,cy+bh*0.84),(cx+bw*0.8,cy+bh*0.45),(cx+bw*0.6,cy+bh*0.7),(cx-bw*0.2,cy+bh*0.76)],True,2),BROWN_D)
    # rim
    rim=ell(cx,cy-6,bw,bh*0.28)
    shape(rim,BROWN_L,INK,4.2)
    inner=ell(cx,cy-6,bw*0.8,bh*0.16)
    shape(inner,sauce_col,INK,2.6)
    if sauce_top is not None:
        shape(ell(cx-bw*0.1,cy-10,bw*0.5,bh*0.07),sauce_top)
    # rim highlight
    line([(cx-bw*0.75,cy-15),(cx-bw*0.3,cy-20),(cx+bw*0.05,cy-20)],LIGHT,1.8)
def leaf(x,y,length,width,angle,fill=GREEN,vein=True,outline=INK,ow=3.0):
    ca,sa=math.cos(angle),math.sin(angle)
    pts=[]
    for t in np.linspace(0,1,12):
        w=width*math.sin(math.pi*t)**0.8
        px=-w; py=t*length
        pts.append((x+px*ca-py*sa,y+px*sa+py*ca))
    for t in np.linspace(1,0,12):
        w=width*math.sin(math.pi*t)**0.8
        px=w; py=t*length
        pts.append((x+px*ca-py*sa,y+px*sa+py*ca))
    shape(pts,fill,outline,ow,True)
    if vein:
        line([(x,y+length*0.12),(x+ (length*0.5)*sa, y+(length*0.5)*ca+0),(x+length*0.9*sa*0.95, y+length*0.9*ca)],GREEN_D,1.6)
def finish(img,seed=1):
    arr=np.array(img).astype(np.float32); h,w=arr.shape[:2]; rng=np.random.default_rng(seed)
    low=cv2.resize(rng.normal(0,1,(max(2,h//24),max(2,w//24))).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)
    low=cv2.GaussianBlur(low,(0,0),S*3); low/=low.std()+1e-6
    fine=cv2.GaussianBlur(rng.normal(0,1,(h,w)).astype(np.float32),(0,0),0.7)
    lum=arr[...,:3].mean(axis=2,keepdims=True)/255.0
    arr[...,:3]=np.clip(arr[...,:3]*(1+(low[...,None]*0.045+fine[...,None]*0.05)*(0.4+0.6*lum)),0,255)
    return Image.fromarray(arr.astype(np.uint8),"RGBA")
def canvas(): return Image.new("RGBA",(W,H),(0,0,0,0))
def set_cv(img):
    global CUR,DRAW
    CUR=img; DRAW=ImageDraw.Draw(img,"RGBA")
# ----- icons -----
def ic_cheese(fill=YEL_L,seed=1):
    img=canvas(); set_cv(img); shadow()
    shape([(20,97),(38,52),(70,41),(104,79),(101,99),(58,108),(28,104)],(203,162,88),INK,4.4,True,2)
    shape([(20,97),(38,52),(70,41),(80,47),(50,61),(35,99)],fill,INK,4.0,True,2)
    shape([(50,61),(80,47),(104,79),(99,94),(75,86),(55,90)],YEL,INK,3.4,True,2)
    for (x,y,r) in [(53,76,4),(66,68,3),(80,82,4.2),(90,76,2.8),(45,91,2.6)]:
        blob(x,y,r,r,(176,132,70),outline=None)
        blob(x-r*0.25,y-r*0.3,r*0.32,r*0.32,YEL_L,outline=None)
    line([(28,74),(40,56),(60,46)],YEL_L,2.2,iters=2)
    return finish(img,seed)
def ic_imeruli():
    img=canvas(); set_cv(img); shadow()
    blob(64,77,47,29,(203,177,119),INK,4.6)
    blob(64,73,42,26,YEL_L,INK,3.2)
    # cut wedge
    shape([(64,73),(92,55),(106,82),(80,99)],YEL,INK,3.6,True,2)
    blob(64,73,11,8,(176,138,85),INK,2.8)
    for (x,y,r) in [(46,76,4.2),(60,62,3),(82,82,4),(50,90,3),(87,73,5),(72,85,2.6),(39,85,2.4)]:
        blob(x,y,r,r*0.85,(194,151,86),outline=None); blob(x-1,y-1.2,r*0.3,r*0.28,YEL_L,outline=None)
    line([(25,73),(33,57),(48,48)],(250,239,205),2.2,iters=2)
    return finish(img,2)
def ic_suluguni():
    img=canvas(); set_cv(img); shadow()
    # braided cheese: three intertwined strands
    for k in range(3):
        xs=[]; ys=[]
        for t in np.linspace(0,1,40):
            x=24+t*80+6*math.sin(t*math.pi*4+k*2.094)
            y=78+16*math.sin(t*math.pi*3+k*2.094)
            xs.append(x); ys.append(y)
        line(list(zip(xs,ys)),INK,15.5)
    for k in range(3):
        xs=[]; ys=[]
        for t in np.linspace(0,1,40):
            x=24+t*80+6*math.sin(t*math.pi*4+k*2.094)
            y=78+16*math.sin(t*math.pi*3+k*2.094)
            xs.append(x); ys.append(y)
        line(list(zip(xs,ys)),(239,219,176) if k%2 else (231,205,153),11.5)
    line([(28,70),(50,61),(72,60),(95,68)],LIGHT,2.2,iters=2)
    line([(30,88),(52,96),(77,95),(100,84)],(180,141,86),1.8,iters=2)
    return finish(img,3)
def ic_cheese_mix():
    img=canvas(); set_cv(img); shadow()
    # two pieces: pale cake and yellow wedge
    shape([(17,91),(30,54),(68,48),(79,82),(66,103),(26,102)],YEL,INK,4.2,True,2)
    shape([(17,91),(30,54),(48,50),(38,82),(26,103)],YEL_L,INK,3.4,True,2)
    shape([(58,100),(62,64),(88,32),(109,57),(99,98),(78,107)],(230,190,112),INK,4.2,True,2)
    shape([(62,64),(88,32),(96,38),(75,70),(68,101),(58,100)],(244,218,157),INK,3.4,True,2)
    for (x,y,r) in [(42,73,3.6),(54,82,3),(32,86,2.4),(82,72,4),(92,62,3),(88,88,3.2),(97,81,2.2)]:
        blob(x,y,r,r*0.9,(184,140,79),outline=None); blob(x-r*0.3,y-r*0.3,r*0.28,r*0.28,LIGHT,outline=None)
    return finish(img,4)
def ic_meat(kind):
    img=canvas(); set_cv(img); shadow()
    if kind=="beef":
        shape(smooth([(17,70),(33,43),(70,34),(102,45),(112,76),(95,101),(58,109),(27,99)],True,2),(164,52,38),INK,4.6)
        shape(smooth([(26,70),(40,50),(69,43),(95,52),(101,73),(86,92),(57,99),(35,92)],True,2),(188,66,48))
        # marbling
        for pts in [[(34,70),(52,61),(69,68),(86,58)],[(40,86),(60,77),(75,83),(93,73)],[(62,48),(70,58),(66,68)]]:
            line(pts,(246,213,177),3.6,iters=2)
        shape(smooth([(23,71),(37,45),(69,36),(65,43),(41,50),(30,72)],True,2),(125,36,29))
        return finish(img,10)
    if kind=="lamb":
        # bone
        shape([(77,34),(94,24),(105,27),(107,38),(98,44),(85,47)],LIGHT,INK,4.0,True,2)
        blob(97,28,7,6,LIGHT,INK,3.4); blob(105,35,7,6,LIGHT,INK,3.4)
        shape(smooth([(17,78),(27,50),(53,42),(78,50),(88,72),(72,99),(44,108),(25,98)],True,2),(169,58,46),INK,4.6)
        shape(smooth([(25,77),(34,57),(54,51),(73,58),(79,72),(66,92),(45,99),(31,92)],True,2),(194,75,54))
        for pts in [[(32,79),(48,68),(65,74),(76,63)],[(41,90),(56,82),(69,87)]]:
            line(pts,(248,220,190),3.2,iters=2)
        line([(32,72),(43,59),(58,54)],LIGHT,2.4,iters=2)
        return finish(img,11)
    # pork_beef: two meat chunks
    shape(smooth([(14,82),(28,57),(59,54),(77,72),(67,98),(38,104),(20,96)],True,2),(176,83,68),INK,4.4)
    shape(smooth([(66,71),(86,45),(108,54),(113,83),(98,103),(75,97)],True,2),(151,62,48),INK,4.4)
    for (pts,col) in [([(25,76),(42,68),(57,75)],LIGHT),([(34,89),(51,82),(60,87)],LIGHT),([(80,67),(94,60),(103,68)],LIGHT),([(83,86),(95,81),(103,86)],LIGHT)]:
        line(pts,col,2.6,iters=2)
    for (x,y) in [(24,88),(50,64),(70,80),(99,92),(88,59)]:
        blob(x,y,2.0,2.0,(241,208,177))
    return finish(img,12)
def ic_mushrooms():
    img=canvas(); set_cv(img); shadow()
    # two boletes
    for (cx,base_y,top_y,rx,seed) in [(47,111,59,33,1),(92,108,69,25,2)]:
        # stem
        shape([(cx-11,base_y-42),(cx+8,base_y-42),(cx+16,base_y-6),(cx+9,base_y+3),(cx-10,base_y+3),(cx-17,base_y-8)],(222,190,146),INK,4.0,True,2)
        line([(cx-4,base_y-33),(cx-3,base_y-9)],(187,149,99),2.0)
        # cap
        cap=smooth([(cx-rx,top_y+25),(cx-rx*0.8,top_y+9),(cx-rx*0.35,top_y-1),(cx+rx*0.25,top_y-3),(cx+rx*0.8,top_y+7),(cx+rx,top_y+22),(cx+rx*0.85,top_y+33),(cx+rx*0.3,top_y+38),(cx-rx*0.4,top_y+37),(cx-rx*0.88,top_y+31)],True,2)
        shape(cap,BROWN,INK,4.4)
        shape(smooth([(cx-rx*0.75,top_y+15),(cx-rx*0.3,top_y+5),(cx+rx*0.25,top_y+3),(cx+rx*0.7,top_y+13),(cx+rx*0.45,top_y+18),(cx-rx*0.3,top_y+20)],True,2),BROWN_L)
        line([(cx-rx*0.66,top_y+24),(cx+rx*0.1,top_y+25),(cx+rx*0.8,top_y+21)],(220,180,125),2.2,iters=2)
    return finish(img,13)
def ic_peppers(hot=False):
    img=canvas(); set_cv(img); shadow()
    def pepper(x0,y0,x1,y1,curve,col):
        cx=(x0+x1)/2+curve; cy=(y0+y1)/2
        pts=[(x0,y0),(cx-10,cy-12),(cx+8,cy+2),(x1,y1)]
        line(smooth(pts,False,3),INK,19)
        line(smooth(pts,False,3),col,14)
        # stem
        line([(x0-2,y0),(x0-6,y0-11)],GREEN_D,10); line([(x0-5,y0-10),(x0+3,y0-16)],GREEN_D,7)
    pepper(48,48,63,101,23,(191,58,40))
    if hot:
        pepper(92,35,75,92,-20,(158,39,32))
        # flame hints
        for (fx,fy) in [(27,40),(106,74),(70,19)]:
            shape([(fx,fy+13),(fx-8,fy+5),(fx+1,fy-8),(fx+5,fy+2),(fx+8,fy+6)],(235,150,49),INK,2.4,True,2)
    else:
        # gentle steam curls
        for (fx,fy) in [(30,52),(105,58)]:
            line([(fx,fy+17),(fx+6,fy+9),(fx,fy+1),(fx+5,fy-7)],LIGHT,3.0,iters=2)
    return finish(img,14 if hot else 15)
def ic_sauce(base_col,topper="nuts",seed=1):
    img=canvas(); set_cv(img); shadow()
    bowl(64,56,44,30,base_col)
    if topper=="nuts":
        for (x,y,r) in [(46,48,6),(78,45,7),(62,56,6.5),(88,57,5)]:
            blob(x,y,r,r*0.85,BROWN_L,INK,2.4)
            line([(x-r*0.5,y-1),(x,y-3),(x+r*0.5,y-1)],(112,68,42),1.6,iters=2)
        leaf(27,28,26,7,-0.9,GREEN_L,True,INK,2.4); leaf(32,26,22,6,-0.35,GREEN,True,INK,2.4)
    elif topper=="beans":
        for (x,y,rx,ry,rot) in [(46,50,9,5,-0.35),(61,54,9,5,0.25),(79,48,9,5,0.45),(89,56,7,4,-0.2)]:
            blob(x,y,rx,ry,(137,57,44),INK,2.4,rot=rot)
            line([(x-rx*0.6,y),(x-rx*0.1,y-2.4),(x+rx*0.5,y)],(224,158,118),1.6,iters=2)
    elif topper=="plum":
        blob(64,45,10,10,(76,35,69),INK,3.0); blob(61,42,3,2.4,(139,79,120),rot=-0.3)
        leaf(69,49,20,5,0.55,GREEN_L,True,INK,2.2)
        line([(42,65),(67,70),(87,65)],(126,37,42),2.2,iters=2)
    return finish(img,seed)
def ic_green_beans():
    img=canvas(); set_cv(img); shadow()
    for i,(x0,y0,ang,col) in enumerate([(35,104,-1.22,GREEN),(52,108,-1.28,GREEN_L),(70,108,-1.24,GREEN),(88,102,-1.18,GREEN_D),(42,107,-1.05,GREEN_L),(78,105,-1.4,GREEN)]):
        L=61; x1=x0+math.sin(ang)*-L*-1 if False else x0+math.cos(ang)*L; y1=y0+math.sin(ang)*L
        # pods as tapered lines
        line([(x0,y0),(x1,y1)],INK,9.0)
        line([(x0,y0),(x1,y1)],col,5.6)
        # seam
        line([(x0+3,y0-4),(x1+3,y1-4)],(202,205,133),1.4)
    # twine bundle
    line([(40,96),(62,99),(81,93)],(214,182,125),6.0)
    line([(40,96),(62,99),(81,93)],INK,1.8)
    return finish(img,16)
def ic_onion_cilantro():
    img=canvas(); set_cv(img); shadow()
    # onion
    shape(smooth([(24,81),(29,55),(49,46),(66,53),(73,76),(66,102),(44,108),(28,99)],True,2),(238,208,173),INK,4.2)
    shape(smooth([(42,52),(54,57),(57,89),(48,105)],True,2),(195,133,119))
    shape(smooth([(26,78),(36,56),(48,50),(38,82),(37,100),(28,94)],True,2),(247,224,197))
    for pts in [[(61,67),(59,86),(50,100)],[(47,64),(50,82),(42,99)]]:
        line(pts,(178,114,100),2.2,iters=2)
    line([(48,46),(52,29),(57,18)],GREEN_D,5.2); line([(48,46),(38,27),(30,19)],GREEN_D,5.0)
    line([(41,20),(32,28),(36,39)],GREEN,2.0,iters=2)
    # cilantro leaves
    for (x,y,L,w,a,c) in [(82,70,30,8,-0.55,GREEN),(92,62,27,7,-1.1,GREEN_L),(97,82,28,7,-0.1,GREEN),(79,88,24,6,0.4,GREEN_L),(98,48,22,6,-1.5,GREEN)]:
        leaf(x,y,L,w,a,c,True,INK,2.6)
    line([(77,95),(84,78),(88,66)],GREEN_D,3.0,iters=2)
    return finish(img,17)
def ic_walnut(single=True):
    img=canvas(); set_cv(img); shadow()
    def half(cx,cy,scale,rot):
        # walnut half with brain-like lobes
        blob(cx,cy,32*scale,25*scale,(192,152,101),INK,4.2*scale,rot=rot)
        blob(cx-2*scale,cy-2*scale,25*scale,19*scale,(218,181,128),None,0,rot=rot)
        # inner lobes
        for dx,dy,r in [(-10,-6,7),(-2,-10,7),(7,-8,6),(-13,4,6),(-3,1,7),(7,3,6),(-6,10,6),(5,10,5)]:
            blob(cx+dx*scale,cy+dy*scale,r*scale,r*0.78*scale,(173,128,76),None,0,rot=rot)
        # central seam
        line([(cx-2*scale,cy-19*scale),(cx+1*scale,cy),(cx-1*scale,cy+18*scale)],(110,68,41),3.0*scale,iters=2)
        line([(cx-16*scale,cy-14*scale),(cx-22*scale,cy-3*scale)],(247,222,176),2.2*scale,iters=2)
    if single:
        half(60,70,1.25,-0.15)
    else:
        half(44,68,0.85,-0.42); half(83,72,0.85,0.38)
        half(72,46,0.62,0.15)
    return finish(img,18 if single else 19)
def ic_hazelnuts():
    img=canvas(); set_cv(img); shadow()
    leaf(22,38,40,11,-0.85,GREEN,True,INK,3.0); leaf(28,38,34,9,-0.35,GREEN_L,True,INK,3.0)
    for (cx,cy,r) in [(42,84,20),(86,82,19),(65,64,14)]:
        blob(cx,cy,r,r*0.96,(180,132,82),INK,4.0)
        # lighter shoulder
        blob(cx-r*0.25,cy-r*0.25,r*0.55,r*0.5,(216,172,118),None,0,rot=-0.3)
        # cap
        shape(smooth([(cx-r*0.8,cy-r*0.5),(cx-r*0.3,cy-r*0.88),(cx+r*0.35,cy-r*0.82),(cx+r*0.75,cy-r*0.35),(cx+r*0.2,cy-r*0.5),(cx-r*0.35,cy-r*0.45)],True,2),(136,88,52),INK,2.8)
        blob(cx+r*0.15,cy-r*0.75,r*0.15,r*0.16,(187,134,78),INK,1.8)
    return finish(img,20)
def ic_spinach():
    img=canvas(); set_cv(img); shadow()
    # stems
    for (x0,y0,x1,y1) in [(64,105,48,54),(65,105,64,44),(66,105,83,56),(63,104,35,68),(67,104,96,68)]:
        line([(x0,y0),(x1,y1)],GREEN_D,4.6)
    leaves=[(50,56,39,14,-0.55,GREEN),(64,48,40,15,0.05,GREEN_L),(81,58,40,14,0.55,GREEN),(38,72,36,13,-1.08,GREEN_L),(94,72,35,13,1.05,GREEN_D),(62,80,30,12,0.1,GREEN)]
    for (x,y,L,w,a,c) in leaves:
        leaf(x,y,L,w,a,c,True,INK,3.2)
    line([(60,102),(70,102)],(195,160,107),6.0); line([(60,102),(70,102)],INK,1.8)
    return finish(img,21)
def ic_beet():
    img=canvas(); set_cv(img); shadow()
    for (x,y,L,w,a,c) in [(55,60,42,13,-0.6,GREEN),(82,58,42,13,0.5,GREEN_L),(67,52,38,12,-0.05,GREEN_D)]:
        leaf(x,y,L,w,a,c,True,INK,3.2)
    line([(64,74),(69,33)],GREEN_D,5.0)
    # beet bulb
    shape(smooth([(67,75),(89,86),(91,107),(74,119),(56,114),(46,98),(52,84)],True,2),(149,45,75),INK,4.4)
    blob(59,94,10,16,(184,74,105),None,rot=-0.3)
    line([(67,75),(71,61),(69,52)],(192,72,93),7.0,iters=2)
    line([(80,86),(88,101),(88,113)],(108,28,57),2.6,iters=2)
    line([(55,88),(51,100),(56,111)],(190,82,112),2.2,iters=2)
    return finish(img,22)
def ic_eggplant():
    img=canvas(); set_cv(img); shadow()
    # body
    body=smooth([(63,36),(82,31),(95,46),(98,73),(89,101),(74,116),(58,113),(45,96),(42,68),(48,50)],True,2)
    shape(body,(79,39,76),INK,4.6)
    shape(smooth([(52,55),(58,42),(69,39),(62,64),(61,94),(68,112),(58,110),(47,94),(44,70)],True,2),(111,62,107))
    line([(88,44),(94,70),(88,95),(77,111)],PURPLE,2.6,iters=2)
    # cap and stem
    shape(smooth([(54,40),(65,31),(78,32),(87,25),(92,34),(84,45),(70,47),(60,46)],True,2),(95,116,53),INK,3.8)
    line([(78,32),(82,17),(85,11)],(72,49,34),5.6,iters=2,closed=False)
    blob(68,39,8,4,(137,153,78),None,rot=-0.2)
    # highlight
    blob(54,66,4.5,16,(145,91,138),None,rot=0.2)
    return finish(img,23)
ICONS={
 "Имеретинский сыр":("imeruli_cheese",ic_imeruli),
 "Сулугуни":("suluguni",ic_suluguni),
 "Смесь сыров":("cheese_mix",ic_cheese_mix),
 "Говядина":("beef",lambda: ic_meat("beef")),
 "Баранина":("lamb",lambda: ic_meat("lamb")),
 "Умеренно острый":("mild",lambda: ic_peppers(False)),
 "Острый с перцем":("hot",lambda: ic_peppers(True)),
 "По-мегрельски, с орехами":("megrel",lambda: ic_sauce((221,190,136),"nuts",30)),
 "Говядина со свининой":("pork_beef",lambda: ic_meat("pork_beef")),
 "Сыр":("cheese",ic_cheese),
 "Грибы":("mushrooms",ic_mushrooms),
 "Красная фасоль":("red_beans",lambda: ic_sauce((116,42,38),"beans",31)),
 "Стручковая фасоль":("green_beans",ic_green_beans),
 "С луком и кинзой":("onion_cilantro",ic_onion_cilantro),
 "С грецкими орехами":("walnuts",lambda: ic_walnut(False)),
 "С ткемали":("tkemale",lambda: ic_sauce((112,43,55),"plum",32)),
 "Шпинат":("spinach",ic_spinach),
 "Свёкла":("beet",ic_beet),
 "Баклажан":("eggplant",ic_eggplant),
 "Грецкий орех":("walnut",lambda: ic_walnut(True)),
 "Лесной орех":("hazelnuts",ic_hazelnuts),
}
def raw_khinkali():
    # larger standalone raw khinkali, 256x256, for cooking minigames
    global S,CW,CH,W,H
    S0,CW0,CH0,W0,H0=S,CW,CH,W,H
    S=4; CW=256; CH=256; W=CW*S; H=CH*S
    img=Image.new("RGBA",(W,H),(0,0,0,0)); set_cv(img)
    shadow(128,224,80,12)
    # pouch body
    shape(smooth([(60,193),(65,164),(78,143),(97,131),(111,143),(128,151),(145,143),(159,131),(178,143),(191,163),(197,193),(172,213),(128,220),(84,213)],True,3),CREAM,INK,6.5)
    # shading
    shape(smooth([(150,147),(177,151),(190,170),(193,193),(173,208),(156,202),(166,175)],True,2),(218,177,124))
    # twisted top
    shape(smooth([(111,143),(99,126),(94,107),(104,92),(111,76),(120,85),(119,102),(126,108),(131,92),(139,77),(148,89),(148,109),(143,127),(145,143),(128,151)],True,2),(233,199,151),INK,6.0)
    # folds
    folds=[[(94,139),(108,151),(118,174),(111,200)],[(115,150),(124,168),(124,198)],[(139,149),(148,166),(148,198)],[(159,139),(139,158),(138,198)],[(85,160),(98,184),(94,207)],[(169,160),(157,186),(160,205)],[(105,110),(109,129),(120,139)],[(139,112),(133,130),(128,138)]]
    for pts in folds: line(pts,(151,83,49),5.5,iters=2)
    line([(108,97),(115,84)],(250,225,187),4.0,iters=2)
    line([(90,160),(78,182),(82,203)],(250,229,197),4.0,iters=2)
    # speck flour
    for (x,y,r) in [(70,148,3),(93,121,2),(167,135,2.4),(184,174,2.2),(61,180,2.4),(129,204,2.0)]:
        blob(x,y,r,r,(251,234,205))
    img=finish(img,60).resize((256,256),Image.LANCZOS)
    S,CW,CH,W,H=S0,CW0,CH0,W0,H0
    return img
def main():
    out=os.path.join(os.path.dirname(__file__),"out"); os.makedirs(out,exist_ok=True)
    icons_dir=os.path.join(out,"ingredients"); os.makedirs(icons_dir,exist_ok=True)
    for name,(slug,fn) in ICONS.items():
        img=fn().resize((CW,CH),Image.LANCZOS) if False else fn().resize((128,128),Image.LANCZOS)
        img.save(os.path.join(icons_dir,slug+".png"))
    raw=raw_khinkali(); raw.save(os.path.join(out,"khinkali_raw.png"))
    print("icons",len(ICONS),"raw",raw.size)
if __name__=="__main__":
    main()
