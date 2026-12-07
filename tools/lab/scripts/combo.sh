#!/bin/sh
# combo.sh <label>: build the gfx-one tree, print same-offset and .text size
cd ~/cod2/test/dev/cod2_wip/.worktrees/gfx-one
mkdir -p /tmp/rbo
DXSDK=/home/nawaf/cod2/test/dev/sdk/sum2004 sh workspace/work/tools/build.sh > /tmp/rbo/c_$1.log 2>&1
D=workspace/build/codex_boundsoutside_1016_02/gfx.dll; cp workspace/build/codex_boundsoutside_1016_02/gfx.map /tmp/rbo/map_$1
echo "$1 $(tail -1 /tmp/rbo/c_$1.log | cut -c1-40) so=$(python3 ~/gfx_tools/scripts/so.py $D) text=$(python3 -c "import pefile;print(hex(pefile.PE('$D').sections[0].Misc_VirtualSize))")"
