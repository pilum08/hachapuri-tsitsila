# -*- coding: utf-8 -*-
"""Minigame art: raw khinkali, flame, pot/cauldron overlays, painted oven, dough and rolling pin."""
import os, sys, math, numpy as np, cv2
sys.path.insert(0, os.path.dirname(__file__))
try:
    import icons_gen as ic
except ImportError:
    import icons as ic
from PIL import Image, ImageDraw, ImageFilter
INK=ic.INK; INK2=ic.INK2; GOLD=ic.GOLD; GOLD_L=ic.GOLD_L; CREAM=ic.CREAM; LIGHT=ic.LIGHT
OUT=os.path.join(os.path.dirname(__file__),"out","minigame"); os.makedirs(OUT,exist_ok=True)
def setup(w,h,s=3):
    ic.S=s; ic.CW=w; ic.CH=h; ic.W=w*s; ic.H=h*s
    img=Image.new("RGBA",(ic.W,ic.H),(0,0,0,0)); ic.CUR=img; ic.DRAW=ImageDraw.Draw(img,"RGBA"); return img, s
def finish(img,down,seed=1): return ic.finish(img,seed).resize(down,Image.LANCZOS)
def cut_ellipse_alpha(img, cx,cy,rx,ry, S):
    arr=np.array(img); mask=np.zeros(arr.shape[:2],np.uint8)
    cv2.ellipse(mask,(int(cx*S),int(cy*S)),(int(rx*S),int(ry*S)),0,0,360,255,-1,cv2.LINE_AA)
    arr[...,3][mask>0]=0
    return Image.fromarray(arr,"RGBA")
# ---------------- raw khinkali ----------------
def raw_khinkali():
    S=3; w=h=256; img,s=setup(w,h,S)
    # shadow
    ic.blob(128,224,79,12,(30,15,10,85),None,0)
    # body bag
    body=ic.smooth([(62,196),(56,168),(66,137),(88,117),(108,105),(120,90),(120,72),(110,57),(111,43),(122,31),(137,24),(151,33),(158,48),(147,60),(148,77),(153,93),(174,104),(193,123),(202,151),(198,185),(179,207),(150,217),(112,218),(82,211)],True,3)
    ic.shape(body,(233,207,168),INK,6.4,True)
    # shading on right
    ic.shape(ic.smooth([(158,102),(177,116),(189,143),(188,176),(172,199),(158,206),(170,173),(168,140)],True,2),(212,180,136),None,0)
    # creases / pleats
    for pts,col in [
        ([(120,182),(108,160),(110,131),(120,113),(124,93)],(150,82,48)),
        ([(136,183),(143,160),(140,133),(132,113),(130,94)],(150,82,48)),
        ([(100,183),(81,162),(78,137),(94,118),(110,112)],(163,96,58)),
        ([(158,185),(177,165),(183,142),(168,121),(151,113)],(137,74,43)),
        ([(128,188),(126,158),(127,132),(128,111)],(169,105,66)),
        ([(111,201),(92,190),(74,167)],(190,136,91)),
        ([(145,204),(167,192),(187,170)],(195,142,96)),
    ]:
        ic.line(pts,col,3.4,iters=2)
    # knot top (twisted)
    ic.shape([(105,57),(111,38),(124,27),(137,25),(152,35),(158,51),(156,63),(144,56),(136,66),(126,57),(116,67),(110,63)],(239,214,175),INK,5.2,True,2)
    ic.line([(115,53),(129,44),(143,50)],(166,113,77),3.4,iters=2)
    ic.line([(132,33),(141,41),(145,53)],(166,113,77),3.0,iters=2)
    # highlights and flour dust
    for (pts,col,wd) in [([(78,150),(89,127),(105,114)],(251,235,207),5.0), ([(91,181),(80,165)],(248,228,196),3.4), ([(160,208),(177,193)],(247,226,194),2.8)]:
        ic.line(pts,col,wd,iters=2)
    rng=np.random.default_rng(3)
    for _ in range(18):
        a=rng.uniform(0,2*math.pi); rr=rng.uniform(0.2,1.0)
        ic.blob(128+math.cos(a)*92*rr, 192+math.sin(a)*44*rr, rng.uniform(1.2,3.0), rng.uniform(1.1,2.4), (252,238,213), None, 0)
    res=finish(img,(256,256),seed=41); res.save(os.path.join(OUT,"khinkali_raw.png")); return res
