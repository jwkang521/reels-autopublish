# Sonification: each pendulum plays its note when its ball crosses the centre moving +x
# (phase 0.75 of its own period). Loop-safe: everything wraps modulo the 30 s loop.
import numpy as np, json, wave
d=json.load(open('data.json')); SR=48000; G=d['G']; OFF=8.0; N=int(SR*G); out=np.zeros((N,2))
names=[0,3,5,7,10]  # A minor pentatonic (semitones from A)
freqs=[220*2**((12*(i//5)+names[i%5])/12) for i in range(15)]
def tone(f,dur=1.4):
    n=int(dur*SR); x=np.arange(n)/SR
    s=np.sin(2*np.pi*f*x)*np.exp(-x/0.55)+0.35*np.sin(2*np.pi*f*2*x)*np.exp(-x/0.25)+0.12*np.sin(2*np.pi*f*3.98*x)*np.exp(-x/0.06)
    return s*np.minimum(1,x/0.003)
def add(sig,t0,gain,pan):
    i=int(round(t0*SR))%N; idx=(i+np.arange(len(sig)))%N
    out[idx,0]+=sig*gain*np.sqrt((1-pan)/2); out[idx,1]+=sig*gain*np.sqrt((1+pan)/2)
cnt=0
for k,T in enumerate(d['T']):
    tn=tone(freqs[k]); m=0
    while (m+0.75)*T < G-1e-9:
        add(tn,(m+0.75)*T-OFF,0.10*(1-0.25*k/14),-0.5+k/14); m+=1; cnt+=1
t=np.arange(N)/SR   # drone: every component has a whole number of cycles in 30 s -> seamless loop
for f,g in [(55,0.05),(110,0.03),(164.8333,0.012)]:
    f=round(f*G)/G; lfo=0.75+0.25*np.cos(2*np.pi*t/G*2)
    out[:,0]+=g*np.sin(2*np.pi*f*t)*lfo; out[:,1]+=g*np.sin(2*np.pi*f*t+0.4)*lfo
# soft sub swell into the realignment (video 22 s), periodic gaussian
ts=G-OFF; dd=np.minimum(np.abs(t-ts),G-np.abs(t-ts)); sw=np.exp(-(dd/1.2)**2)
out+=(0.08*np.sin(2*np.pi*(round(41.2*G)/G)*t)*sw)[:,None]
out=np.tanh(out*1.2); out/=np.abs(out).max()/0.89
w=wave.open('out/audio.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out*32767).astype(np.int16).tobytes()); w.close(); print('notes',cnt)
