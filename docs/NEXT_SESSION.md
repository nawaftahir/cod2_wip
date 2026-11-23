# Renderer next session (2026-11-20)

## State: gfx/w-rdata22 = 1,282,621 / 1,851,392 same-offset, game C/C++ 129,155 B (clean gate). .text 0x10a090.
Session: +3 same-offset, +223 game (R_PrepareStaticModelLightingCache bound: write the size math on the smodelLoadGlob
fields). ~20 builds, 10 functions probed; most unmatched game fns are already in TRIED.

## Tools (~/gfx_tools/scripts)
- unmatched.py [tree]: every unmatched game fn, retail addr/size vs our size (nearest-anchor pairing), opencod2 draft file, Mac file (1.3 STABS / Steam MP). 191 of 408 Mac-named; the other 217 names are ours.
- rawdiff.py NAME VA: cmp.py-style masked byte diff (fdiff.py also masks internal branch targets and hides real diffs).
- Root finder (inline in the session): a fn without cmp hits blocks every caller whose bind why = "call X"; rank roots by
  bytes unblocked. Top roots: RB_GetLightingAtPoint 3.2 KB, RB_Set2D 3.1 KB, Image_TrackFullscreenTexture 2.8 KB,
  Material_Register 1.7 KB, Material_ParseRuleSetCondition 1.4 KB, RB_UpdateViewportConstants 1.3 KB (all already in TRIED).
- cod2-unbound docs/fidelity/modules/functions.json: Mac-checked behaviour notes for 188 of our 409 unmatched fns
  (/tmp/refnotes.txt join). The checked ones were already in our source.

## Front-to-back .text drift steps (matched anchors, 2026-11-20; each step = the fns between two bound anchors)
- 10001a20..100025d0 -16: R_BuildLightmapMergability 611/620, R_CombineLightmapsForDx7 364/372, R_LoadLightmaps 1537/1542
- 10004870..10004dc0 +64: R_LoadWorldInternal 1261/1297
- 100051e0..100052c0 -32: no unbound fn between (matched-fn padding / function set: check r_caps head)
- 100063e0..100079d0 +16: r_dpvs winding/portal block (FrustumClipPlanes 446/386, ProjectPortal 595/578, PortalClipPlanes 1439/1513)
- 100079d0..10007d60 -16 and 10007ef0..10008570 -16: back to 0 at R_LinkEntityToCell
Drift is 0 again from 10008570; zeroing 100025d0..10008570 = ~24 KB of .text same-offset once the steps cancel.
Tool: python3 ~/gfx_tools/scripts/unmatched.py, then the anchor-step snippet (bind.json + gfx.map).

## Oracle: tools/ra_gfx.sh (KNOWLEDGE 2026-11-20) logs c2 colour picks for every gfx function; use it on the RA residues before more blind probes.

## Leads
1. R_SkinXModel: branch gfx/w-skin22 (95a5aa3e) is 904/886 with the inline R_SkinSceneEnt; 18 B left (TRIED 11-20). Was (906 vs 886): retail self-aligns (and esp,-8, frame 0xeb4) and R_SkinSceneEnt is inlined at all 8
   call sites (r_dpvs x5, r_model x2, r_shadowcookie) with a NOREF body at 1001fd70. Ours: callers align, SkinSceneEnt is
   not inlined. Fixing it fixes R_DrawCellEntities (287/288) and the r_dpvs entity cullers. Shrinks .text: pair it.
2. R_VisitPortals + static portal colour: head and duplicated free/ret tail are retail shapes but the fn grows to 954 B
   (retail slot 0x3a0); find the extra 0x20 (TRIED 2026-11-20).
3. R_WaterNormalMap: 22 diff lines left, dz vs previousX stack slot swap.

# Renderer next session (updated 2026-11-15 night)

## State: gfx/w-rdata21 d34f1d33 = 1,282,616 / 1,851,392 = 69.28% whole-file same-offset (local clean
build, gate green; CI publishes on gfx/main). .text exactly 0x10a090. Session path 67.24 -> 68.65
(imageLightGridBasis local: retail has no copy, ours emitted it unreferenced = +0x28 over 49 KB)
-> 68.80 (shadowFrustumSidePlanes file-scope + w-dpvs17/w-mid16 pair) -> 69.14 (rb_state table
order, s_textureArgTable[7]) -> 69.28 (r_dvars enum arrays retail order + g_profile_mode_values).

## Method that paid (.rdata)
- python3 /tmp/gfx_shift.py <dll> (backup ~/gfx_tools/scripts): prints the ours->retail shift where
  it changes. Take the FIRST step, dump both sides (/tmp/gfx_dump.py, /tmp/gfx_str.py), name the
  object that is extra/missing/out of order. Pointer tables only match once strings align.
- Patterns: unreferenced static const data retail lacks (make it a local so it folds); file-scope
  statics are emitted in definition order per object; function-local statics go into the string
  pool; each function's/array's strings come out in reverse source order; .data arrays follow
  definition order. KisakCOD (CoD4) has names for some unreferenced data (g_profile_mode_values).
- identityMatrix44/colour "16 vs 8 alignment" was wrong: they only follow the upstream shift.

## .rdata next (in order)
1. 10192530..: uniform +0x10 = r_dpvs R_VisitPortals portal colour {0,1,1,0.25}: retail static at
   10192528. static const lands there but .text shrinks 0x20 (VisitPortals 0x38a vs retail 0x39a,
   retail keeps the hull pool head in edi + different tail). Needs a +0x20 retail-true .text growth.
   Fixing it also realigns the r_image strings already put in retail order.
2. 10193360: r_image R_RegisterBuiltinImages strings emitted before R_SetPicmip's (retail after).
3. Then gfx_shift.py again; LIBCMT order (owner decision), reals pool, .data, .reloc.

## RULE: keep .text exactly 0x10a090; the game half of .text is drifted throughout, so a growth
anywhere in game code pairs with a shrink anywhere in game code (d3dx/DxErr9 after it stay aligned).
Parked: w-ffloor14 -48. Used this session: w-dpvs17 +48, w-mid16 +48.

## Next (game code)
50% of game C/C++ bytes still unproven: work unmatched functions size-neutral, 3 probes max each.

## Previous (2026-11-15 late)

