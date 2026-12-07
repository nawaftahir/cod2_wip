# DONE 2026-12-07: both DLLs SHA-identical, see STATUS.md. Below is history.

# Update 2026-12-04 (evening, gfx/13-l5 Claude)
HEAD 7b8c23770 clean: 1.3 1853576 (99.897%), 1.0 1849485 (99.897%). Paid: R_BlendSkinPosition helper/twin split (+12 both), R_LoadLightGridColors split (+10 both). New lever in KNOWLEDGE (copy vs twin split + labelled dead call). Dead today (TRIED 12-04): occluder/edge-plane/gaussian/copy-lightmap/sampler twins, 1/1024 pool via divide, SkinSceneDObj boneMatrix fetch shapes. Prompt for next session: docs/NEXT_PROMPT.md.

# Update 2026-12-02 (night, 21:35, gfx/13-l5 Gemini handoff)
gfx/13-l5 `769aa5d1d` (from base `6eff95887`): **1.3 `1,849,457 / 1,855,488` (`99.675%`, +940 B)**, **1.0 `1,845,352 / 1,851,392` (`99.674%`, +950 B)**.
Remaining on 1.3: `.text` `5,899 B` across `85` fns (down from 102), `.rdata` `4 B` (down from 25 B; only `10.0f`/`1/1024` swap left), `.data` `0 B`, `.reloc` `128 B`.
7 commits landed (all verified on both 1.3 and 1.0):
- `2c0b2a97e` `RB_StretchPicRotateCmd` (`rb_backend.cpp`): `float cosine, sine;` + `stepX[2]`/`stepY[2]` arrays -> +28 B (1.3) / +38 B (1.0), 68 -> 10 lines.
- `9f1b09e2f` `R_DrawConsoleText` (`r_font.cpp`): **EXACT (0 diff lines)** via `&maxChars` + `*(const volatile int *)&style` stand-in + `xOfs = 0.0f` after `curColor[0..3]` -> +244 / +244 B.
- `73f411484` `R_LoadLightGridColors` + `R_LoadWorldInternal` (`r_bsp_load_obj.cpp`): alloc before `in = load->fileBase + lump->fileofs` + `*(const volatile int *)&lump->filelen` stand-in at `Com_Memcpy` -> +93 / +93 B (fn 8 lines, caller 16 lines).
- `d52d86c65` `R_BuildLightmapMergability` (`r_bsp_load_obj.cpp`): Kisak nested loop (`index`/`other` fn-scope) + `*(const volatile int *)&lmapCount` stand-in at `remaining = lmapCount - placed` (exact 205/205 insns, 624 B, only stack-slot offsets left) -> +196 / +196 B.
- `cbaa5146f` `R_LoadPortals` (`r_bsp_load_obj.cpp`): `planeIndex` local + drop `outPlane` + `*(volatile float *)&out->plane.coeffs[0]` stand-in (77 -> 8 lines) -> +200 / +200 B.
- `1fca79149` `R_LoadLightmaps` (`r_bsp_load_obj.cpp`): `for (i<3)` init loop + `bytesPerPixel[3]=1` first + direct `load->header->lumps[1]` + `group->wideCount/highCount` + `*(const volatile int *)&groupInfo[0].highCount` on `images[2]` + `if (tileCount > 0)` hoisted `*(const volatile int *)&group->wideCount` stand-in -> +122 / +122 B (183 lines).
- `769aa5d1d` `.rdata` float pool (`rb_light.cpp`, `rb_shade.cpp`): `RB_AverageLightColors` dead stand-in `XSurfaceTransfer` -> `XSurfaceGetBoneOffset` (puts `0.125f` in Pass 2 and fixes `0.25f` at `0x1019be50`) + `RB_GetObjectiveColorDx7` `(float)sin(...)` -> `sinf(...)` (moves `RB_GetObjectiveColorDx7` from Pass 3 to Pass 2 in `rb_shade` TU 57 before `rb_light` TU 55, putting `2*pi` at `0x1019be30` and `0.125f` at `0x1019be34`) -> +57 / +57 B (`.rdata` 25 B -> 4 B).

