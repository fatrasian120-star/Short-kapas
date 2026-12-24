"""The full short, 1580 frames at 24 fps, cut to the narration (timeline in show.py).
python render.py --frames 1-100 (or 58,190,330) --pct 100 --samples 40 [--no-assets]"""
import bpy,bmesh,math,random,sys,os,json,argparse,time
from mathutils import Vector,noise,Quaternion
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import show
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),".."))
ap=argparse.ArgumentParser(); ap.add_argument("--frames",default="1"); ap.add_argument("--pct",type=int,default=50)
ap.add_argument("--samples",type=int,default=32); ap.add_argument("--no-assets",action="store_true"); ap.add_argument("--out",default="out")
A=ap.parse_args(sys.argv[1:]); ASSETS=not A.no_assets; AD=os.path.join(ROOT,"assets")
rnd=random.Random(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def lin(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(x/12.92 if x<=0.04045 else ((x+0.055)/1.055)**2.4 for x in c)+(1,)
MATS={}
def mat(c,c2=None,scale=3,rough=0.9,bump=0.0):
    key=(c,c2,scale,bump)
    if key in MATS: return MATS[key]
    m=bpy.data.materials.new(c); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value=rough; b.inputs["Specular IOR Level"].default_value=0.1
    b.inputs["Base Color"].default_value=lin(c)
    tc=nt.nodes.new("ShaderNodeNewGeometry")
    n=nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=scale; n.inputs["Detail"].default_value=8
    nt.links.new(tc.outputs["Position"],n.inputs["Vector"])
    if c2:
        r=nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position=0.38; r.color_ramp.elements[1].position=0.64
        r.color_ramp.elements[0].color=lin(c); r.color_ramp.elements[1].color=lin(c2)
        nt.links.new(n.outputs["Fac"],r.inputs["Fac"]); nt.links.new(r.outputs["Color"],b.inputs["Base Color"])
    if bump:
        bp=nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=bump; bp.inputs["Distance"].default_value=0.05
        nt.links.new(n.outputs["Fac"],bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"],b.inputs["Normal"])
    MATS[key]=m; return m
def inkmat():
    m=bpy.data.materials.new("ink"); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    o=nt.nodes.new("ShaderNodeOutputMaterial"); g=nt.nodes.new("ShaderNodeNewGeometry")
    e=nt.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value=lin("#141018")
    t=nt.nodes.new("ShaderNodeBsdfTransparent"); x=nt.nodes.new("ShaderNodeMixShader")
    # flipped hull: faces turned toward the viewer are invisible, the far side draws the line
    lp=nt.nodes.new("ShaderNodeLightPath"); mx=nt.nodes.new("ShaderNodeMath"); mx.operation="MULTIPLY"
    inv=nt.nodes.new("ShaderNodeMath"); inv.operation="SUBTRACT"; inv.inputs[0].default_value=1
    nt.links.new(lp.outputs["Is Camera Ray"],inv.inputs[1])
    mm=nt.nodes.new("ShaderNodeMath"); mm.operation="MAXIMUM"
    nt.links.new(g.outputs["Backfacing"],mm.inputs[0]); nt.links.new(inv.outputs[0],mm.inputs[1])
    nt.links.new(mm.outputs[0],x.inputs["Fac"]); nt.links.new(e.outputs[0],x.inputs[1]); nt.links.new(t.outputs[0],x.inputs[2])
    nt.links.new(x.outputs[0],o.inputs["Surface"]); return m
INK=inkmat()
def link(o):
    sc.collection.objects.link(o); return o
def ink(o,t):
    o.data.materials.append(INK)
    md=o.modifiers.new("ink","SOLIDIFY"); md.thickness=t; md.offset=1; md.use_flip_normals=True; md.material_offset=1; md.use_rim=False
    o.visible_shadow=True
def mesh(name,bm,m,line=0.012,smooth=False):
    bm.normal_update(); me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons: p.use_smooth=True
    o=link(bpy.data.objects.new(name,me)); me.materials.append(m)
    if line: ink(o,line)
    return o
def box(loc,size,m,line=0.015,bev=0.02,rot=(0,0,0)):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=size,verts=bm.verts)
    if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=2,affect='EDGES')
    o=mesh("b",bm,m,line); o.location=loc; o.rotation_euler=rot; return o
def rod(a,b,r,m,line=0.008):
    a,b=Vector(a),Vector(b); d=b-a; bm=bmesh.new()
    bmesh.ops.create_cone(bm,cap_ends=True,segments=14,radius1=r,radius2=r,depth=d.length)
    o=mesh("r",bm,m,line,True); o.location=(a+b)/2; o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); return o
def blob(loc,s,m,amp=0.2,freq=1.3,sub=3,line=0.012,smooth=False,rot=None,seed=0):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1)
    for v in bm.verts:
        k=1+amp*noise.noise(v.co*freq+Vector((seed*3.1,seed*1.7,seed))); v.co=Vector((v.co.x*s[0],v.co.y*s[1],v.co.z*s[2]))*k
    o=mesh("s",bm,m,line,smooth); o.location=loc; o.rotation_euler=rot or (rnd.random(),rnd.random(),rnd.random()*6); return o
rockm=mat("#6e6a72","#96909a",6,bump=0.6)
def rock(loc,r,seed): return blob(loc,(r,r*0.85,r*0.72),rockm,0.55,1.4,2,0.012,False,(0,0,seed),seed)
burlap=mat("#b08a55","#c9a56c",25,bump=0.8); cotton=mat("#f4f0e4","#ffffff",9,bump=0.5); rope=mat("#6a4a26")
def sack(loc,s=1.0,fluff=True,seed=1):
    x,y,z=loc
    o=blob((x,y,z+0.42*s),(0.42*s,0.36*s,0.46*s),burlap,0.16,1.6,4,0.016,True,(0,0,0),seed)
    for v in o.data.vertices:
        if v.co.z<-0.3*s: v.co.z=-0.3*s+(v.co.z+0.3*s)*0.3
    if fluff:
        for i in range(16):
            a=rnd.random()*6.28; d=rnd.random()**0.5*0.22*s
            blob((x+math.cos(a)*d,y+math.sin(a)*d,z+0.86*s+rnd.random()*0.12*s),(0.11*s,)*3,cotton,0.3,2,3,0.008,True,seed=i)

