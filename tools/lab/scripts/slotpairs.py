import json
B='/home/nawaf/cod2/test/dev/cod2_wip/.worktrees/gfx-one/workspace/build/codex_boundsoutside_1016_02'
b=json.load(open(B+'/bind.json'))
ours={}
for l in open(B+'/gfx.map'):
    p=l.split()
    if len(p)>=4 and p[0].startswith('0001:') and len(p[2])==8: ours.setdefault(int(p[2],16),p[1])
ostarts=sorted(ours)
import bisect
rv={s:int(v['t'],16) for s,v in b.items()}
rstarts=sorted(set(rv.values()))
ov={n:a for a,n in ours.items()}
out=[]
for s,r in rv.items():
    if s not in ov or ':' in b[s]['obj']: continue
    o=ov[s]
    i=bisect.bisect_right(rstarts,r); j=bisect.bisect_right(ostarts,o)
    if i>=len(rstarts) or j>=len(ostarts): continue
    rn=rstarts[i]; on=ostarts[j]
    # next function must be the same symbol in both
    if ours[on] in rv and rv[ours[on]]==rn:
        d=(rn-r)-(on-o)
        if d: out.append((r,d,rn-r,on-o,b[s]['obj'],s[:55]))
out.sort()
print(len(out),'net %+#x'%sum(x[1] for x in out))
for x in out: print('%#x %+#x r%#x o%#x %s %s'%x)
