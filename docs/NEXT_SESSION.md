# Update 2026-12-02 (end of day)
Merged at handoff (463d1b410): lanes 5, B, 6. Incremental 1.3 reads: lane B +103 (RB_TessXModelSkinnedCached exact,
RB_GetObjectiveColorDx7 floorf), lane 6 +49 (Dx7Sse normalIn load, R_StaticModelBounds per-row alias), lane 5 +17.
Clean build of 463d1b410 was running at handoff: CLEAN_LINE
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
4. R_TransformRigidVertexDx7: `const float (*axis)[4]` alias of bone->axis in normal rows 0 and 2 only = 28 -> 12 lines,
   1.3 +16; 1.0 never checked, so it was reverted. Re-apply, check 1.0. Lever 12 is per row: sweep the 2^rows splits.
5. Frame-size class: RB_TessSunBillboard (8 B bigger retail frame, whole diff) and R_CreateShadowCookie (4 B) share it.
   Find what makes c2 reserve the extra slot (dead local, double temp, address-taken local) and both may fall.
6. Pool order (after the code levers): 0.125f sits after 2*pi in retail, after 0.25 in ours (~10 fns x 2-4 B);
   10.0f and 1/1024 swapped (RB_TessCylinder/Dx7, R_ImageList_f, 4 B each; cause in r_material_load_obj).
7. Re-run the permsw batch on the FAITHFUL list (gfx-s2) now that builds are settled.
Biggest 1.3 residue: R_LoadLightmaps, R_MarkFragments, R_DrawShadowCookies, R_SkinXSurfaceBlendedSse,
R_CreateShadowCookie, Image_LoadWavelet, FFT, R_SkinSceneDObj (fnrank13.py for the live list).