# ---------------- flame ----------------
def flame_asset():
    S=3; w,h=112,156; img,s=setup(w,h,S)
    def layer(fill,pts,outline=None,ow=0):
        ic.shape(ic.smooth(pts,True,3),fill,outline,ow,True)
    # outer flame
    outer=[(56,150),(34,133),(28,112),(36,95),(24,79),(34,59),(46,67),(43,41),(56,20),(62,38),(68,12),(82,37),(78,57),(91,67),(86,50),(99,73),(88,95),(101,116),(90,135),(70,151)]
    ic.shape(ic.smooth(outer,True,3),(183,61,36),(73,31,20),5.2,True)
    mid=[(57,145),(43,129),(39,111),(48,96),(40,82),(49,65),(57,77),(59,44),(68,63),(74,32),(82,62),(80,82),(91,90),(83,108),(91,128),(82,141),(69,146)]
    ic.shape(ic.smooth(mid,True,3),(229,113,45),None,0,True)
    core=[(59,141),(50,126),(51,113),(58,102),(64,87),(73,100),(75,82),(82,104),(87,117),(83,133),(73,142)]
    ic.shape(ic.smooth(core,True,3),(248,190,78),None,0,True)
    ic.shape(ic.smooth([(65,137),(61,124),(65,111),(70,121),(72,134)],True,2),(255,231,172),None,0,True)
    # sparks
    ic.blob(30,44,3.2,4.8,(236,139,55),INK,2.0); ic.blob(90,61,2.6,4.0,(236,139,55),INK,2.0); ic.blob(44,24,2.6,3.4,(244,180,78),INK,1.8)
    res=finish(img,(112,156),seed=42); res.save(os.path.join(OUT,"flame.png")); return res
