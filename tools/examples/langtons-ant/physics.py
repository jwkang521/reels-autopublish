"""Langton's ant: exact simulation. White cell -> turn right, flip; black -> turn left, flip; step forward.
Outputs positions per step and finds the exact step where the period-104 highway begins."""
import json
N=15000
x=y=0; d=0  # d: 0 up,1 right,2 down,3 left (screen y down -> up is y-1)
DX=[0,1,0,-1]; DY=[-1,0,1,0]
black=set(); pos=[(0,0)]; dirs=[0]; colors=[]
for s in range(N):
    c=(x,y) in black; colors.append(c)
    d=(d-1)%4 if c else (d+1)%4
    if c: black.remove((x,y))
    else: black.add((x,y))
    x+=DX[d]; y+=DY[d]; pos.append((x,y)); dirs.append(d)
# highway: earliest s0 such that for all s>=s0 (within N-104): pos[s+104]-pos[s] == const and colors[s+104]==colors[s]
P=104
dlt=[(pos[s+P][0]-pos[s][0],pos[s+P][1]-pos[s][1]) for s in range(N-P)]
last=dlt[-1]
s0=N-P-1
while s0>0 and dlt[s0-1]==last and colors[s0-1+P]==colors[s0-1]: s0-=1
print('highway periodic from step',s0,'displacement per 104 steps',last)
xs=[p[0] for p in pos[:s0]]; ys=[p[1] for p in pos[:s0]]
print('chaos bbox',min(xs),max(xs),min(ys),max(ys))
print('black cells at s0',sum(1 for _ in black))
# symmetric pattern check (known: step 386 etc)
json.dump({'N':N,'pos':[c for p in pos for c in p],'highway':s0,'disp':last,'period':P},open('data.json','w'))
