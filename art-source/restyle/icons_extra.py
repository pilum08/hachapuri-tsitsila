# -*- coding: utf-8 -*-
import os, sys, math, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import icons as ic
OUT = os.path.join(os.path.dirname(__file__),"out","ingredients"); os.makedirs(OUT, exist_ok=True)
ic.S=4; ic.CW=128; ic.CH=128; ic.W=512; ic.H=512
INK=ic.INK; GREEN=ic.GREEN; GREEN_L=ic.GREEN_L; GREEN_D=ic.GREEN_D; GOLD=ic.GOLD; CREAM=ic.CREAM
def newimg():
    img=Image_new(); ic.CUR=img; ic.DRAW=ImageDraw_new(img); return img
from PIL import Image as PILImage, ImageDraw as PILImageDraw
def Image_new(): return PILImage.new("RGBA",(ic.W,ic.H),(0,0,0,0))
def ImageDraw_new(img): return PILImageDraw.Draw(img,"RGBA")
def finish(img,seed): return ic.finish(img,seed).resize((128,128),PILImage.LANCZOS)
def save(img,slug): finish(img,0).save(os.path.join(OUT,slug+".png"))
def ic_rice():
    img=newimg(); ic.shadow()
    ic.bowl(64,70,43,28,(191,132,84))
    ic.shape(ic.smooth([(24,67),(35,47),(57,35),(77,36),(96,47),(106,63),(92,71),(64,74),(37,72)],True,2),(249,239,219),INK,3.4)
    rng=np.random.default_rng(51)
    for _ in range(34):
        x=rng.uniform(35,92); y=rng.uniform(45,66)
        ic.line([(x,y),(x+rng.uniform(3,7),y+rng.uniform(-3,-1))],(212,196,166),2.2,iters=0)
    for (x,y) in [(37,64),(85,58),(63,42)]:
        ic.blob(x,y,6,3.4,(250,241,223),INK,2.0,rot=rng.uniform(-0.5,0.5))
        ic.line([(x-3,y-1),(x+3,y-2)],(205,186,153),1.3)
    return finish(img,33)
def ic_onion_plain():
    img=newimg(); ic.shadow()
    ic.shape(ic.smooth([(20,80),(27,52),(48,41),(65,47),(75,73),(68,101),(45,107),(27,99)],True,2),(238,208,173),INK,4.2)
    ic.shape(ic.smooth([(41,46),(55,53),(58,88),(48,104)],True,2),(195,133,119))
    ic.shape(ic.smooth([(23,78),(34,54),(47,46),(36,80),(36,98),(26,91)],True,2),(247,224,197))
    for pts in [[(62,64),(60,84),(51,99)],[(46,62),(50,80),(42,99)]]:
        ic.line(pts,(178,114,100),2.2,iters=2)
    ic.line([(46,45),(48,28),(53,17)],(98,112,55),5.0,iters=2)
    ic.line([(48,45),(38,29),(30,23)],(98,112,55),4.6,iters=2)
    ic.line([(53,18),(58,27),(55,37)],GREEN,2.0,iters=2)
    ic.line([(30,24),(28,34),(34,41)],GREEN_L,2.0,iters=2)
    for (x,y) in [(32,58),(68,92),(40,98)]:
        ic.line([(x-8,y),(x+8,y+1)],(216,170,131),2.0,iters=0)
    return finish(img,34)
def ic_garlic():
    img=newimg(); ic.shadow(); rng=np.random.default_rng(257)
    ic.shape(ic.smooth([(64,30),(77,42),(88,62),(90,85),(80,104),(64,112),(48,104),(38,85),(40,62),(51,42)],True,2),(246,235,214),INK,4.2)
    ic.shape(ic.smooth([(64,63),(78,74),(80,94),(68,108),(64,106)],True,2),(222,208,186))
    for pts in [[(64,34),(59,62),(62,102)],[(46,50),(47,74),(52,99)],[(82,50),(81,74),(76,99)],[(64,66),(52,79),(53,101)],[(64,66),(76,79),(75,101)]]:
        ic.line(pts,(176,154,126),2.6,iters=2)
    for _ in range(8):
        x=rng.uniform(45,82); y=rng.uniform(50,97)
        ic.line([(x,y),(x+5,y+6)],(218,204,183),1.6,iters=0)
    for (x0,x1) in [(58,52),(66,68),(72,80)]:
        ic.line([(64,111),(x0,116),(x1,120)],(168,143,110),2.2,iters=2)
    return finish(img,35)