def texmat(name,tex,tint,scale,bump=1.0,flat=0.55):
    """Poly Haven texture gives the grain (luminance), we choose the colour. Box mapped in world space."""
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes.new; L=nt.links.new
    b=nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value=0.85; b.inputs["Specular IOR Level"].default_value=0.1
    g=N("ShaderNodeNewGeometry"); mp=N("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(scale,)*3; L(g.outputs["Position"],mp.inputs[0])
    d=N("ShaderNodeTexImage"); d.image=bpy.data.images.load(os.path.join(AD,tex,"Diffuse.jpg")); d.projection='BOX'; d.projection_blend=0.25; L(mp.outputs[0],d.inputs[0])
    px=list(d.image.pixels)[::4*97]; mean=sum(px)/len(px); mean_lin=max(((mean+0.055)/1.055)**2.4,0.02)
    bw=N("ShaderNodeRGBToBW"); L(d.outputs["Color"],bw.inputs[0])
    k=N("ShaderNodeMath"); k.operation="MULTIPLY_ADD"; k.inputs[1].default_value=(1-flat)/mean_lin; k.inputs[2].default_value=flat; L(bw.outputs[0],k.inputs[0])
    mul=N("ShaderNodeVectorMath"); mul.operation="SCALE"; mul.inputs[0].default_value=lin(tint)[:3]; L(k.outputs[0],mul.inputs["Scale"]); L(mul.outputs[0],b.inputs["Base Color"])
    nimg=bpy.data.images.load(os.path.join(AD,tex,"nor_gl.jpg")); nimg.colorspace_settings.name="Non-Color"
    n=N("ShaderNodeTexImage"); n.image=nimg; n.projection='BOX'; n.projection_blend=0.25; L(mp.outputs[0],n.inputs[0])
    bp=N("ShaderNodeBump"); bp.inputs["Strength"].default_value=min(bump,1.0); bp.inputs["Distance"].default_value=0.03
    L(n.outputs["Color"],bp.inputs["Height"]); L(bp.outputs[0],b.inputs["Normal"])
    return m
# ground
bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=220,y_segments=220,size=40)
for v in bm.verts:
    d=max(0,v.co.y-12); v.co.z=noise.noise(v.co*0.5)*0.05+noise.noise(v.co*0.09)*d*0.18+noise.noise(v.co*4)*0.008
mesh("ground",bm,texmat("gr","dry_ground_01","#c4925c",0.3,0.3,0.8) if ASSETS else mat("#a8774a","#c89c66",1.1,bump=0.7),0,True)
for i in range(420):
    x,y=rnd.uniform(-8,8),rnd.uniform(-5,9); r=rnd.uniform(0.012,0.045)
    blob((x,y,r*0.3),(r,r,r*0.6),mat("#8a7462","#a89480",8),0.3,2,1,0,seed=i)
grass=[mat("#6f8c34"),mat("#8aa23e"),mat("#56742c")]
for i in range(380):
    x=rnd.uniform(-9,9); y=rnd.uniform(-1,14)
    if abs(x)<2.6 and y<3: continue
    bm=bmesh.new()
    for j in range(14):
        bx,by=rnd.uniform(-.11,.11),rnd.uniform(-.11,.11); h=rnd.uniform(.08,.24)
        a=bm.verts.new((bx-.012,by,0)); b=bm.verts.new((bx+.012,by,0)); c=bm.verts.new((bx+rnd.uniform(-.08,.08),by,h)); bm.faces.new((a,b,c))
    mesh("g",bm,rnd.choice(grass),0).location=(x,y,0)
# buildings
glass=mat("#2e3c50"); trim=mat("#f0e4c8"); dark=mat("#4a2e22")
if ASSETS:
    _plain=mat
    def mat(c,c2=None,scale=3,rough=0.9,bump=0.0):
        if c in ("#5f8f8a","#d8a24a","#b8604a","#c8b48a","#7a8a5a","#9a6a40","#7a5030","#8a5a34"):
            if ("w",c) not in MATS: MATS[("w",c)]=texmat("w"+c,"weathered_planks",c,0.55,0.8,0.5)
            return MATS[("w",c)]
        return _plain(c,c2,scale,rough,bump)
def house(x,y,w,h,wall,roof,yaw):
    root=link(bpy.data.objects.new("h",None)); parts=[]
    parts.append(box((0,0,h/2),(w,2.4,h),mat(wall,None),0.025))
    for i in range(int(h/0.24)):
        parts.append(box((0,-1.215,0.12+i*0.24),(w*0.99,0.03,0.2),mat(wall,None),0.006,0.006))
    rh=w*0.38; L=math.hypot(w/2+0.25,rh); a=math.atan2(rh,w/2+0.25)
    for s in (-1,1): parts.append(box((s*(w/4+0.12),0,h+rh/2),(L,2.9,0.14),mat(roof,"#5a2c22",7),0.025,0.02,(0,s*a,0)))
    bm=bmesh.new(); v=[bm.verts.new(p) for p in ((-w/2,-1.2,h),(w/2,-1.2,h),(0,-1.2,h+rh))]; bm.faces.new(v); parts.append(mesh("gb",bm,mat(wall),0))
    parts.append(box((-w*0.18,-1.25,0.75),(0.75,0.08,1.5),dark))
    for wx,wz in ((w*0.24,1.05),(w*0.24,h-0.55),(-w*0.22,h-0.55)):
        parts.append(box((wx,-1.25,wz),(0.62,0.08,0.66),trim)); parts.append(box((wx,-1.3,wz),(0.48,0.04,0.52),glass,0))
        parts.append(box((wx,-1.33,wz),(0.04,0.03,0.52),trim,0)); parts.append(box((wx,-1.33,wz),(0.48,0.03,0.04),trim,0))
    for i in range(7):
        parts.append(box((-w*0.18-0.6+i*0.2,-1.55,1.75),(0.2,0.75,0.05),mat("#c8422f" if i%2 else "#f4ead2"),0.008,0.008,(0.35,0,0)))
    for p in parts: p.parent=root
    root.location=(x,y,0); root.rotation_euler=(0,0,yaw)
house(-4.3,8.5,3.2,3.0,"#5f8f8a","#a84a32",0.25)
house(0.4,12.5,3.6,3.7,"#d8a24a","#8a3a2a",0.0)
house(4.6,9.0,3.0,2.7,"#b8604a","#6a4a5a",-0.3)
house(-8.5,13,3.5,3.2,"#c8b48a","#4a5a6a",0.2); house(8.6,14,3.5,3.4,"#7a8a5a","#8a3a2a",-0.2)
for i in range(70):
    x=rnd.uniform(-28,28); y=rnd.uniform(19,30)
    rod((x,y,0),(x,y,2.2),0.18,dark,0)
    for j in range(4): blob((x+rnd.uniform(-.8,.8),y,2.6+rnd.uniform(-.3,1.1)),(1.0,1,0.95),mat("#4f7a36" if i%2 else "#6c8e3a","#86a446",3),0.35,1.5,3,0.03,True,seed=i+j)
for i in range(46):
    x=-9+i*0.42; box((x,6.8+noise.noise((x,0,0))*0.2,0.45),(0.11,0.06,0.9+rnd.random()*0.12),mat("#9a6a40","#7a5030",9),0.012,0.01,(0,rnd.uniform(-.06,.06),0))
