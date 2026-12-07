#!/bin/sh
# szset.sh <label> <patch>...: apply size patches on a fresh gfx/one tree in gfx-sz, dev build + release link
W=${W:-~/cod2/test/dev/cod2_wip/.worktrees/gfx-sz}; L=$1; shift
cd $W && git checkout -q -- . && git reset -q --hard ${BR:-gfx/one}
for p; do git apply "$p" || { echo "FAIL apply $p"; exit 1; }; done
~/gfx_tools/scripts/wbuild.sh $W $L
python3 -c "import pefile;print('reloc',hex(pefile.PE('$W/workspace/build/codex_boundsoutside_1016_02/gfx.dll').OPTIONAL_HEADER.DATA_DIRECTORY[5].Size))"
git checkout -q -- workspace/work/proof workspace/work/layout
sed "s|cd ~/cod2/test/dev/cod2_wip/.worktrees/gfx-one/workspace|cd $W/workspace|" ~/gfx_tools/scripts/release.sh > /tmp/rel_$L.sh
sh /tmp/rel_$L.sh 2>&1 | tail -3
