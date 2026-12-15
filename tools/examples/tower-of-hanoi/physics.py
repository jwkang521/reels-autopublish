"""Tower of Hanoi: exact optimal move lists + verified numbers -> data.json"""
import json
def hanoi(n,a=0,b=1,c=2,out=None):
    # move n disks from a to c using b (iterative stack to allow large n)
    out=[] if out is None else out
    st=[(n,a,b,c,False)]
    while st:
        k,x,y,z,done=st.pop()
        if k==0: continue
        if done: out.append((k,x,z)); continue
        st.append((k-1,y,x,z,False)); st.append((k,x,y,z,True)); st.append((k-1,x,z,y,False))
    return out
def verify(n,moves):
    p=[list(range(n,0,-1)),[],[]]
    for d,f,t in moves:
        assert p[f] and p[f][-1]==d, 'top mismatch'
        assert not p[t] or p[t][-1]>d, 'big on small'
        p[t].append(p[f].pop())
    assert p[2]==list(range(n,0,-1)) and len(moves)==2**n-1
    return True
data={}
for n in (3,5,10):
    m=hanoi(n); verify(n,m); data[f'm{n}']=m
# first move of 64 disks: smallest disk, peg A->B (even n)
def first_move(n): return (1,0,1) if n%2==0 else (1,0,2)
assert tuple(hanoi(4)[0])==first_move(4) and tuple(hanoi(5)[0])==first_move(5)
data['first64']=first_move(64)
N=2**64-1
YEAR=365.25*86400
years=N/YEAR
UNIV=13.787e9   # Planck 2018
data.update(N=str(N), years=years, univ=UNIV, ratio=years/UNIV)
print(f"{N:,}", years, years/1e9, years/UNIV)
json.dump(data,open('data.json','w'))