box((0,6.86,0.62),(20,0.05,0.09),mat("#7a5030"),0.01)
for x,y,s in ((-2.5,4.6,1.0),(-1.85,5.3,0.9),(-2.3,5.0,0.8),(2.6,4.8,1.05),(3.2,5.4,0.9)): sack((x,y,0),s,x<0,int(x*10))
wood=mat("#8a5a34"); iron=mat("#3c3a44","#57525c",14); brass=mat("#c8922c","#e0b040",8,rough=0.45)
def scale(x,y,tilt,full=True):
    rod((x,y,0),(x,y,2.62),0.09,wood,0.016); box((x,y,0.08),(0.8,0.6,0.16),wood)
    blob((x,y,2.7),(0.13,)*3,brass,0,1,3,0.014,True)
    ends=[]
    for s in (-1,1):
        e=(x+s*1.08*math.cos(tilt),y,2.55+s*1.08*math.sin(tilt)); ends.append(e); rod((x,y,2.55),e,0.05,iron,0.012)
        pz=e[2]-1.55
        for dx,dy in ((-.45,0),(.45,0),(0,.42)): rod(e,(e[0]+dx,y+dy,pz),0.012,rope,0.005)
        bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=32,radius1=0.5,radius2=0.54,depth=0.09)
        mesh("pan",bm,brass,0.014).location=(e[0],y,pz)
    return [(e[0],y,e[2]-1.5) for e in ends]

def model(name,locs):
    before=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(AD,name,name+".gltf"))
    new=[o for o in bpy.data.objects if o not in before]
    meshes=[o for o in new if o.type=="MESH"]
    for i,(x,y,z,s,yaw) in enumerate(locs):
        src=meshes[i%len(meshes)]
        picks=meshes if name!="grass_medium_01" else [src]
        for p in picks:
            o=p.copy(); o.parent=None; o.matrix_world=p.matrix_world.copy(); link(o)
            o.location=(x,y,z); o.scale=(s,)*3; o.rotation_mode='XYZ'; o.rotation_euler.z+=yaw
    for o in new: bpy.data.objects.remove(o)
if ASSETS:
    model("barrel_03",[(-2.0,3.4,0,1.0,0.4),(2.45,3.0,0,1.0,2.0),(2.95,3.6,0,0.9,1.0)])
    model("wooden_crate_01",[(1.75,3.9,0,1.3,0.5),(-1.45,3.9,0,1.2,-0.4)])
    model("grass_medium_01",[(rnd.uniform(-4,4),rnd.uniform(2.6,6.5),0,rnd.uniform(.7,1.1),rnd.uniform(0,6)) for i in range(60)])



# ---------------- market details ----------------
def group(name,fn):
    before=set(sc.collection.objects); fn(); e=link(bpy.data.objects.new(name,None))
    for o in set(sc.collection.objects)-before-{e}:
        if o.parent is None: o.parent=e
    return e
def text(body,size,loc,col,line=True):
    cu=bpy.data.curves.new(body,'FONT'); cu.body=body; cu.size=size; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.extrude=0.01; cu.offset=size*0.024
    o=link(bpy.data.objects.new(body,cu)); o.location=loc; o.rotation_euler=(math.pi/2,0,0); cu.materials.append(mat(col)); return o
def sign(body,size,loc,w,h,col="#fbf4e4",tc="#c8302a",sub=None):
    def build():
        x,y,z=loc; box((x,y,z),(w,0.07,h),mat(col),0.022,0.03)
        text(body,size,(x,y-0.045,z+(h*0.14 if sub else 0)),tc)
        if sub: text(sub,size*0.55,(x,y-0.045,z-h*0.24),"#241a1c")
    return group("sign",build)
cloth=["#d8432f","#f2b824","#2f8f6a","#2a6ab8","#f4ead2","#c8507a"]
def stall(x,y,stripe,fruit,yaw):
    def build():
        wd=mat("#8a5a34")
        for dx in (-0.62,0.62):
            for dy in (-0.3,0.3): rod((dx,dy,0),(dx,dy,1.95 if dy>0 else 1.75),0.035,wd,0.008)
        box((0,0,0.72),(1.45,0.75,0.1),wd)
        box((0,0,0.36),(1.3,0.6,0.55),mat("#9a6a40"),0.014)
        for i in range(7): box((-0.63+i*0.21,0,1.92),(0.21,0.95,0.05),mat(stripe if i%2 else "#fbf4e4"),0.009,0.008,(0.22,0,0))
        for i in range(7): blob((-0.63+i*0.21,-0.46,1.76),(0.1,0.02,0.09),mat(stripe if i%2 else "#fbf4e4"),0,1,2,0.007,True,(0,0,0))
        for j,c in enumerate(fruit):
            bx_=-0.45+j*0.45; box((bx_,-0.08,0.85),(0.4,0.42,0.14),mat("#6a4024"),0.01)
            for i in range(12): blob((bx_+rnd.uniform(-.14,.14),-0.08+rnd.uniform(-.15,.15),0.95+rnd.random()*0.07),(0.075,)*3,mat(c),0.08,2,2,0.007,True,seed=i)
    e=group("stall",build); e.location=(x,y,0); e.rotation_euler=(0,0,yaw)
stall(-2.15,4.2,"#d8432f",("#e8542a","#f2b824","#6aa83a"),0.3)
stall(2.2,4.6,"#2a6ab8",("#c8303a","#8a3a8a","#f08a20"),-0.3)
def bunting(y,z,sag,off):
    pts=[(-5+i*0.34,y,z-sag*(1-((i%12)/6-1)**2)) for i in range(31)]
    for a,b in zip(pts,pts[1:]): rod(a,b,0.008,mat("#3a2a20"),0)
    for i,(x,yy,zz) in enumerate(pts[:-1]):
        bm=bmesh.new(); v=[bm.verts.new(q) for q in ((x+0.03,yy,zz),(x+0.29,yy,zz),(x+0.16,yy,zz-0.3))]; bm.faces.new(v)
        mesh("flag",bm,mat(cloth[(i+off)%len(cloth)]),0)
bunting(6.3,3.95,0.42,0); bunting(7.6,4.9,0.5,3)
sign("PASAR KAPAS",0.27,(0.35,6.7,3.05),2.3,0.55,"#2f5a52","#fbf4e4")
def cart(x,y):
    def build():
        wd=mat("#a0703f")
        box((0,0,0.62),(1.3,0.7,0.32),wd)
        for dx in (-0.42,0.42):
            for k_ in range(8):
                a=k_*math.pi/8; rod((dx-0.3*math.cos(a),-0.4,0.32-0.3*math.sin(a)),(dx+0.3*math.cos(a),-0.4,0.32+0.3*math.sin(a)),0.022,mat("#5a3a22"),0.006)
            for k_ in range(20):
                a=k_*math.pi/10; b=a+math.pi/10
                rod((dx+0.31*math.cos(a),-0.4,0.32+0.31*math.sin(a)),(dx+0.31*math.cos(b),-0.4,0.32+0.31*math.sin(b)),0.035,mat("#3c2a20"),0.006)
        for i in range(9): blob((rnd.uniform(-.45,.45),rnd.uniform(-.2,.2),0.9+rnd.random()*0.16),(0.2,0.2,0.17),cotton,0.3,2,3,0.01,True,seed=i+40)
    e=group("cart",build); e.location=(x,y,0); e.rotation_euler=(0,0,0.15)
