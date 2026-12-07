# win.py lo hi: retail fns vs ours (by map) across a retail window, with bound names
import json,re,sys
W='/home/nawaf/cod2/test/dev/cod2_wip/.worktrees/gfx-one/'
B=W+'workspace/build/codex_boundsoutside_1016_02/'
lo,hi=int(sys.argv[1],16),int(sys.argv[2],16)
bind=json.load(open(B+'bind.json'))
rn={int(v['t'],16):(n,v.get('why')==[]) for n,v in bind.items() if v.get('t')}
ret=[(int(f['addr'],16),f['size']) for f in json.load(open(W+'workspace/work/proof/retail/functions_gfx10.json'))['functions'] if not f['thunk']]
o=[]
for l in open(B+'gfx.map',errors='replace'):
    m=re.match(r'\s*0001:\S+\s+(\S+)\s+([0-9a-f]{8})\s+f\s+(\S+)',l)
    if m:o.append((int(m.group(2),16),m.group(1),m.group(3)))
o.sort()
oa={n:a for a,n,_ in o}
print('RETAIL');[print(f'{a:08x} {s:5d} {rn.get(a,("",0))[0][:60]} {"OK" if rn.get(a,("",0))[1] else ""}') for a,s in sorted(ret) if lo<=a<hi]
# our window: from first bound fn's drift
d=[oa[rn[a][0]]-a for a,s in sorted(ret) if lo<=a<hi and a in rn and rn[a][0] in oa]
d0=d[0] if d else 0
print('OURS drift',d0)
for i,(a,n,obj) in enumerate(o):
    if lo+d0<=a<hi+d0+0x100:
        nx=o[i+1][0] if i+1<len(o) else a
        print(f'{a:08x} {nx-a:5d} {n[:60]} {obj}')
