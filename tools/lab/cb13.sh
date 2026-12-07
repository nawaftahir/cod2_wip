#!/bin/sh
# clean build both gfx dlls of a tree and print same-offset scores (1.3 then 1.0)
cd "$1/workspace" || exit 1
B=$HOME/cod2/test/dev/cod2_wip/binaries/windows
L=/tmp/cb13.$$; mkdir -p $L
docker run --rm -v "$PWD/build:/b" --entrypoint rm sha256:093ff3cf41bff5ef6b7ef1dafce5ace185814c694066cdeef2686042d5324c7d -rf /b/codex_boundsoutside_1016_02 /b/codex_boundsoutside_1016_13
for v in 13:release13 02:release; do
  d=build/codex_boundsoutside_1016_${v%%:*}/release/gfx_d3d_mp_x86_s.dll
  for i in 1 2; do [ -f $d ] || GFXW=$PWD sh ~/gfx_tools/scripts/${v##*:}.sh > $L/${v%%:*}.log 2>&1; done
  r=1.3; [ ${v%%:*} = 02 ] && r=1.0
  echo "$r $(python3 ~/gfx_tools/scripts/so13.py $d $B/$r/gfx_d3d_mp_x86_s.dll | tail -1)"
done
