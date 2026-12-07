import json
W='/home/nawaf/cod2/test/dev/cod2_wip/.worktrees/gfx-one/workspace'
B=W+'/build/codex_boundsoutside_1016_02'
R=open('/home/nawaf/cod2/test/dev/cod2_wip/binaries/windows/1.0/gfx_d3d_mp_x86_s.dll','rb').read()
O=open(B+'/gfx.dll','rb').read()
b=json.load(open(B+'/bind.json')); rv={s:int(v['t'],16) for s,v in b.items()}
starts=sorted(set(rv.values()))
import bisect
out=[]
for l in open(B+'/gfx.map'):
    p=l.split()
    if len(p)>=4 and p[0].startswith('0001:') and p[1] in rv and len(p[2])==8:
        o=int(p[2],16)
        if o!=rv[p[1]]: continue
        i=bisect.bisect_right(starts,o); e=starts[i] if i<len(starts) else o+0x100
        a=o-0x10000000; n=e-o
        if n>0x2000: continue
        bad=sum(1 for k in range(n) if R[a+k]!=O[a+k])
        if bad: out.append((bad,hex(o),n,p[-1],p[1][:60]))
out.sort(reverse=True)
print(len(out),'in-place fns with diffs, total',sum(x[0] for x in out))
for x in out[:40]: print(*x)
