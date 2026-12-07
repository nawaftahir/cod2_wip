#!/usr/bin/env python3
# rstarts2.py lo hi: retail fn starts (after int3 pad) with bound names, beside our map at the same drift
import pefile,json,re,sys
W='/home/nawaf/cod2/test/dev/cod2_wip/.worktrees/gfx-one/'
B=W+'workspace/build/codex_boundsoutside_1016_02/'
lo,hi=int(sys.argv[1],16),int(sys.argv[2],16)
p=pefile.PE(W+'../../binaries/windows/1.0/gfx_d3d_mp_x86_s.dll');img=p.get_memory_mapped_image()
b=lambda a:img[a-0x10000000]
bind=json.load(open(B+'bind.json'));rn={int(v['t'],16):n for n,v in bind.items() if v.get('t')}
starts=[a for a in range(lo,hi,16) if b(a)!=0xcc and (a==lo or b(a-1)==0xcc)]
for a in starts: print(f'R {a:08x} {rn.get(a,"")[:70]}')
