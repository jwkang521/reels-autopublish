import sys, os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../production'))
from audio_lib import Mix
T=25.0; m=Mix(T); m.drone(base=41.0)
m.add_fast(m.tone(262,1.2,2.4),0.15,gain=0.25)
for i in range(3): m.add_fast(m.noise_hit(0.08,0.02),3.0+i*0.87,gain=0.5); m.add_fast(m.tone(659,0.5,1.2),3.05+i*0.87,gain=0.2)
# 빠른 구간: 이정표마다 음
for t,f in [(5.6,784),(6.4,740),(7.8,698),(8.8,659),(9.6,587),(11.0,523),(11.2,659),(13.6,494),(14.6,440),(15.9,392),(19.0,262),(19.1,330),(22.6,392),(22.9,587)]:
    m.add_fast(m.tone(f,0.9,2.0),t,gain=0.27)
m.write('audio.wav')
