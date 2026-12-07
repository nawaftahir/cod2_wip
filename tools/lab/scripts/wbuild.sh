#!/bin/sh
# wbuild.sh <worktree> <label>: build a gfx worktree, print same-offset and .text size
cd "$1" || exit 1
L=$1/.rbo; mkdir -p $L
DXSDK=/home/nawaf/cod2/test/dev/sdk/sum2004 sh workspace/work/tools/build.sh > $L/c_$2.log 2>&1
D=workspace/build/codex_boundsoutside_1016_02/gfx.dll; cp workspace/build/codex_boundsoutside_1016_02/gfx.map $L/map_$2
echo "$2 so=$(python3 ~/gfx_tools/scripts/so.py $D) text=$(python3 -c "import pefile;print(hex(pefile.PE('$D').sections[0].Misc_VirtualSize))") loss=$(grep -o "checkpoint loss', \[[^]]*\]" $L/c_$2.log)"
