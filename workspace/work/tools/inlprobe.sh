# inlprobe.sh [FN-substr...]: tuprobe r_material_load_obj+q_parse, LTCG link with the inline-logging c2 (~/gfx_tools/measure/c2/c2y.dll), print per-site decisions
cd /home/nawaf/cod2/test/dev/cod2_wip/.worktrees/gfx-ld/workspace
BASE=~/gfx_tools/measure/gld_base work/tools/tuprobe.sh Material_LoadPassVertexDecl gfx_d3d/r_material_load_obj.cpp universal/q_parse.cpp > /dev/null || exit 1
cp ~/gfx_tools/measure/hl.sh build/tuprobe/hl.sh
docker run --rm --network none -v ~/gfx_tools/measure/gld_base:/base:ro -v $PWD:/w -v $PWD/work/src:/w/scratch/codex_boundsoutside_1016 -v ~/cod2/test/dev/sdk/sum2004:/dxsdk:ro -v ~/gfx_tools/measure/c2:/c2:ro -w /w sha256:093ff3cf41bff5ef6b7ef1dafce5ace185814c694066cdeef2686042d5324c7d sh build/tuprobe/hl.sh
for f; do python3 ~/gfx_tools/measure/inl.py build/tuprobe/hl.txt $f | grep -v "GetParseThread\|ParseExt"; done
