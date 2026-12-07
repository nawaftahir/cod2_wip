# objdrift.py: drift (ours - retail) at first and last bound function of each object, address order
import json,re
W='/home/nawaf/cod2/test/dev/cod2_wip/.worktrees/gfx-one/'
B=W+'workspace/build/codex_boundsoutside_1016_02/'
bind=json.load(open(B+'bind.json'))
o={}
for l in open(B+'gfx.map',errors='replace'):
    m=re.match(r'\s*0001:\S+\s+(\S+)\s+([0-9a-f]{8})\s+f\s+(i\s+)?(\S+)',l)
    if m:o[m.group(1)]=(int(m.group(2),16),m.group(4))
r=sorted((int(v['t'],16),o[n][0],n,o[n][1]) for n,v in bind.items() if v.get('why')==[] and n in o and int(v['t'],16)<0x10062200)
cur=None
for a,b,n,f in r:
    if f!=cur:
        if cur: print(f'{cur:28s} {first:+6d} .. {last:+6d}')
        cur=f;first=b-a
    last=b-a
print(f'{cur:28s} {first:+6d} .. {last:+6d}')
