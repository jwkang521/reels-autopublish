import { chromium } from '/opt/node22/lib/node_modules/playwright/index.mjs';
import fs from 'fs';
const [,, outdir, mode] = process.argv;
fs.mkdirSync(outdir,{recursive:true});
const b = await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--force-color-profile=srgb']});
const p = await b.newPage({viewport:{width:1080,height:1920}});
p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file:///home/user/coin/scene.html'); await p.evaluate(()=>document.fonts.ready);
const frames = mode==='preview' ? [0,60,120,129,140,200,245,270,300,340,370,420,440,480,560,610,650,680] : [...Array(690).keys()];
for (const f of frames){ await p.evaluate(f=>render(f),f);
  await p.screenshot({path:`${outdir}/${mode==='preview'?'p':'f'}${String(f).padStart(4,'0')}.png`}); }
await b.close();
