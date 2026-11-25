# vdprofile.sh: tuprobe Material_LoadPassVertexDecl (BASE ~/gfx_tools/measure/gld_base), print its Com_* helper call counts
cd /home/nawaf/cod2/test/dev/cod2_wip/.worktrees/gfx-ld/workspace
BASE=~/gfx_tools/measure/gld_base work/tools/tuprobe.sh Material_LoadPassVertexDecl gfx_d3d/r_material_load_obj.cpp universal/q_parse.cpp > /tmp/gld/vd_p.txt || exit 1
M=build/tuprobe/r_material_load_obj.map; s=$(grep LoadPassVertexDecl@ $M | awk '$4=="f"{print $3}'); e=$(grep BufferOffset $M | awk '{print $3}')
for f in Com_Parse@ Com_ParseExt Com_UngetToken Com_ScriptErrorDrop Com_MatchToken; do a=$(grep "$f" $M | awk '{print $3}' | head -1); printf "%s=%s " $f $(objdump -d build/tuprobe/r_material_load_obj.dll --start-address=0x$s --stop-address=0x$e | grep -c "call   0x$a"); done; echo size=$((0x$e-0x$s))