cart(-1.15,5.7)
for x in (-3.0,3.05):
    rod((x,5.6,0),(x,5.6,2.6),0.05,mat("#2c2a34"),0.01); box((x,5.6,2.72),(0.26,0.26,0.3),mat("#ffd86a"),0.012)
    box((x,5.6,2.92),(0.36,0.36,0.08),mat("#2c2a34"),0.01)
for i in range(70):
    x=rnd.uniform(-5,5); y=rnd.uniform(3.0,6.6)
    if abs(x)<0.8 and y<4: continue
    for j in range(5):
        px,py=x+rnd.uniform(-.1,.1),y+rnd.uniform(-.1,.1); h=rnd.uniform(.1,.24)
        rod((px,py,0),(px,py,h),0.006,mat("#56742c"),0)
        blob((px,py,h),(0.032,)*3,mat(rnd.choice(["#f2c824","#e8505a","#fbf4e4","#b86ad0"])),0,1,1,0,True,seed=j)
def chicken(x,y,face):
    def build():
        white=mat("#fbf6ec"); blob((0,0,0.2),(0.15,0.11,0.12),white,0.05,1,3,0.009,True,(0,0,0))
        blob((0.13,0,0.34),(0.07,)*3,white,0,1,2,0.008,True); blob((0.2,0,0.33),(0.045,0.02,0.02),mat("#f08a20"),0,1,1,0.005)
        blob((0.13,0,0.42),(0.035,0.015,0.035),mat("#d8322a"),0,1,1,0.005); blob((-0.15,0,0.28),(0.07,0.03,0.09),white,0.2,2,2,0.007,True)
        for d in (-0.04,0.04): rod((d,0,0.1),(d,0,0),0.01,mat("#f08a20"),0.004)
    e=group("hen",build); e.location=(x,y,0); e.scale=(face*0.9,0.9,0.9); return e
HENS=[chicken(-1.75,2.7,1),chicken(1.85,3.0,-1),chicken(1.45,3.4,-1)]
for i in range(26):
    x=-60+i*5+rnd.uniform(-2,2); blob((x,48+rnd.uniform(-3,3),0),(rnd.uniform(6,10),3,rnd.uniform(3,6.5)),mat("#7a9ab0" if i%2 else "#90acb8"),0.25,1.2,3,0,True,(0,0,0),seed=i)

# ---------------- actors ----------------
R=0.29
INDEX=json.load(open(os.path.join(ROOT,"cards","index.json")))
def card_material():
    m=bpy.data.materials.new("card"); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new
    out=N("ShaderNodeOutputMaterial"); t=N("ShaderNodeTexImage"); t.extension='CLIP'; nm=N("ShaderNodeTexImage"); nm.extension='CLIP'
    mapn=N("ShaderNodeNormalMap"); mapn.inputs["Strength"].default_value=0.8; L(nm.outputs["Color"],mapn.inputs["Color"])
    d=N("ShaderNodeBsdfDiffuse"); e=N("ShaderNodeEmission"); add=N("ShaderNodeAddShader"); L(mapn.outputs[0],d.inputs["Normal"])
    mul=N("ShaderNodeVectorMath"); mul.operation='SCALE'; mul.inputs["Scale"].default_value=0.36
    L(t.outputs["Color"],mul.inputs[0]); L(mul.outputs[0],d.inputs["Color"]); L(t.outputs["Color"],e.inputs["Color"]); e.inputs["Strength"].default_value=0.64
    L(d.outputs[0],add.inputs[0]); L(e.outputs[0],add.inputs[1])
    tr=N("ShaderNodeBsdfTransparent"); mix=N("ShaderNodeMixShader")
    L(t.outputs["Alpha"],mix.inputs["Fac"]); L(tr.outputs[0],mix.inputs[1]); L(add.outputs[0],mix.inputs[2]); L(mix.outputs[0],out.inputs["Surface"])
    return m,t,nm
ACTORS={}
for who in show.T:
    bm=bmesh.new(); s9=9*R
    v=[bm.verts.new((px*s9/2,pz*s9/2,0)) for px,pz in ((-1,-1),(1,-1),(1,1),(-1,1))]; fc=bm.faces.new(v); uv=bm.loops.layers.uv.new()
    for l,c in zip(fc.loops,((0,0),(1,0),(1,1),(0,1))): l[uv].uv=c
    me=bpy.data.meshes.new(who); bm.to_mesh(me); bm.free(); o=link(bpy.data.objects.new(who,me))
    m,c,n=card_material(); me.materials.append(m); ACTORS[who]=(o,c,n)

def hide(g,flag):
    g.hide_render=flag
    for c in g.children_recursive: c.hide_render=flag
def ease(t): t=max(0,min(1,t)); return t*t*t*(t*(t*6-15)+10)
def keyed(keys,f):
    V=lambda v: tuple(Vector(p) if isinstance(p,tuple) else p for p in v)
    if f<=keys[0][0]: return V(keys[0][1:])
    for a,b in zip(keys,keys[1:]):
        if a[0]<=f<=b[0]:
            t=ease((f-a[0])/(b[0]-a[0])) if b[0]>a[0] else 1
            return tuple(p.lerp(q,t) if isinstance(p,Vector) else p+(q-p)*t for p,q in zip(V(a[1:]),V(b[1:])))
    return V(keys[-1][1:])
def lob(p0,p1,t,h):
    t=max(0,min(1,t)); return Vector(p0).lerp(Vector(p1),t)+Vector((0,0,h*4*t*(1-t)))
def pop(o,f,t0,base=1.0):
    """comic pop-in"""
    t=(f-t0)/8; hide(o,f<t0)
    k_=0.01 if t<0 else (1+0.35*math.sin(min(t,1)*math.pi)) if t<1 else 1.0
    o.scale=(k_*base,)*3
def centred(e):
    """move a group's origin to the middle of its children so it can scale / bounce"""
    bpy.context.view_layer.update(); cs=[c.location for c in e.children]; c0=sum(cs,Vector())/len(cs)
    for c in e.children: c.location-=c0
    e.location=c0; e["home"]=tuple(c0); return e

brass=mat("#c8922c","#e0b040",8,rough=0.45); iron=mat("#3c3a44","#57525c",14); wd=mat("#8a5a34","#6a4024",12,bump=0.4)
gold=mat("#f2b824","#ffd45a",9,rough=0.4); white=mat("#fbf4e4"); red=mat("#c8302a"); ink_=mat("#241a1c")
def puffset(n,size,m,seed0):
    return [(group("p",lambda: [blob((rnd.uniform(-.05,.05),0,rnd.uniform(-.04,.04)),(size,)*3,m,0.4,2.5,2,0.003,True,seed=seed0+i*5+j) for j in range(4)]),rnd.uniform(-1,1),rnd.uniform(.4,1.3)) for i in range(n)]
def burst(ps,f,t0,origin,spread=0.6,dur=22):
    for o,dx,up in ps:
        t=(f-t0)/dur; hide(o,not(0<=t<=1.1)); t=max(0,t)
        o.location=Vector(origin)+Vector((spread*dx*t,-0.1,1.4*up*t-1.4*t*t))
def rocks(n,r,seed0): return [group("rk",lambda: rock((0,0,0),r,seed0+i)) for i in range(n)]
def sackobj(s,fluff,seed):
    return group("sk",lambda: sack((0,0,0),s,fluff,seed))

