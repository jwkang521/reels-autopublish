// "GUT vs MATH" 시리즈 공통: 회차 배지, 다음 문제 카드 (common.js 다음에 불러온다)
function badge(str,y,al,size=46){ if(al<=0.001)return;
  ctx.save();ctx.font=`900 ${size}px ${FONT}`;const w=ctx.measureText(str).width+60,h=size*1.55;
  ctx.globalAlpha=clamp(al);ctx.fillStyle='#f4c76a';ctx.shadowColor='rgba(244,199,106,0.6)';ctx.shadowBlur=30;
  ctx.beginPath();ctx.roundRect(W/2-w/2,y-h/2,w,h,h/2);ctx.fill();ctx.restore();
  text(str,W/2,y+2,size,al,{color:'#1a1206',blur:0,nodrift:true}); }
// 화면을 어둡게 덮고 더 어려운 다음 문제를 남긴다. draw(al): 문제 그림
function nextCard(u,a,b,o){ const al=win(u,a,b,.3,.3); if(al<=0)return;
  ctx.save();ctx.globalAlpha=al*0.82;ctx.fillStyle='#05060d';ctx.fillRect(0,0,W,H);ctx.restore();
  badge(o.tag,340,al);
  o.lines.forEach((l,i)=>text(l,W/2,460+i*82,o.size||62,al*ph(u,a+.15+i*.2,a+.4+i*.2),{nodrift:true,color:i===o.lines.length-1?'#f4c76a':'#fff'}));
  if(o.draw)o.draw(al);
  caption(o.foot,1335,al*ph(u,a+.9,a+1.15),56); }
