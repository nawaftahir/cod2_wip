#!/bin/sh
# gfxrc.sh TREE: relink 1.3 and log every __real constant creation to TREE/workspace/build/ow/rc.txt
O=$HOME/gfx_tools/g13/ow/gfx-m1; T=$1/workspace; K=${3:-0}; [ "$K" = 0 ] && K=99999; bash $O/mkc2rc.sh "" >/dev/null || exit 1
mkdir -p $T/build/ow; cp $O/build/c2rc.dll $T/build/ow/c2ow.dll; rm -f $T/build/ow/ow.dll
sed 's#build\\aln\\aln#build\\ow\\ow#g' $HOME/cod2/test/dev/cod2_wip/.worktrees/gfx-b/workspace/build/aln/link.rsp > $T/build/ow/link.rsp
cd $T && docker run --rm --network none -v "$PWD:/w" -v "$PWD/work/src:/w/scratch/codex_boundsoutside_1016" -v ~/gfx_tools/psdk:/psdk:ro \
  -v ~/cod2/test/dev/sdk/sum2004:/dxsdk:ro -w /w sha256:093ff3cf41bff5ef6b7ef1dafce5ace185814c694066cdeef2686042d5324c7d \
  sh -c "cp /w/build/ow/c2ow.dll /opt/msvc710/Vc7/bin/c2.dll; wine /opt/msvc710/Vc7/bin/link.exe @build/ow/link.rsp > build/ow/link.log 2>&1; chown -R $(id -u):$(id -g) build/ow"
grep -a '^OW' build/ow/link.log | sed 's/^OW//' > build/ow/rc.txt