S={}
# 1 hook
def s1():
    S["sack1"]=sackobj(1.2,True,3); S["rk1"]=rocks(1,0.21,4)[0]
    for i,(x,y) in enumerate(((-1.2,-0.3),(-1.35,0.45),(-1.05,0.6),(1.3,-0.35))): rock((x,y,0.09),0.14+0.02*(i%3),i+9)
    S["puff1"]=puffset(9,0.05,cotton,100)
S["set1"]=group("set1",s1)
# 2 + 4 the hanging scale
SX,SY=0.02,0.45
def s24():
    for x in (SX-0.66,SX+0.66): rod((x,SY+0.12,0),(x,SY+0.12,2.72),0.055,wd,0.014)
    box((SX,SY+0.12,2.72),(1.62,0.13,0.13),wd); rod((SX,SY,2.72),(SX,SY,2.5),0.014,iron,0.006)
    def disc(r,d,y,z,m,line=0.012):
        bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=40,radius1=r,radius2=r,depth=d)
        o=mesh("disc",bm,m,line); o.location=(SX,y,z); o.rotation_euler=(math.pi/2,0,0); return o
    disc(0.3,0.09,SY,2.2,brass); disc(0.245,0.02,SY-0.055,2.2,white,0.006)
    for i in range(11):
        a=math.radians(135-27*i); rod((SX+math.cos(a)*0.17,SY-0.075,2.2+math.sin(a)*0.17),(SX+math.cos(a)*0.22,SY-0.075,2.2+math.sin(a)*0.22),0.008,ink_,0)
    rod((SX,SY,1.9),(SX,SY,1.6),0.012,rope,0.005)
S["set24"]=group("set24",s24)
S["needle"]=group("needle",lambda: (rod((0,0,-0.04),(0,0,0.19),0.016,red,0.005),blob((0,0,0),(0.035,)*3,ink_,0,1,2,0,True))); S["needle"].location=(SX,SY-0.09,2.2)
def hanging():
    for dx in (-0.22,0.22): rod((0,0,0.95),(dx,0,-0.23),0.012,rope,0.005)
    sack((0,0,-0.95),0.95,True,5)
S["load"]=group("load",hanging)
S["sg2"]=sign("KAPAS",0.21,(SX,SY+0.03,3.08),1.36,0.54,sub="DIBAYAR PER KILO")
S["sg4"]=centred(sign("100 KG!",0.3,(SX,SY-0.05,3.12),1.5,0.64,"#ffd45a",sub="REKOR PASAR"))
S["coins"]=[group("coin",lambda: blob((0,0,0),(0.075,0.022,0.075),gold,0.0,1,3,0.008,True,(0,0,0))) for i in range(14)]
S["tuft"]=group("tuft",lambda: [blob((rnd.uniform(-.06,.06),rnd.uniform(-.03,.03),rnd.uniform(-.04,.04)),(rnd.uniform(.045,.07),)*3,cotton,0.4,2.5,3,0.003,True,seed=90+j) for j in range(7)])
S["confetti"]=[(group("cf",lambda: box((0,0,0),(0.06,0.008,0.038),mat(cloth[i%6]),0.003,0)),rnd.uniform(-1.6,1.6),rnd.uniform(-.4,1.2),rnd.uniform(0,1),rnd.uniform(0,6)) for i in range(110)]
# 3 day one, two, three
S["set3"]=group("set3",lambda: (sack((1.95,1.6,0),0.8,True,31),sack((-1.75,1.3,0),0.75,True,32)))
S["sack3"]=sackobj(1.0,True,33)
S["day"]=[centred(sign("HARI %d"%i,0.3,(0,0.9,3.05),1.25,0.5,"#fbf4e4")) for i in (1,2,3)]
S["sold"]=centred(sign("TERJUAL!",0.26,(0.1,0.9,3.05),1.45,0.5,"#ffd45a"))
S["rk3"]=rocks(3,0.19,50)
def boulder():
    rock((0,0,0),0.48,77)
    for j in range(5): blob((-0.12+j*0.06,-0.5,0.05+0.04*(j%2)),(0.09,)*3,cotton,0.45,2.5,3,0.006,True,seed=j)
S["boulder"]=group("boulder",boulder)
S["wad"]=group("wad",lambda: [blob((rnd.uniform(-.05,.05),0,rnd.uniform(-.04,.04)),(0.085,)*3,cotton,0.4,2.5,3,0.006,True,seed=60+j) for j in range(5)])
S["puff3"]=puffset(7,0.045,cotton,200)
# 5 + 6 + 7 the hoist
HX,HY=-0.12,0.28
def frame_():
    for x in (HX-1.15,HX+1.15): rod((x,HY+0.2,0),(x,HY+0.2,3.55),0.07,wd,0.016)
    box((HX,HY+0.2,3.55),(2.6,0.16,0.16),wd); blob((HX,HY,3.43),(0.1,0.05,0.1),iron,0,1,3,0.012,True)
    for s_ in (-1,1): rod((HX+s_*1.15,HY+0.2,3.1),(HX+s_*0.72,HY+0.2,3.55),0.045,wd,0.012)
S["hoist"]=group("hoist",frame_)
S["rope1"]=group("rope1",lambda: rod((0,0,-0.5),(0,0,0.5),0.022,rope,0.008))
S["rope2"]=group("rope2",lambda: rod((0,0,-0.5),(0,0,0.5),0.018,rope,0.007))
S["sack5"]=sackobj(0.95,True,8)
S["sg5"]=centred(sign("KARUNG JUARA",0.2,(HX,HY+0.1,3.95),1.9,0.45,"#ffd45a"))
def torn():
    pts=[(-.3,.62),(-.08,.4),(-.2,.3),(.05,.12),(.0,.02),(.18,.2),(.1,.34),(.28,.46),(.2,.66)]
    bm=bmesh.new(); bm.faces.new([bm.verts.new((px,-0.395,pz)) for px,pz in pts]); mesh("tear",bm,mat("#2a1a12"),0)
    for i in range(5): rock((rnd.uniform(-.12,.12),-0.36,0.2+rnd.random()*0.28),0.08,i+70)
S["tear"]=group("tear",torn)
S["rain"]=[(group("rn",lambda: rock((0,0,0),rnd.uniform(.09,.17),120+i)),1262+i*2.6+rnd.uniform(-2,2),rnd.uniform(-1,1),rnd.uniform(-1,1)) for i in range(30)]
S["dust"]=puffset(12,0.085,mat("#d8b48a"),300); S["fluff6"]=puffset(14,0.055,cotton,400)
S["crash"]=centred(group("crash",lambda: (text("GEDEBRAK!",0.4,(HX,-0.45,2.75),"#241a1c"),text("GEDEBRAK!",0.385,(HX,-0.49,2.76),"#ffd030"))))
def star():
    bm=bmesh.new(); v=[bm.verts.new((math.sin(i*math.pi/5)*(0.09 if i%2==0 else 0.04),0,math.cos(i*math.pi/5)*(0.09 if i%2==0 else 0.04))) for i in range(10)]
    bm.faces.new(v); mesh("star",bm,mat("#ffd030"),0.008)
