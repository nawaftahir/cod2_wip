# gfx 1.0 next session (written 2026-11-23)

Tree: gfx/one at .worktrees/gfx-one (not pushed). Gate build so=1,366,398, release build 1,366,442 / 1,851,392 (73.81%), .text exact 0x10a090, no loss.

Tools: ~/gfx_tools/scripts/combo.sh <label> (build), wbuild.sh <worktree> <label>, gfx_fdiff.py, rwalk.py (.rdata steps),
dwalk.py (.data, pointers wildcard), strdiff.py (.rdata string sets), release.sh (retail name/PDB/time/GUID link),
~/cod2/lab/tn/macshape.py (Mac demo STABS shape; sheet ~/gfx_tools/measure/macshape.txt).

Paid today: helper-call structure and data placement (GUID include order, dead retail literals, R_DX_CALL stringized text).
Did not pay: agent rounds 2-3 (0 B), Mac-shape local order (0 B). Residue = LTCG register/convention ties.

Open, highest value first:
1. Parked balanced set ~/gfx_tools/measure/init_set.patch + font_set.patch (R_Init -> RB_RegisterBackendAssets, R_InitSystems -> R_InitLightDefs):
   .text exact, fixes 2 .rdata steps, blocked by R_DrawConsoleText (477 vs 483, register tie: ours caches style/font, retail font/string).
2. .rdata steps: 10192528 portal colour (static, needs +16 partner), 101938c4 48 B basis table (no name source), 1019913c "Viewport is NULL"
   (dead literal, null test must vanish), 1019b8bc MatchToken string owned by q_parse (inlinable Com_MatchToken not yet tried), float pool.
3. .bss: 96 B before d3dxtok_vs (alignment or missing object).
4. Rich header: 121 vs 110 /GL objects (r_xsurface_optimize.cpp + ~10 non-gfx), some lib objects from compiler builds 2067/2179.
Read docs/KNOWLEDGE.md tail and docs/TRIED.md before any probe.

## 2026-11-24 additions
- Same-offset map tool: ~/gfx_tools/scripts/absdrift.py [map] (absolute drift runs of matched fns), nslots.py MAP LO HI (retail vs our slot by name).
- Biggest single lever: jpeg block 10040f30..100579f0 (92 KB) sits at +16 in base; the 40 KB after 10058220 at 0. RB_TessCylinder (ours 16 long) is the fix before it; then com_math needs retail's floorf copy at 10058200 (+32) to keep the tail at 0.
- Parked retail-size fixes (each moves .text, land in a balanced set): textinspace_set.patch (RB_DrawTextInSpace 442, +0x10), visitportals_set.patch (R_VisitPortals 922 + static portal colour = .rdata 10192528, -0x10), init_set.patch (0). vp+tis+init = .text exact but so 1,337,242 (< base): r_dpvs/r_font spans between them shift.
- gfx/skin branch (agent): indexed out + do/while blend loops, R_SkinXSurfaceBlendedDx7 = retail 330, .text +0x30; see its TRIED.

## 2026-11-24 gfx/dpvs (best line, not landed)
- 7bd9f271: dpvs set (PopMin, VisitPortals+static colour, PortalQueuePush, SetupOccludersForCell) + TextInSpace + init_set: .text exact 0x10a090, so 1,365,247 (base 1,366,398). Remaining -16 from 10009700 = R_AddCullGroup, blocked by R_AddDrawSurf convention (ours material->ebx, retail eax->edi).
- b388d6fa + a8b32e61: TessCylinder 1005 (jpeg block 10040f30..100579f0 at drift 0) and Dot2Product copy moved to r_water_load (com_convexhull at 0). .text 0x10a070, tail from 10058220 at -32. so collapses while .text is not exact.
- Tail fix route: floor(float) copy to com_math 100581e0 (rule: first TU in link order using floor(float); rb_backend floorf + rb_shade off floor(float)) costs RB_GetObjectiveColorDx7 (schedule flip, every spelling tried) + RB_RenderDrawSurfList +32 (retail inlines RB_PushMatrixStack and the in-loop near-clip restore). Patch: ~/gfx_tools/measure/tail_floorf_rdsl.patch.
- Open blockers, highest value: (1) ObjectiveColorDx7 under the floor move, (2) RenderDrawSurfList inlining, (3) R_AddDrawSurf convention, (4) R_DrawConsoleText regs.

## 2026-11-25 parallel session (gfx/one f76cc197, so 1,613,320, game 1700/2123, .text/.reloc exact)
- Main lever: game code 0x10002000-0x10027000 (~150 KB) is off-offset behind small size steps. Map deltas with bind.json
  (t) vs gfx.map VA; first step R_LoadLightmaps 0x606 vs retail 0x613 (three separate (high0<<20)*wide0 products, param in ebp).
- Root binders: RB_SetupPassDx7 (48 B short; `default: goto` gives the 0..5 table) gates ~20 byte-identical fns;
  RB_GetCodeImage enters `code` in ebx in retail (caller-decided). R_SetPicmip 1 B (store from eax).
