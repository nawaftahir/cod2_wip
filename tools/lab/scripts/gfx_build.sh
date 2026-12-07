W=$1; S=$W/workspace/work/src/gfx_d3d/rb_backend.cpp
asm() { awk '/__asm/{f=1} f{print} f&&/^\s*}/{f=0}' | md5sum; }
if [ "$(git -C $W show gfx/main:workspace/work/src/gfx_d3d/rb_backend.cpp | asm)" = "$(asm < $S)" ]; then
  H=$(sha256sum $S | cut -d' ' -f1); sed -i "s/'gfx_d3d\/rb_backend.cpp': '[0-9a-f]*'/'gfx_d3d\/rb_backend.cpp': '$H'/" $W/workspace/work/tools/source_coverage.py
else echo "ASM CHANGED in rb_backend - not refreshing"; fi
cd $W/workspace && for f in ${@:2}; do rm -f build/codex_boundsoutside_1016_02/obj/$f.obj; done; DXSDK=/home/nawaf/cod2/test/dev/sdk/sum2004 sh work/tools/build.sh > /home/nawaf/gfx_tools/lastbuild.log 2>&1; echo build.sh rc=$?; grep -m5 "error\|AssertionError" /home/nawaf/gfx_tools/lastbuild.log; python3 /home/nawaf/gfx_tools/scripts/gfx_so.py build/codex_boundsoutside_1016_02/gfx.dll; git -C $W checkout -- workspace/work/layout workspace/work/proof 2>/dev/null
