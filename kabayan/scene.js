import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {RGBELoader} from 'three/addons/loaders/RGBELoader.js';
const TL=new THREE.TextureLoader(),HL=new RGBELoader();
const load=async(f,srgb=true,rx=1,ry=1)=>{const t=await TL.loadAsync('/assets/'+f);if(srgb)t.colorSpace=THREE.SRGBColorSpace;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(rx,ry);t.anisotropy=8;return t};
const P={grass:await load('grasslight-big.jpg',true,55,55),wood:await load('hardwood2_diffuse.jpg'),woodB:await load('hardwood2_bump.jpg',false),brick:await load('brick_diffuse.jpg',true,3,1),brickB:await load('brick_bump.jpg',false,3,1),water:await load('waternormals.jpg',false,2,2),moon:await load('moon_1024.jpg')};
const HDR={};for(const[k,f]of[['day','quarry_01_1k'],['dawn','spruit_sunrise_1k'],['night','moonless_golf_1k']]){const t=await HL.loadAsync('/assets/'+f+'.hdr');t.mapping=THREE.EquirectangularReflectionMapping;HDR[k]=t}
// foto asli (Poly Haven, CC0)
const PH={};await Promise.all(['tanah','rumput','anyaman','genteng','jerami','kulit','papan','batu','kain','goni'].map(async n=>{PH[n]={d:await load('../ph/tex/'+n+'_diff.jpg'),n:await load('../ph/tex/'+n+'_nor.jpg',false),r:await load('../ph/tex/'+n+'_rough.jpg',false)}}));
function foto(n,rx=1,ry=1,color=0xffffff,extra={}){const c=t=>{const u=t.clone();u.repeat.set(rx,ry);u.needsUpdate=true;return u};return new THREE.MeshStandardMaterial({map:c(PH[n].d),normalMap:c(PH[n].n),roughnessMap:c(PH[n].r),color,...extra})}
const GL=new GLTFLoader(),MD={};await Promise.all(['rock_07','rock_moss_set_01','grass_medium_01','shrub_02','fern_02','wicker_basket_01','wooden_bucket_01','watering_can_metal_01','barrel_03','wooden_crate_01'].map(async n=>{const g=await GL.loadAsync('/ph/model/'+n+'/'+n+'.gltf');g.scene.updateMatrixWorld(true);const parts=[];g.scene.traverse(o=>{if(o.isMesh){const m=o.material;m.transparent=false;m.alphaTest=.4;m.side=THREE.DoubleSide;parts.push({geo:o.geometry.clone().applyMatrix4(o.matrixWorld),mat:m,name:o.name})}});MD[n]={parts,scene:g.scene}}));
// satu varian model, alas di y=0, tinggi (atau lebar) = 1
function varian(n,i,lebar=false){const p=MD[n].parts[i%MD[n].parts.length],g=p.geo.clone();g.computeBoundingBox();const b=g.boundingBox,c=b.getCenter(new THREE.Vector3()),z=b.getSize(new THREE.Vector3());g.translate(-c.x,-b.min.y,-c.z);const k=1/(lebar?Math.max(z.x,z.z):z.y);g.scale(k,k,k);return{geo:g,mat:p.mat}}
function prop(n,tinggi,p,par=S){const o=MD[n].scene.clone(true);const b=new THREE.Box3().setFromObject(o),z=b.getSize(new THREE.Vector3()),c=b.getCenter(new THREE.Vector3()),k=tinggi/z.y;o.scale.setScalar(k);o.position.set(-c.x*k,-b.min.y*k,-c.z*k);const g=new THREE.Group();g.add(o);g.position.set(...p);o.traverse(m=>{if(m.isMesh){m.castShadow=m.receiveShadow=true}});par.add(g);return g}
const BELUKAR=[];
const SK=+(new URLSearchParams(location.search).get('s')||1),W=900*SK,H=1600*SK,PI=Math.PI;
const R=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
R.setSize(W,H);R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFSoftShadowMap;R.toneMapping=THREE.ACESFilmicToneMapping;R.toneMappingExposure=1.05;document.body.appendChild(R.domElement);
const S=new THREE.Scene();S.fog=new THREE.Fog(0xbfe0ff,75,420);
const cam=new THREE.PerspectiveCamera(42,W/H,.1,600);
let seed=7;const rnd=(a=0,b=1)=>{seed=(seed*16807)%2147483647;return a+(b-a)*seed/2147483647};
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lerp=(a,b,k)=>a+(b-a)*k,ease=k=>{k=clamp(k);return k*k*(3-2*k)},seg=(t,a,b)=>ease((t-a)/(b-a)),within=(t,a,b)=>t>=a&&t<b;
const mats={};const M=(c,r=.85,extra)=>{const k=c+'_'+r;if(extra)return new THREE.MeshStandardMaterial({color:c,roughness:r,...extra});return mats[k]||(mats[k]=new THREE.MeshStandardMaterial({color:c,roughness:r}))};
function tex(w,h,draw,rx=1,ry=1){const c=document.createElement('canvas');c.width=w;c.height=h;draw(c.getContext('2d'),w,h);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(rx,ry);t.anisotropy=4;return t}
const speck=(base,cols,n,s)=>(g,w,h)=>{g.fillStyle=base;g.fillRect(0,0,w,h);for(let i=0;i<n;i++){g.fillStyle=cols[i%cols.length];g.beginPath();g.ellipse(rnd(0,w),rnd(0,h),rnd(1,s),rnd(1,s*.6),rnd(0,3),0,7);g.fill()}};
const weave=tex(256,256,(g,w,h)=>{for(let y=0;y<8;y++)for(let x=0;x<8;x++){g.fillStyle=(x+y)%2?'#d9a85c':'#bd8a43';g.fillRect(x*32,y*32,32,32);g.strokeStyle='#8a5f2c';g.lineWidth=2;for(let i=4;i<32;i+=8){g.beginPath();if((x+y)%2){g.moveTo(x*32,y*32+i);g.lineTo(x*32+32,y*32+i)}else{g.moveTo(x*32+i,y*32);g.lineTo(x*32+i,y*32+32)}g.stroke()}}},3,2);
const thatch=tex(256,256,(g,w,h)=>{g.fillStyle='#8a4a2c';g.fillRect(0,0,w,h);for(let y=0;y<8;y++)for(let x=-1;x<9;x++){g.fillStyle=['#b4603a','#a4532f','#c06c42'][(x*7+y*3+30)%3];g.beginPath();g.roundRect(x*32+(y%2)*16+1,y*32,30,30,[2,2,14,14]);g.fill()}},3,2);
const wood=PH.papan.d;const KAYU_ON={};
const kayu=c=>foto('papan',1,1,c);const KAYU={};for(const c of[0x8b5a30,0x5b3a1e,0x6e4424,0x9a6a3c])KAYU_ON[c]=kayu(new THREE.Color(c).multiplyScalar(2.4));
function mesh(geo,mat,p,parent=S,cast=true){const m=new THREE.Mesh(geo,mat);if(p)m.position.set(...p);m.castShadow=cast;m.receiveShadow=true;parent.add(m);return m}
const box=(x,y,z,c,p,par)=>(typeof c!='object'&&KAYU_ON[c]&&(c=KAYU_ON[c]),0)||mesh(new THREE.BoxGeometry(x,y,z),typeof c=='object'?c:M(c),p,par);
const ball=(r,c,p,par,sc)=>{const m=mesh(new THREE.SphereGeometry(r,24,18),typeof c=='object'?c:M(c),p,par);if(sc)m.scale.set(...sc);return m};
const cyl=(a,b,h,c,p,par,n=16)=>mesh(new THREE.CylinderGeometry(a,b,h,n),typeof c=='object'?c:M(c),p,par);
const cap=(r,l,c,p,par)=>mesh(new THREE.CapsuleGeometry(r,l,6,14),typeof c=='object'?c:M(c),p,par);
const grp=(p,par=S)=>{const g=new THREE.Group();if(p)g.position.set(...p);par.add(g);return g};
const MULUT=await (await fetch('/mulut.json')).json();
// muka gaya kit
const FACE={};{const names=[];for(const w of['kabayan','abah']){names.push(w+'_back');for(const md of['biasa','senang','tawa','kaget','malas','bingung','marah'])for(let m=0;m<4;m++)for(let b=0;b<2;b++)names.push(`${w}_${md}_${m}_${b}`)}
await Promise.all(names.map(async n=>{const t=await TL.loadAsync('/faces/'+n+'.png');t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;FACE[n]=t}))}
// langit
const skyU={top:{value:new THREE.Color()},bot:{value:new THREE.Color()},awan:{value:new THREE.Color()},T:{value:0}};
mesh(new THREE.SphereGeometry(280,32,16),new THREE.ShaderMaterial({side:THREE.BackSide,depthWrite:false,uniforms:skyU,vertexShader:'varying vec3 v;void main(){v=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:`uniform vec3 top,bot,awan;uniform float T;varying vec3 v;
float hs(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hs(i),hs(i+vec2(1,0)),f.x),mix(hs(i+vec2(0,1)),hs(i+vec2(1,1)),f.x),f.y);}
void main(){vec3 d=normalize(v);float h=clamp(d.y*2.2,0.,1.);vec3 c=mix(bot,top,pow(h,.7));vec2 p=d.xz/(d.y+.18)*1.6+vec2(T*.02,0.);float f=0.,a=.5;for(int i=0;i<5;i++){f+=a*ns(p);p*=2.1;a*=.5;}float m=smoothstep(.5,.75,f)*smoothstep(0.,.12,d.y);gl_FragColor=vec4(mix(c,awan*(.8+.35*f),m),1.);}`}),null,S,false);
const hemi=new THREE.HemisphereLight(0xcfe8ff,0x8a6a44,1);S.add(hemi);
const sun=new THREE.DirectionalLight(0xfff0d0,2.6);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);Object.assign(sun.shadow.camera,{left:-16,right:16,top:16,bottom:-16,near:1,far:70});sun.shadow.bias=-.0004;sun.shadow.normalBias=.03;S.add(sun,sun.target);
// tanah
const g1=mesh(new THREE.PlaneGeometry(200,200),foto('rumput',70,70,0xd8f5a8),null,S,false);g1.rotation.x=-PI/2;
const tepi=tex(256,256,(g,w,h)=>{g.fillStyle='#000';g.fillRect(0,0,w,h);const r=g.createRadialGradient(128,128,85,128,128,127);r.addColorStop(0,'#fff');r.addColorStop(1,'#000');g.fillStyle=r;g.fillRect(0,0,w,h)});tepi.colorSpace=THREE.NoColorSpace;
const patch=(x,z,w,d,y=.012)=>{const m=mesh(new THREE.CircleGeometry(1,40),foto('tanah',Math.max(1,w*.7),Math.max(1,d*.7),0xffd2a0,{alphaMap:tepi,transparent:true,depthWrite:false}),[x,y,z],S,false);m.rotation.x=-PI/2;m.scale.set(w*1.12,d*1.12,1);return m};
patch(0,2,6,4.5);patch(-9,2.5,9,1.6,.014);patch(-18,1.5,6,4.5,.016);patch(2,-13,7,5.5,.018);patch(5.5,-5,2,8,.02);
// rumput & bunga (instansi)
function scatter(geo,mat,n,fn){const im=new THREE.InstancedMesh(geo,mat,n),d=new THREE.Object3D();let i=0,tries=0;while(i<n&&tries++<n*8){const x=rnd(-32,18),z=rnd(-28,12);const inD=((x/6)**2+((z-2)/4.6)**2<1)||(((x-2)/7)**2+((z+13)/5.5)**2<1)||(((x+18)/6)**2+((z-1.5)/4.5)**2<1)||(x<0&&x>-18&&Math.abs(z-2.5)<1.5)||(Math.abs(x-5.5)<1.8&&z<2&&z>-12);if(inD)continue;fn(d,x,z);d.updateMatrix();im.setMatrixAt(i++,d.matrix)}im.count=i;im.receiveShadow=true;S.add(im)}
const WIND={value:0};
function goyang(m,amp){m.onBeforeCompile=sh=>{sh.uniforms.T=WIND;sh.vertexShader='uniform float T;\n'+sh.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n#ifdef USE_INSTANCING\nfloat ph=instanceMatrix[3].x*.7+instanceMatrix[3].z*.9;transformed.x+=sin(T*2.1+ph)*'+amp+'*position.y*position.y;transformed.z+=cos(T*1.7+ph)*'+amp+'*.6*position.y*position.y;\n#endif')};return m}
for(const i of[3,4,5]){const v=varian('grass_medium_01',i);v.mat.color.set(0xd8f0a0);scatter(v.geo,goyang(v.mat,'.12'),1100,(d,x,z)=>{d.position.set(x,0,z);d.rotation.set(0,rnd(0,6),0);d.scale.setScalar(rnd(.4,.8))})}

// gunung, awan
for(const[x,z,r,h,c]of[[-95,-90,40,24,0x6f9a7a],[85,-100,44,27,0x6a96a0],[-70,-30,25,18,0x5f8f7a],[60,-30,24,16,0x548a63]])mesh(new THREE.ConeGeometry(r,h,40),foto('rumput',14,9,c),[x,h/2-1,z],S,false);
const clouds=[];for(let i=0;i<0;i++){const g=grp([rnd(-60,50),rnd(17,30),rnd(-65,-35)]);for(let j=0;j<5;j++){const m=ball(rnd(1.2,2.4),M(0xffffff,1,{emissive:0x8899aa,emissiveIntensity:.35}),[j*1.7-3.4,rnd(-.3,.5),0],g,[1,.65,.8]);m.castShadow=false}clouds.push(g)}
// pohon
const DAUN=[];const V=new THREE.Vector3();
function rimbun(cx,cy,cz,r,n,sz){for(let i=0;i<n;i++){V.set(rnd(-1,1),rnd(-1,1),rnd(-1,1));if(V.lengthSq()>1){i--;continue}V.multiplyScalar(r);DAUN.push([cx+V.x,cy+V.y*.8,cz+V.z,sz*rnd(.7,1.3),rnd(0,6),rnd(-.9,.9),rnd(-.9,.9),rnd(0,1)])}}
const bark=foto('kulit',2,2,0xd8b898);
function tree(x,z,s=1,far=false){const g=grp([x,0,z]);g.scale.setScalar(s);cyl(.2,.36,2.6,bark,[0,1.3,0],g);
 for(const[a,b,c]of[[-.8,2.7,.2],[.85,2.8,-.1],[.1,3.6,.1],[0,3,-.7]]){const v=new THREE.Vector3(a,b-2,c),L=v.length(),br=cyl(.05,.12,L,bark,[a/2,2+(b-2)/2,c/2],g,8);br.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),v.normalize())}
 for(const[a,b,c,r]of[[0,3.2,0,1.25],[-.9,2.8,.2,.85],[.95,2.9,-.1,.9],[.2,4,.1,.85]])rimbun(x+a*s,b*s,z+c*s,r*s,Math.round((far?90:230)*r),(far?.55:.2)*s)}
const DF=await load('../ph/ash_color.png'),DAUNFOTO=new THREE.MeshStandardMaterial({map:DF,alphaTest:.45,side:THREE.DoubleSide,roughness:.7});
function palm(x,z,s=1,lean=.12){const g=grp([x,0,z]);g.scale.setScalar(s);let px=0;for(let i=0;i<9;i++){px+=lean*i/9;const m=cyl(.17-i*.006,.2-i*.006,.66,foto('kulit',2,.5,i%2?0xe0c098:0xc8a880),[px,.33+i*.62,0],g,10);m.rotation.z=-lean*i/9}
 for(let i=0;i<8;i++){const a=i/8*PI*2,l=grp([px,5.7,0],g);l.rotation.y=a;for(let j=0;j<7;j++){const f=mesh(new THREE.PlaneGeometry(.8,1.15-j*.11),DAUNFOTO,[.3+j*.36,.25*j-.055*j*j,0],l);f.rotation.x=-PI/2+(j%2?.35:-.35)}}
 for(const a of[0,2,4])ball(.22,0x8fbf3a,[px+Math.cos(a)*.28,5.4,Math.sin(a)*.28],g)}
function banana(x,z,s=1){const g=grp([x,0,z]);g.scale.setScalar(s);cyl(.14,.2,1.8,0x7da84a,[0,.9,0],g);for(let i=0;i<7;i++){const l=grp([0,1.75,0],g);l.rotation.y=i*.9;const m=ball(1,i%2?0x4aa53e:0x66bd4b,[.8,.35-(i%3)*.15,0],l,[.95,.035,.36]);m.rotation.z=.35-(i%3)*.25}}
[[-6.5,-3,1.1],[-12,-4,1.3],[-27,-3,1.2],[-14,13,1],[-7,-16,1.3],[11.5,-17,1.4],[2,-23,1.5],[-23,-9,1.1],[14,6,1.1],[-3,-22,1.1],[8,-22,1.2]].forEach(a=>tree(...a));
palm(-5,-7,1.15);palm(9.5,-9,1,-.1);palm(-25,4,1.1);palm(-11,-10,.95,-.12);
[[-5.5,-12,1.1],[9,-14,1],[7,-19,1.2],[-4.5,-17,.9],[5.5,-1.5,.8],[-10,-1.5,.9]].forEach(a=>banana(...a));
for(let i=0;i<34;i++){const x=rnd(-75,60),z=rnd(-86,-68);tree(x,z,rnd(1,1.8),true)}
function batu(x,z,s){const v=s>.3?varian('rock_moss_set_01',Math.floor(rnd(0,6)),true):varian('rock_07',0,true);const m=mesh(v.geo,v.mat,[x,-s*.12,z]);m.scale.setScalar(s*2);m.rotation.y=rnd(0,6)}
function semak(x,z,h){BELUKAR.push([x,z,h,rnd(0,6),Math.floor(rnd(0,5))])}
for(const[x,z]of[[-4,3.8],[5.6,3],[-5.6,.2],[-13,-.3],[-23,4.8],[7.8,-11],[-4.3,-15],[8,-17],[-3,-9.5],[6.6,1.2],[-8,5],[-21,-3]]){batu(x,z,rnd(.25,.55));batu(x+rnd(.4,.8),z+rnd(-.4,.4),rnd(.12,.24));semak(x-.6,z-.2,rnd(.5,.8))}
for(let i=0;i<46;i++){const x=rnd(-30,16),z=i%2?rnd(-24,-19.5):rnd(-9,-7.6);if(x>-5&&x<8&&z>-12)continue;semak(x,z,rnd(.6,1.25))}
{const vs=[0,1,2,3].map(i=>varian('shrub_02',i));vs.push(varian('fern_02',0));vs.forEach((v,j)=>{const list=BELUKAR.filter(b=>b[4]==j);const im=new THREE.InstancedMesh(v.geo,v.mat,list.length),d=new THREE.Object3D();list.forEach(([x,z,h,r],i)=>{d.position.set(x,0,z);d.rotation.set(0,r,0);d.scale.setScalar(j==4?h*.8:h);d.updateMatrix();im.setMatrixAt(i,d.matrix)});im.castShadow=im.receiveShadow=true;S.add(im)})}
// kolam
const kolam=mesh(new THREE.CircleGeometry(1,48),new THREE.MeshStandardMaterial({color:0x2a7f96,roughness:.06,metalness:.55,normalMap:P.water,envMapIntensity:1.6}),[-8.5,.05,-13],S,false);kolam.rotation.x=-PI/2;kolam.scale.set(2.6,2,1);
for(let i=0;i<22;i++){const a=i/22*PI*2;batu(-8.5+Math.cos(a)*2.7,-13+Math.sin(a)*2.1,rnd(.18,.34))}
const BAMBU=foto('papan',.2,.6,0xffe090);
function fence(x0,z0,x1,z1){const L=Math.hypot(x1-x0,z1-z0),n=Math.floor(L/.45),a=Math.atan2(z1-z0,x1-x0);for(let i=0;i<=n;i++){const k=i/n;cyl(.07,.075,rnd(.9,1.05),BAMBU,[lerp(x0,x1,k),.5,lerp(z0,z1,k)],S,8)}for(const y of[.35,.75]){const r=cyl(.045,.045,L,BAMBU,[(x0+x1)/2,y,(z0+z1)/2],S,8);r.rotation.set(0,-a,PI/2,'YXZ')}}
fence(-5,-18.5,9,-18.5);fence(-5,-18.5,-5,-9);fence(9,-18.5,9,-9);fence(-13,-1,-6,-1);fence(-13,6,-4,6);
// rumah panggung: dapur terbuka di sisi kanan
const win=M(0xffd27a,.6,{emissive:0xffa830,emissiveIntensity:0});
function roof(g,w,d,y,h){const sh=new THREE.Shape();sh.moveTo(-w/2,0);sh.lineTo(0,h);sh.lineTo(w/2,0);const e=new THREE.ExtrudeGeometry(sh,{depth:d,bevelEnabled:false});const m=mesh(e,d<4?foto('jerami',.4,.5,0xe8c890):foto('genteng',.45,.55,0xffffff),[0,y,-d/2],g);return m}
const house=grp([-.8,0,-5.2]);const wall=foto('anyaman',2,1,0xf2d9a8);
box(5.4,.3,3.6,0x8b5a30,[0,.45,0],house);for(const x of[-2.5,0,2.5])for(const z of[-1.6,1.6])box(.26,.6,.26,0x5b3a1e,[x,.2,z],house);
box(5,2.5,3,wall,[0,1.85,-.1],house);roof(house,6.4,4.6,3.1,1.7);
box(1,1.9,.08,0x6e4424,[0,1.55,1.43],house);ball(.07,0xffd34d,[.3,1.5,1.5],house);
for(const x of[-1.55,1.55]){box(1,.85,.06,0x5b3a1e,[x,2.1,1.42],house);box(.82,.68,.07,win,[x,2.1,1.43],house);box(.06,.7,.09,0x5b3a1e,[x,2.1,1.44],house)}
for(let i=0;i<2;i++)box(1.4,.16,.4,0x8b5a30,[0,.3-i*.17,1.95+i*.36],house);
// dapur
box(5.45,.34,.12,M(0xffffff,.9,{map:P.brick,bumpMap:P.brickB,bumpScale:3}),[0,.2,1.78],house);
const dap=grp([3.9,0,-5.2]);box(3.6,.12,3,0x9a6a3c,[0,.06,0],dap);box(3.6,2.8,.14,wall,[0,1.5,-1.45],dap);box(.14,2.8,2.9,wall,[1.75,1.5,0],dap);roof(dap,4.3,3.8,2.95,1.1);
for(const y of[1.55,2.2]){box(2.6,.08,.5,0x6e4424,[0,y,-1.15],dap)}
for(let i=0;i<4;i++){const x=-1+i*.66;cyl(.17,.13,.28,[0xb5542f,0x444444,0xd8c7a0,0x2f6f8f][i],[x,2.38,-1.15],dap)}
const piring=cyl(.55,.45,.07,0xf4f4ec,[-.35,1.63,-1.05],dap,32);mesh(new THREE.TorusGeometry(.38,.025,8,32),M(0x3f7fd0),[-.35,1.675,-1.05],dap).rotation.x=PI/2;
box(.9,.55,.6,M(0xffffff,.9,{map:P.brick,bumpMap:P.brickB,bumpScale:3}),[1.05,.4,-.9],dap);cyl(.3,.24,.3,0x333333,[1.05,.83,-.9],dap);
// lentera
const lamps=[];for(const[x,z]of[[-4.2,-1.8],[5.8,-8.8],[-8,7]]){cyl(.06,.09,2.3,0x4a3420,[x,1.15,z]);const b=ball(.2,M(0xffe2a0,.5,{emissive:0xffb340,emissiveIntensity:0}),[x,2.4,z]);const L=new THREE.PointLight(0xffa640,0,9,1.6);L.position.set(x,2.4,z+.3);S.add(L);lamps.push([b,L])}
// ikan asin
function fish(par,p,s=1){const g=grp(p,par);g.scale.setScalar(s);const c=foto('goni',1,1,0xf2d8a0);ball(.22,c,[0,0,0],g,[1.45,.55,.32]);const t=mesh(new THREE.ConeGeometry(.13,.2,3),M(0xb89a62),[-.38,0,0],g);t.rotation.z=-PI/2;t.scale.z=.35;ball(.035,0x222222,[.2,.035,.07],g);for(let i=0;i<3;i++)box(.02,.16,.02,0x9c7f4c,[-.12+i*.09,0,.072],g);return g}
// pasar
const stall=grp([-19,0,-.8]);for(const x of[-2,2])for(const z of[-.8,.8])cyl(.09,.09,3,0x8b5a30,[x,1.5,z],stall);
for(let i=0;i<10;i++){const a=box(.46,.1,2.3,i%2?0xf2f2ea:0xd9433b,[-2.07+i*.46,3.05,0],stall);a.rotation.x=.16;ball(.23,i%2?0xf2f2ea:0xd9433b,[-2.07+i*.46,2.85,1.12],stall,[1,1,.3])}
box(4.2,.18,1.5,M(0xffffff,.8,{map:wood}),[0,1,.1],stall);box(4,.85,.1,wall,[0,.5,.75],stall);
for(let i=0;i<14;i++){const f=fish(stall,[-1.75+(i%7)*.58,1.2+(i>6?.1:0),i>6?-.25:.35],.9);f.rotation.set(-PI/2+.3,0,rnd(-.3,.3))}
cyl(.03,.03,4,0x5b3a1e,[0,2.6,.7],stall).rotation.z=PI/2;const gant=[];for(let i=0;i<8;i++){const f=fish(stall,[-1.6+i*.45,2.25,.7],.95);f.rotation.z=-PI/2;gant.push(f)}
const sign=tex(512,160,(g,w,h)=>{g.drawImage(PH.papan.d.image,0,0,w,h);g.fillStyle='rgba(20,90,55,.55)';g.fillRect(0,0,w,h);g.strokeStyle='#ffe08a';g.lineWidth=10;g.strokeRect(10,10,w-20,h-20);g.fillStyle='#fff';g.font='bold 82px sans-serif';g.textAlign='center';g.textBaseline='middle';g.fillText('IKAN ASIN',w/2,h/2+4)});
box(3,.9,.08,M(0xffffff,.8,{map:sign}),[0,3.7,.6],stall);
for(const[x,z]of[[-22.3,.5],[-15.8,-.6],[-22,3.4]]){prop('wooden_bucket_01',.75,[x,0,z]);for(let i=0;i<9;i++)ball(.17,[0xe2563c,0x7cb83e,0xf0b429][(i)%3],[x+rnd(-.3,.3),.75+rnd(0,.12),z+rnd(-.3,.3)])}
for(const[x,z,h]of[[-21.6,-1.4,.95],[-16.4,-1.7,.95],[5.9,-3,.9],[-3.9,-3.6,.85]])prop('barrel_03',h,[x,0,z]);
for(const[x,z,h,r]of[[-16,1,.55,.3],[-21,1.9,.45,-.4],[6.4,-4,.6,.2]]){prop('wooden_crate_01',h,[x,0,z]).rotation.y=r}
for(const[x,z]of[[-18,.9],[-20.4,.8],[-3,-3],[6,-15.5]])prop('wicker_basket_01',.5,[x,0,z]);
// kebun: lubang, gundukan
const hole=mesh(new THREE.CircleGeometry(1,32),foto('tanah',1.5,1.5,0x4a2a18),[2,.035,-13],S,false);hole.rotation.x=-PI/2;
const mound=ball(1,foto('tanah',3,2,0xb07850),[2,0,-13],S,[1,.001,.75]);
const pile=ball(.6,foto('tanah',3,2,0xc08860),[3.5,0,-13.4],S,[1,.001,.9]);
const buried=[];for(let i=0;i<10;i++){const f=fish(S,[0,-5,0],1.1);buried.push(f)}
// karakter bersendi
function makeChar(o){const root=grp();const body=grp([0,1.12,0],root);const skin=M(o.skin,.7);
 const torso=grp([0,0,0],body);mesh(new THREE.CapsuleGeometry(.34,.45,8,20),foto('kain',2,2,new THREE.Color(o.shirt).multiplyScalar(1.9)),[0,.42,0],torso).scale.z=.75;cyl(.33,.36,.22,o.pants,[0,.08,0],torso).scale.z=.75;cyl(.345,.345,.09,o.belt,[0,.2,0],torso).scale.z=.77;
 for(let i=0;i<3;i++)ball(.028,0xf5e9c8,[0,.38+i*.14,.262],torso);
 const sr=grp([0,.46,0],torso);sr.rotation.set(PI/2-.15,.72,0);sr.scale.set(1,.72,1);mesh(new THREE.TorusGeometry(.4,.085,12,40),foto('kain',8,1,new THREE.Color(o.s1).multiplyScalar(2)),[0,0,0],sr);
 for(const z of[-.045,.045])mesh(new THREE.TorusGeometry(.4+.0,.022,8,40),foto('kain',8,1,new THREE.Color(o.s2).multiplyScalar(1.8)),[0,0,z*1.6],sr).scale.setScalar(1.13);
 const head=grp([0,1.02,0],torso);const hd=grp([0,.36,0],head);
 const wajah=new THREE.Mesh(new THREE.PlaneGeometry(1.41,1.41),new THREE.MeshBasicMaterial({map:FACE[o.who+'_biasa_0_0'],alphaTest:.5,toneMapped:false,fog:false}));wajah.castShadow=true;
 wajah.customDepthMaterial=new THREE.MeshDepthMaterial({depthPacking:THREE.RGBADepthPacking,map:FACE[o.who+'_back'],alphaTest:.5});hd.add(wajah);
 if(o.iket){const topi=grp([0,.11,0],hd);mesh(new THREE.SphereGeometry(.47,28,12,0,PI*2,0,PI*.34),foto('kain',3,2,0xb87850),[0,.02,0],topi);mesh(new THREE.TorusGeometry(.41,.045,8,36),M(0x3a1c0e),[0,.25,0],topi).rotation.x=PI/2;
  const t=mesh(new THREE.ConeGeometry(.13,.36,4),M(0x5a2f1a),[.14,.56,-.08],topi);t.rotation.z=-.5;const t2=mesh(new THREE.ConeGeometry(.1,.3,4),M(0x6e3a20),[-.18,.5,-.1],topi);t2.rotation.z=.8}
 else{cyl(.33,.37,.3,foto('kain',3,1,0x30303a),[0,.48,0],hd,28)}
 const lidi=M(0x0b0b0d,.55);
 const arm=s=>{const sh=grp([s*.37,.78,0],torso);cap(.036,.4,lidi,[0,-.21,0],sh);const el=grp([0,-.42,0],sh);ball(.04,lidi,[0,0,0],el);cap(.034,.38,lidi,[0,-.2,0],el);const ha=grp([0,-.4,0],el);ball(.075,lidi,[0,0,0],ha);return{sh,el,ha}};
 const leg=s=>{const hp=grp([s*.15,0,0],body);cap(.044,.54,lidi,[0,-.27,0],hp);const kn=grp([0,-.55,0],hp);ball(.048,lidi,[0,0,0],kn);cap(.042,.48,lidi,[0,-.26,0],kn);ball(.12,lidi,[0,-.52,.07],kn,[.85,.48,1.45]);return{hp,kn}};
 return{root,body,torso,head,hd,wajah,who:o.who,key:o.who+'_biasa_0_0',aL:arm(-1),aR:arm(1),lL:leg(-1),lR:leg(1)}}
const K=makeChar({who:'kabayan',skin:0xd99a66,nose:0xc98252,shirt:0x2b3350,pants:0x181820,belt:0x8a2f22,hair:0x1c130c,iket:true,s1:'#a3262a',s2:'#f0c04a'});
const A=makeChar({who:'abah',skin:0xc98a5c,nose:0xb8744a,shirt:0xf1ead8,pants:0x4a3b2a,belt:0x222222,hair:0xeeeeee,iket:false,s1:'#1f6f5a',s2:'#e8e2c8'});
// properti di tangan
const bakul=grp([0,-.22,.05],K.aR.ha);prop('wicker_basket_01',.23,[0,-.12,0],bakul);for(let i=0;i<4;i++){const f=fish(bakul,[rnd(-.08,.08),.14+i*.02,rnd(-.08,.08)],.6);f.rotation.set(-PI/2,0,i)}
const skop=grp([0,0,0],K.aR.ha);cyl(.03,.03,1,0x8b5a30,[0,-.25,.1],skop).rotation.x=-.5;box(.24,.3,.04,0x8f9498,[0,-.74,.36],skop).rotation.x=-.5;
const gembor=grp([0,-.15,.15],K.aR.ha);{const g=prop('watering_can_metal_01',.42,[0,-.2,.05],gembor);g.rotation.y=-PI/2}
const air=[];for(let i=0;i<60;i++)air.push(ball(.035,M(0x7fd4ff,.15,{emissive:0x2a88cc,emissiveIntensity:.5}),[0,-9,0],S,[1,1.7,1]));
// lampu ide, gelembung pikiran, hati, bau, bintang
const bulb=grp();ball(.24,M(0xffe14a,.3,{emissive:0xffc400,emissiveIntensity:1.6}),[0,0,0],bulb);cyl(.1,.09,.14,0x8a8f96,[0,-.27,0],bulb);for(let i=0;i<8;i++){const a=i/8*PI*2;box(.05,.18,.05,M(0xffd000,.4,{emissive:0xffb000}),[Math.cos(a)*.45,Math.sin(a)*.45,0],bulb).rotation.z=a-PI/2}
const think=grp();const tb=M(0xffffff,.9,{emissive:0x777777});for(const[x,y,r]of[[0,0,.8],[-.75,-.1,.55],[.75,-.05,.58],[-.35,.45,.55],[.4,.48,.55],[0,-.4,.6]])ball(r,tb,[x,y,-.45],think,[1,1,.35]);ball(.17,tb,[-.55,-1.15,0],think);ball(.1,tb,[-.7,-1.45,.1],think);
const t1=grp([0,-.2,.25],think);cyl(.07,.1,.8,0x8b5a30,[0,0,0],t1);for(let i=0;i<7;i++){const a=i/7*PI*2;const l=ball(.28,0x4aa53e,[Math.cos(a)*.3,.45+Math.sin(a)*.18,0],t1,[1,.28,.2]);l.rotation.z=a}
for(const[x,r]of[[-.22,.9],[0,.15],[.22,-.9]]){const u=cap(.085,.3,0x9a6038,[x,-.52,.1],t1);u.rotation.z=r}
const t2=grp([0,-.2,.25],think);cyl(.08,.12,.9,0x8b5a30,[0,-.05,0],t2);ball(.5,0x3f8f3a,[0,.55,-.1],t2,[1.2,.9,.4]);for(let i=0;i<7;i++){const f=fish(t2,[-.45+(i%4)*.3+(i>3?.14:0),.75-(i>3?.38:0),.22],.55);f.rotation.z=-PI/2}
function heartGeo(){const h=new THREE.Shape();h.moveTo(0,-.16);h.bezierCurveTo(-.3,.05,-.14,.26,0,.1);h.bezierCurveTo(.14,.26,.3,.05,0,-.16);return new THREE.ExtrudeGeometry(h,{depth:.06,bevelEnabled:false})}
const hg=heartGeo(),hearts=[];for(let i=0;i<8;i++)hearts.push(mesh(hg,M(0xff4f74,.4,{emissive:0x991133}),[0,-9,0]));
const stink=[];for(let i=0;i<26;i++){const pts=[];for(let j=0;j<20;j++)pts.push(new THREE.Vector3(Math.sin(j*.7)*.18,j*.07,0));const m=mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts),40,.035,6),new THREE.MeshBasicMaterial({color:0xb6f25a,transparent:true,opacity:.75}),[0,-9,0],S,false);stink.push(m)}
const stars=new THREE.Group();S.add(stars);for(let i=0;i<260;i++){const a=rnd(0,PI*2),e=rnd(.08,1.2);const m=new THREE.Mesh(new THREE.SphereGeometry(rnd(.1,.28),6,4),new THREE.MeshBasicMaterial({color:0xffffff,fog:false}));m.position.set(Math.cos(a)*Math.cos(e)*220,Math.sin(e)*220,Math.sin(a)*Math.cos(e)*220);stars.add(m)}
const moon=ball(4,new THREE.MeshBasicMaterial({color:0xfff6cf,fog:false,map:P.moon}),[-25,42,-95]);
// kucing
function cat(c,c2){const g=grp();const bulu=k=>foto('kain',3,3,0xffffff,{map:null,color:k}),m=bulu(c),m2=bulu(c2);const b=grp([0,.34,0],g);const bb=cap(.19,.34,m,[0,0,0],b);bb.rotation.x=PI/2;
 const h=grp([0,.25,.33],b);ball(.21,m,[0,0,0],h,[1.1,1,.95]);ball(.09,m2,[0,-.06,.16],h,[1.2,.8,.8]);ball(.025,0xe06a7a,[0,-.03,.235],h);
 for(const s of[-1,1]){const e=mesh(new THREE.ConeGeometry(.075,.16,4),m,[s*.12,.2,0],h);e.rotation.z=-s*.3;ball(.048,M(0x9fe04a,.3,{emissive:0x335500}),[s*.085,.035,.175],h);ball(.022,0x111111,[s*.085,.035,.215],h,[.5,1.4,.6]);for(const y of[-.04,-.08]){const w=box(.19,.006,.006,0xffffff,[s*.17,y,.19],h);w.rotation.z=s*(y+.06)*4}}
 const legs=[];for(const[x,z]of[[-.11,.17],[.11,.17],[-.11,-.17],[.11,-.17]]){const l=grp([x,-.08,z],b);cap(.052,.17,m,[0,-.12,0],l);ball(.062,m2,[0,-.24,.02],l,[1,.7,1.2]);legs.push(l)}
 const tail=[];let p=b;for(let i=0;i<5;i++){const s=grp(i?[0,.13,0]:[0,.06,-.33],p);cap(.042-i*.003,.11,i==4?m2:m,[0,.065,0],s);tail.push(s);p=s}
 return{g,b,h,legs,tail}}
const CC=[[0xe8903a,0xffe8c8],[0x8a8d92,0xf0f0f0],[0x222226,0xffffff],[0xf3efe6,0xffffff],[0xb5702e,0xf3d9a8]];
const cats=[];for(let i=0;i<28;i++){const c=cat(...CC[i%5]);let x,z,ok=false;for(let n=0;n<200&&!ok;n++){x=rnd(-2.8,7.4);z=rnd(-17,-10.3);ok=Math.hypot(x-.2,z+12.2)>1.2&&Math.hypot(x-4,z+11.6)>1.1&&cats.every(o=>Math.hypot(o.x-x,o.z-z)>.8)}c.x=x;c.z=z;c.ph=rnd(0,7);c.s=rnd(.85,1.2);c.a=Math.atan2((i%3?1.5:2)-x,(i%3?-9:-13)-z)+rnd(-.4,.4);cats.push(c)}
{const daun=await load('../ph/oak_color.png');const g=new THREE.PlaneGeometry(2.3,2.3,2,2),p=g.attributes.position;for(let i=0;i<p.count;i++)p.setZ(i,Math.abs(p.getX(i))*.25);g.computeVertexNormals();
const list=DAUN.filter((_,i)=>i%2==0);const im=new THREE.InstancedMesh(g,goyang(new THREE.MeshStandardMaterial({map:daun,alphaTest:.45,roughness:.75,side:THREE.DoubleSide,emissive:0xffffff,emissiveMap:daun,emissiveIntensity:.12}),'.015'),list.length),d=new THREE.Object3D(),c=new THREE.Color();
list.forEach(([x,y,z,s,ry,rx,rz,k],i)=>{d.position.set(x,y,z);d.rotation.set(rx-.3,ry,rz);d.scale.setScalar(s);d.updateMatrix();im.setMatrixAt(i,d.matrix);im.setColorAt(i,c.set(0xc8e8b0).lerp(new THREE.Color(0xffffff),k))});im.castShadow=true;im.receiveShadow=true;
im.customDepthMaterial=new THREE.MeshDepthMaterial({depthPacking:THREE.RGBADepthPacking,map:daun,alphaTest:.45});S.add(im)}
// ---------- desa: gunung, sawah, rumah, warga, hewan ----------
const HIDUP=[];
{const pts=[[62,0],[46,6],[32,16],[21,28],[13,39],[8,45],[5.5,46],[4,43.5]].map(p=>new THREE.Vector2(...p));const g=new THREE.LatheGeometry(new THREE.SplineCurve(pts).getPoints(48),96),p=g.attributes.position,col=[],c=new THREE.Color();
 for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i),a=Math.atan2(z,x),k=1+(Math.sin(a*11+y*.18)*.05+Math.sin(a*23-y*.4)*.025+Math.sin(a*5)*.06)*(1-y/60);p.setXYZ(i,x*k,y+Math.sin(a*7)*(y>40?1.2:.3),z*k);
  c.set(0x6fae6a).lerp(new THREE.Color(0x4f7f8a),clamp(y/34)).lerp(new THREE.Color(0x8a7b78),clamp((y-30)/12));col.push(c.r,c.g,c.b)}
 g.setAttribute('color',new THREE.Float32BufferAttribute(col,3));g.computeVertexNormals();const gn=foto('batu',24,8,0xffffff,{vertexColors:true,map:null,roughness:1});mesh(g,gn,[-10,-1,-175],S,false);
 for(let i=0;i<7;i++){const m=ball(1.4+i*.45,new THREE.MeshBasicMaterial({color:0xf2f4f8,transparent:true,opacity:.22-i*.025}),[0,0,0]);m.castShadow=false;HIDUP.push(t=>{const k=(t*.05+i/7)%1;m.position.set(-10+k*26,46+k*20,-175);m.scale.setScalar(.5+k*1.6)})}}
// sawah bertingkat
function tuft(){const pos=[],col=[],nor=[],A=new THREE.Color(0x3f8f22),B=new THREE.Color(0xc4ee55);for(let b=0;b<9;b++){const a=b*2.4,r=rnd(0,.16),h=rnd(.32,.55),x=Math.cos(a)*r,z=Math.sin(a)*r,dx=Math.cos(a)*.2,dz=Math.sin(a)*.2,w=.04;
 for(const[v,c]of[[[x-w,0,z],A],[[x+w,0,z],A],[[x+dx,h,z+dz],B]]){pos.push(...v);col.push(c.r,c.g,c.b);nor.push(0,1,0)}}const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('color',new THREE.Float32BufferAttribute(col,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(nor,3));return g}
const padi=[];const airS=new THREE.MeshStandardMaterial({color:0x6fa3a0,roughness:.08,metalness:.5,normalMap:P.water,envMapIntensity:1.5});
for(let r=0;r<6;r++)for(let i=-6;i<6;i++){const w=10,d=6.4,x=i*w+(r%2)*4+3,z=-27-r*d,y=r*.34;box(w,.34+y,.45,foto('tanah',8,1,0xc89868),[x,(y+.34)/2-.02,z+d/2],S);box(.45,.3+y,d,foto('tanah',1,5,0xc89868),[x-w/2,(y+.3)/2-.02,z],S);
 const a=mesh(new THREE.PlaneGeometry(w,d),r%3==1?foto('tanah',5,3,0x9a7a50):airS,[x,y+.08,z],S,false);a.rotation.x=-PI/2;
 const n=r<2?150:r<4?80:40,hij=(r+i+20)%4==0;for(let k=0;k<n;k++)padi.push([x+rnd(-w/2+.5,w/2-.5),y+.06,z+rnd(-d/2+.5,d/2-.5),rnd(.8,1.5)*(r>3?1.4:1),hij])}
{const g=tuft(),m=goyang(new THREE.MeshStandardMaterial({vertexColors:true,roughness:1,side:THREE.DoubleSide}),'.5'),im=new THREE.InstancedMesh(g,m,padi.length),d=new THREE.Object3D(),c=new THREE.Color();padi.forEach(([x,y,z,sc,h],i)=>{d.position.set(x,y,z);d.rotation.set(0,i,0);d.scale.set(sc,sc*1.2,sc);d.updateMatrix();im.setMatrixAt(i,d.matrix);im.setColorAt(i,c.set(h?0xfff0a0:0xffffff))});S.add(im)}
// rumah kampung
function rumah(x,z,ry,sc,y=0){const g=grp([x,y,z]);g.rotation.y=ry;g.scale.setScalar(sc);for(const a of[-1.7,1.7])for(const b of[-1.1,1.1])box(.22,.5,.22,0x5b3a1e,[a,.25,b],g);box(3.8,.2,2.6,0x8b5a30,[0,.55,0],g);box(3.5,1.9,2.3,foto('anyaman',1.6,1,[0xf2d9a8,0xd8f0d0,0xf0c0a0,0xe8e8f0][Math.abs(Math.round(x+z))%4]),[0,1.6,0],g);
 roof(g,4.6,3.4,2.5,1.4);box(.75,1.4,.06,0x6e4424,[0,1.35,1.18],g);for(const a of[-1.15,1.15]){box(.75,.65,.05,0x5b3a1e,[a,1.75,1.17],g);box(.6,.5,.06,win,[a,1.75,1.18],g)}return g}
const RUMAH=[[-24,-15,.5,1],[-33,-9,.9,1.1],[-17,-20,.25,.95],[-38,-22,.5,1.2],[15,-13,-.7,1],[21,-22,-.4,1.15],[13,-22,-.2,.9],[29,-12,-.9,1.1],[34,-24,-.5,1.2],[-30,-21,.4,1]];
RUMAH.forEach(([x,z,ry,sc],i)=>{rumah(x,z,ry,sc);if(i%2==0)for(let j=0;j<6;j++){const m=ball(.22,new THREE.MeshBasicMaterial({color:0xe8e8ee,transparent:true,opacity:.45}),[0,-9,0]);m.castShadow=false;HIDUP.push(t=>{const k=(t*.22+j/6+i*.13)%1;m.position.set(x+.8+k*1.6+Math.sin(t*2+j)*.12,3.9*sc+k*2.6,z);m.scale.setScalar(.5+k*1.8)})}});
for(const[x,z,r]of[[-18,-58,.1],[-8,-64,-.1],[14,-60,.2],[30,-55,-.3],[-40,-52,.4],[44,-40,-.6]])rumah(x,z,r,1.2,2);
[[-21,-19],[-28,-13],[18,-18],[25,-17],[-36,-15],[11,-25],[-13,-23],[39,-18],[-46,-34],[24,-30]].forEach(([x,z],i)=>palm(x,z,rnd(.9,1.35),(i%2?1:-1)*.1));
[[-27,-18],[17,-24],[-20,-13],[31,-18]].forEach(a=>banana(...a,1.3));
// umbul-umbul dan jemuran
for(const[x0,x1,z,y]of[[-30,-18,-12,2.6],[13,24,-17,2.6]]){for(const x of[x0,x1])cyl(.06,.08,y+.2,BAMBU,[x,y/2,z],S,8);box(x1-x0,.02,.02,0x333333,[(x0+x1)/2,y,z]);for(let i=0;i<9;i++){const k=box(.55,.7,.03,foto('kain',1,1,[0xe2463c,0x3f8fd0,0xf0b429,0xffffff,0x5aa845][i%5]),[lerp(x0+.7,x1-.7,i/8),y-.36,z]);HIDUP.push(t=>k.rotation.x=Math.sin(t*2.2+i)*.22)}}
// petani bercaping
function warga(x,y,z,baju,fase,jalan){const g=grp([x,y,z]);const lidi=M(0x0b0b0d,.55);for(const a of[-.13,.13])cap(.045,.7,lidi,[a,.42,0],g);const b=grp([0,.85,0],g);cap(.28,.4,foto('kain',2,2,baju),[0,.35,0],b);
 const h=new THREE.Mesh(new THREE.PlaneGeometry(1.25,1.25),new THREE.MeshBasicMaterial({map:FACE[(fase%2?'abah':'kabayan')+'_senang_0_0'],alphaTest:.5,fog:true,toneMapped:false}));h.position.set(0,1.12,.05);b.add(h);
 mesh(new THREE.ConeGeometry(.6,.34,20),foto('goni',3,1,0xf0d080),[0,1.56,0],b);const tg=cap(.035,.55,lidi,[.36,.4,.18],b);tg.rotation.x=-1.1;const tk=cap(.035,.55,lidi,[-.36,.4,.18],b);tk.rotation.x=-1.1;
 HIDUP.push(t=>{if(jalan){const k=((t*.035+fase*.21)%1);g.position.x=lerp(jalan[0],jalan[1],k);g.position.y=Math.abs(Math.sin(t*6+fase))*.08;g.rotation.y=0}else b.rotation.x=.35+Math.sin(t*2.6+fase)*.35;h.material.color.setScalar(clamp(sun.intensity/2.4,.4,.95))})}
warga(-9,.1,-28,0xc0503a,0);warga(3,.1,-30,0x3f7f4f,1);warga(12,.45,-34,0x3f6fb0,2);warga(-19,.45,-35,0xb08030,3);warga(-2,.8,-40,0x8a4a8a,5);
warga(-30,0,-23.2,0x2f8f8f,1,[-30,28]);warga(20,0,-23.6,0xd07030,4,[28,-30]);
// bebek berbaris di sawah, ayam, burung
for(let i=0;i<7;i++){const g=grp();ball(.2,0xf6f2e8,[0,.2,0],g,[1.35,.9,.9]);ball(.11,0xf6f2e8,[.24,.44,0],g);const p=mesh(new THREE.ConeGeometry(.05,.13,8),M(0xf2a020),[.37,.43,0],g);p.rotation.z=-PI/2;HIDUP.push(t=>{const k=((t*.028+i*.035)%1);g.position.set(lerp(-9,12,k),.1+Math.sin(t*7+i)*.025,-26.4)})}
for(let i=0;i<9;i++){const x=[-6,-4.6,7.6,9,-13,-14.2,6.9,-7.5,10.5][i],z=[-6,-9,-4,-10,3.5,-3,-16,-15,-5][i];const g=grp([x,0,z]);const c=[0xc8702a,0xf4efe4,0x7a3a1a][i%3],h=grp([0,.34,0],g);ball(.17,c,[0,0,0],h,[1,.95,1.35]);const k=grp([0,.1,.2],h);ball(.09,c,[0,.1,0],k);ball(.035,0xd92f2f,[0,.19,0],k);const p=mesh(new THREE.ConeGeometry(.03,.09,6),M(0xf2a020),[0,.09,.11],k);p.rotation.x=PI/2;ball(.11,c,[0,.09,-.24],h,[.5,1.2,.8]);for(const a of[-.06,.06])cyl(.012,.012,.2,0xe0a030,[a,.1,0],g,6);g.scale.setScalar(1.15);
 HIDUP.push(t=>{h.rotation.x=Math.max(0,Math.sin(t*4+i*1.7))*.5;g.rotation.y=Math.sin(t*.4+i*2)*1.4})}
for(let i=0;i<11;i++){const g=grp(),w=[-1,1].map(a=>{const q=grp([0,0,0],g);box(.9,.05,.24,0x2a2a30,[a*.45,0,0],q);return[q,a]});const y=rnd(11,17),z=rnd(-70,-38),f=rnd(0,1);HIDUP.push(t=>{g.position.set(((t*2.6+f*90+i*1.8)%110)-55,y+Math.sin(t+i)*.6,z);w.forEach(([q,a])=>q.rotation.z=a*Math.sin(t*8+i)*.55)})}
// ---------- pose ----------
function reset(c){c.body.position.set(0,1.12,0);c.body.rotation.set(0,0,0);c.torso.rotation.set(0,0,0);c.head.rotation.set(0,0,0);for(const[a,s]of[[c.aL,-1],[c.aR,1]]){a.sh.rotation.set(0,0,s*.14);a.el.rotation.set(-.12,0,0)}for(const l of[c.lL,c.lR]){l.hp.rotation.set(0,0,0);l.kn.rotation.set(0,0,0)}c.root.visible=true}
function face(c,t,{open=0,mood='biasa',talk=false}={}){const bl=(t+(c===A?1.7:0))%3.4<.12;let o=open;if(talk){const v=MULUT[Math.round(t*24)]||0;o=v<.1?0:Math.min(1,.12+v*.95)}if(mood=='tawa')o=.75+.25*Math.sin(t*18);if(mood=='kaget')o=Math.max(o,.8);
 const m=o<.08?0:o<.33?1:o<.66?2:3;c.key=`${c.who}_${mood}_${m}_${bl?1:0}`}
function hadapMuka(c){const hp=new THREE.Vector3(),q=new THREE.Quaternion();c.hd.getWorldPosition(hp);c.torso.getWorldQuaternion(q);const fw=new THREE.Vector3(0,0,1).applyQuaternion(q),kc=cam.position.clone().sub(hp);
 let a=Math.atan2(kc.x,kc.z)-Math.atan2(fw.x,fw.z);a=Math.atan2(Math.sin(a),Math.cos(a));const key=Math.abs(a)>1.95?c.who+'_back':c.key;c.wajah.material.map=FACE[key];
 c.hd.getWorldQuaternion(q);const roll=new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0,0,1),-c.head.rotation.z*Math.cos(a));c.wajah.quaternion.copy(q.invert().multiply(cam.quaternion).multiply(roll));
 const g=clamp((sun.intensity-1)/2);c.wajah.material.color.setRGB(lerp(.42,.97,g),lerp(.47,.96,g),lerp(.7,.94,g))}
function walk(c,sp,t,amp=1){const p=t*sp;const s=Math.sin(p);c.lL.hp.rotation.x=s*.65*amp;c.lR.hp.rotation.x=-s*.65*amp;c.lL.kn.rotation.x=Math.max(0,-Math.cos(p))*1*amp;c.lR.kn.rotation.x=Math.max(0,Math.cos(p))*1*amp;c.aL.sh.rotation.x=-s*.55*amp;c.aR.sh.rotation.x=s*.55*amp;c.body.position.y=1.12+Math.abs(Math.cos(p))*.07*amp}
const at=(c,x,z,ry)=>{c.root.position.set(x,0,z);c.root.rotation.y=ry};
const face2=(x0,z0,x1,z1)=>Math.atan2(x1-x0,z1-z0);
function arms(c,l,r){if(l){c.aL.sh.rotation.set(l[0],0,l[1]);c.aL.el.rotation.x=l[2]}if(r){c.aR.sh.rotation.set(r[0],0,r[1]);c.aR.el.rotation.x=r[2]}}
function jalur(pts,k){let L=0;const d=[];for(let i=1;i<pts.length;i++){const l=Math.hypot(pts[i][0]-pts[i-1][0],pts[i][1]-pts[i-1][1]);d.push(l);L+=l}let u=clamp(k)*L,i=0;while(i<d.length-1&&u>d[i])u-=d[i++];const a=pts[i],b=pts[i+1],f=u/d[i];return[lerp(a[0],b[0],f),lerp(a[1],b[1],f),face2(a[0],a[1],b[0],b[1])]}
const RUTE_K=[[-11,2.6],[0,3],[7.2,-.4],[7.6,-8],[3,-12],[.35,-13]],RUTE_A=[[4,-11.6],[7.6,-9],[7.3,-2.6],[3.75,-4.75]];
function poseK(t){reset(K);bakul.visible=skop.visible=gembor.visible=false;K.torso.rotation.x=Math.sin(t*2.4)*.01;const F=face2(.35,-13,3.2,-11);
 if(t<2.1){at(K,-2.4,2.2,face2(-2.4,2.2,-.7,1.6)*.75);K.head.rotation.x=Math.max(0,Math.sin(t*5))*.18*seg(t,1,1.4);bakul.visible=true;face(K,t,{mood:'malas'})}
 else if(t<5.2){const k=clamp((t-2.1)/3.1);at(K,lerp(-2.4,-17,k),lerp(2.2,1.7,k),-PI/2+.55);walk(K,12,t,1.1);bakul.visible=true;face(K,t,{mood:'biasa'})}
 else if(t<6.5){at(K,-17,1.7,lerp(-PI/2+.55,-2.5,seg(t,5.2,5.6)));bakul.visible=true;arms(K,[-1.3,-.2,-.3],null);face(K,t,{mood:'biasa'})}
 else if(t<8.9){const k=clamp((t-6.5)/2.4);at(K,lerp(-17,-10,k),lerp(1.7,2.7,k),PI/2-.55);walk(K,6,t,.8);K.torso.rotation.x=.25;K.head.rotation.x=.2;bakul.visible=true;face(K,t,{mood:'malas'})}
 else if(t<11.2){const k=clamp((t-9.3)/1.6);at(K,lerp(-10,-11,k),lerp(2.7,2.6,k),lerp(PI/2-.55,-.55,seg(t,8.9,9.5))*(1-seg(t,10.6,11.1)));if(t>9.3&&t<10.9)walk(K,6,t,.6);K.torso.rotation.x=.28;K.head.rotation.x=.25;bakul.visible=true;face(K,t,{mood:'malas',open:within(t,9.8,10.5)?.6:0})}
 else if(t<21.3){at(K,-11,2.6,0);
  if(t<11.6){K.head.rotation.set(-.15,0,.18);arms(K,null,[-.9,-.35,-2.2]);face(K,t,{mood:'bingung'})}
  else if(t<12.85){const j=Math.sin(seg(t,11.6,12.3)*PI);K.body.position.y=1.12+j*.45;arms(K,[-.2,-.5,-.3],[0,2.85,-.05]);face(K,t,{mood:'kaget'})}
  else if(t<20.1){arms(K,[-.6,-.5,-.9+Math.sin(t*5)*.3],[-.7,.45,-1.1+Math.sin(t*4.2)*.35]);K.head.rotation.z=Math.sin(t*2.6)*.1;face(K,t,{talk:true,mood:t>18.5?'senang':'biasa'})}
  else{const j=Math.abs(Math.sin((t-20.1)*7));K.body.position.y=1.12+j*.4;arms(K,[0,-2.6,-.2],[0,2.6,-.2]);face(K,t,{mood:'tawa'})}}
 else if(t<24){const[x,z,r]=jalur(RUTE_K,(t-21.3)/2.6);at(K,x,z,t<23.8?r:PI/2);walk(K,17,t,1.25);skop.visible=true;face(K,t,{mood:'senang'})}
 else if(t<25.15){at(K,.35,-13,PI/2);const d=Math.sin((t-24)*10);skop.visible=true;K.torso.rotation.x=.45+d*.22;arms(K,[-1.1+d*.4,.1,-.4],[-1.15+d*.55,-.1,-.35]);K.lL.kn.rotation.x=K.lR.kn.rotation.x=.35;K.lL.hp.rotation.x=K.lR.hp.rotation.x=-.3;K.body.position.y=1.05;face(K,t,{mood:'biasa',open:d>.7?.4:0})}
 else if(t<28.6){at(K,.35,-13,PI/2);const d=Math.sin((t-25.15)*PI*2/.32);K.torso.rotation.x=.35;arms(K,[-.9,-.1,-.7],[-1.2+d*.25,0,-.5]);face(K,t,{mood:'senang'})}
 else if(t<31.4){at(K,.35,-13,PI/2-.5);gembor.visible=true;K.torso.rotation.x=.18;arms(K,[-.5,-.45,-1.2],[-1.25+Math.sin(t*3)*.08,0,-.3]);K.head.rotation.z=.2;face(K,t,{mood:'senang'})}
 else if(t<38){at(K,.35,-13,lerp(PI/2-.5,F*.5,seg(t,31.6,32.6)));face(K,t,{mood:t<34.7?'biasa':'malas'})}
 else if(t<44.3){at(K,.35,-12.6,.35);const q=within(t,39.9,44.2);arms(K,[.1,-.75,-1.7],q?(t<41.4?[-.6,.5,-1.5+Math.sin(t*8)*.18]:[-1,.25,-1+Math.sin(t*9)*.25]):[.1,.75,-1.7]);K.torso.rotation.z=Math.sin(t*3)*.06;K.head.rotation.z=.14;face(K,t,{talk:q,mood:t>41.4&&t<43?'senang':'biasa'})}
 else if(t<47.4){K.root.visible=false}
 else if(t<52.4){at(K,.4,-12.6,.1);const j=Math.abs(Math.sin((t-47.4)*6.2));K.body.position.y=1.12+j*.5;arms(K,[0,-2.5-Math.sin(t*12)*.25,-.3],[0,2.5+Math.sin(t*12)*.25,-.3]);K.lL.kn.rotation.x=K.lR.kn.rotation.x=(1-j)*.5;face(K,t,{mood:'kaget',talk:within(t,49.9,52.3)})}
 else if(t<57.1){at(K,.2,-12.2,.5);arms(K,[-.1,-.3,-.2],[-.3,1.3,-.2]);face(K,t,{mood:'senang'})}
 else if(t<65.5){at(K,.2,-12.2,.3);const q=within(t,58.7,62.7);if(q)arms(K,[.1,-.75,-1.7],t>60.8?[-.5,.9,-.6]:[-1.2,.15,-.7]);else arms(K,[.1,-.75,-1.7],[.1,.75,-1.7]);K.torso.rotation.x=-.08;K.head.rotation.x=-.1;face(K,t,{mood:t<58.7?'senang':t>63?'biasa':'senang',talk:q})}
 else if(t<69.2){at(K,.2,-12.2,.3);if(t<67.35){arms(K,null,[-.9,-.35,-2.2]);K.head.rotation.z=.2;face(K,t,{mood:'bingung'})}else{arms(K,[-.3,-.85,-1.2],[-.3,.85,-1.2]);K.head.rotation.z=.15;face(K,t,{mood:'senang',talk:t<69})}}
 else if(t<75.5){K.root.visible=false}
 else if(t<79.7){const k=clamp((t-75.6)/3.4);at(K,lerp(3.3,.9,k),lerp(-3.4,-2.2,k),face2(3.3,-3.4,.9,-2.2)*.35);walk(K,6,t,k<1?.55:0);K.body.position.y-=.1;K.torso.rotation.x=.25;K.head.rotation.y=Math.sin(t*5)*.6;bakul.visible=true;face(K,t,{mood:'senang'})}
 else{at(K,.9,-2.3,0);arms(K,[-.2,-.6,-1.1],[-.5,.2,-1.3]);bakul.visible=true;K.body.position.y=1.12+Math.abs(Math.sin(t*9))*.08;face(K,t,{mood:'tawa'})}}
function poseA(t){reset(A);A.torso.rotation.x=Math.sin(t*2.1)*.012;
 if(t<9){at(A,-.7,1.6,-.6);const q=within(t,.2,4.4);arms(A,null,q?[-.3,1.45,-.15+Math.sin(t*6)*.12]:[-.2,.2,-.3]);face(A,t,{talk:q,mood:q?'marah':'biasa'})}
 else if(t<31.3){A.root.visible=false}
 else if(t<44.3){const k=clamp((t-31.3)/1.4);at(A,lerp(5.6,3.2,k),lerp(-7,-11,k),k<1?face2(5.6,-7,3.2,-11):-.65);if(k<1)walk(A,9,t);
  else if(t<34.7){const h=Math.sin(t*14);A.torso.rotation.x=.3+Math.sin(t*3.3)*.25;A.body.position.y=1.08+Math.abs(h)*.05;arms(A,[-.6,.5,-1.6],[-.6,-.5,-1.6]);face(A,t,{mood:'tawa'})}
  else if(t<38){arms(A,[.1,-.7,-1.6],[-1.3,-.2,-.3+Math.sin(t*7)*.15]);face(A,t,{talk:true,mood:'senang'})}
  else{arms(A,[.1,-.7,-1.7],[-.2,.2,-.4]);face(A,t,{mood:'biasa'})}}
 else if(t<52.45){A.root.visible=false}
 else if(t<69.5){const k=clamp((t-52.45)/1.8);at(A,lerp(5.8,3.4,k),lerp(-6.8,-11.4,k),k<1?face2(5.8,-6.8,3.4,-11.4):-.6);if(k<1){walk(A,13,t,1.3);A.torso.rotation.x=.3;face(A,t,{mood:'kaget'})}
  else if(t<62.7){arms(A,[-1.9,.1,-1.9],[-1.9,-.1,-1.9]);face(A,t,{mood:'kaget'})}
  else if(t<65.4){const q=within(t,63.3,65.3);arms(A,[-.3,-.9,-.9],[-.3,.9,-.9]);A.head.rotation.z=.12;face(A,t,{talk:q,mood:'bingung'})}
  else{arms(A,[.1,-.7,-1.7],[.1,.7,-1.7]);face(A,t,{mood:'marah'})}}
 else if(t<75.5){const k=clamp((t-69.5)/2);const[x,z,r]=jalur(RUTE_A,k);at(A,x,z,k<1?r:lerp(PI,.35,seg(t,73,73.6)));if(k<1){walk(A,14,t,1.2);face(A,t,{mood:'marah'})}else if(t<73){arms(A,null,[-1.1,0,-.4]);face(A,t,{mood:'bingung'})}else{arms(A,[-1.9,.1,-1.9],[-1.9,-.1,-1.9]);face(A,t,{mood:'kaget'})}}
 else if(t<79.7){A.root.visible=false}
 else{at(A,-.9,-2.3,.15);arms(A,[-.3,-.3,-.3],[-2.6,.2,-.3]);A.body.position.y=1.12+Math.abs(Math.sin(t*10))*.1;face(A,t,{mood:'marah',talk:true})}}
function poseProps(t){HIDUP.forEach(f=>f(t));
 clouds.forEach((c,i)=>c.position.x=((i*11.7+t*.35)%110)-60);gant.forEach((f,i)=>f.rotation.x=Math.sin(t*2+i)*.12);
 const dug=seg(t,24,25.1),fill=seg(t,28.6,29.2);hole.visible=t>=24&&fill<1;hole.scale.set(.9*dug+.01,.68*dug+.01,1);pile.scale.y=Math.max(.001,.7*dug*(1-fill));mound.scale.set(1,Math.max(.001,.3*fill*(1-seg(t,47.3,47.5)*.6)),.75);
 buried.forEach((f,i)=>{const s=25.3+i*.3;const k=clamp((t-s)/.35);f.visible=t>=s&&t<29;f.position.set(lerp(1.25,1.65+(i%4)*.24,k),lerp(1.3,.1,k*k),-13+((i%3)-1)*.25*k);f.rotation.set(-PI/2*k,0,k*5+i)});
 air.forEach((d,i)=>{const on=within(t,28.8,31.4);const k=((t*1.5+i/60)%1);d.visible=on;d.position.set(1.33+k*.75+Math.sin(i*7)*.09,1.28-1.2*k*k+Math.sin(i*3)*.03,-13+Math.sin(i*13)*.2*k)});
 bulb.visible=within(t,11.6,12.85);bulb.position.set(-11,4.05+Math.sin(t*6)*.04,2.6);bulb.scale.setScalar(Math.max(.01,seg(t,11.6,11.85)*(1+.3*Math.max(0,1-(t-11.6)*2))));
 think.visible=within(t,13,21.2);think.position.set(-10.55,4.45+Math.sin(t*2)*.06,2);think.scale.setScalar(.82*seg(t,13,13.4)+.01);t1.visible=t<16.5;t2.visible=t>=16.5;const po=1+.35*Math.max(0,1-Math.abs(t-16.65)*5);t2.scale.setScalar(po);
 hearts.forEach((h,i)=>{const k=((t-29)*.6+i/8)%1;h.visible=within(t,29,31.4);h.position.set(.5+Math.sin(i*2.4)*.55,2.4+k*1.5,-13+Math.cos(i*3)*.3);h.scale.setScalar(.4+Math.sin(k*PI)*.8);h.rotation.y=PI/2*.6+Math.sin(t*3+i)*.3});
 stink.forEach((m,i)=>{const s=44.5+(i%9)*.12;const k=clamp((t-s)/2.4);m.visible=within(t,s,47.4);if(i<6)m.position.set(2+Math.sin(i*2)*.7,.2+k*2.5+i*.15,-13+Math.cos(i*2)*.5);else m.position.set(2+((i*37)%17-8)*1.2*k,1+k*(2+(i%5)*.6),-13+k*(((i*23)%13)-1)*1.1);m.scale.setScalar(.6+k*1.4);m.rotation.y=Math.sin(t*3+i)*.5;m.material.opacity=.8*(1-k*.5)});
 cats.forEach((c,i)=>{const show=t>=52.4;c.g.visible=show;if(!show)return;const s=c.s*(t<58.6?1:1);c.g.scale.setScalar(s*1.05);let y=0;const hop=Math.sin(t*5+c.ph);if(i%4==0)y=Math.max(0,hop)*.28;let x=c.x,z=c.z;if(t>=79.7){x=lerp(c.x,(i%2?1:-1)*(1.4+(i%5)*.55)+.4,1);z=-1.6+(i%4)*.75}
  c.g.position.set(x,y,z);c.g.rotation.y=(t>=79.7?Math.sin(c.ph)*.6:c.a)+Math.sin(t*1.3+c.ph)*.15;c.h.rotation.set(Math.sin(t*2+c.ph)*.18,Math.sin(t*1.1+c.ph*2)*.45,0);c.tail.forEach((s,j)=>{s.rotation.z=Math.sin(t*3+c.ph+j*.8)*.22;s.rotation.x=j?.12:-.55});c.legs.forEach((l,j)=>l.rotation.x=y>0?(j<2?-.6:.6):0)})}
// ---------- cahaya ----------
const DAY={top:0x2f7fe0,bot:0xc4e6ff,sun:0xfff0d0,si:3.1,hs:0xcfe8ff,hg:0x8a6a44,hi:.6,sp:[9,15,11]},NIGHT={top:0x060b2a,bot:0x27407a,sun:0x8fb0ff,si:1.0,hs:0x5a74b8,hg:0x1c1c30,hi:.75,sp:[-7,13,8]},DAWN={top:0x5a86d8,bot:0xffc58a,sun:0xffc07a,si:2.6,hs:0xffe0c0,hg:0x8a5a44,hi:.6,sp:[13,8,9]};
const col=(a,b,k)=>new THREE.Color(a).lerp(new THREE.Color(b),k);
function light(t,tg){let a=DAY,b=DAY,k=0,n=0;if(within(t,44,47.45)){a=DAY;b=NIGHT;k=seg(t,44.1,45.2);n=k}else if(t>=47.45&&t<75){a=DAWN;b=DAY;k=seg(t,52,58)}
 skyU.top.value.copy(col(a.top,b.top,k));skyU.bot.value.copy(col(a.bot,b.bot,k));S.fog.color.copy(skyU.bot.value);sun.color.copy(col(a.sun,b.sun,k));sun.intensity=lerp(a.si,b.si,k);hemi.color.copy(col(a.hs,b.hs,k));hemi.groundColor.copy(col(a.hg,b.hg,k));hemi.intensity=lerp(a.hi,b.hi,k);
 sun.position.set(tg.x+lerp(a.sp[0],b.sp[0],k),lerp(a.sp[1],b.sp[1],k),tg.z+lerp(a.sp[2],b.sp[2],k));sun.target.position.copy(tg);
 skyU.awan.value.copy(n>.5?new THREE.Color(0x223366):a===DAWN?col(0xffd2b0,0xffffff,k):col(0xffffff,0x334477,k));skyU.T.value=t;WIND.value=t;P.water.offset.set(t*.02,t*.013);
 const env=n>.5?HDR.night:(t>=47.45&&t<55)?HDR.dawn:HDR.day;S.environment=env;S.environmentIntensity=n>.5?.55:(t>=47.45&&t<55)?.5:lerp(.55,.15,clamp(n*2));
 lamps.forEach(([m,L])=>{m.material.emissiveIntensity=.15+n*2;L.intensity=n*22});win.emissiveIntensity=n*1.6;stars.visible=moon.visible=n>.5;clouds.forEach(c=>c.visible=n<.6)}
// ---------- kamera mengikuti aksi: [detik, bobotK, bobotA, bobotTitik, titik x, titik z, dx, tinggi, dz, tinggi target] ----------
const C=[
[0,.5,.5,0,0,0, 5,8.5,17,2.6],[1.9,.55,.45,0,0,0, .6,2.5,7.4,1.6],[3.4,1,0,0,0,0, 2.6,2.5,7,1.5],[5.6,.6,0,.4,-19,0, 1.6,2.6,8.2,1.7],[6.9,1,0,0,0,0, 1,2.2,6,1.6],[8.8,1,0,0,0,0, -1.4,2.2,6,1.5],[10.6,1,0,0,0,0, .6,2,5.2,1.7],
[11.7,1,0,0,0,0, .2,2.2,6.2,2.3],[13.5,1,0,0,0,0, .2,2.6,9.2,3.1],[16.2,1,0,0,0,0, .9,2.6,8.8,3.1],[18.8,1,0,0,0,0, -.7,2.5,8.4,3],[20.6,1,0,0,0,0, .4,2.4,6.6,2.1],
[22.4,1,0,0,0,0, 2.4,8.5,8,1.2],[23.8,1,0,0,0,0, 3.6,3.2,5,1.2],[24.6,.7,0,.3,2,-13, 1.2,3,5.2,.9],[26.4,.5,0,.5,2,-13, 2.4,3.8,4.4,.6],[28.2,.5,0,.5,2,-13, .8,3.6,4.8,.8],[29.4,1,0,0,0,0, 2.8,2.3,4.8,1.7],[31,1,0,0,0,0, 1.6,2.4,5.2,1.7],
[32.4,0,1,0,0,0, -1,2.3,6.6,1.5],[34.4,0,1,0,0,0, -.6,2.2,5.8,1.6],[35.4,0,1,0,0,0, -1.4,2.1,5,1.7],[37.6,0,1,0,0,0, -.8,2.1,5,1.7],
[39,1,0,0,0,0, 1,2.1,5.2,1.7],[41,1,0,0,0,0, -.4,2,4.4,1.9],[43.8,1,0,0,0,0, -1.4,2.2,5,1.8],
[45,0,0,1,1.5,-13, 2,3.8,5.8,1.2],[46.2,0,0,1,1.5,-12, 3.4,6.5,7.5,1.5],[47.1,0,0,1,0,-7, 7,9,12,1.8],
[48.1,1,0,0,0,0, 1,2.3,5.6,1.9],[50.2,1,0,0,0,0, -.6,2,4.6,2.1],[52,1,0,0,0,0, .6,2,4.8,2],
[53.3,0,1,0,0,0, -.6,2.8,6.2,1.4],[54.4,.35,.45,.2,2,-13, -1.2,4,6.8,1.1],[55.4,.3,.2,.5,2,-13.5, -2.4,6,7,.6],[56.6,.3,.2,.5,2,-13.5, 2.4,5,6,.7],
[57.6,1,0,0,0,0, .8,2,4.6,1.8],[59,1,0,0,0,0, .4,1.9,4.2,1.8],[62.4,1,0,0,0,0, -.3,2,4.6,1.8],[63.6,0,1,0,0,0, -.6,2,4.8,1.6],[65.2,0,1,0,0,0, -.2,2,4.6,1.7],
[66.2,1,0,0,0,0, .9,2,4.4,1.8],[68.8,1,0,0,0,0, -.4,2.1,4.8,1.7],
[70.3,0,1,0,0,0, 4.5,6.5,5,1.4],[71.5,0,1,0,0,0, 1.2,2.6,5.4,1.5],[72.6,0,.6,.4,3.55,-6.2, .2,2.3,4.6,1.7],[75.2,0,.7,.3,3.55,-6.2, -.4,2.3,4.4,1.8],
[76.3,1,0,0,0,0, 1.6,2.4,5,1.5],[79,1,0,0,0,0, .4,2.2,5.2,1.6],[80,.5,.5,0,0,0, .5,2.8,7.8,1.5],[82,.5,.5,0,0,0, -.4,4.4,10,1.4]];
function cr(j,t){const n=C.length;let a=0;while(a<n-2&&C[a+1][0]<=t)a++;const p=C[a],q=C[a+1],o=C[Math.max(0,a-1)],r=C[Math.min(n-1,a+2)],u=clamp((t-p[0])/(q[0]-p[0])),u2=u*u,u3=u2*u;
 const m=(x,y,z)=>(y-x)*(z-y)<=0?0:(z-x)/2,v0=m(o[j],p[j],q[j]),v1=m(p[j],q[j],r[j]);return(2*u3-3*u2+1)*p[j]+(u3-2*u2+u)*v0+(-2*u3+3*u2)*q[j]+(u3-u2)*v1}
function fokus(t){poseK(t);poseA(t);let wk=K.root.visible?cr(1,t):0,wa=A.root.visible?cr(2,t):0;const wf=cr(3,t),v=new THREE.Vector3();
 if(wk+wa+wf<.001){if(K.root.visible)wk=1;else wa=1}const W=wk+wa+wf;
 v.x=(wk*K.root.position.x+wa*A.root.position.x+wf*cr(4,t))/W;v.z=(wk*K.root.position.z+wa*A.root.position.z+wf*cr(5,t))/W;v.y=wk/W*Math.max(0,K.body.position.y-1.12)*.5;return v}
window.renderAt=t=>{const f=new THREE.Vector3();let W=0;for(let i=-4;i<=4;i++){const w=5-Math.abs(i);f.addScaledVector(fokus(clamp(t+i*.13,0,82)),w);W+=w}f.divideScalar(W);
 poseK(t);poseA(t);poseProps(t);
 const tg=new THREE.Vector3(f.x,cr(9,t)+f.y,f.z),p=new THREE.Vector3(f.x+cr(6,t)+Math.sin(t*.9)*.05,cr(7,t)+f.y+Math.sin(t*1.3)*.035,f.z+cr(8,t));
 // rumah disembunyikan saat kamera ada di dalamnya untuk adegan kebun
 house.visible=dap.visible=!(f.z<-8.5&&p.z>-9.8&&p.y<8&&p.x>-6&&p.x<8);
 cam.position.copy(p);cam.lookAt(tg);light(t,tg);S.updateMatrixWorld(true);hadapMuka(K);hadapMuka(A);R.render(S,cam)};
window.ready=true;
