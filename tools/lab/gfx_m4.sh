#!/bin/bash
w=~/cod2/test/dev/cod2_wip/.worktrees/gfx-w-stack4
bash /tmp/gfx_build.sh $w
python3 - <<'P'
import pefile
for p,n in [("/home/nawaf/cod2/test/dev/cod2_wip/.worktrees/gfx-w-stack4/workspace/build/codex_boundsoutside_1016_02/gfx.dll","ours"),("/home/nawaf/cod2/test/dev/cod2_wip/binaries/windows/1.0/gfx_d3d_mp_x86_s.dll","retail")]:
  e=pefile.PE(p,fast_load=True); print(n,[(s.Name.rstrip(b'\0').decode(),hex(s.Misc_VirtualSize),hex(s.PointerToRawData)) for s in e.sections][:3])
P
