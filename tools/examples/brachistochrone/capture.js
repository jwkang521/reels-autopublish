const puppeteer=require('puppeteer-core');const fs=require('fs');const {spawn}=require('child_process');
(async()=>{
 const mode=process.argv[2]; // 'stills' times... or 'video' out fps start end
 const browser=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--disable-gpu-vsync','--force-device-scale-factor=1']});
 const page=await browser.newPage(); await page.setViewport({width:1080,height:1920});
 page.on('console',m=>console.log('PAGE',m.text())); page.on('pageerror',e=>console.log('ERR',e.message));
 await page.goto('file://'+__dirname+'/scene.html'); 
 const data=JSON.parse(fs.readFileSync(__dirname+'/data.json'));
 await page.evaluate(d=>window.setData(d),data); await page.evaluate(()=>document.fonts.ready);
 const grab=async(t)=>{const b64=await page.evaluate(t=>{window.render(t);return document.getElementById('c').toDataURL('image/png').split(',')[1];},t);return Buffer.from(b64,'base64');};
 if(mode==='stills'){ for(const t of process.argv.slice(3)){fs.writeFileSync(`/home/user/brach/out/still_${t}.png`,await grab(parseFloat(t)));} }
 else { const out=process.argv[3], fps=+process.argv[4], t0=+process.argv[5], t1=+process.argv[6];
   const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate',String(fps),'-c:v','png','-i','-','-c:v','libx264','-preset','slow','-crf','15','-pix_fmt','yuv420p',out],{stdio:['pipe','inherit','inherit']});
   const n=Math.round((t1-t0)*fps);
   for(let i=0;i<n;i++){ const buf=await grab(t0+i/fps); if(!ff.stdin.write(buf)) await new Promise(r=>ff.stdin.once('drain',r)); if(i%60==0) console.log('frame',i,'/',n);}
   ff.stdin.end(); await new Promise(r=>ff.on('close',r)); }
 await browser.close();
})();
