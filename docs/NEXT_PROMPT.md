gfx 1.3 (gfx_d3d_mp_x86_s.dll) toward 100% without regressing 1.0, on a token budget. Tree: cod2_wip/.worktrees/gfx-l5, branch gfx/13-l5.
Start: 1.3 1854328 (99.938%), 1.0 1850242 (99.938%), HEAD dfb943ffe (clean). ~1.2 KB of .text over ~50 fns + 4 B .rdata.
Read docs/LEVERS.md (one page) first. Do NOT read KNOWLEDGE.md or TRIED.md whole (1.3 MB): grep them per function.
Silent, percentages only. Commit as Nawaf (git -c user.name=Nawaf -c user.email=nawaf@local), no trailer, never push.
Verify try13.sh AND try10.sh before a commit. Log every try in TRIED.md with numbers.

## Budget rules (owner 12-05: usage is the main concern)
- 12-05 cost ~30% of a weekly MAX quota for +0.025 points (99.913 -> 99.938). Agent rounds paid ~40 B per 1M tokens; blind
  sweeps paid ~60 B over ~6000 builds. Neither scales to the last 1.2 KB. Spend tokens only where one decision unlocks many bytes.
- Max 2 agents at a time, Opus, one decision each, 90 min box. Brief = GFX_C2_BRIEF.md + LEVERS.md + the fn's grep lines,
  nothing else. Tools must print summaries (fin.py / prods.py / n3 lines), never raw dumps into context.
- A round that gains 0 B on its decision: write the finding, do not resume that agent on the same decision.
- No generator sweeps (paren layers, swaps, hoists, dead inits are exhausted: LEVERS.md "Dead ends").
- Main session: no status chatter, no re-reading files, merge reports by cherry-pick, one try13+try10 per merge.

## Priority (bytes per decision)
1. R_SkinSceneDObj 239 B, one decision: why boneMatrix gets 3 H refs (spill store + 2 reloads) where retail has 2.
   Read c2 statically: the H walk 0x10785d05 (called from 0x107855af) and the spill/reload placement that creates the
   second reload. Retail form = variant A (debug fed loopObj, TRIED 12-04). Find the source shape that makes c2 keep
   boneMatrix in a register across one of the two arm uses. Tools: ow/gfxowh.sh, ow/gfx-m3/skin/{perm,wsearch}.py, walk.py.
2. R_LoadLightmaps 174 B, one decision: retail has three identical `(high<<20)*wide` imuls that c2 did not merge
   (one shl, three copies). Our forms all merge in phase 107d6bc9 (unroll + const-prop + CSE in one step).
   Read c2 statically for what blocks that CSE: a basic-block boundary between the three, a memory dependence, or an
   unroll that runs after the merge pass. Lab: ow/gfx-la/lm/ (zz_lmlab.cpp, labph.sh), ~1 min per probe.
3. Only after 1 and 2: R_SkinCachedVertices 120, R_LoadNodesAndLeafs 64, R_CellSurfaces 45 (open notes in LEVERS.md).

## Tools
- try13.sh / try10.sh TREE [FN]; fnd.sh TREE FN side (right = retail); fnrank13.py in the release dir.
- Build trees: gfx-l5 (main), gfx-a/b/c, gfx-m1/m2/m3 (reset to gfx/13-l5 before use; one agent per tree).
- c2 hooks under `flock /tmp/gfx_c2tool.lock`: ow/gfxow.sh, ow/gfxowh.sh, ow/gfx-m3/{gfxpm,gfxcost}.sh,
  ow/gfx-m3/cmp/{dump,gfxph,mkc2ph,gfxcmp}.sh (prefix <= ~14-20 chars or SKIP=n; a too-long prefix silently reuses
  an old c2 dll), ow/gfx-a/gfxschb.sh (scheduler), ow/gfx-m3/trv4/w3.py (burst-walk model).

## 12-05 late result (both decisions read, 0 B; do not resume them as framed)
- R_SkinSceneDObj: no c2 path after the H walk adds a stack access (KNOWLEDGE gfx-m1 12-05). Next: static read of the code
  emitter after 0x107855af for one IL access becoming two; separately the skinned-arm register picks (GAIN=2).
- R_LoadLightmaps: value numbering is global; `#pragma optimize("g", off)` gives retail's shape but loses global RA.
  Next: find a per-function size/symbol limit in optimizer callees 0x10763111, 0x1075e196, 0x1075c671, 0x1075e4f3, 0x10764bae.
