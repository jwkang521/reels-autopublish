import numpy as np, json, math
# ---- layout (px, screen coords; camera only applies uniform scale + translate)
W,H=1080,1920; CX=540; S=76; ROWS=12; ROW0=420; DH=46
PEG_R=4.5; BR=6.5; C=PEG_R+BR+0.5          # contact offset
DIV_TOP=962; FLOOR=1502; ROWH=2*BR*0.866
G=9000.0; FUNNEL_Y=352
import sys
N=800; T_END=24.0; SEED=int(sys.argv[1]) if len(sys.argv)>1 else 1
rng=np.random.default_rng(SEED)
POUR_A=-1.7; POUR_B=10.0
spawn=np.sort(rng.uniform(POUR_A,POUR_B,N))
dirs=rng.integers(0,2,(N,ROWS))            # 0=left 1=right, fair coin at every peg
k=dirs.sum(1)                               # final bin 0..12
def peg_x(row,j): return CX+(j-row/2)*S
def hop_time(dy,vy0): return (-vy0+math.sqrt(vy0*vy0+2*G*dy))/G
balls=[]
pre=[]
for i in range(N):
    segs=[]; t=spawn[i]
    x0=CX+rng.uniform(-3,3); y0=FUNNEL_Y; j=0
    sgn=1 if dirs[i,0] else -1
    xc=peg_x(0,0)+sgn*rng.uniform(1.5,3.5); yc=ROW0-C
    d=hop_time(yc-y0,40.0); segs.append([t,d,x0,xc,y0,40.0,0]); t+=d
    hits=[t]
    for row in range(ROWS-1):
        j+=dirs[i,row]; sgn=1 if dirs[i,row+1] else -1
        xn=peg_x(row+1,j)+sgn*rng.uniform(1.5,3.5); yn=ROW0+(row+1)*DH-C
        vy=-rng.uniform(180,330)
        d=hop_time(yn-yc,vy); segs.append([t,d,xc,xn,yc,vy,0]); t+=d; hits.append(t)
        xc,yc=xn,yn
    pre.append(dict(segs=segs,hits=hits,t_exit=t,xc=xc,yc=yc))
# slot assignment by order of leaving the last peg
order=np.argsort([p['t_exit'] for p in pre]); fill=[0]*13
for i in order:
    p=pre[i]; kk=int(k[i]); n=fill[kk]; fill[kk]+=1
    # rows alternate 5 and 4 balls
    blk,rem=divmod(n,9)
    if rem<5: rowi=2*blk; col=rem-2
    else: rowi=2*blk+1; col=rem-5-1.5
    sx=CX+(kk-6)*S+col*2*BR; sy=FLOOR-BR-rowi*ROWH
    vy=-rng.uniform(120,260); d=hop_time(sy-p['yc'],vy)
    p['segs'].append([p['t_exit'],d,p['xc'],sx,p['yc'],vy,1])
    p['land']=p['t_exit']+d; p['slot']=[sx,sy,rowi]
for i,p in enumerate(pre):
    balls.append(dict(s=[[round(v,4) for v in sg] for sg in p['segs']],k=int(k[i]),d=dirs[i].tolist(),
                      land=round(p['land'],4),hits=[round(h,4) for h in p['hits']],row=p['slot'][2]))
# gold ball: first to reach row 0 after scene tau(3.05) that lands in the centre bin
target=2.85
cand=[i for i in range(N) if k[i]==6 and pre[i]['hits'][0]>=target]
gold=min(cand,key=lambda i:pre[i]['hits'][0])
# ---- time warp (real t -> scene s): slow-mo while the gold ball falls
def build(hold_end):
    def rate(t):
        def sm(a,b,x): x=min(max((x-a)/(b-a),0),1); return x*x*(3-2*x)
        return 1-0.6*sm(2.5,3.0,t)+0.6*sm(hold_end,hold_end+0.6,t)
    tt=np.arange(0,T_END+1e-9,0.001); r=np.array([rate(x) for x in tt])
    ss=np.concatenate([[0],np.cumsum((r[1:]+r[:-1])/2*0.001)])
    return tt,ss
he=7.0
for _ in range(20):
    tt,ss=build(he); tl=float(np.interp(pre[gold]['land']+0.08,ss,tt)); he=tl
tt,ss=build(he); S_END=float(ss[-1]); tau=lambda t: float(np.interp(t,tt,ss))
real=lambda s: float(np.interp(s,ss,tt))
print('hold_end',round(he,2),'gold hit0 real',round(real(pre[gold]['hits'][0]),2),'land real',round(real(pre[gold]['land']),2))
# ---- verification vs binomial
counts=np.bincount(k,minlength=13)
exp=np.array([N*math.comb(12,j)/4096 for j in range(13)])
# chi-square with sparse tails pooled (0-2, 10-12)
o=np.array([counts[:3].sum(),*counts[3:10],counts[10:].sum()]); e=np.array([exp[:3].sum(),*exp[3:10],exp[10:].sum()])
chi=float(((o-e)**2/e).sum()); df=len(o)-1
def gammq(a,x):  # upper regularized gamma via series of P
    s=1/a; term=s
    for n in range(1,500): term*=x/(a+n); s+=term
    return 1-s*math.exp(-x+a*math.log(x)-math.lgamma(a))
pval=gammq(df/2,chi/2)
mean=k.mean(); var=k.var()
print('counts',counts.tolist()); print('expected',np.round(exp,1).tolist())
print(f'chi2={chi:.2f} df={df} p={pval:.3f} mean={mean:.3f}(6) var={var:.3f}(3)')
print('max rows used',max(p['slot'][2] for p in pre),'cap',int((FLOOR-DIV_TOP)/ROWH))
print('gold',gold,'dirs',dirs[gold].tolist(),'S_END',S_END)
print('last land real',real(max(p['land'] for p in pre)))
json.dump(dict(balls=balls,gold=gold,counts=counts.tolist(),expected=exp.tolist(),chi=chi,p=pval,
  warp_t=tt[::10].round(3).tolist(),warp_s=ss[::10].round(5).tolist(),S_END=S_END,
  L=dict(CX=CX,S=S,ROWS=ROWS,ROW0=ROW0,DH=DH,PEG_R=PEG_R,BR=BR,DIV_TOP=DIV_TOP,FLOOR=FLOOR,ROWH=ROWH,G=G,FUNNEL_Y=FUNNEL_Y,N=N,T_END=T_END)),
  open('data.json','w'))
