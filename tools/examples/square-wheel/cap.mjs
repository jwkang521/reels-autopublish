import { chromium } from '/opt/node22/lib/node_modules/playwright/index.mjs';
import fs from 'fs'; import {spawn} from 'child_process';
const [,, mode, ...rest] = process.argv;
const b = await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--force-color-profile=srgb']});
const p = await b.newPage({viewport:{width:1080,height:1920}});
p.on('console',m=>console.log('console:',m.text())); p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('http://localhost:8765/scene.html'+(process.env.GLB?'?glb='+process.env.GLB:''));
await p.waitForFunction(()=>window.ready===true,null,{timeout:120000}); await p.evaluate(()=>document.fonts.ready);
const grab=async t=>{await p.evaluate(t=>render(t),t);return await p.screenshot({type:'png'});};
if(mode==='stills'){fs.mkdirSync('out',{recursive:true});for(const t of rest){fs.writeFileSync(`out/s_${t}.png`,await grab(parseFloat(t)));console.log('still',t);}}
else{ const [out,fps,t0,t1]=rest; const n=Math.round((+t1-+t0)*+fps);
  const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate',fps,'-c:v','png','-i','-','-c:v','libx264','-preset','medium','-crf','14','-pix_fmt','yuv420p',out],{stdio:['pipe','inherit','inherit']});
  const st=Date.now();
  for(let i=0;i<n;i++){const buf=await grab(+t0+i/+fps);if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));if(i%60==0)console.log('frame',i,'/',n,((Date.now()-st)/1000).toFixed(0)+'s');}
  ff.stdin.end();await new Promise(r=>ff.on('close',r));}
await b.close();