def ic_greens():
    img=newimg(); ic.shadow()
    for (x0,y0,x1,y1) in [(61,106,48,58),(64,106,64,46),(66,106,83,60),(62,104,36,74),(66,104,94,74)]:
        ic.line([(x0,y0),(x1,y1)],(88,110,51),4.4)
    for (x,y,L,w,a,c) in [(48,60,37,12,-0.5,GREEN),(64,51,38,13,0.05,GREEN_L),(81,61,37,12,0.5,GREEN),(38,75,33,11,-1.0,GREEN_L),(92,75,32,11,1.0,GREEN_D),(58,82,30,11,-0.15,GREEN)]:
        ic.leaf(x,y,L,w,a,c,True,INK,3.0)
        dx=math.sin(a)*L*0.55; dy=math.cos(a)*L*0.55
        ic.leaf(x+dx*0.6,y+dy*0.6,L*0.55,w*0.8,a+0.9,c,False,INK,2.4)
        ic.leaf(x+dx*0.6,y+dy*0.6,L*0.55,w*0.8,a-0.9,c,False,INK,2.4)
    ic.line([(59,103),(68,104)],(196,163,110),6.0); ic.line([(59,103),(68,104)],INK,1.8)
    return finish(img,36)
def ic_butter():
    img=newimg(); ic.shadow()
    ic.shape(ic.ell(64,106,50,10),(233,213,177),INK,3.4)
    ic.shape([(18,88),(26,50),(86,40),(108,58),(100,97),(48,108),(24,102)],(247,209,103),INK,4.4,True,2)
    ic.shape([(18,88),(48,98),(44,107),(26,102)],(203,156,63),INK,3.2,True,2)
    ic.shape([(48,98),(100,84),(100,97),(48,108)],(218,172,79),INK,3.2,True,2)
    ic.shape([(26,50),(86,40),(100,52),(46,64)],(255,231,152),INK,3.2,True,2)
    ic.shape([(46,60),(100,48),(100,84),(48,98)],(250,217,122),INK,3.0,True,2)
    for (pts,col,wd) in [([(58,64),(72,61),(82,61)],(255,242,196),3.2), ([(58,82),(74,78)],(255,238,178),2.4), ([(32,58),(50,54)],(255,242,196),2.6)]:
        ic.line(pts,col,wd,iters=2)
    ic.blob(101,104,7,5,(249,220,132),INK,2.4,rot=0.2); ic.blob(44,111,5,3.4,(248,223,140),INK,2.0)
    return finish(img,37)
def ic_egg():
    img=newimg(); ic.shadow()
    ic.shape(ic.smooth([(16,80),(28,55),(52,42),(82,41),(106,56),(112,81),(96,101),(66,108),(38,101),(22,93)],True,2),(249,239,221),INK,4.0)
    ic.blob(71,74,27,25,(245,180,57),INK,3.6)
    ic.blob(62,64,10,8,(255,226,150),None,0,rot=-0.3)
    ic.blob(80,86,7,5,(225,142,40),None,0,rot=0.3)
    ic.shape(ic.smooth([(92,43),(110,52),(116,74),(110,94),(94,102),(106,82),(106,62)],True,2),(230,205,164),INK,3.4)
    ic.line([(100,46),(113,58),(114,76)],(250,238,214),2.6,iters=2)
    for (x,y) in [(30,68),(43,85),(89,101),(24,79)]:
        ic.blob(x,y,1.6,1.4,(205,182,147),None,0)
    return finish(img,38)
def ic_pomegranate():
    img=newimg(); ic.shadow(); rng=np.random.default_rng(77)
    ic.shape(ic.smooth([(22,68),(34,42),(58,31),(84,36),(101,54),(106,80),(94,103),(66,113),(40,103),(25,88)],True,2),(150,50,52),INK,4.2)
    ic.shape(ic.smooth([(44,59),(62,47),(84,51),(96,70),(90,90),(70,99),(52,92),(42,77)],True,2),(179,60,63),INK,3.0)
    for _ in range(32):
        a=rng.uniform(0,2*math.pi); rr=math.sqrt(rng.uniform(0,0.75))
        x=69+math.cos(a)*21*rr; y=73+math.sin(a)*19*rr
        ic.blob(x,y,4.2,3.8,(196,44,50),INK,1.5,rot=rng.uniform(-1,1))
        ic.blob(x-1.2,y-1.2,1.1,0.9,(255,175,155),None,0)
    ic.shape([(52,37),(57,21),(62,30),(68,18),(73,30),(80,23),(82,38)],(199,150,85),INK,3.0,True,1)
    ic.blob(92,88,14,17,(156,45,47),INK,3.6,rot=0.2)
    ic.blob(88,82,4,5,(205,79,74),None,0)
    for (x,y) in [(108,106),(31,111),(116,82)]:
        ic.blob(x,y,5.5,4.8,(197,45,51),INK,2.2); ic.blob(x-1.6,y-1.4,1.6,1.3,(255,170,150),None,0)
    return finish(img,39)
if __name__=="__main__":
    save(ic_rice(),"rice"); save(ic_onion_plain(),"onion"); save(ic_garlic(),"garlic"); save(ic_greens(),"greens"); save(ic_butter(),"butter"); save(ic_egg(),"egg"); save(ic_pomegranate(),"pomegranate")
    print("extra icons done")
