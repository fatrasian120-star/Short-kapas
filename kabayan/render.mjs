import {createRequire} from 'module';import http from 'http';import fs from 'fs';import path from 'path';
const require=createRequire(import.meta.url);const {chromium}=require('playwright');
const dir=path.dirname(new URL(import.meta.url).pathname);
const html='<body style="margin:0"><script type="importmap">{"imports":{"three":"/node_modules/three/build/three.module.js","three/addons/":"/node_modules/three/examples/jsm/"}}</script><script type="module" src="/scene.js"></script>';
const srv=http.createServer((q,r)=>{if(q.url=='/'||q.url.startsWith('/?')){r.setHeader('content-type','text/html');return r.end(html)}r.setHeader('content-type','text/javascript');fs.createReadStream(path.join(dir,q.url)).pipe(r)}).listen(0);
const [mode,a,b,out]=process.argv.slice(2);
const br=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const pg=await br.newPage({viewport:{width:900,height:1600}});pg.on('pageerror',e=>{console.log('ERR',e.message);process.exit(1)});pg.on('console',m=>{if(m.type()=='error')console.log(m.text())});
await pg.goto('http://localhost:'+srv.address().port+'/?s='+(process.env.SK||1));await pg.waitForFunction('window.ready',null,{timeout:60000});
fs.mkdirSync(out,{recursive:true});
const list=mode=='at'?a.split(',').map(Number):Array.from({length:b-a+1},(_,i)=>(+a+i)/24);
const t0=Date.now();let n=0;
for(const t of list){const d=await pg.evaluate(t=>{renderAt(t);return document.querySelector('canvas').toDataURL('image/jpeg',.93)},t);
 const name=mode=='at'?'s'+String(n).padStart(2,'0'):String(Math.round(t*24)).padStart(5,'0');fs.writeFileSync(`${out}/${name}.jpg`,Buffer.from(d.split(',')[1],'base64'));n++}
console.log(n,'frame',((Date.now()-t0)/1000/n).toFixed(2),'s/frame');await br.close();srv.close();