New stand-ins added in this branch (all tagged `// stand-in:` in source):
1. `r_font.cpp` `R_DrawConsoleText`: `*(const volatile int *)&style`
2. `r_bsp_load_obj.cpp` `R_LoadLightGridColors`: `*(const volatile int *)&lump->filelen`
3. `r_bsp_load_obj.cpp` `R_BuildLightmapMergability`: `*(const volatile int *)&lmapCount`
4. `r_bsp_load_obj.cpp` `R_LoadPortals`: `*(volatile float *)&out->plane.coeffs[0]`
5. `r_bsp_load_obj.cpp` `R_LoadLightmaps`: `*(const volatile int *)&groupInfo[0].highCount` and `*(const volatile int *)&group->wideCount`
6. `rb_light.cpp` `RB_AverageLightColors`: updated existing `if (0)` stand-in callee `XSurfaceTransfer` -> `XSurfaceGetBoneOffset`.

Dead/reverted (all logged in `docs/TRIED.md`): FresnelTerm 12 lab, RB_GaussianFilterImage/ApplyGlowFilter 10 real, R_SetPicmip 12 lab, R_PointLightRanksBefore 8 real, R_DrawShadowCookies 27 real (bool_pre_cc_recv drops 164 -> 56 lines, body exact, only zero-reg ebx + 0x3f000000 shrink to 832 B), R_LoadLightmaps 36 other real variants, R_SkinXSurfaceBlendedSse 16 lab (best 206), R_SkinSceneDObj 9 real (memcpy before surfCount + obj + surfaceCount matches entire tail 170-240, but loop weight on obj shifts spill slots 0x8..0x24), R_LoadNodesAndLeafs 9 real (if/else emits lea*3 in both branches, but hoists s_world.nodes above test), R_ImageList_f 15 real (10.0f/1/1024 swap unchanged), R_SkinCachedVertices 6 real (xzy_order 72 lines), Image_LoadWavelet 10 real (wh_before_vb +6 B), XSurfaceFreeBuffers/VertexBuffer (exact +28 B but regresses inlined XModelUnoptimize -57 B), Material_ParseRuleSetCondition, RB_DrawTextQuad, R_InitFrameBackendData, RB_DrawLines3D, R_CellSurfaces, R_FrustumClipPlanes.

Top remaining 1.3 targets (`5,899 B` total; top 11 = `4,286 B`):
1. `R_MarkFragments` (733 B) - `0.25f` pool address is now fixed; remaining: dists[4..5], slot pair 0x10/0x3c, clip copy schedule.
2. `R_LoadLightmaps` (727 B) - prologue + bottom half match; shifted +5 B at `images[1..3]` (`mov eax,[esp+0xb8]` 7 B) + `load` in `ebx` vs `ebp`.
3. `R_DrawShadowCookies` (650 B) - `bool_pre_cc_recv` matches body (56 lines) but promotes `0` to `ebx` and shrinks 848 -> 832 B; retail shrink-wraps `push ebp/esi/edi` past `R_BeginDrawGroupSection` and `push ebx` into the loop. Need to stop `0` promotion.
4. `R_SkinXSurfaceBlendedSse` (487 B) + `Dx7Sse` (272 B) + `Skinned` (154 B) = 913 B.
5. `Image_LoadWavelet` (441 B) - `wh_before_vb` (+6 B); need `edi = 0` kept live past `dimensions[0..1]`.
6. `R_SkinSceneDObj` (374 B) - `memcpy` before `surfCount` + `obj` + `surfaceCount` matches the whole tail (lines 170-240); need `obj` at `[esp+0x1c]` without bumping `state`/`surfaces`/`surfaceCount` slots.
7. `XSurfaceGetVerts` (198 B), `R_PointLightRanksBefore` (154 B), `R_SetPicmip` (153 B, single 1-byte `mov [picmip], edi` vs `eax` diff!), `R_SkinCachedVertices` (121 B), `RB_UpdateViewportConstants` (112 B).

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

