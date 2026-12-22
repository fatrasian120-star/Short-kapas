"""Test clip: 96 frames at 24 fps, the merchant drops a rock into a cotton sack.
python render.py --frames 1-96 --pct 50 --samples 32 [--no-assets]"""
import bpy,bmesh,math,random,sys,os,json,argparse,time
from mathutils import Vector,noise,Quaternion
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),".."))
ap=argparse.ArgumentParser(); ap.add_argument("--frames",default="1-96"); ap.add_argument("--pct",type=int,default=50)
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
scale(2.3,4.4,-0.14)

# ---------------- the acted part ----------------
R=0.29; MX,MY=-0.48,0.22
ROCK={int(k):v for k,v in json.load(open(os.path.join(ROOT,"cards","rock.json"))).items()}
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
s9=9*R; bm=bmesh.new()
v=[bm.verts.new((px*s9/2,pz*s9/2,0)) for px,pz in ((-1,-1),(1,-1),(1,1),(-1,1))]; f=bm.faces.new(v); uv=bm.loops.layers.uv.new()
for l,c in zip(f.loops,((0,0),(1,0),(1,1),(0,1))): l[uv].uv=c
me=bpy.data.meshes.new("he"); bm.to_mesh(me); bm.free(); man=link(bpy.data.objects.new("he",me))
cm,tex_c,tex_n=card_material(); me.materials.append(cm)

def group(name,fn):
    """build objects with fn(), parent them to one empty so they move / squash together"""
    before=set(sc.collection.objects); fn(); e=link(bpy.data.objects.new(name,None))
    for o in set(sc.collection.objects)-before-{e}: o.parent=e
    return e
SX=0.5
big=group("sack",lambda: sack((0,0,0),1.2,True,3)); big.location=(SX,0,0)
rk=group("rock",lambda: rock((0,0,0),0.21,4))
for i,(x,y) in enumerate(((-1.2,-0.3),(-1.35,0.45),(-1.05,0.6),(1.3,-0.35))): rock((x,y,0.09),0.14+0.02*(i%3),i+9)
puffs=[]
for i in range(9):
    a=rnd.uniform(0,6.28); puffs.append((group("p%d"%i,lambda: [blob((rnd.uniform(-.04,.04),0,rnd.uniform(-.03,.03)),(0.045,)*3,cotton,0.4,2.5,2,0.003,True,seed=i*5+j) for j in range(4)]),math.cos(a)*rnd.uniform(.25,.6),rnd.uniform(.5,1.3)))

cd=bpy.data.cameras.new("c"); cd.lens=48; cd.sensor_fit='VERTICAL'; cd.sensor_height=36
co=link(bpy.data.objects.new("c",cd)); sc.camera=co; cd.dof.use_dof=True; cd.dof.aperture_fstop=1.6
# (frame, camera, aim): move - land - hold
CAM=[(1,(-0.12,-5.95,1.75),(-0.08,0,1.14)),(16,(-0.11,-5.8,1.74),(-0.07,0,1.13)),(32,(-0.14,-5.35,1.62),(-0.13,0,0.92)),
     (40,(-0.14,-5.35,1.62),(-0.13,0,0.92)),(54,(0.0,-5.75,1.75),(0.0,0,1.28)),(68,(0.1,-5.35,1.74),(0.07,0,1.22)),(96,(0.09,-5.2,1.72),(0.07,0,1.25))]
def ease(t): return t*t*t*(t*(t*6-15)+10)
def cam_at(f):
    for a,b in zip(CAM,CAM[1:]):
        if a[0]<=f<=b[0]:
            t=ease((f-a[0])/(b[0]-a[0])); return Vector(a[1]).lerp(Vector(b[1]),t),Vector(a[2]).lerp(Vector(b[2]),t)
def pose(f):
    pos,aim=cam_at(f); co.location=pos; q=(aim-pos).to_track_quat('-Z','Y'); co.rotation_euler=q.to_euler()
    cd.dof.focus_distance=(Vector((0,0,1.1))-pos).length
    k=f if f%2 else f-1   # characters move on 2s
    for node,suffix,space in ((tex_c,"", "sRGB"),(tex_n,"_n","Non-Color")):
        img=bpy.data.images.load(os.path.join(ROOT,"cards",f"he_{k:04d}{suffix}.png"),check_existing=True); img.colorspace_settings.name=space; node.image=img
    man.rotation_euler=q.to_euler(); man.location=Vector((MX,MY,0))+q@Vector((0,(4.95-(4.5-2.8))*R,0))
    u,v_=ROCK[k]
    if 40<k<66: u+=0.6*ease(min(1,(k-40)/10))*(1 if k<58 else max(0,(66-k)/8))   # keep the rock off his face
    HIT=74
    def held(k_,u_,w_):
        if 40<k_<66: u_+=0.6*ease(min(1,(k_-40)/10))*(1 if k_<58 else max(0,(66-k_)/8))
        return Vector((MX+u_*R,-0.08,(4.95-w_)*R))
    if f<58:
        rk.location=held(k,*ROCK[k]); rk.rotation_euler=(0,0 if f<55 else (f-55)*0.22,0); rk.scale=(1,1,1)
    else:   # big readable lob: up out of his hands, hang, then drop fast into the sack
        t=min(1,(f-58)/(HIT-58)); p0=held(57,*ROCK[57]); p1=Vector((SX,-0.08,1.05))
        x=p0.x+(p1.x-p0.x)*min(1,t*1.15); apex=2.55
        z=p0.z+(apex-p0.z)*(1-(1-t/0.55)**2) if t<0.55 else apex-(apex-p1.z)*((t-0.55)/0.45)**2
        if f>HIT: z=p1.z-0.6*min(1,(f-HIT)/3)
        rk.location=(x,-0.08 if f<=HIT else 0.03,z); rk.rotation_euler=(0,(min(f,HIT)-55)*0.34,0)
        st=1+0.25*max(0,t-0.75)/0.25 if f<=HIT else 1; rk.scale=(1/st**0.5,1/st**0.5,st)
    w=0.0 if f<=HIT else math.exp(-(f-HIT)/5)*math.cos((f-HIT-1)*0.95)
    big.scale=(1+0.16*w,1+0.16*w,1-0.24*w)
    if HIT<f<HIT+10:   # impact shake
        k_=0.035*(1-(f-HIT)/10); co.location=pos+Vector((0,0,k_*math.sin((f-HIT)*2.6)))
    for o,dx,up in puffs:
        t=(f-HIT)/20
        o.hide_render=not(0<=t<=1.2)
        for c in o.children: c.hide_render=o.hide_render
        o.location=(SX+1.5*dx*min(t,1.2),-0.25,1.15+1.6*up*t-1.5*t*t); o.scale=(1.5,)*3 if t>=0 else (SX,0,0.5)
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
cy.seed=0; cy.use_animated_seed=False; cy.use_adaptive_sampling=False; cy.transparent_max_bounces=32; cy.max_bounces=8
sc.render.use_persistent_data=True
sc.render.resolution_x=1080; sc.render.resolution_y=1920; sc.render.resolution_percentage=A.pct
sc.view_settings.view_transform='Standard'
a,_,b=A.frames.partition("-")
for fr in range(int(a),int(b or a)+1):
    t0=time.time(); pose(fr); sc.render.filepath=os.path.join(ROOT,A.out,f"f{fr:04d}.png"); bpy.ops.render.render(write_still=True)
    print(f"TIME frame {fr} {time.time()-t0:.1f}s",flush=True)
