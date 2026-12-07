#!/bin/sh
# clean build the 1.3 gfx dll of a tree and print its same-offset score
cd "$1/workspace" || exit 1
docker run --rm -v "$PWD/build:/b" --entrypoint rm sha256:093ff3cf41bff5ef6b7ef1dafce5ace185814c694066cdeef2686042d5324c7d -rf /b/codex_boundsoutside_1016_13
d=build/codex_boundsoutside_1016_13/release/gfx_d3d_mp_x86_s.dll
for i in 1 2; do [ -f $d ] || GFXW=$PWD sh ~/gfx_tools/scripts/release13.sh > build/b13.log 2>&1; done
echo "1.3 $(python3 ~/gfx_tools/scripts/so13.py $d ~/cod2/test/dev/cod2_wip/binaries/windows/1.3/gfx_d3d_mp_x86_s.dll | tail -1)"
