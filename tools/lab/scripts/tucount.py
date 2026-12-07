# tucount.py: per obj, retail fn slots inside its bound retail range vs our emitted fns there.
import json,collections
B='workspace/build/codex_boundsoutside_1016_02'
d=json.load(open(B+'/bind.json'))
f=json.load(open('workspace/work/proof/retail/functions_gfx10.json'))
fl=sorted(set(int(x['addr'],16) for v in f.values() if isinstance(v,list) for x in v)|{int(v['t'],16) for v in d.values() if v.get('t')})
ours=[]
for l in open(B+'/gfx.map'):
    p=l.split()
    if len(p)>=4 and p[0].startswith('0001:'):
        try: ours.append((int(p[2],16),p[1],p[-1]))
        except: pass
ours.sort()
size={ours[i][1]:ours[i+1][0]-ours[i][0] for i in range(len(ours)-1)}
byobj=collections.defaultdict(list)
for a,n,o in ours: byobj[o].append(n)
for o,ns in byobj.items():
    t=[int(d[n]['t'],16) for n in ns if n in d and d[n].get('t')]
    if len(t)<2 or min(t)>=0x10060000: continue
    lo,hi=min(t),max(t)
    r=[a for a in fl if lo<=a<=hi]
    oa=[a for a,n,oo in ours if oo==o]
    # our fns emitted between the two bound anchors
    nm={n:a for a,n,oo in ours}
    olo=min(nm[n] for n in ns if n in d and int(d[n]['t'],16)==lo); ohi=max(nm[n] for n in ns if n in d and int(d[n]['t'],16)==hi)
    c=sum(1 for a in oa if olo<=a<=ohi)
    if len(r)!=c: print(f"{len(r)-c:+4d} {o:28s} retail {len(r)} ours {c}  {hex(lo)}-{hex(hi)}")
