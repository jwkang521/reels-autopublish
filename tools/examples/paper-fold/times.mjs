import { chromium } from '/opt/node22/lib/node_modules/playwright/index.mjs';
import fs from 'fs';
const b = await chromium.launch({executablePath:'/usr/bin/google-chrome'});
const p = await b.newPage(); await p.goto('file:///home/user/fold/scene.html');
fs.writeFileSync('times.json', await p.evaluate(()=>JSON.stringify(F.slice(1).map((f,i)=>({n:i+1,s:f.s,d:f.d})))));
await b.close();
