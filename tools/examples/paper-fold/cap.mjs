import { chromium } from '/opt/node22/lib/node_modules/playwright/index.mjs';
import fs from 'fs';
const [,, outdir, mode] = process.argv;
fs.mkdirSync(outdir,{recursive:true});
const b = await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--force-color-profile=srgb']});
const p = await b.newPage({viewport:{width:1080,height:1920}});
p.on('console',m=>console.log('console:',m.text())); p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file:///home/user/fold/scene.html'); await p.evaluate(()=>document.fonts.ready);
console.log(await p.evaluate(()=>JSON.stringify({L42, s:[1,10,15,23,27,32,41].map(n=>+(F[n].s+F[n].d).toFixed(2))})));
const times = mode==='preview' ? process.argv.slice(4).map(Number) : [...Array(720).keys()].map(i=>i/30);
let i=0;
for (const t of times){ await p.evaluate(t=>render(t),t);
  await p.screenshot({path:`${outdir}/f${String(i).padStart(4,'0')}.png`}); i++; }
await b.close();