S["stars"]=[group("st",star) for i in range(5)]
def s7():
    for i in range(22): rock((rnd.choice((-1,1))*rnd.uniform(.5,1.5)-.4,rnd.uniform(-.55,.4),0.08),rnd.uniform(.07,.16),200+i)
    sack((1.55,-0.35,0),0.55,False,41)
S["set7"]=group("set7",s7)
S["sg7"]=centred(sign("KAPAS ASLI",0.25,(0.05,0.55,3.25),1.75,0.62,"#2f8f6a","#fbf4e4"))
S["light"]=group("light",lambda: [blob((rnd.uniform(-.08,.08),0,rnd.uniform(-.05,.05)),(0.09,)*3,cotton,0.4,2.5,3,0.006,True,seed=80+j) for j in range(6)])

cd=bpy.data.cameras.new("c"); cd.lens=48; cd.sensor_fit='VERTICAL'; cd.sensor_height=36
co=link(bpy.data.objects.new("c",cd)); sc.camera=co; cd.dof.use_dof=True; cd.dof.aperture_fstop=3.5
def C(f,x,d,z,az): return (f,(x,-d,z),(x,0,az))
CAM={
 1:[C(1,-.2,5.0,1.55,.95),C(12,-.2,4.95,1.55,.95),C(40,0,5.9,1.8,1.4),C(72,.05,5.8,1.8,1.4),C(80,.1,5.2,1.72,1.15),C(102,.1,5.15,1.72,1.15),C(116,-.2,4.75,1.68,1.25),C(155,-.2,4.65,1.68,1.25),C(172,-.3,4.0,1.65,1.4),C(204,-.3,3.9,1.65,1.4),C(216,0,4.9,1.72,1.22),C(232,0,4.8,1.72,1.22)],
 2:[C(233,-.5,4.9,1.75,1.35),C(250,0,7.3,1.95,1.65),C(292,0,7.0,1.95,1.65),C(310,0,6.3,1.8,1.4),C(348,0,6.2,1.8,1.4),C(364,-.45,5.0,1.7,1.3),C(375,-.45,5.0,1.7,1.3),C(392,-.4,4.7,1.65,1.25),C(437,-.2,5.8,1.85,1.8)],
 3:[C(438,0,6.0,1.95,1.45),C(502,0,5.7,1.9,1.4),C(520,.3,5.4,1.8,1.3),C(535,0,6.2,2.0,1.5),C(601,0,5.8,1.95,1.45),C(610,-.05,6.3,2.0,1.45),C(750,-.05,5.7,1.9,1.35),C(766,.05,5.0,1.75,1.2),C(798,.1,4.9,1.75,1.2),C(810,.3,6.2,1.95,1.5),C(828,.3,6.0,1.95,1.5)],
 4:[C(829,0,6.8,1.9,1.55),C(884,0,6.4,1.85,1.6),C(898,0,5.6,1.8,1.9),C(930,0,5.8,1.8,1.85),C(945,0,8.2,2.3,1.6),C(1011,0,7.8,2.25,1.55)],
 5:[C(1012,0,7.6,1.9,1.55),C(1044,0,7.2,1.9,1.55),C(1100,.05,8.0,1.9,1.95),C(1125,.05,8.0,1.9,1.95),C(1150,-.2,6.2,1.7,1.9),C(1178,-.25,5.8,1.65,1.9)],
 6:[C(1179,-.12,4.6,1.9,2.85),C(1198,-.12,4.4,1.9,2.75),C(1215,-.1,5.9,1.8,2.1),C(1238,-.1,5.9,1.8,2.1),C(1250,0,7.0,1.9,1.75),C(1320,-.05,6.4,1.8,1.45),C(1362,-.1,5.2,1.6,1.05)],
 7:[C(1363,.05,6.0,1.7,1.25),C(1430,.1,5.6,1.65,1.2),C(1446,.05,6.6,2.0,1.65),C(1500,0,6.2,1.95,1.6),C(1506,-.6,3.6,1.6,1.4),C(1518,-.6,3.5,1.6,1.4),C(1530,0,7.6,2.2,1.55),C(1580,0,8.0,2.25,1.55)]}
def head(f,who="he"):
    """world position of an actor's head centre"""
    g=f if f%2 else f-1; p=show.pose(who,max(g,show.SCENES[show.scene_of(f)-1][0])); x,y,s=show.CAST[show.scene_of(f)][who]
    return Vector((x,y,(4.95-p[4])*R*s))
def hand(f,who,left=False):
    g=f if f%2 else f-1; p=show.pose(who,max(g,show.SCENES[show.scene_of(f)-1][0])); x,y,s=show.CAST[show.scene_of(f)][who]
    u,v=p[2] if left else p[3]; return Vector((x+u*R*s,y-0.1,(4.95-v)*R*s))

def every_prop():
    for key,v in S.items():
        for o in (v if isinstance(v,list) else [v]): yield o[0] if isinstance(o,tuple) else o
def on(*keys,flag=False):
    for k_ in keys:
        v=S[k_]
        for o in (v if isinstance(v,list) else [v]): hide(o[0] if isinstance(o,tuple) else o,flag)

