# game_steps.py [worktree]: offset steps (>=0x10) in game code, address order, with the owning fn pair (ours vs retail size)
import json,re,sys
W=(sys.argv[1] if len(sys.argv)>1 else '.').rstrip('/')+'/'
B=W+'workspace/build/codex_boundsoutside_1016_02/'
bind=json.load(open(B+'bind.json'))
o={}
for l in open(B+'gfx.map',errors='replace'):
    m=re.match(r'\s*0001:\S+\s+(\S+)\s+([0-9a-f]{8})\s+f\s+(\S+)',l)
    if m:o[m.group(1)]=(int(m.group(2),16),m.group(3))
oa=sorted(set(a for a,_ in o.values()))
ret=json.load(open(W+'workspace/work/proof/retail/functions_gfx10.json'))
ra=sorted(set(int(x['addr'],16) for v in ret.values() if isinstance(v,list) for x in v)|set(int(v['t'],16) for v in bind.values() if v.get('t')))
import bisect
def nxt(L,a):
    i=bisect.bisect_right(L,a); return L[i] if i<len(L) else a
r=sorted((int(v['t'],16),o[n][0],n,o[n][1]) for n,v in bind.items() if v.get('why')==[] and n in o and int(v['t'],16)<0x10062200)
print('delta(retail-ours)  retail_range  last_fn(ours/retail size) -> next_fn obj   (+ = we are short)')
for (a1,o1,n1,f1),(a2,o2,n2,f2) in zip(r,r[1:]):
    if o2<o1: continue
    d=(a2-a1)-(o2-o1)
    if abs(d)>=0x10: print(f'{d:+6d} {a1:08x}-{a2:08x} {n1[:45]}({nxt(oa,o1)-o1}/{nxt(ra,a1)-a1}) -> {n2[:45]} {f2}')