## State: gfx/main 8dd53a6a = 1,244,864 / 1,851,392 = 67.24% (w-rdata20: wavelet tables in
retail order Blue/RedGreen/Alpha +3,933; iEdgePairs local to R_AddDebugBox +541). Before: 67.00% (w-stack20: vec3_colorintensity in r_bsp
removes the early LTCG string group; uuid.lib linked before default libs). Was 66.83% whole-file same-offset (clean build, gate
green). .text exactly retail size (0x10a090). Game C/C++ reconstructed (CI meter before the
rdata17 landing): 128,305 / 253,580 B = 50.6%, 888 functions. Session path: 279,707 -> 400,234
-> 461,164 -> 960,175 -> 1,237,224.

## How the big steps came (do these first on any binary; memory feedback_measure_byte_distribution_first)
- .text total size exact -> d3dx9 + DxErr9 (600 KB) aligned.
- .rdata: retail r_texturemem.cpp includes <initguid.h> (48 d3d9/ddraw GUIDs in that obj);
  RB_DrawDebugPlumes float math (no double 4.0 COMDAT).

## .rdata next (in order): s_lightGridLookupMatrix (rb_shade) emitted early, retail 0x10190600
(function-local = -710, try other); identityMatrix44 + q_shared colours 16-aligned in ours, 8 in retail;
tables point at strings +0x48 late (fix that = ~49 KB). Header edits: delete the .obj, deps not tracked.
## .rdata older: +0x48 drift from the q_shared colour block (retail colors at 0x101913b8, other order);
LIBCMT internal order; reals pool order. Tool: /tmp/gfx_rd.py (backup ~/gfx_tools/scripts).
Byte-matching same-size fns stopped paying (round 2: 46 B for ~350k tok); structure first.

## .rdata leftovers (gfx/w-rdata18 analysis, no commit)
- LIBCMT object order (tidtable, output, crt0msg) ~0x1017c5a0: link order, no source fix found.
- Strings/statics emitted in a different order inside the same objects (r_dvars enum tables,
  sampler names, assert strings, q_parse tokens): LTCG emission order.
- jpeg-6b static Huffman table: retail right after r_bsp_load_obj ($sunhalfangle, ~0x101825b4),
  ours between rb_backend and jerror. Link/TU order question: OWNER DECISION (structure change).
- Missing strings (0x19d .rdata short): "$temp" (r_image 0x1000ccb0 helper, needs paired .text
  shrink), "NULL device", "Viewport is NULL" (not traced); PDB path differs (build path).

## RULE: keep .text exactly 0x10a090; pair growth with shrink inside the same object/region.
Parked parts: w-mid16 +48, w-dpvs17 +48, w-ffloor14 -48, w-midB (r_rendercmds net 0, 956,315),
w-frontA (950,887). R_AddCmdTouchAllImages EXISTS in retail at 100226c0 (end of r_rendercmds).

## Next
1. Game code: 50.6% of game C/C++ bytes still not proven identical: that is the real remaining
   reconstruction. Work unmatched functions in place, size-neutral.
2. Per-object drift zero, front to back, size-neutral pairs.
3. Owner decisions: jpeg/LIBCMT link order.


## State: gfx/main 3affad6a = 960,175 / 1,851,392 = 51.86% whole-file same-offset (clean local
build, gate green). .text is EXACTLY retail size (0x10a090): d3dx9 (435 KB) + DxErr9 (169 KB)
sit at retail offsets. Session path: 279,707 -> 400,234 (threshold) -> 461,164 -> 960,175.

## RULE NOW: keep .text exactly 0x10a090. Every growth must be paired with a shrink, and pairs
must be close together (shrink at A then grow at B shifts everything between A and B).
Ready parts (all real retail-matching, parked, pushed):
- grow: gfx/w-mid16 +48 (r_rendercmds wrappers + LightProperties), gfx/w-dpvs17 +48
  (R_VisitPortalsForCell retail size)
- shrink: gfx/w-ffloor14 -48 (r_outdoor I_ffloor; needs com_math.h/rb_light lock entries),
  gfx/w-bsp e7c61e05 -64 (r_bsp_load_obj), R_AddCmdTouchAllImages 80 B retail lacks (r_rendercmds,
  owner decision: delete?)
- tested: main+ffloor14+mid16 = 956,324 (< main): r_outdoor/r_rendercmds need per-function
  alignment, not a blind pair.
Next: per object front to back, make internal drift zero with in-object pairs (each object
balanced on its own keeps everything after it aligned). LIBCMT tail order still differs.


