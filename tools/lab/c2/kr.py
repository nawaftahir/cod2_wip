#!/usr/bin/env python3
# K&R qsort replay of c2's stack packer sort (0x107aea21, cmp 0x107ae9c2): density desc, ties not moved
import itertools,sys
def dens(e): return e[1]*1000//e[2]
def cmp(a,b): return (dens(b)>dens(a))-(dens(b)<dens(a))
def qs(v,l,r):
    if l>=r: return
    m=(l+r)//2; v[l],v[m]=v[m],v[l]; last=l
    for i in range(l+1,r+1):
        if cmp(v[i],v[l])<0: last+=1; v[last],v[i]=v[i],v[last]
    v[l],v[last]=v[last],v[l]
    qs(v,l,last-1); qs(v,last+1,r)
def run(items):
    v=list(items); qs(v,0,len(v)-1); return [e[0] for e in v]
BIG=[('lods',2,8),('command',5,44),('skinCmd',8,96),('surfaces',3,256),('surfBuffer',3,3584)]
if __name__=='__main__':
    ours=[('walker',4,4),('obj',4,4),('sc',4,4),('U',4,4),('bm',3,4),('bc',3,4)]+BIG
    print(run(ours))
