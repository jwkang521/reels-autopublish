// 공통 보조: 안전 폭(가로 110~970) 자동 맞춤 제목, 별 먼지 배경, 출처 줄
function T1(s,y,size,al,o={}){ if(al<=0.001)return; ctx.save();ctx.font=`${o.weight||900} ${size}px ${FONT}`;const w=ctx.measureText(s).width;ctx.restore();
  text(s,W/2,y,w>860?size*860/w:size,al,{nodrift:true,...o}); }
const note=(s,al)=>T1(s,1452,25,al*.62,{weight:600,blur:4});
let DUST=null;
function backdrop(u,T,c0,c1,rgb='190,210,255'){ const g=ctx.createRadialGradient(W/2,820,80,W/2,820,1250);g.addColorStop(0,c0);g.addColorStop(1,c1);ctx.fillStyle=g;ctx.fillRect(0,0,W,H);
  if(!DUST){const R=rng(5);DUST=[...Array(130)].map(()=>({x:R()*W,y:R()*H,r:R()*2+.4,v:Math.ceil(R()*3),p:R()*7}));}
  for(const p of DUST){const y=((p.y-p.v*H*u/T)%H+H)%H;ctx.fillStyle=`rgba(${rgb},${.13+.12*Math.sin(p.p+2*Math.PI*u/T*3)})`;ctx.beginPath();ctx.arc(p.x,y,p.r,0,7);ctx.fill();} }
function rr(x,y,w,h,r){ctx.beginPath();ctx.roundRect(x,y,w,h,r);}
