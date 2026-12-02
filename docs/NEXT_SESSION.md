# Update 2026-12-02 (end of day)
Last clean build (bdf92a3cd): 1.3 99.510%, 1.0 99.397%. Since then gfx/13 has lane 5 (RB_DrawLines3D, f6dcec8ed,
+17 B in its own build), not clean-built. Lanes gfx/13-lb and gfx/13-l6 may hold unmerged commits: check `git log gfx/13..gfx/13-lb` and `..gfx/13-l6`.
Start of day 99.331%. xhigh effort paid (night at low effort gave ~0).

Read first: ~/gfx_tools/g13/lab/LEVERS_1202.md (13 source levers that paid today, each PINNED in KNOWLEDGE).
Tools added today:
- ~/gfx_tools/g13/lab/permsw.py LABTREE FN FILE.cpp [--check|--dry]: statement-order sweep in the single-TU lab.
  Run `--check` first; only FAITHFUL fns count (list in ~/gfx_tools/g13/lab/tmp/scan.out, 47 of 118 at 12-02).
  The batch in tmp/perm_all.out ran during a clean build: only its first 4 results are valid, re-run it.
- ~/gfx_tools/g13/lab/rsw.py TREE FN VARIANTS.py: the same variant files, real try13 builds (for unfaithful fns).
- ~/gfx_tools/g13/hs/hsrun.sh TREE DELTA: relink a finished tree with a patched c2 in ~6 s (mkc2hs.sh builds the c2).
  Use it for any global compiler-rule experiment.
- ~/gfx_tools/g13/hs/flagsw.sh TREE "TU.obj ..." "FLAG ...": per-file compile flag sweep, real builds.

Ruled out today (TRIED/KNOWLEDGE): symbol-hash bucket shift 1..63 (byte-identical, so global symbol count is not
the tie source); cross-function colour-node state (reset per fn); 0.125 pool (parked by owner); R_LoadLightmaps image
offset forms; R_MarkFragments stacked forms; R_BuildLightmapMergability maxTextureSize forms; R_SkinXSurfaceBlendedSse
statement orders (SSE spill residue).
Per-file flag sweep was still running at handoff in gfx-s1 (8 top-residue TUs x /Oa /Ow /Os /Oy- /Ob1 /Op /G7 /Oi-):
totals in gfx-s1/workspace/build/flagsw/sweep.txt, per-fn ranks in *.rank, baseline base.rank. A variant above the
baseline total = a real per-file flag lead (the existing #pragma optimize("p") pairs may really be per-file /Op).

Open leads, in order:
1. universal/com_math.h vs the byte-proven client header (cod2engine/archive/mp-1.3/src/universal/com_math.h). Client:
   `FloatAsInt(const float &f)` (gfx takes a pointer; callers in com_math.cpp, r_model, rb_fog, rb_state, r_bsp_load_obj,
   r_dpvs), VectorScale4 as a macro (com_math.cpp, r_dpvs), I_clamp via I_sel (r_outdoor). Untested. Docs can be wrong:
   test each with a real build, keep only if 1.3 rises and 1.0 does not drop.
2. R_CreateShadowCookie: retail frame is `sub esp,8` (8 bytes of locals), ours `push ecx` (4). One more stack local or
   temp in the original; the rest of the diff is the register shift that follows.
3. R_NearestPointOnWinding / R_FurthestPointOnWinding: one x87 operand swap in the last dot of each loop
   (retail `fld [plane+4]; fmul [pt]`). Client KNOWLEDGE section 26: a double conversion on one operand flips roles.
4. Re-run the permsw batch on the FAITHFUL list (gfx-s2) now that builds are settled.
Biggest 1.3 residue: R_LoadLightmaps, R_MarkFragments, R_DrawShadowCookies, R_SkinXSurfaceBlendedSse,
R_CreateShadowCookie, Image_LoadWavelet, FFT, R_SkinSceneDObj (fnrank13.py for the live list).

