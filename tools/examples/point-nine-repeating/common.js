// 공통 그리기 도구 (Quiet Proof 릴스). 장면 파일이 <script src="common.js">로 불러온다.
const W=1080,H=1920;
const cv=document.getElementById('c'),ctx=cv.getContext('2d');
const FONT='"Inter Display", Inter, "Noto Color Emoji", sans-serif';
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)), lerp=(a,b,t)=>a+(b-a)*t;
const eio=t=>{t=clamp(t);return t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2};
const eout=t=>{t=clamp(t);return 1-Math.pow(1-t,3)};
const ph=(u,a,b)=>clamp((u-a)/(b-a));
const win=(u,a,b,fi=.3,fo=.3)=>(u<a||u>b)?0:Math.min(clamp((u-a)/fi),clamp((b-u)/fo));
function rng(seed){let s=seed>>>0;return()=>{s=(s*1664525+1013904223)>>>0;return s/4294967296;};}
const fmt=n=>n.toLocaleString('en-US');
// 안전 영역: 위 220px, 아래 420px(캡션·버튼), 오른쪽 140px. 자막은 y 300~1480.
function text(str,x,y,size,alpha=1,o={}){
  if(alpha<=0.001)return;
  ctx.save();ctx.globalAlpha=clamp(alpha);
  ctx.font=`${o.weight||900} ${size}px ${o.font||FONT}`;ctx.textAlign=o.align||'center';ctx.textBaseline='middle';
  if(ctx.letterSpacing!==undefined) ctx.letterSpacing=(o.track||0)+'px';
  ctx.shadowColor=o.glow||'rgba(0,0,0,0.9)';ctx.shadowBlur=o.blur??22;
  ctx.fillStyle=o.color||'#fff';
  const dy=o.nodrift?0:(1-clamp(alpha))*12;ctx.fillText(str,x,y+dy);ctx.restore();
}
// 자막 띠: 반투명 바탕 위 흰 글자(가독성), 여러 줄은 \n
function caption(str,y,alpha,size=58,o={}){
  if(alpha<=0.001)return; const lines=str.split('\n');
  ctx.save();ctx.font=`${o.weight||800} ${size}px ${FONT}`;
  const w=Math.max(...lines.map(l=>ctx.measureText(l).width))+56, h=lines.length*size*1.25+30;
  ctx.globalAlpha=clamp(alpha)*0.55;ctx.fillStyle='#000';
  const x0=W/2-w/2,y0=y-h/2;ctx.beginPath();ctx.roundRect(x0,y0,w,h,22);ctx.fill();ctx.restore();
  lines.forEach((l,i)=>text(l,W/2,y-(lines.length-1)*size*1.25/2+i*size*1.25,size,alpha,{weight:o.weight||800,color:o.color,blur:8}));
}
let grain=[];
function initGrain(){const R=rng(11);for(let k=0;k<4;k++){const g=document.createElement('canvas');g.width=540;g.height=960;
  const gx=g.getContext('2d'),im=gx.createImageData(540,960);
  for(let i=0;i<im.data.length;i+=4){const v=R()*255;im.data[i]=im.data[i+1]=im.data[i+2]=v;im.data[i+3]=255;}
  gx.putImageData(im,0,0);grain.push(g);}}
function finishFrame(t,vig=0.55){
  if(grain.length){ctx.save();ctx.globalAlpha=0.05;ctx.globalCompositeOperation='overlay';ctx.drawImage(grain[Math.floor(t*30)%4],0,0,W,H);ctx.restore();}
  const v=ctx.createRadialGradient(W/2,H*0.45,H*0.25,W/2,H*0.45,H*0.78);v.addColorStop(0,'rgba(0,0,0,0)');v.addColorStop(1,`rgba(0,0,0,${vig})`);
  ctx.fillStyle=v;ctx.fillRect(0,0,W,H);
}
