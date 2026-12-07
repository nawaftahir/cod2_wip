# unbound.py: retail game-range function starts with no bound function of ours (missing code candidates).
import json
B='workspace/build/codex_boundsoutside_1016_02'
d=json.load(open(B+'/bind.json'))
f=json.load(open('workspace/work/proof/retail/functions_gfx10.json'))
fl=sorted(set(int(x['addr'],16) for v in f.values() if isinstance(v,list) for x in v))
bound={int(v['t'],16) for v in d.values() if v.get('t')}
starts=sorted(set(fl)|bound)
tot=0
for i,a in enumerate(starts[:-1]):
    if a in bound or a>=0x10060000: continue
    n=starts[i+1]-a; tot+=n; print(hex(a),n)
print('total',tot)
