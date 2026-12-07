#!/bin/sh
# gfxowh.sh (HOP=1 tuple log on H lines) TREE NAMEPREFIX: c2opwalk (client-1.3 tools/c2opwalk13.sh, same c2.dll) on a gfx 1.3 LTCG relink -> TREE/workspace/build/ow/ow.txt
# GAIN/WGT env as in c2opwalk13.sh. Needs a finished 1.3 release build in TREE.
O=$HOME/gfx_tools/g13/ow; T=$1/workspace; rm -f $T/build/ow/ow.txt; cd $O && bash mkc2owh.sh "$2" >/dev/null || exit 1
mkdir -p $T/build/ow; cp build/ra/c2ow.dll $T/build/ow/
sed 's#build\\aln\\aln#build\\ow\\ow#g' $HOME/cod2/test/dev/cod2_wip/.worktrees/gfx-b/workspace/build/aln/link.rsp > $T/build/ow/link.rsp
cd $T && docker run --rm --network none -v "$PWD:/w" -v "$PWD/work/src:/w/scratch/codex_boundsoutside_1016" -v ~/gfx_tools/psdk:/psdk:ro \
  -v ~/cod2/test/dev/sdk/sum2004:/dxsdk:ro -w /w sha256:093ff3cf41bff5ef6b7ef1dafce5ace185814c694066cdeef2686042d5324c7d \
  sh -c "cp /w/build/ow/c2ow.dll /opt/msvc710/Vc7/bin/c2.dll; wine /opt/msvc710/Vc7/bin/link.exe @build/ow/link.rsp > build/ow/link.log 2>&1; chown -R $(id -u):$(id -g) build/ow"
grep -a '^OW' build/ow/link.log | sed 's/^OW//' > build/ow/ow.txt; wc -l build/ow/ow.txt
cmp build/ow/ow.dll build/codex_boundsoutside_1016_13/release/gfx_d3d_mp_x86_s.dll | head -1
