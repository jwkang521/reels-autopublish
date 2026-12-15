"""무료 효과음 합성 라이브러리(numpy만). 저작권 음원 없이 장면 이벤트에 맞춘 소리를 만든다.
사용: from audio_lib import Mix; m=Mix(24.0); m.drone(); m.add(m.tone(440,0.2,0.6),t0=3.1,gain=0.3,pan=-0.2); m.write('out/audio.wav')
무음 시청이 기본이므로 소리는 보조. 이해에 필요한 정보는 반드시 화면에 있어야 한다."""
import numpy as np, wave
class Mix:
    def __init__(self, dur, sr=48000, seed=4):
        self.sr, self.dur = sr, dur; self.n = int(sr*dur); self.out = np.zeros((self.n, 2)); self.t = np.arange(self.n)/sr
        self.rng = np.random.default_rng(seed)
    def tone(self, f, dec, dur, harm=((1,1),(2.76,0.35),(5.4,0.12))):
        """타악/마림바 계열 음. f Hz, dec 감쇠초."""
        n=int(dur*self.sr); x=np.arange(n)/self.sr
        s=sum(a*np.sin(2*np.pi*f*h*x)*np.exp(-x/(dec/(1+h*0.6))) for h,a in harm)
        return s*np.minimum(1, x/0.002)
    def noise_hit(self, dur=0.08, dec=0.02, lp=0.3):
        n=int(dur*self.sr); x=np.arange(n)/self.sr; w=self.rng.standard_normal(n)
        y=np.empty(n); s=0.0
        for i in range(n): s+=lp*(w[i]-s); y[i]=s
        return y*np.exp(-x/dec)
    def add(self, sig, t0, gain=1.0, pan=0.0, loop=False):
        """loop=True면 끝을 넘친 꼬리를 앞쪽으로 감아 루프 이음매를 없앤다."""
        i=int(t0*self.sr); gl, gr = gain*np.sqrt((1-pan)/2), gain*np.sqrt((1+pan)/2)
        for k,v in enumerate(sig):
            j=i+k
            if j>=self.n:
                if not loop: break
                j-=self.n
            if 0<=j: self.out[j,0]+=v*gl; self.out[j,1]+=v*gr
    def add_fast(self, sig, t0, gain=1.0, pan=0.0):
        i=int(t0*self.sr); m=max(0,min(len(sig), self.n-i))
        if m: self.out[i:i+m,0]+=sig[:m]*gain*np.sqrt((1-pan)/2); self.out[i:i+m,1]+=sig[:m]*gain*np.sqrt((1+pan)/2)
    def drone(self, base=55.0, gains=(0.07,0.05,0.03,0.015), ratios=(1,1.5,2,3)):
        """루프 이음매에서 위상이 같도록 주파수를 DUR의 정수 주기로 맞춘 배경 드론."""
        lfo=0.75+0.25*np.sin(2*np.pi*self.t/self.dur*3)
        for r,g in zip(ratios,gains):
            f=round(base*r*self.dur)/self.dur
            self.out[:,0]+=g*np.sin(2*np.pi*f*self.t)*lfo; self.out[:,1]+=g*np.sin(2*np.pi*(f+1/self.dur)*self.t+0.4)*lfo
    def write(self, path, peak=0.89):
        y=self.out/ max(1e-9, np.abs(self.out).max())*peak
        with wave.open(path,'wb') as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(self.sr); w.writeframes((y*32767).astype('<i2').tobytes())