def pose(f):
    n=show.scene_of(f)
    for o in every_prop(): hide(o,True); o.scale=(1,1,1)
    pos,aim=keyed(CAM[n],f); shake=Vector()
    for hit,amp in ((80,0.035),(918,0.02),(1203,0.05),(1262,0.08),(1286,0.05),(1300,0.04)):
        if hit<f<hit+12: shake+=Vector((0.4,0,1))*(amp*(1-(f-hit)/12)*math.sin((f-hit)*2.6))
    co.location=pos+shake; q=(aim-pos).to_track_quat('-Z','Y'); co.rotation_euler=q.to_euler(); cd.dof.focus_distance=(Vector((aim.x,0,1.3))-pos).length
    g=f if f%2 else max(f-1,show.SCENES[n-1][0])
    for who,(o,c,nm) in ACTORS.items():
        if who not in show.CAST[n]: o.hide_render=True; continue
        o.hide_render=False; x,y,size=show.CAST[n][who]; name=INDEX[who][str(f)]
        for node,suffix,space in ((c,"","sRGB"),(nm,"_n","Non-Color")):
            img=bpy.data.images.load(os.path.join(ROOT,"cards",name+suffix+".png"),check_existing=True); img.colorspace_settings.name=space; node.image=img
        br=1+0.008*math.sin(f/24*4.4+len(who)+x*3)
        hop=0.09*abs(math.sin(f*0.32+x*4)) if who!="he" and (936<f<1011 or f>1522) else 0.0
        o.scale=(size/br**0.5,size*br,1); o.rotation_euler=q.to_euler(); o.location=Vector((x,y,hop))+q@Vector((0,(4.95-(4.5-2.8))*R*size*br,0.012*list(ACTORS).index(who)))   # no two cards share a depth
    for i,h in enumerate(HENS): h.location.z=0.05*max(0,math.sin(f*0.21+i*2)); h.rotation_euler=(0,0.22*max(0,math.sin(f*0.13+i*4)),0)

    if n==1:
        on("set1","sack1","rk1"); SXa=0.5; REL,HIT=46,80
        def held(fr):
            u,w=keyed([(a,Vector((b,c_,0))) for a,b,c_ in ((1,1.15,4.4),(14,1.15,4.4),(36,1.75,.45),(41,1.55,.35),(46,2.1,-.2))],fr)[0][:2]
            return Vector((-.48+u*R,0.14,(4.95-w)*R))
        rk=S["rk1"]
        if f<REL: rk.location=held(f); rk.rotation_euler=(0,max(0,f-36)*0.15,0)
        else:
            t=min(1,(f-REL)/(HIT-REL)); p0=held(REL); p1=Vector((SXa,-0.05,1.05)); apex=2.7
            z=p0.z+(apex-p0.z)*(1-(1-t/0.55)**2) if t<0.55 else apex-(apex-p1.z)*((t-0.55)/0.45)**2
            if f>HIT: z=p1.z-0.6*min(1,(f-HIT)/3)
            rk.location=(p0.x+(p1.x-p0.x)*min(1,t*1.15),p0.y+(p1.y-p0.y)*t if f<=HIT else 0.03,z); rk.rotation_euler=(0,(min(f,HIT)-36)*0.2,0)
            st=1+0.25*max(0,t-0.75)/0.25 if f<=HIT else 1; rk.scale=(1/st**0.5,1/st**0.5,st)
        w=0.0 if f<=HIT else math.exp(-(f-HIT)/5)*math.cos((f-HIT-1)*0.95)
        S["sack1"].location=(SXa,0,0); S["sack1"].scale=(1+0.16*w,1+0.16*w,1-0.24*w)
        burst(S["puff1"],f,HIT,(SXa,-0.2,1.15),0.55,20)
    elif n in (2,4):
        on("set24","needle","load")
        if n==2:
            on("sg2")
            ang,sag=keyed([(233,-105,0.0),(296,-105,0.0),(305,-45,0.04),(320,-45,0.04),(328,10,0.09),(340,10,0.09),(348,60,0.14),(372,60,0.14),(392,-70,0.0),(437,-70,0.0)],f)
            for t0 in (305,328,348,392):
                if f>t0: w=math.exp(-(f-t0)/6)*math.sin((f-t0)*1.1); ang+=14*w; sag+=0.03*w
            for i,o in enumerate(S["coins"]):
                t=(f-(300+i*4))/12; hide(o,not(0<=t<=1)); o.location=lob((0.62,-0.2,1.25),(-0.5,-0.2,1.2),t,0.75); o.rotation_euler=(0,0,f*0.5+i)
            t=(f-376)/61; hide(S["tuft"],f<376)
            for c in S["tuft"].children: c.hide_render=f<376
            S["tuft"].location=(-0.28+0.14*math.sin(t*9)-0.4*ease(t*1.3),-0.35,0.9+1.9*ease(t)); S["tuft"].rotation_euler=(f*0.03,f*0.05,0); S["tuft"].scale=(1.3,)*3
        else:
            ang,sag=keyed([(829,-105,0.0),(850,-105,0.0),(880,100,0.17),(886,125,0.21),(1011,125,0.21)],f)
            if f>886: ang+=8*math.exp(-(f-886)/9)*math.sin((f-886)*1.2)
            pop(S["sg4"],f,887)
            for o,x,y,ph,sp in S["confetti"]:
                t=(f-938)/24-ph*0.8; hide(o,t<0); t=max(0,t)
                o.location=(x+0.15*math.sin(t*5+sp),y,4.2-(t%2.0)*2.1); o.rotation_euler=(t*7+sp,t*5,sp)
        S["needle"].rotation_euler=(0,math.radians(ang),0); S["load"].location=(SX,SY,0.95-sag); S["load"].rotation_euler=(0,0.02*math.sin(f/17),0)
    elif n==3:
        on("set3")
        day=0 if f<536 else 1 if f<602 else 2 if f<799 else 3
        if day<3: pop(S["day"][day],f,(438,536,602)[day])
        else: pop(S["sold"],f,799)
        sk=S["sack3"]; hide(sk,False)
        for c in sk.children: c.hide_render=False
        where=Vector((0.32,0,0))
        if f>=799: where=where.lerp(Vector((0.72,-0.05,0)),ease((f-799)/24))
        sk.location=where; w=0.0; grow=1.0
        if day==0:
            rk=S["rk3"][0]; t=(f-458)/18; hide(S["rk3"][0],f>476)
            for c in rk.children: c.hide_render=f>476
            rk.location=hand(f,"he") if f<458 else lob(hand(458,"he"),(0.32,-0.1,0.8),t,0.8)
            rk.rotation_euler=(0,f*0.2,0); w=max(0,f-476); burst(S["puff3"],f,476,(0.32,-0.2,0.95),0.45,18)
        elif day==1:
            w=0
            for i,rk in enumerate(S["rk3"]):
                t0=548+i*8; t=(f-t0)/13; vis=f>=t0-10 and t<=1
                for c in rk.children: c.hide_render=not vis
                rk.location=hand(f,"he") if f<t0 else lob((0.1,0.05,1.3),(0.32,-0.1,0.8),t,0.75); rk.rotation_euler=(0,f*0.2+i,0)
                if f>t0+13: w=f-t0-13
            burst(S["puff3"],f,577,(0.32,-0.2,0.95),0.5,18)
        elif day==2:
            grow=1+0.28*ease((f-610)/130)
            if f<751:
                i=int((f-602)/17); t=((f-602)%17)/13
                rk=S["rk3"][i%3]
                for c in rk.children: c.hide_render=t>1
                rk.location=lob((0.0,0.05,1.25),(0.34,-0.1,0.95*grow),t,0.8); rk.rotation_euler=(0,f*0.25,0); w=(f-602)%17
            else:
                sk.location=(1.25,0.7,0)
                for k_ in ("boulder","wad"):
                    for c in S[k_].children: c.hide_render=False
                S["boulder"].location=(0.5,-0.05,0.45); S["boulder"].rotation_euler=(0,0.03*math.sin(f*0.9)*(f<790),0)
                t=ease((f-757)/24); S["wad"].location=hand(f,"he").lerp(Vector((0.3,-0.62,0.5)),t); S["wad"].scale=(1-0.35*t,)*3
        squash=math.exp(-w/4)*math.cos(w*0.95) if w>0 else 0
        sk.scale=(grow*(1+0.12*squash),grow*(1+0.12*squash),grow*(1-0.18*squash))
    elif n in (5,6):
        on("hoist","rope1","rope2")
        rise=ease((f-1070)/80) if n==5 else 1.0
        bottom=0.02+(2.24-0.02)*rise if n==5 else 2.24
        sx,sy=HX+0.02,HY-0.28
        sx=HX*(1-rise)+(-0.1)*rise if n==5 else -0.1
        if n==5 and rise<1: sx=0.55+(-0.1-0.55)*rise
        sway=0.05*math.sin(f/11)*(rise>0.9) if f<1200 else 0
        sk=S["sack5"]
        for c in sk.children: c.hide_render=False
        sk.location=(sx+sway,0.05,bottom); sk.rotation_euler=(0,sway*0.8+(0.07*math.sin(f*1.7) if 1179<=f<1200 else 0),0)
        top=Vector((sx+sway,0.05,bottom+0.92)); pulley=Vector((HX,HY,3.43))
        def rope_(name,a,b):
            o=S[name]; d=b-a; o.location=(a+b)/2; o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); o.scale=(1,1,d.length)
            for c in o.children: c.hide_render=False
        rope_("rope1",top,pulley); rope_("rope2",pulley,hand(f,"bu",True))
        if n==5: pop(S["sg5"],f,1056)
        if n==6:
            if f>=1202:
                on("tear"); S["tear"].location=sk.location; op=ease((f-1202)/36); S["tear"].scale=(0.4+0.8*op,1,0.5+0.6*op)
            burst(S["fluff6"],f,1204,(sx,-0.3,2.6),0.9,34)
            for o,t0,dx,dy in S["rain"]:
                for c in o.children: c.hide_render=f<t0-30
                hit_z=head(int(min(max(f,1239),1362)),"he").z+0.42
                if f<t0-30: continue
                t=(f-(t0-12))/12
                start=Vector((sx+dx*0.18,-0.12,2.42))
                if t<0: o.location=start; hide(o,True); continue
                onhead=abs(dx)<0.45
                land=Vector((-.1+dx*0.35,-0.2,hit_z)) if onhead else Vector((sx+dx*1.15,-0.3+dy*0.25,0.09))
                if t<=1: o.location=start.lerp(land,t*t)
                else:
                    u=min(1,(f-t0)/14); end=Vector((-.1+(1 if dx>0 else -1)*(0.55+abs(dx)),-0.35+dy*0.25,0.09))
                    o.location=lob(land,end,u,0.35) if onhead else land
                hide(o,False); o.rotation_euler=(min(f,t0+14)*0.3,dx*6,0)
            burst(S["dust"],f,1270,(-.1,-0.35,0.15),1.3,40)
            pop(S["crash"],f,1239); 
            if f>1262: hide(S["crash"],True)
            for i,o in enumerate(S["stars"]):
                hide(o,f<1296); a=f*0.16+i*1.256; o.location=head(f)+Vector((0.42*math.cos(a),0.3*math.sin(a)-0.1,0.55+0.05*math.sin(a*2)))
    elif n==7:
        on("set7")
        if 1442<=f: pop(S["sg7"],f,1442)
        for i,o in enumerate(S["stars"]):
            for c in o.children: c.hide_render=f>=1442
            a=f*0.14+i*1.256; o.location=head(f)+Vector((0.45*math.cos(a),0.3*math.sin(a)-0.1,0.66+0.05*math.sin(a*2)))
        if f>=1442:
            for c in S["light"].children: c.hide_render=False
            S["light"].location=hand(f,"he")+Vector((0.02,0,0.14+0.03*math.sin(f/6)))
    bpy.context.view_layer.update()