# ---------------- pot overlay (metal) ----------------
def pot_overlay():
    # mapping for reference half_w=200: u=(x-cx)/W, v=(y-cy)/W. Texture 496x192, origin u=-1.24, v=-0.40.
    S=3; w,h=496,192; img,s=setup(w,h,S)
    def P(u,v): return [(u+1.24)*200.0,(v+0.40)*200.0]
    def pts_uv(pairs): return [P(u,v) for u,v in pairs]
    W=200.0; hh=0.62
    # handles (drawn first, behind body)
    for side in (-1,1):
        cu=side*(1.0+4/W); cvv=0.0; rad=34.0/W
        arc=[]
        if side<0: a0,a1=math.radians(60),math.radians(300)
        else: a0,a1=math.radians(-120),math.radians(120)
        for k in range(19):
            a=a0+(a1-a0)*k/18
            arc.append(P(cu+math.cos(a)*rad, cvv+math.sin(a)*rad))
        ic.line(arc,INK,16.0/S*S,iters=0)  # width in logical px; ic scales by S
        ic.line(arc,(168,108,62),10.0,iters=0)
        ic.line(arc,(224,169,98),3.0,iters=0)
    # body silhouette (u,v)
    body_uv=[(-1.0,-0.1612),(-0.94,-0.1612+0.62*0.55)]
    for k in range(9):
        a=math.pi-math.pi*k/8.0
        body_uv.append((math.cos(a)*0.86, -0.1612+0.62*(0.62+0.36*math.sin(a))))
    body_uv += [(0.94,-0.1612+0.62*0.55),(1.0,-0.1612)]
    ic.shape(pts_uv(body_uv),(101,62,45),INK,6.2,True,2)
    # body shading and hammered look
    ic.shape(pts_uv([(-0.9,0.02),(-0.75,0.10),(-0.62,0.33),(-0.72,0.38),(-0.89,0.22)]),(148,95,62),None,0,True,2)
    ic.shape(pts_uv([(0.35,0.16),(0.78,0.09),(0.9,0.23),(0.72,0.39),(0.42,0.4)]),(67,40,30),None,0,True,2)
    # horizontal band and rivets
    band=[]
    for k in range(17):
        u=-0.84+1.68*k/16
        band.append((u, 0.18+0.06*math.cos(u*math.pi*0.9)))
    ic.line(pts_uv(band),(199,145,78),3.4,iters=0)
    ic.line(pts_uv([(u,v+0.008) for u,v in band]),(62,37,27),1.4,iters=0)
    for (u,v) in [(-0.72,0.28),(-0.5,0.34),(-0.24,0.37),(0.05,0.37),(0.32,0.35),(0.58,0.31),(0.79,0.25)]:
        ic.blob(*P(u,v),3.6,3.6,(209,156,82),INK,1.8)
        ic.blob(P(u,v)[0]-1.0,P(u,v)[1]-1.0,1.2,1.2,(249,218,150),None,0)
    # rim ring
    rim_uv_center=(0.0,-0.1612-0.025)
    rim_outer=[(rim_uv_center[0]+math.cos(2*math.pi*k/48)*1.025, rim_uv_center[1]+math.sin(2*math.pi*k/48)*(0.62*0.34)) for k in range(48)]
    ic.shape(pts_uv(rim_outer),(160,104,60),INK,5.8,True,2)
    rim_inner=[(math.cos(2*math.pi*k/48)*0.90, -0.1612-0.005+math.sin(2*math.pi*k/48)*(0.62*0.28)) for k in range(48)]
    ic.shape(pts_uv(rim_inner),(206,146,82),INK,3.4,True,2)
    # top highlights on rim
    ic.line(pts_uv([(-0.8,-0.26),(-0.35,-0.295),(0.15,-0.29)]),(244,204,138),3.0,iters=2)
    ic.line(pts_uv([(-0.86,-0.19),(-0.4,-0.22),(0.1,-0.225)]),(119,73,43),2.0,iters=2)
    res=finish(img,(w,h),seed=43)
    # cut water opening (same centre/radii as code water)
    hole_c=P(0.0,-0.1612+4/W); res=cut_ellipse_alpha(res,hole_c[0],hole_c[1],(W-22),0.62*0.25*W,S=1) if False else res
    # Since res is now downsampled, cut using final texture coords: center (248, (v+0.40)*200 for v=-0.1412) = (248, 51.76), rx=178, ry=31
    res=cut_ellipse_alpha(res,248.0,(-0.1412+0.40)*200.0,178.0,0.62*0.25*200.0,1)
    res.save(os.path.join(OUT,"pot_overlay.png")); return res
