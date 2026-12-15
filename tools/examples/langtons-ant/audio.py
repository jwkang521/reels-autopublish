"""Sound = the ant itself. Each step is a soft tick whose pitch comes from its last 3 turns (R/L).
During chaos the ticks are irregular; once the highway starts the turn sequence repeats every 104 steps,
so a repeating melody/rhythm emerges by itself."""
import sys, json, numpy as np
sys.path.insert(0,'/mnt/project-files/reels-toolkit/production'); from audio_lib import Mix
d=json.load(open('data.json')); P=np.array(d['pos']).reshape(-1,2)
FPS=d['fps']; DUR=d['dur']; st=np.array(d['step']); tf=np.arange(len(st))/FPS
m=Mix(DUR); SR=m.sr; N=m.n
m.drone(base=55.0,gains=(0.06,0.04,0.025,0.012))
# turns: recompute (R if cell was empty)
black=set(); turns=[]
for s in range(len(P)-1):
    k=(int(P[s,0]),int(P[s,1])); c=k in black; turns.append(0 if c else 1)
    black.remove(k) if c else black.add(k)
turns=np.array(turns)
S=np.arange(int(st[-1])+1); ts=np.interp(S,st,tf); ts=ts[(S>=st[0])]; S=S[S>=st[0]]
rate=np.interp(ts,tf[1:],np.diff(st)*FPS)        # steps per second
code=turns[S]*4+turns[np.maximum(S-1,0)]*2+turns[np.maximum(S-2,0)]
penta=[0,2,4,7,9,12,14,16]
HW=d['highway']
for note in range(8):
    sel=code==note
    for hw in (0,1):
        ss=sel&((S>=HW)==bool(hw))
        if not ss.any(): continue
        f=(440 if not hw else 330)*2**(penta[note]/12)
        dec=0.10 if hw else 0.05
        k=m.tone(f,dec,0.5,((1,1),(2.0,0.3),(3.0,0.1)))
        g=0.22/np.sqrt(np.maximum(1,rate[ss]/8))*(1.4 if hw else 1)
        imp=np.zeros(N); idx=(ts[ss]*SR).astype(int); ok=idx<N
        np.add.at(imp,idx[ok],g[ok])
        L=1<<int(np.ceil(np.log2(N+len(k))))
        y=np.fft.irfft(np.fft.rfft(imp,L)*np.fft.rfft(k,L),L)[:N]
        pan=(note-3.5)/6
        m.out[:,0]+=y*np.sqrt((1-pan)/2); m.out[:,1]+=y*np.sqrt((1+pan)/2)
# highway moment: low boom + chord
t_hw=float(np.interp(HW,st,tf)); x=np.arange(int(2*SR))/SR
m.add_fast(np.sin(2*np.pi*(36+60*np.exp(-x/0.08))*x)*np.exp(-x/0.8),t_hw,0.9)
for j,f in enumerate([220,277.2,329.6,440,554.4]): m.add_fast(m.tone(f,1.6,3.0),t_hw+0.35+j*0.12,0.10,(j-2)/3)
# pulse every highway period (104 steps) -> a heartbeat that never stops
for s in range(HW,int(st[-1]),104):
    tp=float(np.interp(s,st,tf)); m.add_fast(np.sin(2*np.pi*60*x[:int(0.4*SR)])*np.exp(-x[:int(0.4*SR)]/0.12),tp,0.35)
# fade out last 0.8 s
fo=np.clip((DUR-m.t)/0.8,0,1); m.out*=fo[:,None]
m.out=np.tanh(m.out*1.3); m.write('out/audio.wav'); print('ok, highway at t=%.2fs'%t_hw)
