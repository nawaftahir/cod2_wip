#!/bin/sh
# release.sh: release-link the current gfx-one objects; print whole-file sha and same-offset vs retail
cd ${GFXW:-~/cod2/test/dev/cod2_wip/.worktrees/gfx-one/workspace}
docker run --rm --network none -v "$PWD:/w" -v "$PWD/work/src:/w/scratch/codex_boundsoutside_1016" -v ~/gfx_tools/rel:/rel:ro -v ~/gfx_tools/psdk:/psdk:ro \
  -v ~/cod2/test/dev/sdk/sum2004:/dxsdk:ro -w /w sha256:093ff3cf41bff5ef6b7ef1dafce5ace185814c694066cdeef2686042d5324c7d \
  sh -c "make -f work/tools/release.mk IN_IMAGE=1 SRCDIR=scratch/codex_boundsoutside_1016 B=build/codex_boundsoutside_1016_02 DBG=1 release; s=\$?; chown -R $(id -u):$(id -g) build; exit \$s"
R=build/codex_boundsoutside_1016_02/release/gfx_d3d_mp_x86_s.dll
sha256sum $R ~/cod2/test/dev/cod2_wip/binaries/windows/1.0/gfx_d3d_mp_x86_s.dll | cut -c1-16
python3 ~/gfx_tools/scripts/so.py $R
