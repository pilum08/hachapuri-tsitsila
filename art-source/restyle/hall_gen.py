# -*- coding: utf-8 -*-
"""Hall, window, vines and backgrounds generator (v1.2.0). Uses primitives from icons_gen."""
import os, sys, math, numpy as np, cv2
sys.path.insert(0, os.path.dirname(__file__))
try:
    import icons_gen as ic
except ImportError:
    import icons as ic
from PIL import Image, ImageDraw, ImageFilter
INK=ic.INK; INK2=ic.INK2; GOLD=ic.GOLD; GOLD_L=ic.GOLD_L; CREAM=ic.CREAM; LIGHT=ic.LIGHT
BROWN=ic.BROWN; BROWN_L=ic.BROWN_L; BROWN_D=ic.BROWN_D; GREEN=ic.GREEN; GREEN_D=ic.GREEN_D; GREEN_L=ic.GREEN_L
OUT=os.path.join(os.path.dirname(__file__),"out"); os.makedirs(OUT,exist_ok=True)
def setup(w,h,s=2):
    ic.S=s; ic.CW=w; ic.CH=h; ic.W=w*s; ic.H=h*s
    img=Image.new("RGBA",(ic.W,ic.H),(0,0,0,0)); ic.CUR=img; ic.DRAW=ImageDraw.Draw(img,"RGBA"); return img
def finish(img,seed=1,down=None):
    # watercolor/gouache finish, then optional downsample
    res=ic.finish(img,seed)
    if down: res=res.resize((down[0],down[1]),Image.LANCZOS)
    return res
def use(img):
    ic.CUR=img; ic.DRAW=ImageDraw.Draw(img,"RGBA")
# ============ WINDOW (380x330) ============
def draw_house(img,x,y,s,wall=(232,196,148),roof=(174,54,38),balcony=False):
    use(img)
    w=22*s; h=17*s; rh=9*s
    ic.shape([(x-w/2,y),(x-w/2,y-h),(x+w/2,y-h),(x+w/2,y)],wall,INK,2.2*s if s<1 else 2.6,True)
    # side shadow
    ic.shape([(x+w*0.12,y-h),(x+w/2,y-h),(x+w/2,y),(x+w*0.12,y)],(205,164,116))
    # roof
    ic.shape([(x-w/2-3*s,y-h),(x-2*s,y-h-rh),(x+2*s,y-h-rh),(x+w/2+3*s,y-h)],roof,INK,2.4,True,1)
    # roof tiles
    ic.line([(x-w*0.35,y-h-2*s),(x-w*0.28,y-h-5*s)],(232,129,80),1.8)
    ic.line([(x+w*0.1,y-h-2*s),(x+w*0.05,y-h-6*s)],(232,129,80),1.8)
    # windows and door
    for wx in (-w*0.24, w*0.2):
        ic.shape([(x+wx-w*0.09,y-h*0.7),(x+wx+w*0.09,y-h*0.7),(x+wx+w*0.09,y-h*0.35),(x+wx-w*0.09,y-h*0.35)],(79,45,30),INK,1.6,True)
        ic.blob(x+wx+w*0.035,y-h*0.53,1.8*s,2.4*s,GOLD_L,None,0)
    # door
    ic.shape([(x-w*0.09,y),(x-w*0.09,y-h*0.48),(x+w*0.02,y-h*0.48),(x+w*0.02,y)],(84,42,28),INK,1.6,True)
    if balcony:
        # wooden balcony with rail
        ic.line([(x-w*0.42,y-h*0.26),(x+w*0.36,y-h*0.26)],(105,62,38),2.2*s)
        ic.line([(x-w*0.42,y-h*0.26),(x-w*0.42,y-h*0.58)],(105,62,38),1.8*s)
        ic.line([(x+w*0.36,y-h*0.26),(x+w*0.36,y-h*0.58)],(105,62,38),1.8*s)
        ic.line([(x-w*0.38,y-h*0.56),(x+w*0.33,y-h*0.56)],(149,95,58),1.8*s)
        for j in range(6):
            bx=x-w*0.36+j*w*0.125
            ic.line([(bx,y-h*0.56),(bx,y-h*0.28)],(105,62,38),1.4*s)
