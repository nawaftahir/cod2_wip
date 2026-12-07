#!/usr/bin/env python3
# szgain.py "VA:d,VA:d" ... : predicted same-offset gain in the game block per candidate set (page-shift model)
import sys, pickle, os
R='/home/nawaf/cod2/test/dev/cod2_wip/binaries/windows/1.0/gfx_d3d_mp_x86_s.dll'
O='/home/nawaf/cod2/test/dev/cod2_wip/.worktrees/gfx-one/workspace/build/codex_boundsoutside_1016_02/release/gfx_d3d_mp_x86_s.dll'
C='/tmp/szgain.pkl'
if os.path.exists(C) and os.path.getmtime(C) > os.path.getmtime(O): tab = pickle.load(open(C,'rb'))
else:
    a=open(R,'rb').read(); b=open(O,'rb').read(); tab={}
    for va in range(0x10001000,0x10042000,0x200):
        o=va-0x10000000
        tab[va]={s:sum(1 for i in range(o,o+0x200) if a[i]==b[i+s]) for s in range(-128,129,16)}
        tab[va]['sh']=max(range(-128,129,16),key=lambda s:tab[va][s])
    pickle.dump(tab,open(C,'wb'))
for arg in sys.argv[1:]:
    fix=[(int(x.split(':')[0],16),int(x.split(':')[1])) for x in arg.split(',')]
    g=sum(tab[va].get(-sum(d for v,d in fix if v<va),0)-tab[va][0] for va in tab)
    print(g, arg)