# ---------------- pot_dish cauldron overlay (clay) ----------------
def cauldron_overlay():
    # bbox u in [-1.28,1.28], v in [-0.36,0.52]; texture 512x176, ref W=200
    S=3; w,h=512,176; img,s=setup(w,h,S)
    def P(u,v): return [(u+1.28)*200.0,(v+0.36)*200.0]
    def pts_uv(pairs): return [P(u,v) for u,v in pairs]
    W=200.0; hh=0.6
    # handles
    for side in (-1,1):
        cu=side*(1.0+6/W); cvv=-0.12+0.3*hh; rad=38.0/W
        a0,a1=(math.radians(60),math.radians(300)) if side<0 else (math.radians(-120),math.radians(120))
        arc=[P(cu+math.cos(a0+(a1-a0)*k/18)*rad, cvv+math.sin(a0+(a1-a0)*k/18)*rad) for k in range(19)]
        ic.line(arc,INK,17.0,iters=0); ic.line(arc,(152,82,50),11.0,iters=0); ic.line(arc,(210,137,82),3.0,iters=0)
    rim_y=-0.12
    body_uv=[(-1.0,rim_y),(-0.97,rim_y+hh*0.5)]
    for k in range(11):
        a=math.pi-math.pi*k/10.0
        body_uv.append((math.cos(a)*0.86, rim_y+hh*(0.6+0.4*math.sin(a))))
    body_uv += [(0.97,rim_y+hh*0.5),(1.0,rim_y)]
    ic.shape(pts_uv(body_uv),(150,80,50),INK,6.2,True,2)
    # shading, clay texture bands
    ic.shape(pts_uv([(-0.9,rim_y+0.04),(-0.74,rim_y+0.12),(-0.62,rim_y+0.37),(-0.78,rim_y+0.38),(-0.92,rim_y+0.22)]),(197,124,80),None,0,True,2)
    ic.shape(pts_uv([(0.38,rim_y+0.16),(0.8,rim_y+0.1),(0.91,rim_y+0.24),(0.72,rim_y+0.39),(0.42,rim_y+0.41)]),(104,51,33),None,0,True,2)
    # dark horizontal hatching
    for i in range(7):
        u0=-0.55+i*0.16; v0=rim_y+0.18
        ic.line(pts_uv([(u0,v0),(u0+0.3,v0+0.12)]),(111,55,34),1.4,iters=0)
    # gold ornament row (like code)
    for i in range(5):
        u=-0.46+i*0.23; v=rim_y+hh*0.78
        ic.blob(*P(u,v),6.5,6.5,(232,187,98),INK,2.2)
        ic.blob(P(u,v)[0]-1.5,P(u,v)[1]-1.5,2.0,2.0,(250,227,171),None,0)
    # rim
    rimc=(0.0,rim_y-4/W)
    outer=[(rimc[0]+math.cos(2*math.pi*k/48)*1.03, rimc[1]+math.sin(2*math.pi*k/48)*0.62*0.31) for k in range(48)]
    ic.shape(pts_uv(outer),(141,73,46),INK,5.6,True,2)
    inner=[(math.cos(2*math.pi*k/48)*0.91, rim_y+math.sin(2*math.pi*k/48)*0.62*0.25) for k in range(48)]
    ic.shape(pts_uv(inner),(204,138,86),INK,3.2,True,2)
    ic.line(pts_uv([(-0.8,rim_y-0.14),(-0.3,rim_y-0.18),(0.2,rim_y-0.175)]),(241,194,131),2.8,iters=2)
    res=finish(img,(w,h),seed=44)
    # cut soup opening: center v=rim_y+3/200=-0.105, radii u=0.88, v=0.6*0.23=0.138
    cx=(0+1.28)*200; cy=(-0.105+0.36)*200
    res=cut_ellipse_alpha(res,cx,cy,0.88*200,0.138*200,1)
    res.save(os.path.join(OUT,"cauldron_overlay.png")); return res
# ---------------- dough & rolling pin ----------------
def dough_asset():
    S=3; w,h=512,480; img,s=setup(w,h,S)
    ic.blob(256,254,222,204,(30,15,10,80),None,0)
    blob=ic.smooth([(256,444),(164,432),(93,391),(59,327),(57,252),(89,175),(151,112),(230,80),(310,78),(383,102),(441,157),(467,225),(470,300),(444,369),(382,418),(315,438)],True,2)
    ic.shape(blob,(241,219,180),INK,10.0,True)
    # inner shading
    ic.shape(ic.smooth([(326,104),(400,129),(447,192),(462,279),(440,353),(384,405),(304,426),(343,356),(360,270),(351,178)],True,2),(224,192,146),None,0,True,2)
    for pts in [[(150,154),(204,186),(240,250),(231,320)], [(330,133),(299,200),(306,278),(340,345)], [(108,246),(142,269),(176,276)], [(392,240),(360,265),(350,314)], [(182,380),(240,404),(309,406)]]:
        ic.line(pts,(203,172,124),5.0,iters=2)
    ic.line([(105,243),(137,152),(204,112),(263,98)],(252,237,208),6.0,iters=2)
    rng=np.random.default_rng(5)
    for _ in range(42):
        a=rng.uniform(0,2*math.pi); rr=rng.uniform(0.2,0.98)
        x=256+math.cos(a)*205*rr; y=258+math.sin(a)*190*rr
        ic.blob(x,y,rng.uniform(2.2,5.2),rng.uniform(2.0,4.6),(252,240,218),None,0)
    res=finish(img,(w,h),seed=45); res.save(os.path.join(OUT,"dough_round.png")); return res