def draw_tree(img,x,y,s,col=GREEN_D,cypress=True):
    use(img)
    if cypress:
        ic.shape(ic.smooth([(x,y),(x-5*s,y-14*s),(x-2*s,y-36*s),(x+2*s,y-38*s),(x+7*s,y-14*s)],True,2),col,INK,2.4,True)
        ic.line([(x+1*s,y-5*s),(x+2*s,y-31*s)],GREEN,1.8*s)
    else:
        ic.line([(x,y),(x,y-16*s)],BROWN_D,3.0*s)
        ic.blob(x,y-25*s,14*s,15*s,GREEN_D,INK,2.4)
        ic.blob(x-7*s,y-32*s,9*s,10*s,GREEN,INK,2.0)
def window_asset():
    W,H=380,330; S=3
    img=setup(W,H,S)
    # --- outer wooden frame ---
    fr=ic.smooth([(4,10),(10,3),(30,1),(350,1),(372,4),(378,12),(378,320),(372,328),(350,329),(28,329),(6,326),(1,314),(1,24)],True,2)
    ic.shape(fr,(139,76,47),INK,6.0,True)
    ic.shape(ic.smooth([(8,16),(30,8),(350,8),(371,14),(371,322),(346,326),(28,326),(8,318)],True,2),(108,57,36),None)
    # wood grain
    for (x0,y0,x1,y1) in [(15,40,15,300),(36,12,36,30),(340,12,340,28),(364,50,364,280),(10,290,10,320),(46,320,330,320)]:
        ic.line([(x0,y0),(x1,y1)],(172,101,62),2.0)
    # --- scene layer ---
    scene=Image.new("RGBA",(ic.W,ic.H),(0,0,0,0)); use(scene)
    # glass region local 24..356 x 20..274, in logical coords
    # sky
    ic.shape([(20,16),(360,16),(360,278),(20,278)],(157,184,207),None)
    ic.shape([(20,16),(360,16),(360,110),(20,150)],(177,200,220),None)
    # warm horizon glow
    ic.blob(180,160,200,50,(232,203,160,90),None)
    # distant Caucasus
    ic.shape(ic.smooth([(20,120),(70,78),(104,98),(146,63),(182,104),(212,82),(250,112),(290,76),(322,108),(360,92),(360,190),(20,190)],True,2),(121,136,159),INK,3.0,True)
    ic.shape(ic.smooth([(52,105),(72,78),(91,100),(76,119),(66,104)],True,1),(238,230,214),INK,2.0,True)
    ic.shape(ic.smooth([(122,83),(146,63),(166,88),(151,104),(140,85)],True,1),(238,230,214),INK,2.0,True)
    ic.shape(ic.smooth([(268,96),(290,76),(310,98),(296,114),(285,97)],True,1),(238,230,214),INK,2.0,True)
    # far hills
    ic.shape(ic.smooth([(20,160),(80,140),(140,154),(200,136),(260,154),(320,132),(360,150),(360,278),(20,278)],True,2),(134,141,83),INK,2.6,True)
    # houses on far slope
    for (hx,hy,hs,roof,bal) in [(66,158,0.55,(164,62,44),False),(102,150,0.5,(190,82,50),False),(150,158,0.6,(162,57,42),False),(198,148,0.55,(190,80,48),False),(243,152,0.6,(172,63,44),True)]:
        draw_house(scene,hx,hy,hs,(234,201,159),roof,bal)
    # mid hill and fortress
    ic.shape(ic.smooth([(20,225),(80,204),(150,216),(220,188),(290,172),(360,186),(360,278),(20,278)],True,2),(105,122,62),INK,3.0,True)
    ic.shape(ic.smooth([(20,246),(80,226),(150,236),(225,214),(300,206),(360,220),(360,278),(20,278)],True,2),(85,101,52),INK,2.6,True)
    # fortress walls and towers on hill
    fx,fy=272,170
    ic.shape(ic.smooth([(fx-48,fy+8),(fx+48,fy+4),(fx+48,fy+24),(fx-48,fy+30)],True,1),(210,146,80),INK,2.8,True)
    # crenellations
    for i in range(8):
        cx=fx-43+i*12
        ic.shape([(cx,fy+7+i*0.2),(cx,fy+1+i*0.2),(cx+6,fy+2+i*0.2),(cx+6,fy+8+i*0.2)],(207,140,73),INK,1.8,True)
    # towers
    for (tx,ty,tw,th,roofc) in [(fx-24,fy-12,16,36,(119,49,38)),(fx+8,fy-6,13,28,(119,49,38)),(fx+28,fy+2,11,22,(103,116,73))]:
        ic.shape([(tx-tw/2,ty+th),(tx-tw/2,ty),(tx+tw/2,ty),(tx+tw/2,ty+th)],(219,159,91),INK,2.6,True)
        ic.shape([(tx-tw/2-3,ty),(tx,ty-th*0.55),(tx+tw/2+3,ty)],roofc,INK,2.4,True,1)
        ic.shape([(tx-tw*0.18,ty+9),(tx+tw*0.18,ty+9),(tx+tw*0.18,ty+18),(tx-tw*0.18,ty+18)],(77,44,32),INK,1.6,True)
    # church dome on fortress
    ic.blob(fx+10,fy-22,5,8,(222,176,86),INK,2.2)
    ic.shape([(fx+4,fy-28),(fx+10,fy-38),(fx+16,fy-28)],(119,49,38),INK,2.0,True,1)
    ic.line([(fx+10,fy-38),(fx+10,fy-44)],GOLD,2.0)
    # mid hill houses
    for (hx,hy,hs,roof,bal) in [(48,235,0.75,(176,62,42),False),(92,227,0.7,(196,86,52),True),(136,232,0.72,(169,58,40),False),(178,222,0.66,(198,84,52),False),(212,228,0.7,(180,64,44),True),(314,236,0.72,(177,63,44),True),(344,242,0.6,(195,85,53),False)]:
        draw_house(scene,hx,hy,hs,(240,209,168),roof,bal)
    # foreground slope, trees, path
    ic.shape(ic.smooth([(20,278),(20,262),(70,252),(130,260),(190,248),(250,258),(310,246),(360,258),(360,278)],True,2),(68,83,43),INK,3.0,True)
    for (tx,ty,ts,col) in [(43,258,0.9,GREEN_D),(70,262,0.75,GREEN),(160,268,0.9,GREEN_D),(238,266,0.8,GREEN),(285,268,0.85,GREEN_D),(352,264,0.85,GREEN_D),(116,264,0.65,GREEN)]:
        draw_tree(scene,tx,ty,ts,col)
    # a winding road/river highlight
    ic.line(ic.smooth([(20,270),(80,262),(140,266),(196,256),(260,260),(330,252),(360,254)],False,2),(203,174,129),4.0,iters=0)
    ic.line(ic.smooth([(20,270),(80,262),(140,266),(196,256),(260,260),(330,252),(360,254)],False,2),(111,86,60),1.2,iters=0)
    # --- mask scene to glass area ---
    mask=Image.new("L",(ic.W,ic.H),0); dm=ImageDraw.Draw(mask)
    gl=[(24,20),(356,20),(356,274),(24,274)]
    dm.polygon([(int(x*ic.S),int(y*ic.S)) for x,y in gl],fill=255)
    # clip using alpha
    arr=np.array(scene); marr=np.array(mask); arr[...,3]=np.minimum(arr[...,3],marr)
    scene=Image.fromarray(arr,"RGBA")
    img.alpha_composite(scene); use(img)
    # --- frame details / glass inner shadow ---
    # glass frame shadow
    ic.line([(24,20),(356,20),(356,274),(24,274),(24,20)],(57,30,19),5.0,iters=0)
    ic.line([(28,24),(352,24)],(232,184,124),2.4,iters=0)
    ic.line([(28,26),(28,270)],(232,184,124),2.4,iters=0)
    ic.line([(28,270),(352,270)],(67,35,22),3.0,iters=0)
    # mullion
    ic.shape([(185,18),(197,18),(197,276),(185,276)],(124,67,42),INK,3.2,True)
    ic.line([(188,25),(188,270)],(190,120,76),2.0)
    ic.blob(191,148,3.2,7.0,GOLD_L,INK,1.8)
    # outer frame highlights
    ic.line([(16,20),(16,302)],(190,120,76),2.4,iters=0)
    ic.line([(18,13),(40,8),(338,8)],(203,139,87),2.4,iters=2)
    # --- lower sill ---
    ic.shape([(2,276),(378,276),(378,326),(2,326)],(155,86,52),INK,5.0,True,2)
    ic.shape([(10,279),(372,279),(372,288),(10,288)],(193,121,76),None,0,True,2)
    ic.line([(18,304),(362,304)],(112,58,35),2.6,iters=0)
    for i in range(11):
        cx=32+i*32
        ic.shape([(cx-6,297),(cx,291),(cx+6,297),(cx,302),(cx,309),(cx-6,302)],(219,163,89),INK,1.8,True,1)
    # --- flowers and pots on sill ---
    # big green pot
    pot=ic.smooth([(28,297),(96,297),(91,326),(80,329),(44,329),(33,326)],True,2)
    ic.shape(pot,(75,109,88),INK,4.2,True)
    ic.shape([(35,302),(91,302),(86,316),(39,316)],(101,133,105),None,2)
    ic.line([(48,318),(48,325)],(50,78,61),2.0); ic.line([(66,318),(66,325)],(50,78,61),2.0)
    # leaves/stems
    for i in range(7):
        fx=32+i*10; fy=297; tx=fx+(i-3)*3.6; ty=258-abs(i-3)*2.4
        ic.line([(fx,fy),(tx,ty)],GREEN_D,2.8,iters=0)
        ic.leaf(tx-10,ty+10,18,5,0.5+i*0.12,GREEN if i%2 else GREEN_L,True,INK,1.8)
        ic.leaf(tx+7,ty+16,16,5,-0.6-i*0.1,GREEN_D,True,INK,1.8)
    # blossoms
    for (fx,fy,col,r) in [(34,262,(202,78,82),8),(52,248,(238,196,99),8),(69,258,(236,122,113),8),(86,266,(232,164,79),7),(58,272,(230,110,114),6),(44,278,(243,206,120),6)]:
        for k in range(5):
            a=k*1.2566+0.3
            ic.blob(fx+math.cos(a)*r*0.65,fy+math.sin(a)*r*0.65,r*0.62,r*0.56,col,INK,1.8)
        ic.blob(fx,fy,r*0.45,r*0.45,GOLD,INK,1.6)
    # small terracotta pot
    ic.shape(ic.smooth([(106,306),(136,306),(131,328),(111,328)],True,2),(199,108,63),INK,3.4,True)
    ic.shape([(104,302),(138,302),(138,310),(104,310)],(213,126,79),INK,3.0,True)
    for i in range(3):
        tx=110+i*10; ty=282+i*2
        ic.line([(tx,304),(tx,ty)],GREEN_D,2.2)
        ic.leaf(tx-7,ty+8,14,4,-0.7,GREEN,True,INK,1.6); ic.leaf(tx+6,ty+10,14,4,0.7,GREEN_L,True,INK,1.6)
    # wooden frame front edge highlights
    ic.shape([(1,276),(379,276),(379,289),(1,289)],(179,110,68),INK,3.2,True,1)
    # finish
    res=finish(img,seed=301,down=(380,330))
    res.save(os.path.join(OUT,"window.png"))
    return res
