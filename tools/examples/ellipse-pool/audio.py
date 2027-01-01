import sys, os, json, math
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../production'))
from audio_lib import Mix
import numpy as np
T=17.0; m=Mix(T); m.drone(base=49.0,gains=(.05,.035,.02,.01)); D=json.load(open('data.json'))
N=lambda t,f,g=.3,d=1.0,p=0: m.add_fast(m.tone(f,d,min(2.2,d*3)),t,gain=g,pan=p)
def boom(t,g=1): m.add_fast(m.noise_hit(1.2,.3,.03)*3,t,gain=g); N(t,55,.6*g,1.2)
def chord(t,fs,g=.16): [N(t+i*.03,f,g,1.3) for i,f in enumerate(fs)]
a,b,c=D['a'],D['b'],D['c']
def th(t):
    dx,dy=math.cos(t),math.sin(t); A=dx*dx/a/a+dy*dy/b/b; B=-2*c*dx/a/a; C=c*c/a/a-1; return (-B+math.sqrt(B*B-4*A*C))/2/A/(2*a)
hit=lambda u,g=.4: (m.add_fast(m.noise_hit(.08,.01,.6),u,gain=g),N(u,720,g*.5,.08))
def pot(u,g=1): m.add_fast(m.noise_hit(.25,.05,.12)*2,u,gain=.7*g); N(u,330,.25*g,.5); N(u+.06,494,.2*g,.6)
for t,s,e in [(2.25,0,1.25),(1.0,1.25,2.25),(-1.75,2.25,3.15)]: hit(s+.01,.6); hit(s+(e-s)*th(t)); pot(e)
for s,e in [(3.6,6.6),(14,16.2)]:
    hit(s,.9)
    for i in range(60): u=s+(e-s)*th(2*math.pi*(i+.5)/60); N(u,500+i%12*70,.06,.06,.6*math.sin(2*math.pi*i/60))
    pot(e,1.5); boom(e,.5); chord(e,(262,330,392,523,784),.2)
for i,t in enumerate((7.7,7.85,8.0)): N(t,330+80*i,.15,.4); N(t+.8,660,.15,.5)
chord(10,(110,165),.25)
for n in range(1,158): N(10.5+2.7*(n/158)**(1/2.2),420+(n*7)%5*40,.07,.05)
m.write('audio.wav')
