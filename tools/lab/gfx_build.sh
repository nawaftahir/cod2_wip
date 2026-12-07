#!/bin/bash
# gfx_build.sh <worktree dir>: build in that worktree, then same-offset numbers
cd "$1/workspace" || exit 1
export DXSDK=/home/nawaf/cod2/test/dev/sdk/sum2004
sh work/tools/build.sh >/dev/null 2>&1; rc=$?
b=build/codex_boundsoutside_1016_02
grep -qiE ' error |fatal error' $b/build.log && { echo "COMPILE ERROR"; grep -iE ' error |fatal error' $b/build.log | head -5; exit 1; }
echo "build.sh rc=$rc"
python3 /tmp/gfx_so.py $b/gfx.dll