# ============ WALLPAPER 0 (shabby warm plaster) ============
def wallpaper0_asset():
    W,H=1280,500; S=2; PW,PH=W*S,H*S
    rng=np.random.default_rng(2026)
    # base warm ochre plaster with light from above-left
    yy=np.linspace(0,1,PH)[:,None]; xx=np.linspace(0,1,PW)[None,:]
    top=np.array([221,149,86],np.float32); bot=np.array([188,118,66],np.float32)
    base=top[None,None,:]*(1-yy[...,None]*0.65)+bot[None,None,:]*(yy[...,None]*0.65)
    base=np.broadcast_to(base,(PH,PW,3)).astype(np.float32).copy()
    # light pool near center-left (lamp) and warm darkening toward bottom
    glow=np.exp(-(((xx-0.35)/0.55)**2+((yy-0.35)/0.7)**2)*2.2)
    base+=glow[...,None]*np.array([22,14,4],np.float32)
    # low frequency wash
    for size,amp in [(80,0.035),(26,0.025)]:
        low=cv2.resize(rng.normal(0,1,(max(2,PH//size),max(2,PW//size))).astype(np.float32),(PW,PH),interpolation=cv2.INTER_CUBIC)
        low=cv2.GaussianBlur(low,(0,0),size*0.3); low/=(low.std()+1e-6)
        base*=1+low[...,None]*amp
    # faint horizontal trowel marks
    for i in range(22):
        y=int(rng.uniform(0,PH)); thick=int(rng.uniform(2,7)); 
        base[y:y+thick,:,:]+=rng.normal(0,1.8,(1,PW,3))
    base=np.clip(base,0,255)
    img=Image.fromarray(np.dstack([base.astype(np.uint8),np.full((PH,PW),255,np.uint8)]),"RGBA")
    # vector overpaint: peeled patches, cracks, a few bricks
    setup(W,H,S); layer=Image.new("RGBA",(ic.W,ic.H),(0,0,0,0)); use(layer)
    # irregular peeled plaster patches (undercoat darker, top lighter)
    patches=[
      ([(18,118),(42,106),(61,124),(58,174),(77,196),(64,238),(78,276),(56,306),(60,354),(36,372),(22,348),(28,286),(14,238),(24,190),(12,152)],(207,166,121),(229,199,161)),
      ([(444,132),(471,142),(479,186),(469,238),(482,276),(473,318),(481,366),(466,401),(448,386),(444,332),(455,276),(442,228),(450,184)],(206,162,115),(230,200,161)),
      ([(758,112),(805,104),(827,118),(838,148),(821,166),(831,196),(798,213),(776,197),(752,203),(733,177),(742,151),(724,135)],(201,155,110),(225,190,148)),
      ([(1028,306),(1068,296),(1104,306),(1132,332),(1124,365),(1140,399),(1118,428),(1080,442),(1042,428),(1020,396),(1028,362),(1008,338)],(199,148,104),(226,190,145)),
      ([(1164,144),(1202,137),(1230,152),(1244,190),(1228,222),(1240,254),(1213,276),(1184,264),(1160,230),(1169,190),(1152,164)],(203,155,108),(230,196,151)),
      ([(626,322),(656,314),(680,327),(675,351),(656,366),(636,356),(626,340)],(200,151,106),(227,192,148)),
      ([(936,442),(984,436),(1004,452),(993,479),(957,489),(918,482),(906,458)],(198,148,102),(223,186,142)),
      ([(248,54),(291,48),(313,61),(305,85),(275,92),(250,80)],(202,155,110),(228,192,150)),
    ]
    for pts,under,topc in patches:
        sp=ic.smooth(pts,True,2)
        ic.shape(sp,under,INK,3.4,True)
        inner=ic.smooth([(x*0.96+64*0.04,y*0.96+10*0.04) for x,y in pts],True,2)
        # lighter central plaster patch, shifted slightly up-left
        shifted=ic.smooth([(x*0.78+(min(p[0] for p in pts)+18)*0.22, y*0.78+(min(p[1] for p in pts)+10)*0.22) for x,y in pts],True,2)
        ic.shape(shifted,topc,None,0,True)
        # rim highlight and inner shadow strokes
        ic.line(sp[:max(2,len(sp)//3)],(245,212,166),2.0,iters=0)
        q=len(sp)//2
        ic.line(sp[q:q+max(2,len(sp)//5)],(135,86,55),2.0,iters=0)
        # hatch marks in undercoat
        for k in range(5):
            hx=min(x for x,y in pts)+rng.uniform(4,28); hy=min(y for x,y in pts)+rng.uniform(18,60)
            ic.line([(hx,hy),(hx+8,hy+12)],(158,112,80),1.2,iters=0)
    # exposed timber/brick patch inside one peel
    for (bx,by,bw,bh) in [(1052,346,34,15),(1088,351,30,14),(1069,366,32,14),(1100,381,28,12)]:
        ic.shape([(bx,by),(bx+bw,by-2),(bx+bw+2,by+bh),(bx-3,by+bh+2)],(175,84,52),INK,1.8,True)
        ic.line([(bx+4,by+5),(bx+bw-4,by+3)],(126,57,39),1.2)
    # cracks radiating
    cracks=[
      [(42,106),(34,84),(48,64),(38,42),(51,24),(45,8)],
      [(64,238),(92,251),(118,243),(139,265),(162,262),(184,284)],
      [(471,142),(494,131),(512,146),(532,130),(550,143)],
      [(471,320),(496,333),(514,358),(534,351)],
      [(782,112),(768,91),(780,68),(766,45),(778,22)],
      [(1052,317),(1030,303),(1010,313),(990,291),(966,296)],
      [(1124,399),(1150,409),(1162,431),(1192,442),(1216,465)],
      [(1228,222),(1250,232),(1262,250)],
      [(1164,161),(1141,169),(1123,158)],
    ]
    for cr in cracks:
        ic.line(cr,(96,57,35),2.4,iters=2)
        if rng.random()<0.8:
            mid=cr[len(cr)//2]
            ic.line([mid,(mid[0]+rng.uniform(-30,30),mid[1]+rng.uniform(12,40)),(mid[0]+rng.uniform(0,40),mid[1]+rng.uniform(35,70))],(112,68,41),1.5,iters=2)
    # small hairline cracks
    for _ in range(14):
        x0=rng.uniform(0,W); y0=rng.uniform(110,H-30)
        pts=[(x0,y0),(x0+rng.uniform(-35,35),y0+rng.uniform(15,40)),(x0+rng.uniform(-60,60),y0+rng.uniform(40,80))]
        ic.line(pts,(128,79,47),1.2,iters=2)
    layer=ic.finish(layer,seed=33)
    img.alpha_composite(layer)
    # water streaks / drips — semi-transparent, natural vertical runs
    dmg=np.zeros((PH,PW),np.float32); rng2=np.random.default_rng(7)
    for i in range(26):
        x=float(rng2.uniform(0,PW)); y0=float(rng2.uniform(-40,120)); ln=float(rng2.uniform(80,360)); wd=float(rng2.uniform(5,24))
        col=(1.0,0.55,0.22)
    # do streaks with cv2 on RGBA overlay for proper alpha
    overlay=Image.new("RGBA",(PW,PH),(0,0,0,0)); od=ImageDraw.Draw(overlay)
    for i in range(26):
        x=int(rng2.uniform(0,PW)); y0=int(rng2.uniform(-60,140)); ln=int(rng2.uniform(90,380)); wd=int(rng2.uniform(6,26))
        col=(75,45,28,int(rng2.uniform(18,42)))
        pts=[(x,y0),(x+int(rng2.uniform(-12,12)),y0+ln//2),(x+int(rng2.uniform(-20,20)),y0+ln)]
        od.line(pts,fill=col,width=wd)
        od.ellipse([x-wd//2,y0+ln-wd//2,x+wd//2,y0+ln+wd//2],fill=col)
    overlay=overlay.filter(ImageFilter.GaussianBlur(5))
    img.alpha_composite(overlay)
    # subtle whole-wall paper grain and warm vignette
    arr=np.array(img).astype(np.float32); arr[...,:3]=np.clip(arr[...,:3]*1.015+np.array([4,1,-2])[None,None,:],0,255)
    img=Image.fromarray(arr.astype(np.uint8),"RGBA")
    res=img.resize((W,H),Image.LANCZOS)
    res.save(os.path.join(OUT,"wallpaper_0.png"))
    return res
# ============ VINES (5 growth levels, transparent overlay 1280x720) ============
def vine_leaf_colors(rng):
    cols=[(124,138,63),(95,118,53),(150,151,75),(86,96,44),(160,128,66),(110,130,70)]
    return cols[int(rng.integers(0,len(cols)))]
def draw_grape_cluster(rng,x,y,size=1.0,down=True):
    # bunch of purple grapes with ink contours
    rad=6.2*size
    rows=[4,4,3,2,1] if size>=0.9 else [3,3,2,1]
    yd=0; made=0
    for ri,count in enumerate(rows):
        for j in range(count):
            gx=x+(j-(count-1)/2)*rad*1.65+rng.uniform(-1.2,1.2)
            gy=y+ri*rad*1.45+rng.uniform(-1.0,1.0)
            col=(91,42,68) if (ri+j)%3 else (122,63,93)
            if rng.random()<0.2: col=(78,35,55)
            ic.blob(gx,gy,rad,rad*0.94,col,INK,2.4)
            ic.blob(gx-rad*0.32,gy-rad*0.35,rad*0.26,rad*0.2,(176,119,155),None,0)
            made+=1
    # small stem at top
    ic.line([(x,y-rad*1.2),(x+rng.uniform(-6,6),y-rad*2.8)],(78,49,31),2.8,iters=1)
def add_tendril(rng,x,y,ang):
    pts=[]
    for k in range(16):
        r=2.0+k*0.5
        a=ang+k*0.55
        pts.append((x+math.cos(a)*r, y+math.sin(a)*r))
    ic.line(pts,(89,55,34),1.8,iters=0)
def draw_vine_branch(layer, rng, points, leaf_count, clusters=(), leaf_scale=1.0, tendrils=0, avoid=None):
    # stem
    ic.line(points,INK,7.0,iters=2)
    ic.line(points,(102,64,38),3.6,iters=2)
    # smoother sample path for leaves
    sp=ic.smooth(points,False,3)
    # cumulative length
    seglen=[]; total=0
    for i in range(len(sp)-1):
        d=math.hypot(sp[i+1][0]-sp[i][0],sp[i+1][1]-sp[i][1]); seglen.append(d); total+=d
    def at(t):
        d=t*total; acc=0
        for i,l in enumerate(seglen):
            if acc+l>=d or i==len(seglen)-1:
                k=(d-acc)/max(l,1e-6); k=min(max(k,0),1)
                x=sp[i][0]+(sp[i+1][0]-sp[i][0])*k; y=sp[i][1]+(sp[i+1][1]-sp[i][1])*k
                ang=math.atan2(sp[i+1][1]-sp[i][1],sp[i+1][0]-sp[i][0])
                return x,y,ang
            acc+=l
    # clusters
    for frac,size in clusters:
        cx,cy,ang=at(min(max(frac+rng.uniform(-0.03,0.03),0.05),0.95))
        off=16*size
        gx=cx+math.cos(ang+math.pi/2)*off; gy=cy+math.sin(ang+math.pi/2)*off
        if avoid and avoid(gx,gy): continue
        draw_grape_cluster(rng,gx,gy,size)
    # leaves
    for i in range(leaf_count):
        t=(i+rng.uniform(0.2,0.8))/max(1,leaf_count)
        x,y,ang=at(min(max(t,0.02),0.98))
        side=1 if i%2 else -1
        off=rng.uniform(10,24)*leaf_scale
        lx=x+math.cos(ang+side*math.pi/2)*off
        ly=y+math.sin(ang+side*math.pi/2)*off
        if avoid and avoid(lx,ly): continue
        # leaf points generally downward/outwards
        la=side*rng.uniform(0.5,1.25)+ang*0.35+rng.uniform(-0.3,0.3) if False else (0 if False else rng.uniform(-0.5,0.5))
        if rng.random()<0.5: la=la+math.pi*0.0
        # rotate to hang down: angle around 0 down, but alternate sides pointing sideways
        la=rng.uniform(-1.15,1.15)
        ic.leaf(lx,ly,rng.uniform(20,33)*leaf_scale,rng.uniform(7,11)*leaf_scale,la,vine_leaf_colors(rng),True,INK,2.6)
        # little petiole
        ic.line([(x,y),(lx,ly)],(84,52,32),1.6,iters=0)
    for k in range(tendrils):
        tx,ty,ang=at(rng.uniform(0.15,0.85))
        if avoid and avoid(tx,ty): continue
        add_tendril(rng,tx,ty,ang+rng.uniform(-1,1))
def avoid_hall(x,y):
    # keep window glass, sign centre and chandelier bulbs readable
    if 78<=x<=422 and 128<=y<=394: return True
    if 446<=x<=744 and 146<=y<=214: return True
    if 640<=x<=890 and 90<=y<=280: return True
    return False
def vines_asset():
    W,H=1280,720; S=2
    specs={
      0:[
        ([(-20,92),(56,72),(128,70),(196,84),(254,104),(300,116)],7,[],1.0,1),
        ([(1100,-8),(1150,44),(1210,58),(1284,84)],4,[],0.9,0),
      ],
      1:[
        ([(-20,92),(60,68),(140,74),(220,56),(300,72),(384,62),(470,84),(528,70)],14,[(0.74,0.7)],1.0,2),
        ([(950,-8),(1020,42),(1100,55),(1180,40),(1250,58),(1288,80)],10,[(0.58,0.65)],1.0,1),
        ([(30,112),(22,170),(34,228),(28,278)],4,[],0.9,0),
      ],
      2:[
        ([(-20,92),(64,64),(150,74),(240,54),(330,72),(420,58),(510,78),(590,66)],19,[(0.45,0.75),(0.8,0.7)],1.0,3),
        ([(938,-10),(1010,44),(1090,54),(1170,40),(1240,56),(1288,82)],16,[(0.4,0.7),(0.68,0.8)],1.0,2),
        ([(26,108),(20,160),(30,212),(24,264),(36,306)],7,[(0.6,0.6)],0.95,1),
        ([(1250,56),(1262,130),(1252,196),(1264,260),(1256,318)],8,[(0.55,0.7)],0.95,1),
      ],
      3:[
        ([(-20,90),(60,60),(142,72),(225,50),(312,68),(398,52),(482,72),(560,58),(616,40)],24,[(0.38,0.8),(0.7,0.75)],1.0,3),
        ([(920,-10),(995,44),(1074,54),(1152,38),(1226,54),(1288,82)],22,[(0.38,0.75),(0.64,0.8),(0.86,0.7)],1.0,3),
        ([(22,106),(18,160),(28,215),(20,272),(32,330),(26,376)],10,[(0.55,0.65),(0.84,0.55)],0.95,2),
        ([(1256,56),(1266,120),(1255,184),(1268,250),(1258,312),(1270,370),(1262,414)],12,[(0.4,0.7),(0.66,0.8),(0.9,0.55)],0.95,2),
        ([(456,120),(450,154),(460,190)],4,[],0.8,0),
        ([(760,220),(770,280),(766,340),(778,400)],7,[(0.46,0.6)],0.85,1),
      ],
      4:[
        ([(-20,88),(58,58),(140,70),(222,48),(308,66),(394,50),(478,70),(552,56),(620,38)],30,[(0.3,0.85),(0.52,0.7),(0.76,0.8)],1.05,4),
        ([(916,-12),(990,42),(1068,52),(1148,36),(1222,52),(1286,80)],28,[(0.3,0.75),(0.52,0.85),(0.72,0.7),(0.9,0.65)],1.05,4),
        ([(20,104),(16,158),(26,212),(18,268),(30,326),(22,374),(34,420)],13,[(0.42,0.65),(0.66,0.7),(0.88,0.55)],1.0,2),
        ([(1256,54),(1266,118),(1254,180),(1268,246),(1258,308),(1270,368),(1262,412),(1272,460),(1264,500)],16,[(0.3,0.75),(0.52,0.7),(0.72,0.8),(0.92,0.55)],1.0,3),
        ([(454,118),(448,150),(458,188),(454,220)],5,[],0.85,1),
        ([(762,214),(772,274),(766,334),(780,394),(770,446)],9,[(0.42,0.6),(0.72,0.65)],0.9,1),
        ([(1284,560),(1250,600),(1210,620),(1170,650),(1130,660)],8,[(0.35,0.6)],0.95,1),
        ([(132,104),(170,142),(210,150),(250,178)],6,[(0.6,0.55)],0.9,1),
      ],
    }
    outs=[]
    for lv,branches in specs.items():
        img=setup(W,H,S); rng=np.random.default_rng(700+lv)
        # draw back-to-front: vines/specs order
        for (points,leaf_count,clusters,leaf_scale,tendrils) in branches:
            draw_vine_branch(img,rng,points,leaf_count,clusters,leaf_scale,tendrils,avoid_hall)
        img=finish(img,seed=800+lv,down=(W,H))
        img.save(os.path.join(OUT,f"vine_{lv}.png"))
        outs.append(img)
    return outs
def main():
    window_asset(); wallpaper0_asset(); vines_asset(); print("hall assets done")
if __name__=="__main__": main()
