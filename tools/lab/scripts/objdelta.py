import json,re
B='/home/nawaf/cod2/test/dev/cod2_wip/.worktrees/gfx-one/workspace/build/codex_boundsoutside_1016_02'
b=json.load(open(B+'/bind.json'))
rv={s:int(v['t'],16) for s,v in b.items()}
rows=[]
for l in open(B+'/gfx.map'):
    p=l.split()
    if len(p)>=4 and p[0].startswith('0001:') and p[1] in rv:
        rows.append((int(p[2],16),p[-1],rv[p[1]]))
rows.sort()
# median drift per obj (robust)
from collections import OrderedDict
objs=OrderedDict()
for o,ob,r in rows:
    d=o-r
    if abs(d)<0x1000: objs.setdefault(ob,[]).append(d)
prev=None
for ob,ds in objs.items():
    first=ds[0]; last=ds[-1]
    if prev is not None and first!=prev: print('%-34s enter %+#x (from prev end %+#x) step %+#x'%(ob,first,prev,first-prev))
    if last!=first: print('%-34s inside %+#x -> %+#x'%(ob,first,last))
    prev=last
