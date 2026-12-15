import { chromium } from '/opt/node22/lib/node_modules/playwright/index.mjs';
import fs from 'fs'; import path from 'path';
const b=await chromium.launch({executablePath:'/usr/bin/google-chrome'});
const p=await b.newPage(); await p.goto('file://'+path.resolve('scene.html'));
await p.waitForFunction(()=>window.ready===true);
const ev=await p.evaluate(()=>({...window.EVENTS,CHECK:window.CHECK}));
fs.writeFileSync('events.json',JSON.stringify(ev)); console.log(JSON.stringify(ev));
await b.close();
