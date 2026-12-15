import { chromium } from '/opt/node22/lib/node_modules/playwright/index.mjs';
import fs from 'fs';
const [,, outdir, mode] = process.argv;
fs.mkdirSync(outdir,{recursive:true});
const b = await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--force-color-profile=srgb']});
const p = await b.newPage({viewport:{width:1080,height:1920}});
p.on('console',m=>console.log('console:',m.text())); p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file:///home/user/msq/scene.html'); await p.evaluate(()=>document.fonts.ready);
const times = mode==='preview' ? [0,0.6,13.8,14.6,15.3,16.0,16.8,17.6] : [...Array(720).keys()].map(i=>i/30);
let i=0;
for (const t of times){ await p.evaluate(t=>render(t),t);
  await p.screenshot({path:`${outdir}/f${String(i).padStart(4,'0')}.png`}); i++; }
await b.close();
