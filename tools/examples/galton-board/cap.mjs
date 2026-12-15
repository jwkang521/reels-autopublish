import { chromium } from '/opt/node22/lib/node_modules/playwright/index.mjs';
import fs from 'fs';
// node cap.mjs outdir t1,t2,... | node cap.mjs outdir range i0 i1 fps
const [,, outdir, a, i0, i1, fps] = process.argv;
fs.mkdirSync(outdir,{recursive:true});
const b = await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--force-color-profile=srgb']});
const p = await b.newPage({viewport:{width:1080,height:1920}});
p.on('console',m=>console.log('console:',m.text())); p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file:///home/user/galton/scene.html');
await p.evaluate(d=>window.setData(d), JSON.parse(fs.readFileSync('/home/user/galton/data.json')));
await p.evaluate(()=>document.fonts.ready);
const grab=async t=>Buffer.from(await p.evaluate(t=>{render(t);return document.getElementById('c').toDataURL('image/png').split(',')[1];},t),'base64');
if(a==='range'){ for(let i=+i0;i<+i1;i++){ fs.writeFileSync(`${outdir}/f${String(i).padStart(4,'0')}.png`, await grab(i/ +fps)); } }
else { for(const t of a.split(',')) fs.writeFileSync(`${outdir}/still_${t}.png`, await grab(parseFloat(t))); }
await b.close();
