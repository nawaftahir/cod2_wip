# hl3.sh FN-substr: tuprobe + hooked link; per site: result u(cost input) count callee
cd /home/nawaf/cod2/test/dev/cod2_wip/.worktrees/gfx-ld/workspace
BASE=~/gfx_tools/measure/gld_base work/tools/tuprobe.sh Material_LoadPassVertexDecl gfx_d3d/r_material_load_obj.cpp universal/q_parse.cpp > /dev/null || exit 1
cp ~/gfx_tools/measure/hl.sh build/tuprobe/hl.sh
docker run --rm --network none -v ~/gfx_tools/measure/gld_base:/base:ro -v $PWD:/w -v $PWD/work/src:/w/scratch/codex_boundsoutside_1016 -v ~/cod2/test/dev/sdk/sum2004:/dxsdk:ro -v ~/gfx_tools/measure/c2:/c2:ro -w /w sha256:093ff3cf41bff5ef6b7ef1dafce5ace185814c694066cdeef2686042d5324c7d sh build/tuprobe/hl.sh
awk -v f="$1" '/^F /{p=index($0,f)>0; if(p)print; next} p&&/^W/{w=strtonum("0x"$2)" u="strtonum("0x"$3)} p&&/^I /{n=$2} p&&/^V/{if($4=="00000001")printf "  %s cost=%s budget=%d count=%d %s\n",($2=="00000001"?"IN":"no"),w,strtonum("0x"$6),strtonum("0x"$11),substr(n,1,50); w="-"}' build/tuprobe/hl.txt
