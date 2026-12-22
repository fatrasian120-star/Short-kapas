# Paints cards/ from the free Cartoon Shorts Kit painter (the kit itself is not in this repo).
# usage: python paint_cards.py <kit>/kit/rick-match cards
import sys,json,math
K=sys.argv[1]; OUT=sys.argv[2]; sys.path[:0]=[K+"/stories/01-salted-cows/chars",K+"/kit2"]
sys.dont_write_bytecode=True
import numpy as np
import vec; vec.SS=2
from vec import Canvas
import cast
from flat_paint import normal_map
R=150
he=dict(hat="flat",hat_col="#3f6b63",band="#d8a82a",shirt="#d99a2b",suspenders="#4a2a1a",belt=True,bandana="#2a5aa8",base="#4a3428",
        moustache="handlebar",hair="#2a2024",hair_front=[(-1.1,-0.65),(0.3,-0.75),(-0.2,-0.45),(-1.0,-0.15)],bodyw=0.66,seed=4)
# frame: crouch, left hand, right hand, rock (absolute head units, y down), face
K_=[(1,0,(-.9,2.6),(1.2,2.6),(1.15,4.45),"sly"),
    (14,0,(-.9,2.6),(1.2,2.55),(1.15,4.45),"sly"),
    (19,-.08,(-1.0,2.4),(1.3,2.3),(1.15,4.45),"smirk"),
    (30,1.3,(.65,4.35),(1.65,4.35),(1.15,4.45),"smirk"),
    (36,1.35,(.65,4.35),(1.65,4.35),(1.15,4.45),"smirk"),
    (50,-.05,(.75,.75),(1.75,.75),(1.25,.45),"proud"),
    (55,.18,(.45,.7),(1.45,.7),(.95,.35),"proud"),
    (60,-.08,(1.3,.2),(2.2,.3),(2.2,-.45),"grin"),
    (66,0,(1.0,1.0),(2.1,1.0),(3.45,1.0),"grin"),
    (74,.12,(.0,2.05),(.55,2.0),(3.45,1.6),"proud"),
    (78,0,(.35,1.95),(.2,2.05),(3.45,1.6),"proud"),
    (86,0,(-.95,2.3),(1.8,.55),(3.45,1.6),"grin"),
    (91,0,(-.95,2.3),(1.75,.5),(3.45,1.6),"wink"),
    (96,0,(-.95,2.32),(1.77,.52),(3.45,1.6),"wink")]
def ease(t): return t*t*t*(t*(t*6-15)+10)
def state(f):
    for a,b in zip(K_,K_[1:]):
        if a[0]<=f<=b[0]:
            t=ease((f-a[0])/(b[0]-a[0])); L=lambda x,y:x+(y-x)*t; P=lambda p,q:(L(p[0],q[0]),L(p[1],q[1]))
            # face changes snap over the last frames before a key
            fa,fb=cast.EXPR[a[5]],cast.EXPR[b[5]]; face=dict(fb if f>=b[0]-2 else fa)
            rock=P(a[4],b[4])
            if 55<=f<=66: rock=(rock[0],rock[1]-0.35*math.sin(math.pi*(f-55)/11))
            return L(a[1],b[1]),P(a[2],b[2]),P(a[3],b[3]),rock,face
meta={}
for f in range(1,97,2):
    d,hl,hr,rock,face=state(f); br=0.025*math.sin(f/24*2*math.pi*0.7); d+=br
    if f in (21,81): face.update(eo=0.0,arc=-0.6)
    bx,y0,y1=.08,.78,2.83
    def arm(sh,h,side):
        h=(h[0],h[1]-d); mid=((sh[0]+h[0])/2+side*.3,(sh[1]+h[1])/2+.35); return [sh,mid,h]
    arms=[arm((-.43,1.18),hl,-1),arm((.59,1.18),hr,1)]
    legs=[[(bx-.28,y1-.2),(bx-.36-.55*max(d,0),y1+1.0-.5*d),(bx-.42,y1+2.05-d)],[(bx+.3,y1-.2),(bx+.4+.55*max(d,0),y1+1.0-.5*d),(bx+.5,y1+2.05-d)]]
    cv=Canvas(9*R,9*R)
    cast.person(cv,4.5*R,(2.8+d)*R,R,he,dict(face=face,arms=arms,legs=legs,front=[True,True],lean=0.6*max(d,0)))
    im=cv.out(); im.save(f"{OUT}/he_{f:04d}.png",optimize=True)
    normal_map(np.asarray(im,float)[...,3]/255.0,f"{OUT}/he_{f:04d}_n.png",rad=0.08*R)
rocks={f:state(f)[3] for f in range(1,97)}
json.dump(rocks,open(f"{OUT}/rock.json","w"))
