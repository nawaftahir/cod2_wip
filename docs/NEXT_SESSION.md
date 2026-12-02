# Update 2026-12-02 (evening, 19:00)
gfx/13 464545733 clean: 1.3 1848517 (99.624%), 1.0 1844402 (99.622%). Paid this evening:
Image_GenerateCubemapFunction Mac shape + dead `scale` init (+157 each), R_AddMarkFragment real param order
+ R_MarkFragments Mac shape (+39), RB_UpdateViewportConstants dead viewportOffset inits (+15), R_DrawConsoleText
component copies (+12). Dead (TRIED): Mac rewrites of R_LoadLightmaps/R_LoadPortals/R_LoadSurfaces/
Image_LoadWavelet/XSurfaceGetVerts, copy-form scan (no sites left), param-order scan (only R_LoadLightGridColors).
Stand-ins to flag (6): the 4 below + cubemap `scale = 0.0f`, viewport `viewportOffset` dead inits.
Leads: FresnelTerm whole Mac rewrite; R_LoadLightGridColors alloc-first (fn exact, -78 in R_LoadWorldInternal);
R_BuildLightmapMergability row pointer (~/gfx_tools/g13/lab/tmp/l6bm/v4.py, v5.py); untouched mid fns
(RB_GaussianFilterImage, RB_ApplyGlowFilter, Material_ParseRuleSetCondition, R_DownsamplePixelData,
RB_StretchPicRotateCmd, R_RecoverLostDevice, R_InitFrameBackendData). Gemini prompt: ../GEMINI_GFX_PROMPT.md.

# Update 2026-12-02 (late)
gfx/13 530e32e94 clean: 1.3 1848294 (99.612%), 1.0 1844179 (99.610%). Paid today: FFT radix-4 pass was x87 asm in
the original (Mac line gap, stack reloads, no loop pad), rebuilt as inline asm + twiddle struct copy + comma loop
form: exact on both (+384 each); R_FilterEntityIntoCells_r twin shape +19; Material_LoadPassSamplerDx7 exact via a
labelled redundant `ok &&` test (+30/+29); RB_SunSpriteScreenFraction pointer assignment order +2.
Dead today (TRIED): slot-packer predictor on the big slot fns (frames <= 0x80 are not density sorted), asm scan of
all other residues (only FFT), Mac scope moves of scalars, twin shapes, Mac line order.
Stand-ins to flag (4): R_SetShadowViewParms dead double, R_WaterHkt volatile N, R_SkinXSurfaceRigid volatile bone,
Material_LoadPassSamplerDx7 repeated ok test. FFT now holds inline asm (owner rule: asm where the original had it).
Leads: cubemap faceVecs + retail row block together (~/gfx_tools/g13/slotpred/slotpred.py), FFT-style asm signs on
any new residue (~/gfx_tools/g13/asmsign).

# Update 2026-12-02 (night)
gfx/13 head 5a62d1c9c+: incremental 1.3 1847715 (99.579%), 1.0 1843602 (99.579%). Levers 17-24 added to
~/gfx_tools/g13/lab/LEVERS_1202.md (1.0 shares 1.3 text, `||` layout, param-order contract, volatile reload
stand-in, index loop with stepped pointer, named call arg, copy order, release metadata). Lanes D2 (gfx-l5:
shadowcookie/font/cubemap), F (gfx-a: wavelet/FFT/picmip/downsample) and G (gfx-c: cells/dpvs/staticmodel)
may still be running; merge their branches. Run a clean build before any accept into gfx/main.
Stand-ins to flag to the owner: dead `double unused` in R_SetShadowViewParms (alignment level), volatile N read
in R_WaterHkt (1.0 reload), volatile bone in R_SkinXSurfaceRigid (lane B2).

# Update 2026-12-02 (end of day)
Merged at handoff (463d1b410): lanes 5, B, 6. Incremental 1.3 reads: lane B +103 (RB_TessXModelSkinnedCached exact,
RB_GetObjectiveColorDx7 floorf), lane 6 +49 (Dx7Sse normalIn load, R_StaticModelBounds per-row alias), lane 5 +17.
Clean build of 463d1b410: 1.3 99.519%, 1.0 99.406%.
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
Evening: per-file flag sweep re-run clean (first run was contaminated, script fixed): no flag raises any of the 8 TUs.
Leads 1 and 3 below closed or parked (TRIED 2026-12-02 evening).

Open leads, in order:
1. CLOSED (TRIED 12-02 evening): universal/com_math.h vs the byte-proven client header (cod2engine/archive/mp-1.3/src/universal/com_math.h). Client:
   `FloatAsInt(const float &f)` (gfx takes a pointer; callers in com_math.cpp, r_model, rb_fog, rb_state, r_bsp_load_obj,
   r_dpvs), VectorScale4 as a macro (com_math.cpp, r_dpvs), I_clamp via I_sel (r_outdoor). Untested. Docs can be wrong:
   test each with a real build, keep only if 1.3 rises and 1.0 does not drop.
2. R_CreateShadowCookie: retail frame is `sub esp,8` (8 bytes of locals), ours `push ecx` (4). One more stack local or
   temp in the original; the rest of the diff is the register shift that follows.
3. PARKED (TRIED 12-02 evening, 60+ lab forms inert): R_NearestPointOnWinding / R_FurthestPointOnWinding: one x87 operand swap in the last dot of each loop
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