def rolling_pin():
    S=3; w,h=560,120; img,s=setup(w,h,S)
    # handles
    for side in (-1,1):
        cx=280+side*228
        ic.shape(ic.smooth([(cx-32,40),(cx+32,40),(cx+38,60),(cx+32,80),(cx-32,80),(cx-38,60)],True,2),(112,64,37),INK,5.0,True)
        ic.line([(cx-20,53),(cx+20,53)],(196,126,77),3.6,iters=2)
    # barrel
    shape=ic.smooth([(76,36),(100,26),(460,26),(484,36),(490,60),(484,84),(460,94),(100,94),(76,84),(70,60)],True,2)
    ic.shape(shape,(174,101,58),INK,5.4,True)
    ic.shape([(80,44),(100,34),(460,34),(480,44),(483,60),(460,52),(100,52),(77,60)],(196,124,73),None,0,True,2)
    ic.shape([(76,66),(100,72),(460,72),(484,66),(483,82),(460,88),(100,88),(77,82)],(132,72,43),None,0,True,2)
    for x0 in (130,190,250,310,370,430):
        ic.line([(x0,34),(x0-2,87)],(128,68,40),2.6,iters=1)
    ic.line([(102,42),(200,40),(330,40),(452,40)],(240,196,144),3.2,iters=2)
    res=finish(img,(w,h),seed=46); res.save(os.path.join(OUT,"rolling_pin.png")); return res
# ---------------- painted oven ----------------
def cut_poly_alpha(img, pts, S):
    arr=np.array(img); mask=np.zeros(arr.shape[:2],np.uint8)
    cv2.fillPoly(mask,[np.array([[int(x*S),int(y*S)] for x,y in pts],np.int32)],255)
    arr[...,3][mask>0]=0
    return Image.fromarray(arr,"RGBA")
