import { chromium } from '/opt/node22/lib/node_modules/playwright/index.mjs';
import fs from 'fs';
const [,, outdir, mode, a, b] = process.argv;   // mode: stills t1,t2.. | range i0 i1
fs.mkdirSync(outdir,{recursive:true});
const br = await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--force-color-profile=srgb']});
const p = await br.newPage({viewport:{width:1080,height:1920}});
p.on('console',m=>console.log('console:',m.text())); p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file:///home/user/pw/scene.html');
await p.evaluate(d=>window.setData(d), JSON.parse(fs.readFileSync('/home/user/pw/data.json')));
await p.evaluate(()=>document.fonts.ready);
if(mode==='stills'){ for(const t of a.split(',')){ await p.evaluate(t=>render(t),+t); await p.screenshot({path:`${outdir}/s_${t}.png`}); } }
else { for(let i=+a;i<+b;i++){ await p.evaluate(t=>render(t),i/30); await p.screenshot({path:`${outdir}/f${String(i).padStart(4,'0')}.png`}); } }
await br.close();
