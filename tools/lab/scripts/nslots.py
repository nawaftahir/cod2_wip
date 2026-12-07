#!/usr/bin/env python3
# nslots.py MAP LO HI: retail fns in [LO,HI) (bound + unmatched list) with retail slot vs our slot by name
import sys,json,re
W='/home/nawaf/cod2/test/dev/cod2_wip/.worktrees/gfx-one/workspace/build/codex_boundsoutside_1016_02/'
mp,lo,hi=sys.argv[1],int(sys.argv[2],16),int(sys.argv[3],16)
o={}
for l in open(mp,errors='replace'):
    m=re.match(r'\s*0001:\S+\s+(\S+)\s+([0-9a-f]{8})\s+f\s',l)
    if m:o.setdefault(m.group(1),int(m.group(2),16))
short={}
for n in o:
    m=re.match(r'\?([^@]+)@',n); short.setdefault(m.group(1) if m else n,n)
r={}
for n,v in json.load(open(W+'bind.json')).items():
    if v.get('t'): r[int(v['t'],16)]=n
for l in open('/tmp/unm.txt'):
    f=l.split(); r.setdefault(int(f[0],16),short.get(f[5],f[5]))
ra=sorted(r); oa=sorted(set(o.values()))
nxt=lambda L,a:min([x for x in L if x>a],default=a)
for a in ra:
    if lo<=a<hi:
        n=r[a]; b=o.get(n)
        rs=nxt(ra,a)-a; os_=(nxt(oa,b)-b) if b else -1
        print(f'{a:08x} {rs:5d} {os_:5d} {"" if rs==os_ else "<<"} {n[:60]}')
