# gaps.py: per pair of consecutive bound fns, retail span minus our span (positive = we are short)
import json,re
W='/home/nawaf/cod2/test/dev/cod2_wip/.worktrees/gfx-one/'
B=W+'workspace/build/codex_boundsoutside_1016_02/'
bind=json.load(open(B+'bind.json'))
o={}
for l in open(B+'gfx.map',errors='replace'):
    m=re.match(r'\s*0001:\S+\s+(\S+)\s+([0-9a-f]{8})\s+f\s+(\S+)',l)
    if m:o[m.group(1)]=(int(m.group(2),16),m.group(3))
r=sorted((int(v['t'],16),o[n][0],n,o[n][1]) for n,v in bind.items() if v.get('why')==[] and n in o and int(v['t'],16)<0x10062200)
out=[]
for (a1,o1,n1,f1),(a2,o2,n2,f2) in zip(r,r[1:]):
    if o2<o1: continue
    d=(a2-a1)-(o2-o1)
    if abs(d)>=0x20: out.append((d,a1,a2,n1[:45],n2[:45],f2))
for x in sorted(out,reverse=True)[:40]: print(f'{x[0]:+6d} {x[1]:08x}-{x[2]:08x} {x[3]} -> {x[4]} {x[5]}')
