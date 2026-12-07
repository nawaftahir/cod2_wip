#!/usr/bin/env python3
# absdrift.py [MAP]: runs of matched fns by absolute drift (ours - retail), with byte span per run
import sys,json,re
B='/home/nawaf/cod2/test/dev/cod2_wip/.worktrees/gfx-one/workspace/build/codex_boundsoutside_1016_02/'
mp=sys.argv[1] if len(sys.argv)>1 else B+'gfx.map'
o={}
for l in open(mp,errors='replace'):
    m=re.match(r'\s*0001:\S+\s+(\S+)\s+([0-9a-f]{8})\s+f\s',l)
    if m:o.setdefault(m.group(1),int(m.group(2),16))
r=sorted((int(v['t'],16),n) for n,v in json.load(open(B+'bind.json')).items() if v.get('t') and n in o and int(v['t'],16)<0x10062200)
runs=[]
for t,n in r:
    d=o[n]-t
    if runs and runs[-1][0]==d: runs[-1][2]=t
    else: runs.append([d,t,t,n])
for d,a,b,n in runs:
    if b-a>=0x200 or d==0: print(f'{d:+7d} {a:08x}-{b:08x} {b-a:7d} {n[:40]}')
