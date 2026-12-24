# Paints cards/ with the free Cartoon Shorts Kit painter (the kit itself is not in this repo).
# usage: python paint_cards.py <kit>/kit/rick-match cards [frames like 1,50,90 | all]
import sys,json,hashlib,os
from multiprocessing import Pool
HERE=os.path.dirname(os.path.abspath(__file__))
K=sys.argv[1]; OUT=sys.argv[2]; sys.path[:0]=[HERE,K+"/stories/01-salted-cows/chars",K+"/kit2"]
sys.dont_write_bytecode=True
import numpy as np
from PIL import Image,ImageDraw
import vec; vec.SS=2
from vec import Canvas
import cast,show
from flat_paint import normal_map
def _paint(self,m,color,clip=None,opacity=1.0):
    """same result as vec.Canvas.paint, but only works inside the mask's bounding box (much faster)"""
    if not getattr(self,"on",True): return
    bb=m.getbbox()
    if bb is None: return
    x0,y0,x1,y1=bb; mk=np.asarray(m.crop(bb))
    if clip is not None: mk=np.minimum(mk,np.asarray(clip.crop(bb)))
    if opacity<1: mk=(mk*opacity).astype(np.uint8)
    if isinstance(color,np.ndarray): src=color[y0:y1,x0:x1].copy()
    else: src=np.empty((y1-y0,x1-x0,4),np.uint8); src[:]=vec.rgba(color)
    src[...,3]=(src[...,3].astype(np.uint16)*mk.astype(np.uint16)//255).astype(np.uint8)
    self.im.alpha_composite(Image.fromarray(src,"RGBA"),dest=(x0,y0))
Canvas.paint=_paint
def _lin(self,c0,c1,t):
    a,b=np.array(vec.rgba(c0),np.float32),np.array(vec.rgba(c1),np.float32); return (a+(b-a)*t).astype(np.uint8)
def _grad(self,c0,c1,p0,p1):
    dx,dy=p1[0]-p0[0],p1[1]-p0[1]; L2=dx*dx+dy*dy or 1
    return _lin(self,c0,c1,np.clip(((self.X-p0[0])*np.float32(dx/L2)+(self.Y-p0[1])*np.float32(dy/L2)),0,1)[...,None])
def _radial(self,c0,c1,ctr,r):
    return _lin(self,c0,c1,np.clip(np.hypot(self.X-np.float32(ctr[0]),self.Y-np.float32(ctr[1]))/np.float32(r),0,1)[...,None])
Canvas.grad=_grad; Canvas.radial=_radial
R=150; E=dict(cast.EXPR); E["shut"]=dict(eo=0.75,ew=0.0,mouth="shut",brow=0.02)
def person(hat,col,shirt,**kw): return dict(dict(hat=hat,hat_col=col,shirt=shirt),**kw)
WHO=dict(
 he=dict(hat="flat",hat_col="#3f6b63",band="#d8a82a",shirt="#d99a2b",suspenders="#4a2a1a",belt=True,bandana="#2a5aa8",base="#4a3428",
   moustache="handlebar",hair="#2a2024",hair_front=[(-1.1,-0.65),(0.3,-0.75),(-0.2,-0.45),(-1.0,-0.15)],bodyw=0.66,seed=4),
 bu=dict(hat="bowler",hat_col="#8a3a4a",coat="#4a3a78",coat_kind="frock",shirt="#fbf6ec",vest="#d8c060",bowtie="#c8302a",monocle=True,
   hair="#8a8a8a",moustache="droopy",base="#2a2440",bodyw=0.9,bodyh=2.0,blush=True),
 x1=person("straw","#d8b060","#4f9a5a",band="#8a3a2a",suspenders="#3a3a2a",base="#4a4a3a",hair="#6a3a1a",bodyw=0.7,seed=9),
 x2=dict(shirt="#d0486a",belt=True,base="#5a2a3a",hair="#3a2018",hair_front=[(-1.15,-0.3),(-0.6,-1.15),(0.6,-1.15),(1.15,-0.3),(0.4,-0.7),(-0.4,-0.7)],blush=True,bodyw=0.72,seed=12),
 x3=person("cap","#2a6aa8","#e8d8b0",suspenders="#5a3a22",base="#3a3a4a",hair="#a8582a",freckles=True,bodyw=0.62,seed=17),
 x4=person("cowboy","#7a4a2a","#c8422f",band="#e0b040",belt=True,base="#2a3a5a",hair="#1c1418",moustache="droopy",bodyw=0.74,seed=21))
def paint(item):
    name,(who,fn,hl,hr,d,bag,lump,blink)=item
    face=dict(E[fn])
    if blink: face.update(eo=0.0,arc=-0.6)
    sp=dict(WHO[who])
    if lump: sp["hat"]=None
    bx,y1=.08,2.83; sh=((-.43,1.18),(.59,1.18))
    def arm(s,h,side):
        h=(h[0],h[1]-d); return [s,((s[0]+h[0])/2+side*.3,(s[1]+h[1])/2+.35),h]
    legs=[[(bx-.28,y1-.2),(bx-.36-.55*max(d,0),y1+1.0-.5*d),(bx-.42,y1+2.05-d)],[(bx+.3,y1-.2),(bx+.4+.55*max(d,0),y1+1.0-.5*d),(bx+.5,y1+2.05-d)]]
    props=[("coinbag",hr[0]+.05,hr[1]-d-.3,0.0,bag)] if bag>.2 else []
    cv=Canvas(9*R,9*R)
    cast.person(cv,4.5*R,(2.8+d)*R,R,sp,dict(face=face,arms=[arm(sh[0],hl,-1),arm(sh[1],hr,1)],legs=legs,front=[True,True],lean=0.6*max(d,0),props=props))
    im=cv.out()
    if lump:  # the bump on his head
        dr=ImageDraw.Draw(im); cx,cy=4.75*R,(2.8+d-1.12)*R
        dr.ellipse([cx-.42*R,cy-.55*R,cx+.42*R,cy+.2*R],fill=(240,104,104,255),outline=(24,16,20,255),width=int(.06*R))
        dr.ellipse([cx-.2*R,cy-.42*R,cx-.02*R,cy-.24*R],fill=(255,206,200,255))
    finish(im,name)
def finish(im,name):
    """store small: 256-colour card, third-size normal map"""
    nm=f"{OUT}/{name}_n.png"
    normal_map(np.asarray(im,float)[...,3]/255.0,nm,rad=0.08*R)
    Image.open(nm).resize((450,450),Image.LANCZOS).save(nm,optimize=True)
    im.quantize(256,method=Image.Quantize.FASTOCTREE,dither=Image.Dither.NONE).save(f"{OUT}/{name}.png",optimize=True)
if __name__=="__main__":
    os.makedirs(OUT,exist_ok=True); want=sys.argv[3] if len(sys.argv)>3 else "all"
    frames=range(1,show.TOTAL+1) if want=="all" else [int(x) for x in want.split(",")]
    ip=f"{OUT}/index.json"; index=json.load(open(ip)) if os.path.exists(ip) else {}; todo={}
    for f in frames:
        g=f if f%2 else max(f-1,show.SCENES[show.scene_of(f)-1][0])
        for who in show.T:
            p=show.pose(who,g)
            if p is None: continue
            name=who+"_"+hashlib.md5(repr(p).encode()).hexdigest()[:10]; index.setdefault(who,{})[str(f)]=name
            if not os.path.exists(f"{OUT}/{name}_n.png"): todo[name]=p
    print(len(todo),"cards to paint",flush=True)
    with Pool(os.cpu_count()) as pool: pool.map(paint,todo.items())
    json.dump(index,open(ip,"w"))