# sun + sky
sd=bpy.data.lights.new("s",'SUN'); sd.energy=4.2; sd.angle=math.radians(2.5); sd.color=(1.0,0.9,0.76)
so=link(bpy.data.objects.new("s",sd)); so.rotation_euler=(math.radians(48),0,math.radians(-34))
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; nt=w.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new
g=N("ShaderNodeTexCoord"); sep=N("ShaderNodeSeparateXYZ"); L(g.outputs["Generated"],sep.inputs[0])
r=N("ShaderNodeValToRGB"); L(sep.outputs["Z"],r.inputs[0]); el=r.color_ramp.elements; el[0].position=0.0; el[0].color=lin("#cfeaf2"); el[1].position=0.4; el[1].color=lin("#2f7fd0")
mp=N("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(1,1,2.6); L(g.outputs["Generated"],mp.inputs[0])
n=N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=4.2; n.inputs["Detail"].default_value=12; n.inputs["Roughness"].default_value=0.62; L(mp.outputs[0],n.inputs["Vector"])
cr=N("ShaderNodeValToRGB"); L(n.outputs["Fac"],cr.inputs[0]); cr.color_ramp.elements[0].position=0.49; cr.color_ramp.elements[1].position=0.62
mx=N("ShaderNodeMix"); mx.data_type='RGBA'; L(cr.outputs[0],mx.inputs[0]); L(r.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=lin("#fff8ee")
lp=N("ShaderNodeLightPath"); bgc=N("ShaderNodeBackground"); L(mx.outputs[2],bgc.inputs[0])
bgl=N("ShaderNodeBackground"); bgl.inputs[0].default_value=lin("#a8b4ea"); bgl.inputs[1].default_value=0.75
ms=N("ShaderNodeMixShader"); L(lp.outputs["Is Camera Ray"],ms.inputs[0]); L(bgl.outputs[0],ms.inputs[1]); L(bgc.outputs[0],ms.inputs[2])
o=N("ShaderNodeOutputWorld"); L(ms.outputs[0],o.inputs[0])

if ASSETS:   # camera sees the Poly Haven sky (saturated); lighting keeps the flat fill, so there is only one shadow
    env=N("ShaderNodeTexEnvironment"); env.image=bpy.data.images.load(os.path.join(AD,"sky.hdr"))
    tc=N("ShaderNodeTexCoord"); rot=N("ShaderNodeMapping"); L(tc.outputs["Generated"],rot.inputs[0])
    hs=N("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value=1.3; hs.inputs["Value"].default_value=1.0
    L(rot.outputs[0],env.inputs[0]); L(env.outputs[0],hs.inputs["Color"]); L(hs.outputs[0],bgc.inputs[0]); bgc.inputs[1].default_value=0.85
sc.render.engine='CYCLES'; cy=sc.cycles; cy.samples=A.samples; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'
cy.seed=0; cy.use_animated_seed=False; cy.use_adaptive_sampling=False; cy.transparent_max_bounces=48; cy.max_bounces=8
sc.render.use_persistent_data=True
sc.render.resolution_x=1080; sc.render.resolution_y=1920; sc.render.resolution_percentage=A.pct
sc.view_settings.view_transform='Standard'
frames=[]
for part in A.frames.split(","):
    a,_,b=part.partition("-"); frames+=range(int(a),int(b or a)+1)
try: from PIL import Image,ImageFilter,ImageEnhance
except ImportError: Image=None
for fr in frames:
    t0=time.time(); pose(fr); path=os.path.join(ROOT,A.out,f"f{fr:04d}.png"); sc.render.filepath=path; bpy.ops.render.render(write_still=True)
    if Image:   # crisper lines, richer colour
        im=Image.open(path).convert("RGB").filter(ImageFilter.UnsharpMask(radius=1.6*A.pct/100,percent=70,threshold=2))
        ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.12)).enhance(1.05).save(path)
    print(f"TIME frame {fr} {time.time()-t0:.1f}s",flush=True)