def oven_asset():
    W,H=688,564; S=2; img,s=setup(W,H,S)
    rng=np.random.default_rng(15)
    # outer oven body
    body=ic.smooth([(18,36),(60,18),(628,18),(670,36),(680,84),(680,546),(664,556),(24,556),(8,546),(8,84)],True,2)
    ic.shape(body,(154,73,47),INK,8.0,True)
    # top lintel / beam
    ic.shape(ic.smooth([(12,40),(64,18),(624,18),(676,40),(678,84),(12,84)],True,2),(103,54,38),INK,6.0,True)
    ic.line([(34,46),(220,38),(450,38),(654,46)],(170,104,67),4.0,iters=2)
    for x0 in (76,190,310,430,550,642):
        ic.blob(x0,61,5.5,5.5,(217,169,83),INK,2.4); ic.blob(x0-1.5,59.5,1.8,1.8,(247,222,160),None,0)
    # brick field
    brick_cols=[(196,109,67),(178,87,52),(209,128,82),(162,75,45),(186,96,59),(202,116,72)]
    for row in range(7):
        y=94+row*62
        for col in range(7):
            x=-30+col*108+(52 if row%2 else 0)
            colr=brick_cols[int(rng.integers(0,len(brick_cols)))]
            ic.shape(ic.smooth([(x+4,y+4),(x+98,y+2),(x+104,y+52),(x+8,y+58)],True,1),colr,(89,45,29),3.2,True)
            # highlight stroke
            ic.line([(x+12,y+14),(x+58,y+11)],(235,166,110),2.4,iters=1)
            if rng.random()<0.35:
                ic.line([(x+70,y+15),(x+86,y+12),(x+93,y+28)],(123,62,40),1.8,iters=2)
    # inner dark arch recess (opaque) with stone frame
    outer_arch=ic.smooth([(72,502),(72,300),(92,214),(142,156),(214,118),(344,102),(474,118),(546,156),(596,214),(616,300),(616,502)],True,3)
    ic.shape(outer_arch,(190,138,88),INK,6.0,True)
    # stone blocks on ring
    for (x,y) in [(86,330),(90,250),(128,184),(190,140),(270,110),(344,102),(418,110),(498,140),(560,184),(598,250),(602,330),(602,430),(88,430)]:
        ic.blob(x,y,14,9,(219,173,116),INK,2.8,rot=rng.uniform(-0.4,0.4))
        ic.line([(x-9,y+2),(x+6,y+4)],(136,89,51),2.0,iters=1)
    # dark soot shading along the inner top edge (opaque warm tones)
    for k in range(3):
        ic.blob(344,112+k*11,210-k*36,10,(96,57,40) if k==0 else (74,42,31),None,0)
    # cut the oven mouth
    hole=ic.smooth([(98,498),(98,304),(116,228),(160,176),(224,142),(344,130),(464,142),(528,176),(572,228),(590,304),(590,498)],True,3)
    img=cut_poly_alpha(img,hole,S); s=ic.S; ic.CUR=img; ic.DRAW=ImageDraw.Draw(img,"RGBA")
    # dark inner edge line of the opening
    ic.line(hole+(hole[0:1]),INK2,6.0,iters=0,closed=False)
    # subtle warm light spill around opening
    spill=Image.new("RGBA",(W*S,H*S),(0,0,0,0)); ds=ImageDraw.Draw(spill)
    for k in range(4):
        ds.ellipse([(118+k*8)*S,(168+k*10)*S,(570-k*8)*S,(508-k*4)*S],outline=(236,161,85,40),width=5*S)
    spill=spill.filter(ImageFilter.GaussianBlur(6*S)); img.alpha_composite(spill); ic.CUR=img; ic.DRAW=ImageDraw.Draw(img,"RGBA")
    # base plinth
    ic.shape(ic.smooth([(10,504),(678,504),(682,548),(668,558),(20,558),(6,548)],True,2),(118,64,46),INK,5.4,True)
    for x in range(40,660,92):
        ic.line([(x,514),(x,550)],(76,40,29),2.6,iters=0)
    ic.line([(22,520),(656,520)],(194,124,78),3.0,iters=0)
    # brass bar under the mouth
    ic.shape(ic.smooth([(268,536),(420,536),(424,548),(264,548)],True,2),(202,150,70),INK,3.4,True)
    ic.blob(262,542,7,7,(229,190,104),INK,2.4); ic.blob(426,542,7,7,(229,190,104),INK,2.4)
    # hanging spoon at right
    ic.line([(636,116),(632,200),(620,300)],(71,40,27),5.0,iters=2)
    ic.blob(617,318,22,30,(184,120,71),INK,4.0,rot=-0.25)
    ic.blob(617,318,14,21,(214,152,91),None,0,rot=-0.25)
    # dry herbs hanging left
    for k in range(5):
        ic.line([(34+k*7,118),(42+k*8,196)],(109,124,63),3.6,iters=1)
        for j in range(5):
            ic.leaf(38+k*8+j*3,120+j*15,17,5,0.3*rng.uniform(-1,1),ic.GREEN if k%2 else ic.GREEN_L,False,INK,1.8)
    # finish
    res=finish(img,(W,H),seed=47); res.save(os.path.join(OUT,"oven.png")); return res
def main():
    raw_khinkali(); flame_asset(); pot_overlay(); cauldron_overlay(); dough_asset(); rolling_pin(); oven_asset(); print("minigame art done")
if __name__=="__main__": main()
