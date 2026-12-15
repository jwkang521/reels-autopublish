"""푸리에 원 그림: DejaVu Sans '♫' 외곽선을 호 길이로 1024점 등간격 샘플 → DFT 계수.
검증: (1) 1024항 전부 합 = 원래 점(오차 ~1e-12) (2) 항 수별 최대 오차 (3) FFT와 직접 합 일치."""
import numpy as np, json
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen
f=TTFont('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'); gs=f.getGlyphSet(); p=RecordingPen(); gs[f.getBestCmap()[ord('♫')]].draw(p)
pts=[]; cur=None
def quad(a,b,c,n=24):
    t=np.linspace(0,1,n,endpoint=False)[1:,None]; return list((1-t)**2*a+2*(1-t)*t*b+t*t*c)
for op,args in p.value:
    if op=='moveTo': cur=np.array(args[0],float); pts.append(cur)
    elif op=='lineTo': cur=np.array(args[0],float); pts.append(cur)
    elif op=='qCurveTo':
        ctrl=[np.array(a,float) for a in args]; on=ctrl[-1]; offs=ctrl[:-1]
        for i,c in enumerate(offs):
            end=on if i==len(offs)-1 else (c+offs[i+1])/2
            pts+=quad(cur,c,end)+[end]; cur=end
P=np.array(pts); P=np.vstack([P,P[:1]])
seg=np.linalg.norm(np.diff(P,axis=0),axis=1); s=np.concatenate([[0],np.cumsum(seg)]); M=1024
u=np.linspace(0,s[-1],M,endpoint=False)
x=np.interp(u,s,P[:,0]); y=np.interp(u,s,P[:,1]); z=x-1j*y  # 화면 좌표(y 아래로)
z=z-z.mean(); z=z/np.abs(z).max()
C=np.fft.fft(z)/M; freq=np.fft.fftfreq(M,1/M).astype(int)
# 직접 합 검증
k=np.arange(M); n0=137
direct=np.sum(C*np.exp(2j*np.pi*freq*n0/M)); assert abs(direct-z[n0])<1e-9
order=[i for i in np.argsort(-np.abs(C)) if freq[i]!=0]
err={}
for N in (1,5,20,60,200,1023):
    idx=order[:N]; r=np.array([np.sum(C[idx]*np.exp(2j*np.pi*freq[idx]*m/M)) for m in range(M)])+C[freq==0][0]
    err[N]=float(np.abs(r-z).max())
print("max error (shape size=1) by #circles:",{k:round(v,5) for k,v in err.items()})
terms=[[int(freq[i]),float(abs(C[i])),float(np.angle(C[i]))] for i in order[:400]]
json.dump(dict(terms=terms,target=[[float(a),float(b)] for a,b in zip(z.real[::2],z.imag[::2])],err=err),open('data.json','w'))