## Start here
- Helper scripts: copy ~/gfx_tools/* to /tmp (brief = gfx_brief.md; rebase its "Base:" line on gfx/main).
- gfx/main 916b187b: .text 0x10a010 (retail 0x10a090), crossed the 0x10a000 threshold, so .rdata,
  .data and .reloc start at retail raw offsets and the file is retail size. Clean local build:
  whole-file same-offset 400,234 / 1,851,392 = 21.62% (CI meter publishes on gfx/main).
- Session path: 279,707 -> 303,624 -> 305,817 -> 310,944 -> 311,937 -> 318,963 -> 400,234.

## What paid (method)
- Missing uncalled retail copies (NOREF keeps them): int3-slot pairing scripts /tmp/gfx_b8_rf.py,
  /tmp/gfx_b9_pair.py, /tmp/gfx_s12/*.py (copy them into ~/gfx_tools if still present).
- Biggest single find: 76 ri-forward functions after Com_Error in common.obj (+1280 B).
- CRT: let LIBCMT pull intrncvt/mbctype/matherr/days (no hand-extracted objects).
- Retail store order: reread tess.indexCount/vertexCount per index store (rb_backend, rb_tess).
- Keep new helpers as uncalled non-static copies; never reroute an already-matched caller
  (w-light7 lost two protected extents that way; fixed).
- Register-argument uncalled helpers are not producible from source (TRIED/KNOWLEDGE).

## Owner rules learned this session
- asm-hash locks in source_coverage.py: refresh without asking when the __asm blocks diff
  identical vs gfx/main (memory feedback_gfx_asm_hash_refresh). New/moved asm asks the owner.
- Owner approved (11-14) moving I_ffloor unchanged into a shared header for r_outdoor:
  branch gfx/w-ffloor14 82ac4034 DONE but PARKED: the r_outdoor helpers were 96 B vs retail 80 (too
  big); now retail size and form, so .text SHRINKS by 0x30 and would drop main below 0x10a000.
  Land only after other objects add >= 0x30 B. Needs lock entries for com_math.h + rb_light.cpp
  and a protected-extent check on RB_GetLightingAtPoint (stack slots moved).
- Never add a Co-Authored-By trailer (one agent did; amended out).
- Run at most 4 parallel builds; 10 agents overloaded the machine (load 15-19).

## Next
1. .text is 0x80 short of retail size: remaining gaps are 16 B codegen residues
   (RB_UpdateViewportConstants 352/368, RB_BuildSprite 480/488, r_model skinners x4 (register
   convention from use), R_DrawShadowCookies 720/848 (LTCG inline choice), r_outdoor rounding
   (w-ffloor14)). Now every object's internal drift matters: run drift_tu.py on main and make each
   object one constant drift, front to back.
2. Then .rdata (secrel-eq 239,187 of 0x914a1) and .data layout.
3. Parked, unlanded: none of value (w-mid10/w-cookie11/w-skin11 are TRIED-only).
4. Disputed/flagged for owner: uncalled helpers with "Name unconfirmed" names (many, PINNED);
   RB_Benchmark3D uses #pragma optimize("p", on); cubemap functions may be a non-/GL object.

## Previous handoff (2026-11-14 evening)

## Start here
- Helper scripts: copy ~/gfx_tools/* to /tmp (brief = gfx_brief.md, bar there is ac7f5c0a / 301,447).
- gfx/main fe4fa81f = w-stack4 (ac7f5c0a) + w-font5. Local same-offset 303,624; CI meter green.
- Threshold: .rdata reaches retail file 0x10c000 only when .text vsize > 0x10a000.

## Stack waiting: gfx/w-stack8 (local, not pushed)
gfx/main + w-backend5 0d6c3db9 + w-skyfilt5 bd64cec0 + w-matwav5 bf4ff455 + w-water5 5b0fcf38
+ w-state5 7bba254b + w-outdoor5 7bb7f340 + w-image5 13ee4f32 + w-guid cb2d8bf1.
.text 0x109040 (needs > 0x10a000: 0x1050 B more). Whole-file 293,459, section-relative 324,759.
w-specpos is superseded by w-skyfilt5 (same r_specularityimage move): do not stack it.
build.sh returns rc=1 on stacks containing w-backend5 although the link succeeds: find the failing
post-link step before pushing (source_coverage asm hash lock on rb_backend.cpp is the suspect).
Owner check: several branches add uncalled retail bodies with "Name unconfirmed" + PINNED names
(r_outdoor x3, r_image x2, r_init x2, r_font R_DrawConsoleIcon). Precedent: R_PointInLeaf.

## Leads, biggest first (details in TRIED.md 2026-11-14 blocks)
- rb_backend: ~1424 B still missing; disassemble the -17136..-14624 and -14608..-12752 steps.
- rb_tess (w-state5): AddQuadStampDx7 376/528, AddLine +84 (TessOverflow inlined; retail start in
  eax), BuildSprite fsincos helper, TessCylinder(+Dx7) too big, head inlines 1003ee60/70/80.
- r_outdoor: -448 net; 0.5-2^-30 rounding form without asm, tail stubs 10020b00/10/40.
- r_xsurface: drop the out-of-line XSurfaceTransformPosWeighted copy; Buf_Read copies order.
- rb_backend head 1002dda0..df37 helpers before RB_TessOverflow.
- rb_imagefilter: GaussianFilterChain 538/543, ~100 B elsewhere.
- r_image 1000ccb0 (64 B, "$temp" image alloc), r_material two ret bodies, r_dpvs, r_staticmodel.

## Previous handoff (2026-11-11)

## Start here
- Helper scripts were in /tmp and get wiped on WSL restart. Copies: ~/gfx_tools (gfx_land.sh,
  gfx_build.sh, gfx_stack.sh, gfx_push.sh, gfx_so.py, gfx_brief.md). Copy them to /tmp first.
- gfx/main 4cc07a48 (= w-best + test fix + w-imgobj2). CI meter was 279,684 at 4b7b29b1;
  4cc07a48 measured 279,707 locally.
- The threshold: whole-file same-offset stays flat or drops until .text reaches retail size, so
  .rdata starts at retail file 0x10c000 (ours 0x109000). Single-region branches score lower alone.
  Judge by .text bytes restored. Target objects by drift_tu.py "net size delta" (missing bytes).

## Stack waiting: gfx/w-stack3 566f1bd6 (pushed)
gfx/main + w-scene3 4c4ec1bf + w-mat3 35fe6ba6 + w-shot3 a19a3ca3 + w-model4 c793e82f.
.text 0x107f70 vs retail 0x10a090: 0x2120 B short (threshold ~0x2090). Whole-file 276,202 alone.
Do not land until .text crosses; then also stack w-guid + w-specpos (parked, pushed).
Each branch's report and next steps are in docs/TRIED.md (2026-11-12 sections).

## Largest missing bytes (net size delta on w-stack2)
r_utils -2080, rb_logfile -1344, r_material -1008 (w-mat3 restores 304), com_convexhull -816,
r_outdoor -688, rb_state -496, r_marks -384, r_font -336, r_sky -304, rb_imagefilter -304.
Agents were running on r_utils, rb_logfile, com_convexhull, r_marks, r_material_load_obj at the
end of the session: check branches gfx/w-utils, w-logfile, w-hull, w-marks3, w-matload.

## Per-object leftovers
- r_scene: RenderSceneDepth -32 (inlining of R_BeginDrawGroupLoop, lives in r_splitscreen),
  AddClear 96/97 and its Fullbright copy, R_AddDrawSurf deferred.
- r_material: two 1 B ret bodies (likely LittleShort/LittleLong, no evidence where used); tail
  ~192 B larger than retail (R_ApplyPicmip_f belongs at 10005290 in another object; sort templates).
- r_screenshot: R_DownsamplePixelData ~350 vs 363 (try the two-variable residual loop);
  CubemapLighting 336/384 and ForDir 784/816 (retail keeps faceIndex as int index, stack args).
- r_model: 1001d800 (4 B) and 1001e640 (31 B) bodies with no name; Blended/Rigid skinners 16 B
  short each (loop alignment); R_SkinSceneDObj +80.
- r_image_load_obj: 1000f160 32 B uncalled byte setter, no name.

## Previous handoff


## Measured state (CI meter, gfx/main b0b6bfd3)
- same-offset 273,475 / 1,851,392 = 14.77% (was 253,888 at the start of 2026-11-11)
- .text matched 81.80%, game C/C++ 48.65%, matched functions 2726
- LTCG TUs 117 of retail 121. SHA identical: no.

## Method that pays now: offset first, one object at a time
1. `retail_order.py <build> <cpp> --across --write` puts definitions in retail address order
   (bind.json + pinned addresses from layout/file_layout.tsv). Data keeps its relative order.
2. `drift_tu.py <build>` per object: drift must become ONE constant value per object.
3. For each drift step, disassemble the retail gap (pefile + capstone; never name a script dis.py)
   and restore what is missing: header inline copies, out-of-line helpers retail keeps, functions
   retail calls out of line. Retail links NOREF, so every extern function has a body in retail;
   refexport stores in R_GetAPI pin API function addresses; `ri` slot = (addr - 0x101d49c8) / 4.
4. Same-offset only rises when everything before an object is aligned. Land region stacks when the
   whole stack beats gfx/main; judge single steps by internal drift.
5. Private helpers with no reference name: "Name unconfirmed" + PINNED address/size (established,
   64+ in tree), only when the body reproduces retail and real callers use it.

## Objects at constant internal drift
r_bsp, r_bsp_load_obj (except below), r_buffers, r_caps, r_cmds, r_debug, r_dvars,
r_image_load_common, r_image_wavelet, r_jpeg, r_specularityimage, r_init*, r_marks*, r_material*
(* on branch gfx/w-imgload2, not landed).

## Branches waiting (each gate green; none beats 273,475 alone yet)
- gfx/w-dpvshead 70ba96a3 (257,275): r_dpvs through R_AddAabbTreeSurfaces_r restructured. Open:
  R_FrustumClipPlanes 400/448 B (unread axisPlanes stores already added), R_ProjectPortal 0x10
  short, R_PortalClipPlanes missing its far-plane struct copy, R_SetupOccludersForCell 0x10 short,
  R_AddAabbTreeSurfaces_r 0x40 short. That branch's docs/NEXT_SESSION.md has the drift table.
- gfx/w-imgload2 3aae0dee (272,899; 273,009 at 462eb057): r_init (R_ResetGamma slot 10011f00,
  name unconfirmed), r_marks (R_BoxSurfaces), r_material constant drift (-0x370, ~20 helper slots),
  Image_UpdatePicmip, retail_order fix for __declspec(noinline), r_material_load_obj reordered.
  Next: r_material_load_obj wrong-size functions (ParseRuleSetCondition 198 vs 111 insns,
  ParseRuleSet, ParseShaderArguments, LoadPass*Dx7, LoadTechniqueDx9, ...; table in TRIED.md),
  ~15 ret stubs (10018320/30/40, 100193f0, 1001a790/7a0, 1001ab40/50) and 32 B at 10019780.
- gfx/w-cmds: r_outdoor, r_rendercmds, r_rendertarget, r_scene in progress.
- Older parked: gfx/w-bsp e7c61e05 (R_LoadLightmaps 16 B short is register allocation),
  gfx/w-backend 67723f4d.

## Deferred, no name evidence
r_flares/r_fog 1000bae0 (BGRA pack) and 1000bb00 (archiveProc thunk) = the 48 B r_fog drift;
r_image 1000c8e0 (hash & 0x7ff), 1000ccb0, 1000ccf0.

## Gotchas
- Never run a /tmp script you did not write; other sessions use /tmp too (gate.sh is client 1.3's).
- `gh run view -q .conclusion` exits 0 on failure; check the text (use /tmp/gfx_land.sh pattern).
- CI behavioral tests that slice source by comments break on reorders; parse by function instead.
- Pushing a NEW branch name from a subagent can be refused by the permission check.
- build.sh can print PASS lines after a compile error and leave a stale DLL: check build.log.
- In wsl.exe bash -lc '...', $vars and quotes get mangled; put logic in a script file.
- Some sources are CRLF; match line endings in scripted edits.

## 2026-11-12 morning: land the stack first
- BEST: commit 1f0a31a3 on local branch gfx/w-sky (worktree .worktrees/gfx-wmodel) = gfx/w-logfog +
  rb_sky (RB_SunSpriteScreenFraction moved in from rb_sunsprite.cpp, which is deleted from tus.txt) +
  RB_TessSunBillboard per-component copy + two rb_imagefilter retail copies. Gate green, same-offset
  279,684. Do NOT take the branch tip (daaa4b05 RB_TouchImage drops it to 277,923). To land: create a
  branch at 1f0a31a3, push it, then `wsl.exe bash -l /tmp/gfx_land.sh <branch> 1f0a31a3`.
- Previous best: local branch gfx/w-logfog (58b9db0e, worktree .worktrees/gfx-wstate) = gfx/w-combo6 +
  rb_state c6622abb + rb_logfile/rb_fog/rb_shade/rb_state work. Gate green, same-offset 277,946.
  To land: `git push origin gfx/w-logfog` from .worktrees/gfx-wstate, then
  `wsl.exe bash -l /tmp/gfx_land.sh gfx/w-logfog 58b9db0e`. Its rb_state copies use Mac names but
  plain calling conventions (retail esi/ecx), so they size-match without byte-matching.
- Previous best stack: local branch gfx/w-combo6 (a61d9dc0, worktree .worktrees/gfx-recon):
  gfx/main + gfx/w-front2 4becf89a (r_fog/r_font/r_image helpers) + gfx/w-cmds 121e4559 (r_scene
  copies) + rb_light b45d08a0. Gate green, same-offset 277,281 vs gfx/main 275,244 (local byte
  compare). Not pushed: subagent pushes were refused by the permission check, so the coordinator did
  not push their work either. To land: `git push origin gfx/w-combo6` from .worktrees/gfx-recon, then
  `wsl.exe bash -l /tmp/gfx_land.sh gfx/w-combo6 a61d9dc0`.
- Tried on top of that stack, all lower: + r_staticmodel (275,833), + r_screenshot (276,949),
  + r_xsurface (276,783), + rb_state c6622abb (277,270).
- Local-only branches (gate green): gfx/w-front2 275,431; gfx/w-cmds 275,000; gfx/w-rblight
  b45d08a0 275,037; gfx/w-state c6622abb 275,255; gfx/w-smodel 274,104; gfx/w-xsurf2 274,649;
  gfx/w-shot2 274,250; gfx/w-cookie 60f6cfb3 (R_AddShadowReceivers 309/303; origin/gfx/w-cookie has
  other history, use a new name); gfx/w-model2 e5d2ecfa (pragma g off: NOT for landing, functions
  grow further from retail).
- Biggest structural lever: .text is ~9.8 KB short of retail (vsize 0x1079xx vs 0x10a090), so with
  0x1000 file alignment .rdata starts at file 0x109000 instead of 0x10c000; .rdata is also 8 KB too
  large (0x94000 vs 0x92000). Section-relative equality across all sections is ~306,375 B vs ~273,700
  whole-file now: about +32 KB available from section placement alone.
- Deferred this round: R_AddDrawSurf register convention (3 probes, no source form);
  R_FrustumClipPlanes 400/448; R_WaterFFT (callee FFT in universal/fft.cpp takes data on the stack in
  retail); r_xsurface_optimize merge needs gfx.h / r_local.h types unified first.
- .rdata lever found: dxguid.lib (one object in sum2004) adds 520 GUIDs, 8,320 B; retail has 4.
  gfx/w-guid cb2d8bf1 (local) defines only IID_IDirectDraw7: .rdata raw size equals retail, .rdata
  section-relative +10.7 KB, but whole-file drops to 260,953 until .text grows ~0x26f0 B. Stack it
  with the .text work; see TRIED.md.
- .text shortfall by drift step on the best stack (drift_tu.py): r_image_load_obj -464, r_material
  -384, r_material_load_obj ~-340, r_model ~-1100 (largest), r_scene/r_screenshot ~-300 each.
  r_specularityimage reports -101136: placed far from retail, check its link position first.
- gfx/w-specpos cb9338d9 (local, off the best stack): r_specularityimage moved to its retail link
  slot after r_sky_load_obj; 279,531 alone. Stack it with gfx/w-guid once upstream drift is fixed.

## 2026-11-20 late (gfx/w-rdata22)
- Matched this session: R_GetSurfaceSortGroup, R_SetupDpvsForPoint, R_CreateWaterSetup (R_CreateWaterMap ushort params),
  R_IsPortalCulled, R_AddPointLightSurfaces (game 129,155 -> 130,050).
- Parked size pairs: gfx/w-skin22 (+0x30, R_SkinXModel 18 B over), gfx/w-popmin (R_PortalQueuePopMin matched, -0x20).
  skin22 + popmin = +0x10; one more -0x10 shrink (or R_SkinXModel to 886) lands both.
- Ranking tool: fdiff each unmatched fn with "?NAME@" (exact symbol) and drop int3 lines; ~60 are shape-identical
  and wait only on callee binding (roots: RB_Set2D, RB_GetLightingAtPoint, Image_TrackFullscreenTexture, Material_Register).
- Paying levers today: retail compare form (!(a > b), < with arms swapped), separate early returns, Q3 vector helpers
  (VectorNegate/Add/Subtract), hoisted loop invariants, global counters read directly (no local copy).

## 2026-11-21 handoff (read this first)
- Gate last clean: same-offset 1,282,746 / 1,851,392; game C/C++ 130,050 / 253,580. HEAD gfx/w-rdata22, nothing pushed.
- Gemini Neon trial runs in .worktrees/gfx-neon (branch gfx/neon): rb_tess then r_bsp_load_obj. Review + gate its commits before merging; don't work those two files meanwhile.
- Queue of every unmatched game fn: docs/NEON_QUEUE.txt. Drift map: python3 on bind.json + gfx.map (steps script logic in this file's history; recreate: per bound symbol, our addr - retail addr, print where it changes).
- Lesson 11-20: one-off register/operand probes paid 0 B over ~15 builds. Remaining 272 fns (~100 KB) are named; the gap is big bodies. Work sizes/missing code front to back; use the recon-drafter (Sonnet) agent for mechanical drafts from opencod2 bodies.
- Open: R_AddDrawSurf lead (TRIED 11-20), parked gfx/w-skin22 + gfx/w-popmin (need R_FrustumClipPlanes +60, R_AddCullGroup +28, R_ProjectPortal +17), .rdata item 1 (R_VisitPortals -0x20), LIBCMT reorder = owner decision.

## 2026-11-21 Gemini Neon merged (42f9a0bd)
- Clean gate on gfx/neon: same-offset 1,297,761 (+15,015), game C/C++ 132,903 / 253,580 = 52.41% (+2,853). 4 commits: rb_tess 15 fns, r_scene/r_rendercmds 6, rb_debug all 9 + R_InitWorldDynamicData.
- Gemini paid far better than solo near-miss probing; next Neon round: continue docs/NEON_QUEUE.txt (regenerate it first) on files it has not touched.

## 2026-11-21 evening (gfx/w-rdata22, solo after Gemini)
- Clean gate: same-offset 1,301,995 / 1,851,392 (+14,234 vs 1,297,761), game C/C++ 132,903 unchanged. Commits 39ec45dd, feeb6d79.
- Paid: rb_backend.cpp definitions reordered to retail order (tool /tmp/rbo/reorder2.py idea: hoist declarations, keep the optimize pragmas on their functions, prototypes before RB_RenderCommandTable). Order inversions across all objs now 0 except com_math/r_image_load_obj/r_marks (1 each).
- Build note: run builds with DXSDK=/home/nawaf/cod2/test/dev/sdk/sum2004 inline; workspace/work/tools/build.sh exits 2 silently when the docker make fails (read build/codex_boundsoutside_1016_02/build.log).
- Parked, all match in place but unbalance .text (must stay 0x10a090):
  gfx/w-alloctemp: Image_AllocTemp 1000ccb0/53 (+0x40).
  gfx/w-pairs: + R_EndRegistration with the touch-all command inline (drops R_AddCmdTouchAllImages, -0x50) + RB_IsDecalHidden 1002f3f0 / static RB_HasTechnique 1002f410 (+0x40, both 100%).
  Without AllocTemp .text is exact but same-offset 1,292,296: big regions (jpeg/rb_tess tail 82 KB, LIBCMT) sit at drift 0 only because errors cancel. Next: pair each fix with a nearby opposite fix in the same stretch, measure with whole-file same-offset, not .text size alone.
- Known excess still in ours: Com_ParseInternal/Com_UngetTokenInternal copies at the r_material_load_obj head (+176) and in q_parse; uncalled RB_WritePointVertex (144 B, no retail copy found).
- Later 11-21: pair landed (e3c119f9): Image_AllocTemp + RB_IsDecalHidden/RB_HasTechnique, uncalled RB_WritePointVertex removed. Clean gate same-offset 1,320,758, game 133,005, .text 0x10a090.
- Still parked: R_EndRegistration inline (gfx/w-pairs r_init/r_rendercmds, -0x50); alone it gives 812,625. Its +0x50 partner should be real missing code after r_rendercmds: R_DrawShadowCookies is 720 vs 839 (retail inlines the R_EndDrawGroupLoop/Section command emits: id 0xe value 3 and id 1 value 0, and passes the lookup matrix without the 64 B stack copy).
- Tool: /tmp/rbo/combo.sh <label> builds and prints whole-file same-offset + .text size (recreate if /tmp is gone: build.sh, then byte-compare against the anchor).

## 2026-11-21 late: approach to 100% + Mac/compiler research check
- State: same-offset 1,320,758 / 1,851,392 (gate clean, .text 0x10a090). 391 unmatched game fns (125 KB);
  15 "wrong-size" rows are jump-table artifacts (0 masked diffs, wait on callees; see TRIED).
- Agent round (r_dpvs, r_material_load_obj, r_model/r_bsp_load_obj, 45 min each, ~257K tok) = 0 B. No more blind rounds.
- Mac Steam MP (`refrences/Call of Duty 2.app/.../Call of Duty 2 Multiplayer`) compiles Source/PC/gfx_d3d with STABS:
  per-file function lists. ~/gfx_tools/scripts/macset.py = Mac set vs our map per TU. Result: every gfx TU's Mac
  names exist in ours except ~45, and the ones checked are renames (R_Cmd_Screenshot = our R_ScreenShot_f), not
  missing code. Mac pays NAMES (194 "unconfirmed" markers), not bytes. Mac 1.3 is not 1.0: confirm by body.
- tucount.py (retail slots vs ours per TU) is noisy: functions_gfx10.json misses starts; don't trust negatives.
- Compiler research (client-1.0/docs/archive/w200 *_notes.txt, oracle/REGALLOC.md, SCHED.md) applies as-is:
  same c2.dll. tools/ra_gfx.sh works (workspace/build/ra/base.txt, split_all.py + cpick.py from
  client-1.0/tools/oracle). Register-param entry regs come from the callee's own RA (conv_notes), so
  R_AddDrawSurf's material eax/ecx swap is a body RA question: next = compare cpick order vs retail per mechanism.
- Plan: (1) classify unmatched fns by c2 mechanism (RA tie, sched, inline budget, loop rotation) using the oracle,
  one rule per class; (2) cross-TU conv cases (R_AddDrawSurf, R_ProcessFrontendCmdInternal); (3) paired size fixes
  (gfx/w-pairs R_EndRegistration -0x50, gfx/a1 CreateOccluderEdgePlane, RB_DrawText +0x40); (4) fix unmatched.py
  jump-table sizing; (5) labelled if(0) compile-slot stand-ins where only LTCG budget differs.

## 2026-11-21 night: size pair landed, parse copies found
- Landed 9bd68a35 (make check clean): same-offset 1,320,758 -> 1,330,291, .text 0x10a090.
  Pair = R_DrawShadowCookies +0x80 (for + early continue lets LTCG inline the post-loop SetRenderTarget
  and group-section emits, 840 vs retail 839), R_SkinCachedVertices/Dx7 -0x30 each (MatrixTransformVector43,
  exact retail sizes), R_FinishStaticModelLightingCache -0x10 (memset glob), R_EndRegistration inline -0x50
  (from gfx/w-pairs), RB_DrawText +0x40 (uncalled wrapper after RB_DrawTextWithCursor). rb_backend hash refreshed
  (no asm line touched).
- unmatched.py (~/gfx_tools/scripts): rows whose cmp 'hits' contain the retail address are marked *J and sized as
  retail (137 rows: code identical, wait on binding only).
- Parked gfx/w-parse: Com_Parse/Com_UngetToken as plain single functions (retail binds them == the Internal
  bodies). Removes every private copy (material head +176 drift gone) but .text -0x160 and loses
  Material_LoadPassVertexDecl (587 -> 586). Land it together with +0x160 of real missing code.
- R_AddDrawSurf: RA log shows the eax/ecx swap = material/entIndex pop tie (n3 equal, n17 = param order).
  Needs an n3 change, not order/locals (TRIED). Still blocks R_AddCullGroup / R_CopyRefEntityToScene.
- Open pair candidates (slot deltas, ~/gfx_tools: unmatched.py then round sizes to 16): R_CreateShadowCookie -0x30
  (aligned frame / x87 spills, retail keeps size on the FPU stack), R_LightCachedVertex +0x10, R_CubemapLighting +0x30
  (fidiv height, int faceIndex, stack-only args), R_BuildShadowCookieList -0x10 (retail shape in TRIED).
- 1.3 renderer: different build (.text +0x4e0, .data bigger); port after 1.0 is done.

## 2026-11-22: gfx/w-parse2 (parse copies + real missing code), not landed
Branch gfx/w-parse2 = gfx/w-rdata22 + parked parse commit (384b0d5d) + 4 commits. Every new body below is
byte-identical and bound at its retail address:
- R_InitStaticModelDynamicData (Mac name) 100296f0/87, r_staticmodel.cpp (uncalled; R_InitWorldDynamicData inlines it).
- Vec3Avg header copy 10029750/43 at the head of r_staticmodel_load_obj (R_GetStaticModelLightingFromGrid now uses Vec3Avg).
- Com_Memcmp 1005ecd0/148 and Com_Prefetch 1005ed70/59 (Q3 common.c, asm) after Com_Memset; com_memory.h's
  "#define Com_Memcmp memcmp" replaced by the real prototype.
- R_ScreenShot_f/R_ScreenShotJpeg_f moved from r_screenshot to r_cmds (their pinned 100052a0/b0 slots): r_cmds
  drift fixed; it exposes r_bsp_load_obj +0x30 (R_LoadWorldInternal, TRIED 11-09).
State: .text 0x10a0a0 (+0x10 over 0x10a090); only lost match Material_LoadPassVertexDecl 100191a0 (586/587).
Same-offset is not meaningful until .text is exact (719,317 now).
Open to land it:
1. Material_LoadPassVertexDecl: one LTCG inline swap. Retail inlines parse#1, parse#2 and the end-branch
   Com_UngetToken, calls parse#3 (source, 100192d1) out of line; ours inlines parse#3 and calls unget. All other
   unget/Com_Parse call sites already match retail (5 / 6 out-of-line calls). Probes A/B in TRIED.
2. -0x10 somewhere, or: fix R_LoadWorldInternal (-0x30) and add the two tiny r_material_load retail bodies at
   10018320 (ret) / 10018330 (add eax,ecx; ret) once they are named (+0x20).
Tools: ~/gfx_tools/scripts/gaps.py (bound-pair span deltas, sorted) , win.py <lo> <hi> (retail vs ours window), rdis.py.

### 2026-11-22 later (gfx/w-parse2, continued)
More real structure, each at its retail address (bound unless noted):
- R_SetSunLightVectors param order (64 B, retail eax/ecx/esi/edx) + Image_Register `byte semantic`:
  R_RegisterBuiltinImages now has retail's inline pattern (2 inlined, 6 calls). __declspec(noinline) on
  Image_Register is WRONG (retail inlines it in RegisterBuiltin x2 and Material_FixupBinary); only
  R_LoadWorldInternal still inlines it where retail calls (10004d60) -> LoadWorldInternal +0x20.
- R_AddCmdTouchAllImages restored at 100226c0 (9bd68a35 had deleted it; retail keeps it AND the inlined
  R_EndRegistration copy).
- RB_DrawResolvedChannelDebug: four explicit draws (slot 0x210 = retail).
- ConvertQuatToMat out-of-line copy now from r_model (retail 1001d660) via new xanim/xanim_quat.h.
- RB_DrawDebugPolys (Mac name) 100344c0, inlined into RB_DrawDebug (binding waits on RB_Set3D like RB_DrawDebug).
State: .text 0x10a160 = +0xd0 over retail. Only lost match: Material_LoadPassVertexDecl (LTCG inline swap).
The remaining work is now EXCESS in our own code (ours bigger than retail), biggest known:
R_LoadWorldInternal +0x20 (Image_Register inlined), Material_CodeSamplerSource_r +0x30 (rotated loop, 4 probes in
TRIED), R_PortalClipPlanes, R_SkinSceneDObj, RB_TessCylinderDx7, R_CreateShadowCookie; plus RB_SetupPassDx7 0x50
short and R_CubemapLighting 0x30 short on the other side. Next: per-object drift (objdelta) still shows
r_material_load +0x70, rb_light +0x30, rb_tess +0x30 inside; gaps.py / rstarts2.py find misplaced bodies fast.
Both LTCG inline mismatches (VertexDecl, LoadWorldInternal) may share one cause: our inliner budget differs.

### 2026-11-22 night (gfx/w-parse2, HEAD 39cc21a8)
Clean baseline reproduced: so=693900, .text 0x10a160 (+0xd0), only checkpoint loss Material_LoadPassVertexDecl.
Retail 10004d43..10004d7c: R_RegisterOutdoorImage is inlined into R_LoadWorldInternal's tail, with its own
duplicated epilogue; Image_Register is called with name in esi, track in eax (xor eax,eax) and semantic pushed
(push 1; add esp,4). Ours inlines Image_Register there. No new probe run; next, compare our private
Image_Register convention with that call shape before any further source probes (TRIED 11-09/11-11/11-14).

### 2026-11-22 late night (gfx/w-parse2)
Removed 0xf0 of excess; .text 0x10a160 -> 0x10a070 (now 0x20 SHORT), same-offset 693,900 -> 756,544, only loss still
Material_LoadPassVertexDecl. Commits:
- bf16ea96 r_model: R_TransformSkelVector/Position (separate r_skin_transform TU) had out-of-line bodies retail never has;
  the math is now written in place in R_TransformRigidVertex(Dx7), TU dropped (-0xa0). inline/static/__forceinline
  helpers all still emitted copies. Byte4Set moved before the gfx.h include = retail copy order (VectorAdd, Byte4Set,
  R_QuantizeCachedColor). test_skinning.py was already failing at HEAD (stale fragment types).
- 502463c1 R_IsZFeatherActive early return (-0x10).
- R_SkinGfxEntity __declspec(noinline): retail calls it out of line at both sites (10020c0e, 10020ce5), like
  R_UpdateGfxEntityBounds (-0x40, R_SkinGfxEntityCmd 12 B = retail).
Still to place (+0x40 of unnamed retail bodies, no name evidence): r_outdoor 10020b00 (zero 4 dwords at eax) and
10020b40 (ret) between R_CreateOutdoorImage and R_HasFloatZTarget; r_material_load 10018320 (ret) and 10018330
(add eax,ecx) after IncludeClass::Close.
LTCG per-site inline mismatches (ours inlines where retail calls): R_LoadWorldInternal/Image_Register,
RB_TessCylinderDx7/RB_TessOverflow (+0x40; noinline breaks other sites, see TRIED), Material_LoadPassVertexDecl.
Ours short: R_ProcessFrontendCmdInternal (retail cdecl + push ecx frame, ours register args; static is not the
cause), RB_SetupPassDx7 (retail 0x3c bigger in the inlined GetMaterialImage/water path), R_LoadLightmaps (3 B).
New tool: ~/gfx_tools/scripts/drift_steps.py (gaps.py steps >= 0x10 in address order) for front-to-back work.

## 2026-11-22 late (gfx/w-parse2)
- .text 0x10a0a0 (retail 0x10a090, +0x10). Only loss still 0x100191a0 (Material_LoadPassVertexDecl).
- New this round: R_SkinSceneDObj retail frame (-0x30); rb_imagefilter RB_VirtualToSceneRadius + RB_PickSymmetricFilterMaterial (byte-identical, retail 10034c60/10034c90); RB_GetMaterialImage out of line with its body written into RB_SetupPassDx7 (SetSamplerFromArgument = retail size); R_PortalClipPlanes else-branch bevel defaults; R_FrustumClipPlanes = retail size (446) and R_SetupViewPlanes = retail slot.
- Tool: ~/gfx_tools/scripts/rmissing.py lists retail bodies whose masked bytes occur nowhere in ours (found the filter helpers). Its named rows are truncated names, verify with the map.
- Open size items (TRIED has details): RB_SetupPassDx7 -64 (inlined switch biased, retail frame +8), RB_GetCodeImage +120 (code in eax + ebx save), R_InitImages +80 (hash inline; noinline breaks LoadLightmaps/ShutdownImages), R_AddDrawSurf convention (blocks R_AddCullGroup), rotated tail loops, Material_LoadPassSamplersDx7 samplerIndex spill, R_PortalClipPlanes remainder-loop spills.

## 2026-11-22 night 2 (gfx/w-parse2)
- Kept the GetMaterialImage split and the FrustumClipPlanes change (sizes first).
- .text 0x10a070 (retail 0x10a090, now 0x20 UNDER). Only loss still 0x100191a0.
- New: RB_ApplyMaterialImageOverride `default: return` (retail 0..5 table), its switch written into RB_SetupPassDx7; RB_DrawSurfTechnique shared fog tail via goto (retail slot); RB_DrawFrameColorDebug retail store order + `| 0x00ffff00` (304 vs 288 slot, 3 B over).
- Under-size to fix next: RB_SetupPassDx7 slot 1072 vs 1136 (retail spills the sampler byte and loop pointer, frame +8, 6-entry table). Over: RB_DrawFrameColorDebug +16 slot, RB_GetCodeImage, R_InitImages, R_PortalClipPlanes, rotated parsers.
- /tmp/retcount.py (ret-count scan) is noise: bind sizes and jump tables break it.

## 2026-11-22 night 3
- .text 0x10a030 (retail 0x10a090, 0x60 under). Only loss vs checkpoint: 0x100191a0 Material_LoadPassVertexDecl.
- New lever (PINNED, KNOWLEDGE): `#pragma inline_depth(0)` around a definition stops LTCG inlining into it everywhere. Used on RB_CheckOverflow, Image_AllocProg.
- Matched/retail-size this round: R_InitImages, R_RenderSceneDepth (manual R_BeginDrawGroupLoop inline), RB_TessCylinderDx7, RB_QuerySunVisibility, RB_ChangeGenTexCoords byte arg.
- Tried and reverted (see TRIED): R_LoadLightmaps image pointer forms, R_SkinSceneEnt copy placement (retail r_model 1001fd70), R_ProjectPortal no-xyz, floorf copies (ObjectiveColorDx7 tie flip).
- Next: drift_steps.py list from r_dpvs on; under-size RB_SetupPassDx7 (-48); over-size RB_GetCodeImage +128 (register convention).

## 2026-11-23
- No source change kept. .text 0x10a030, same-offset 720177 (base build), only loss still 0x100191a0.
- Material_LoadPassVertexDecl: hand-inlined UngetToken matches retail's end branch, but LTCG inlines the source Com_Parse even when it is the only Com_Parse call left (not a budget). Retail out-of-line Com_Parse sites: 100192d1 196bf 19bef 19dca 19f91 1b1db; ours has the other five. Side note: that build had same-offset 817052 (alignment only, function grew to 0x27f), not accepted.
- r_dpvs head: retail has no R_SkinSceneEnt copy between DpvsPlaneViewDist (10005d40) and R_CreateOccluderEdgePlane (10005d70); ours does (10005d80). All known placements already in TRIED.
- Next: find why retail keeps 100192d1 out of line (compare the five other out-of-line sites' source shapes), then drift_steps from r_dpvs.

## 2026-11-23 (later)
- .text 0x10a050 (retail 0x10a090), only loss still 0x100191a0. Kept: R_PortalClipPlanes 1440, r_shadowcookie 100278d0 helper (bytes identical), R_CreateShadowCookie 528 (/Op off for it), RB_DrawFloatZDebug/RB_DrawShadowDebug 272, RB_SetClipPlanesCmd 272, RB_SetLightPropertiesCmd 384, R_GenerateOutdoorLookup 208, RB_ProjectParticleCloudAxis closer.
- Levers that paid: TU-wide optimize("p") can be wrong per function (check x87 spills vs retail); chained a = b = c stores right to left (retail stores in order, and wrong order breaks backEnd binds); `!= N` loops; re-indexing instead of pointer locals.
- Owner decision needed: move the I_ffloor asm helper so r_outdoor owns its copy (retail 10020530); fixes rb_light -48 and R_OutdoorEncodeHeight bias.
- Open: Material_LoadTechniqueSet takes name on the stack (retail eax) with the same two callers; R_GetMaterialHashTable copy in r_init (retail none).

## 2026-11-23 (late)
- Owner OK for asm as the original source has it: I_ffloor in com_math.h (r_outdoor owns the copy, two outdoor fns at retail size), SinCos fsincos form (VectorRotate retail size).
- R_SkinXSurfaceRigid indexed loop: retail size, same-offset 765880, .text 0x10a040 (retail 0x10a090, 0x50 under).
- Still open: 0x100191a0 loss; r_model tail +32 (R_SkinXSurfaceSkinned 192 vs 208, R_PreSkinXSurface 0x150 vs 0x160 slot); r_screenshot CubemapLighting 336 vs 384.
- Note: ~/gfx_tools/scripts/sizediff.py reads the gfx-rdata21 build, so its sizes are stale here.

## 2026-11-23 (end)
- .text 0x10a060 (retail 0x10a090, 0x30 under), same-offset 740663, only loss still 0x100191a0.
- Kept since last note: R_PreSkinXSurface (rigid block last, retail slot), R_PreSkinStaticSurface (reload form, 0x1db vs 0x1df), RB_TessXModelSkinnedUncached byte-identical (per-renderer copies).
- Blockers worth a dedicated attack (each unblocks several callers): R_ProcessFrontendCmdInternal stack-arg convention (R_SkinSceneDObj/R_SkinXModel), R_AddDrawSurf, which statics get stray uncalled copies (rb_light, rb_state/rb_sky seam), the VertexDecl inline choice.
