// 범용 캡처기: Playwright + 컨테이너 google-chrome. Canvas 2D와 WebGL(Three.js) 모두 지원.
// 사용:
//   node cap.mjs stills <scene.html> <data.json|-> <outdir> t1 t2 ...
//   node cap.mjs video  <scene.html> <data.json|-> <out.mp4> <fps> <t0> <t1> [workers=4]
// scene은 window.setData(d)(선택), window.ready, window.render(t) 규약을 따른다.
// three.js 등 모듈을 쓰면 장면 폴더에서 `python3 -m http.server 8765`를 띄우고 scene 인자에 http://localhost:8765/scene.html 을 준다.
import { chromium } from '/opt/node22/lib/node_modules/playwright/index.mjs';
import fs from 'fs'; import path from 'path'; import os from 'os'; import { spawnSync } from 'child_process';
const [,, mode, scene, dataPath, out, ...rest] = process.argv;
const url = scene.startsWith('http') ? scene : 'file://' + path.resolve(scene);
const data = dataPath && dataPath !== '-' ? JSON.parse(fs.readFileSync(dataPath)) : null;
const ARGS=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--force-color-profile=srgb'];
async function open(b){
  const p=await b.newPage({viewport:{width:1080,height:1920}});
  p.on('pageerror',e=>console.log('ERR',e.message));
  await p.goto(url); if(data) await p.evaluate(d=>window.setData(d),data);
  await p.waitForFunction(()=>window.ready===true,null,{timeout:120000}); await p.evaluate(()=>document.fonts.ready);
  return p;
}
const grab=async(p,t)=>{await p.evaluate(t=>window.render(t),t);return p.screenshot({type:'png'});};
const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:ARGS});
if(mode==='stills'){
  fs.mkdirSync(out,{recursive:true}); const p=await open(b);
  for(const t of rest){fs.writeFileSync(`${out}/still_${t}s.png`,await grab(p,+t));console.log('still',t);}
}else{
  const [fps,t0,t1,workers=4]=rest.map(Number); const n=Math.round((t1-t0)*fps);
  const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'frames-')); const st=Date.now(); let done=0;
  await Promise.all([...Array(workers).keys()].map(async w=>{const p=await open(b);
    for(let i=w;i<n;i+=workers){fs.writeFileSync(`${tmp}/f${String(i).padStart(5,'0')}.png`,await grab(p,t0+i/fps));
      if(++done%60===0)console.log(`frame ${done}/${n} ${((Date.now()-st)/1000)|0}s`);}}));
  const r=spawnSync('ffmpeg',['-y','-loglevel','error','-framerate',String(fps),'-i',`${tmp}/f%05d.png`,
    '-c:v','libx264','-preset','medium','-crf','14','-pix_fmt','yuv420p',out],{stdio:'inherit'});
  fs.rmSync(tmp,{recursive:true,force:true}); if(r.status!==0) process.exit(1);
  console.log('video',out,n,'frames',((Date.now()-st)/1000|0)+'s');
}
await b.close();
