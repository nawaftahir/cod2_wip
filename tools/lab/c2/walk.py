#!/usr/bin/env python3
# walk.py OW.TXT [drop=i,j] [add=pos:id]: replay c2's packer item list (size asc, weight desc, stable bubble) from H lines
import sys
from kr import run
L=open(sys.argv[1]).read().split('\n')
H=[l.split() for l in L if l.startswith('H ')]
S={l.split()[1]:l.split() for l in L if l.startswith('S ')}
drop=set(); adds=[]
for a in sys.argv[2:]:
    k,v=a.split('=')
    if k=='drop': drop|={int(x) for x in v.split(',')}
    if k=='add':
        for x in v.split(','): p,s=x.split(':'); adds.append((float(p),s))
seq=[(i+1,h[1]) for i,h in enumerate(H) if i+1 not in drop]
for p,s in adds:
    sym=[k for k in S if (S[k][5] if len(S[k])>5 else 'U').lstrip('_')==s][0]
    seq.append((p,sym))
seq.sort()
size=lambda s:int(S[s][3],16) if s in S else 4
lst=[];w={}
for _,s in seq:
    if s not in w:
        w[s]=1; i=0
        while i<len(lst) and size(lst[i])<=size(s): i+=1
        lst.insert(i,s)
    else:
        w[s]+=1; i=lst.index(s); j=i
        while j>0 and w[lst[j-1]]<w[s] and size(lst[j-1])==size(s): j-=1
        lst.pop(i); lst.insert(j,s)
name=lambda s:(S[s][5] if len(S[s])>5 else 'U').lstrip('_')
walk=[s for s in lst if s in S]
print('walk',[(name(s),w[s]) for s in walk])
ent=[('walker',4,4)]+[(name(s),w[s],size(s)) for s in walk]
print('slots',run(ent))