- Parked sets: ~/gfx_tools/measure/b5_portal_shadow_set.patch (.text -0x20; needs LoadLightmaps +16, CreateShadowCookie +16
  whose extra 4 B frame slot is dead), stage_bool_pixelargs.patch (needs LoadPassOptionsDx7 0x61), outdoor_m0_set.patch
  (orphans unnamed).
- FloatAsInt: retail has only the com_math.h inline (100017f0); our rb_fog extern copy is +16. Pointer-param change is OK
  under the asm-hash rule if asm lines are unchanged; lands with RB_DrawLines3D +16.
- Keep <= 4 parallel builds on this machine.

## 2026-11-25 late session end (gfx/one de3b9e02)
- Release same-offset 1,700,176 / 1,851,392 (dev 1,697,242, a464d24f: + DrawConsoleText/SkinXModel with RDSL reverted), .text 0x10a090, .reloc 0x135dc, loss empty. Session start was 1,643,541.
- Method that paid: ~/gfx_tools/scripts/szgain.py (predict gain of a balanced size-fix set from page shifts; delete /tmp/szgain.pkl after gfx/one changes) + szopt.py, then szset.sh <label> <patches> (W=<worktree> for parallel; per-label release script).
- Parked in ~/gfx_tools/measure/sz (POOL.txt): R_DrawConsoleText +16, R_BuildShadowCookieList -16 (pair measured -2,797, rejected), XModelReadSurface +16 (needs a -16 after it), R_SkinXModel -16 (adds one reloc: needs a -1 reloc partner), two -48 material helpers (wait on IncludeClass +32), RegisterBuiltinImages +16.
- Blocked: FFT convention (r_water two steps), R_ConvertSurfaceBones (regalloc), R_GenerateSceneCommands (0x17f, needs 0x181), RB_SaveLightVisHistory, stubs 10020b00/10020b40 (no confirmed name).
- 7 big fns are byte-identical but unbound: waiting on RB_InsertGridVisLog (3 SIB bytes) and Material_Register.
- Material_Register best form = gfx/m6 aeade82a (only esi push at entry differs; hashed-node tie class). RB_ShowLightVisCachePoints 2-insn reload swap, ~22 variants in gfx/m2b TRIED. s12 (BuildShadowCookieList+XModelReadSurface) loses one reloc: rejected.

## 11-25 late checkpoint (gfx/one = s21)
- release so 1,772,598 / 1,851,392; .text exact; relocs 38357 vs 38356 (+1 = Material_ParseCodeConstantSource_r 8 vs 7).
- Stable probe base: ~/gfx_tools/base/s21 (BRIEF.md points there).
- Open leads (patches in ~/gfx_tools/measure/sz, see POOL.txt):
  - wip_mtok_Com_MatchToken_inline: .rdata +22.9 KB proven, blocked by LoadPassVertexDecl 576 vs 592.
  - lead_10019a80_pccs_voldot_7reloc: 7 relocs but slot 0x240 vs 0x220.
  - lead_bss_101d1af0_GetRefAPI_re_local: correct re placement, pays only after pre-r_init .bss drift is fixed (/tmp/dl_deltas.txt).
  - lead_1002adb0 SkinCachedVertices (no so change), lead_10032890 DrawTextQuad, lead_1002ec00 StretchPicRotate (frame).

## 2026-11-26 late session end (3b233ba8)
- Release so 1,822,177 / 1,851,392 = 98.422%, .text 0x10a090, loss empty. 162 fns differ.
- fd.py default DLL is STALE (11-25). Always pass workspace/build/codex_boundsoutside_1016_02/release/gfx_d3d_mp_x86_s.dll as arg 3.
- Fresh wrong list: wrong2.py <release dll> <release map> <retail dll> (was /tmp/w3.txt).
- Paying levers: running sums in retail term order; store order that frees the zero register (zero stores first); copy an address-taken param to a local; (float)sqrt vs sqrtf.
- Parked: Material_ParseCodeConstantSource_r stack convention (dead address use) matches ParseConstantSource but _r grows past its 0x220 slot.

## 2026-11-27 session end
- Release so 1,823,197 / 1,851,392 = 98.477%, .text 0x10a090, loss empty.
- Paid: self-address stand-in in tail-recursive helpers (KNOWLEDGE 11-27), MatrixMultiply43 retail term order, LoadPassDx7 Bool cast.
- All 160 differing fns have retail's instruction count: residue is register/schedule only.
- Float pool: 78 dwords off (0x1019bd54..), ~430 code refs ride on it. Check with ~/gfx_tools/s27/poolcmp.py <dll>.
- Left in the pool: 0.125 (RB_AverageLightColors first user), 127.5 (R_WaterNormalMap needs an earlier F slot), 10/0.000977 pair, -0.125/0/2/0.0167 tail.
- ParseCodeConstantSource_r: 542 B, routing/text ebx/edi swap only.
