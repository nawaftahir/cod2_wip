#!/usr/bin/env python3
# szsim.py VA:delta ... : predict per-page drift after applying slot-size fixes (delta = ours grows by, bytes)
# drift(page) now = best shift measured vs retail release link; a fix at VA adds delta to every page after VA.
import sys
R='/home/nawaf/cod2/test/dev/cod2_wip/binaries/windows/1.0/gfx_d3d_mp_x86_s.dll'
O='/home/nawaf/cod2/test/dev/cod2_wip/.worktrees/gfx-one/workspace/build/codex_boundsoutside_1016_02/release/gfx_d3d_mp_x86_s.dll'
a=open(R,'rb').read(); b=open(O,'rb').read()
fix=[(int(x.split(':')[0],16),int(x.split(':')[1])) for x in sys.argv[1:]]
tot_now=tot_new=0
for va in range(0x10001000,0x10042000,0x1000):
    o=va-0x10000000
    sh=max(range(-96,97,16),key=lambda s:sum(1 for i in range(o,o+0x1000,4) if a[i]==b[i+s]))
    new=sh+sum(d for v,d in fix if v<va)
    hit=lambda s:sum(1 for i in range(o,o+0x1000) if a[i]==b[i+s]) if -96<=s<=96 else 0
    tot_now+=hit(sh); tot_new+=hit(new) if new==sh else (hit(new) if abs(new)<=96 else 0)
    if new!=sh: print(hex(va),'shift',sh,'->',new)
print('equal bytes in game block now',tot_now,'predicted',tot_new,'gain',tot_new-tot_now)
