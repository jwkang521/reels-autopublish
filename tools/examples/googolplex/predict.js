// 예상 단계: 질문 아래 보기 3개 + 3·2·1 카운트다운(시청자가 먼저 답을 고르게)
function predictBeat(u,a,b,opts,title='Make your guess.'){
  const al=win(u,a,b,0.2,0.2); if(al<=0)return;
  text(title,W/2,380,74,al,{nodrift:true,color:'#f4c76a'});
  const n=opts.length, cw=290, gap=24, x0=W/2-(n*cw+(n-1)*gap)/2;
  opts.forEach((o,i)=>{const fs=o.length>11?36:44,pa=al*ph(u,a+0.1+i*0.15,a+0.3+i*0.15); if(pa<=0)return;
    ctx.save();ctx.globalAlpha=pa*0.8;ctx.fillStyle='rgba(0,0,0,0.6)';ctx.strokeStyle='rgba(255,255,255,0.7)';ctx.lineWidth=3;
    ctx.beginPath();ctx.roundRect(x0+i*(cw+gap),1290,cw,110,24);ctx.fill();ctx.stroke();ctx.restore();
    text(o,x0+i*(cw+gap)+cw/2,1345,fs,pa,{weight:800,nodrift:true,blur:6});});
  const left=Math.ceil((b-0.15-u)/((b-a-0.3)/3)); if(left>=1&&left<=3) text(String(left),W/2,1480,40,al*0.7,{weight:800,nodrift:true,color:'#f4c76a'});
}
