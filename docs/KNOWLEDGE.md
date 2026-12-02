PINNED: SMC_AllocCachedSurface1002acd0/215 recomputes the indexed freelist
address after the split callback instead of retaining a head pointer in ESI.
Direct cache->freelist[listIndex] accesses reproduce the late ESI save and
unlink operand order. Both byte/binding referees and local regression pass;
evidence:workspace/work/proof/cache_allocator_20261105_warm_bind.json and
nov05_cache_allocator_checkpoint.json. Clean CI is required before landing.

PINNED: copier1002b790/82 reads cached->xsurf/triIndices before baseVertIndex.
Reordering those initializations reproduces the incoming EAX use and all bytes
and bindings. Evidence:workspace/work/proof/cache_indices_20261105_warm_bind.json;
negative guards and local regression are in nov05_cache_indices_checkpoint.json.
Historical TU completeness is not inferred from current emitted-body matching.

# Verified renderer knowledge

PINNED: retail renderer SHA256 is
4553b22daff76e1f628d7ba16fda840b8ba415ae5024072b279fe8b820f634f6.
The original compiler/linker hashes and private image recipe are in toolchain/README.md.

PINNED: accepted source and library extents are enforced by
workspace/work/tools/check_checkpoint.py and regression.py. Their historical
proof hashes remain unchanged during migration; do not replace these gates.

PINNED: RB_CalcSunBlindGlare at1003bda0/352 matches bytes AND bindings after
explicit zero/one/fraction branches. Evidence:
workspace/work/proof/sun_blind_glare_20261104_warm_bind.json and
workspace/work/proof/nov04_sun_predicate_checkpoint.json.

PINNED: Set2D's scene viewport reads are1072dde0/dde4/dde8/ddec, corresponding
to sceneViewport at backEnd+3e0..3ec. They are not backEnd.width/height.
The fixture seeds different scene/output dimensions to detect this error.
Set2D remains a draft; see docs/TRIED.md for its unresolved code generation.

PINNED: the lightmap weight image builder1000fe90/605 matches both referees.
Its unchanged I_fround calls expand assembly, so all605 bytes are excluded
from C/C++ coverage. The same full-body exclusion applies to every listed
assembly-bearing function in source_coverage.py.

SUPPORTED: TU link order and source ownership tables are candidate structure,
not recovered historical boundaries. Keep workspace/work/layout alongside
code. A masked byte match does not prove a call or global binding.

Migration preserves all168 commits on the old master line, adds separate
freeze snapshots for the main/Gemini dirty work, and leaves the old repos
and archived research untouched. No build artifacts are imported.

## Transform and diagnostic findings - 2026-11-05

PINNED: R_GetRigidTransform1001ee70/399 passes both byte and binding referees
with definition-level __declspec(noinline), preserving its original arithmetic.
Retail stacks output/scale and uses ECX/ESI/EDX inputs. Evidence:
workspace/work/proof/rigid_transform_20261105_warm_bind.json,
rigid_transform_20261105_negatives.json; clean work CI42036887579 and canonical
CI42038128889. Both retention tools reject removal/unverification of the body.
This is not evidence to add noinline elsewhere; the other boundary probes fail.

PINNED: canonical meter bd80a2ea names source commit db75b7d2. The meter's
119171/253580 C/C++ bytes excludes all40 assembly-bearing bodies in full.
Root source snapshots and current emitted-body-certified TUs are separate
measurements. Two common.obj owners remain ambiguous. Historical TU boundaries
and full-DLL source completion are not established by these counts.

PINNED: the24 tested private vertex signatures all fail. They permute the four
float-vector inputs with bone/output last; they do not cover all720 possible
six-argument signatures. Receipt:proof/vertex_order_20261105.json. No candidate
or coverage was accepted. All three explicit DX7 expression variants also fail;
see TRIED. Do not repeat these batches without new primary evidence.

PINNED: filtering cmp bodies after building the complete sorted symbol table
preserves the next-symbol extent. Filtering that table first would change sizes.
Evidence:tests/test_short_candidates.py exact/missing/plain-name cases and the
real filtered/full row equality recorded in vertex_order_20261105.json.
The --symbol mode is diagnostic only. A passing probe still runs full cmp,
bindcheck, regression and source accounting. It does not certify bindings.

PINNED: the32-bit native fixture can fail with SIGSYS under sandbox seccomp;
the same existing fixture passes outside that restriction. This is not a source
regression. Log:proof/latest/nov05_dx7_explicit_native.log (local diagnostic).
Native tests grant behavioral evidence, not original-compiler byte identity.

PINNED: MP 1.3 gfx_d3d_mp_x86_s.dll (sha 243505f5) differs from MP 1.2 (aed5b8de)
in 24 bytes only: PE timestamp 0x130, 0x10c204 and two .rdata spans near 0x19c92c
and 0x19d4e4. Both have .text 0x10a570 (1.0: 0x10a090). FASTPATH_11-04 "1.3 = 2.9%,
different build" is wrong; that row measured another binary. Order: finish 1.0,
port to 1.2, then 1.3 is a near-trivial patch. Evidence: cmp -l, objdump -h.

PINNED: tools/cmp.py capped raw byte hits at 8. Common SDK bodies (e.g. 33-byte
scalar deleting destructors ??_GCPool/_GCConstant/_GCFragmentInfo) have more
retail copies, so the caller-placed address (AddPool calls 0x100cb926) was absent
and the binder could never place them; 80 KB of chains hung on that. Cap 64:
+96 bound functions/+86990 library bytes, zero previously bound bodies lost
(same DLL, referees rerun). Binder acceptance predicates unchanged.

PINNED: two binder blind spots in LIBCMT x87 code. (1) closed_run: tiny entry
stubs (87ctrigh/87ctran _CItanh, _CIexp) short-jump into neighbours of the same
object, so the 1-byte extent probe fails; the whole contiguous object block is
now compared (masked bytes, identical reloc offsets, closed end). (2)
interior_call: calls to asm entry labels (87disp _rttospop) bind when exactly
one bound owner holds the label on an instruction boundary at the same retail
offset (data refs already used interior_code). Same DLL: +40 fns/+29304 library
bytes, zero lost. memcpy stays blocked by link order (retail: memcpy.obj then a
private _strncnt from a_map/a_cmp; ours: getqloc.obj).

PINNED: __setlocale_lk (4.6 KB chain) fails on ___lc_category (retail 0x101a47c0).
Its 6x12-byte entries hold: name string (binds), locale pointer to an unnamed
setlocal.obj "C" static right after fpinit.obj __FPmtterm (bytes equal, but it
resolves to __FPmtterm+8, another object, so nested_data rejects it), and init
function pointers. ___init_dummy (setlocal) and ___init_collate (initcoll) are
3-byte bodies with no hits and no calls; only this table can place them. Also
fpinit.obj data differs: retail __FPmtinit/__FPmtterm both 0x100f7938, ours
__FPmtterm 0x100f4e49 and FPmtinit 0 (different CRT fp objects linked; HYPOTHESIS).

SUPPORTED (8 worker batches, 2026-11-06): same-size misses fall in three classes
that no C spelling changed in 3 probes each: (a) SIB base/index order
(R_CopyCubemapShot, RB_InsertGridVisLog, Material_CacheShaderText); (b) block
layout of the return/clear paths (RB_GetGlowRadii, RB_EndSurface); (c) store or
x87 operand scheduling (RB_DrawRawSurface, R_WatersEquivalent, R_XModelDebugBoxes).
HYPOTHESIS: a compiler/flag/TU-context difference, not source. Do not hand these
classes to workers; investigate once as a lead task. Type/ABI diffs (16-bit load
vs movzx, Image_BuildWaterMap) DO respond to source and suit workers.

PINNED (Rich header, pefile, 2026-11-06): retail vs ours (prodid,build,count).
(100,3077): retail 121, ours 112 -> retail compiled 9 more LTCG C++ objects with
the same compiler build; our TU set is short by 9 (tus_total 112). (95,3077) 149/148.
Retail also links 12 objects from older tool builds absent in ours: (93,2067)x2,
(93,2179)x6, (95,2179)x1, (105,2067)x3; ours has (93,4035)x11 vs retail x3.
Implication (HYPOTHESIS): merged TUs give wrong /GL context for the register,
scheduling and block-layout miss classes; some SDK/CRT objects come from a different
library version than Summer 2004. Next: split TUs per Mac file list + TU_AUDIT islands
until (100,3077) reaches 121; identify the 2067/2179 objects by their library.
PINNED: retail links libjpeg jctrans.c and jdatadst.c (unmodified IJG 6b): their
bodies sit between jcsample/jdapimin and jdapistd/jdatasrc. Adding both: +11 verified
functions, Rich (100,3077) 112 -> 114 of 121, (95,3077) 148 -> 149 = retail.
PINNED: infoParms lives in its own TU universal/surfaceflags.cpp (Mac STABS path;
retail .rdata has the bark/brick/carpet names). Split from r_utils: Rich (100,3077)
114 -> 115 of 121; whole-file same-offset 249758 -> 249700 (data moved, expected
until data order is fixed). 6 LTCG TUs remain unidentified.
SUPPORTED pattern (2026-11-06): retail stores constant zero to 2-3 globals through one
xor-zeroed register (RB_SaveLightVisHistory 94 B: xor ecx; mov [s_vc_log],ecx;
mov [s_vc_logCount],ecx; RB_Set2D valid[1..3] via cx/cl); ours emits immediate
stores with the same source order. Same compiler build, so a per-TU/per-function
codegen context difference (size-favoring or TU context), not statement order.
Do not spend worker probes on this class; test once TU set reaches Rich (100,3077)=121.
SUPPORTED (s4 R_DownsamplePixelData + lead 2026-11-06): LTCG picks register vs stack
argument passing from the CALLEE body. Callers whose only diff is arg in eax/edx vs
pushed (R_AddRefEntityToScene -> R_CopyRefEntityToScene, R_CullSceneEntities ->
R_CullModelEntity, R_ResampleImage) are fixed by matching the callee first.
PINNED drift (2026-11-06): retail .text starts with r_bsp out-of-line inline copies Vector2Copy 10001000, VectorCopy 10001010, R_WorldVertexSize 10001030, emitted because R_CreateWorldVertexBuffer uses them inline. Using them (DX7 copy: VectorCopy xyz, Vector2Copy lmapCoord, stride helper) puts the first 5 functions at retail offsets; CreateWorldVB slot 0x1e0 = retail (bytes differ in loop pointer bias).
Drift step 2 (2026-11-06): R_GetNormalizedColorFromDvar helper (KisakCOD, 10001290 matched) and r_bsp order CopyParseParamsToDvars, InitWorldDynamicData, LoadWorld, then Shutdown/Release/ReloadWorld: retail offsets through 10001690; same-offset 248390 -> 249193. Tie: D3DX GetSemanticName unbound after the shift. R_LoadWorld is 160/168: retail has dead xor ecx/mov eax,8/mov edi,&shadowCookieGlob before the cookie stores; memset(glob,0,8) is not it.
Drift step 3: r_bsp_load_obj head = header inline copies in declaration order (I_sel, I_min, FloatAsInt, FloatIdentity, I_fround, Vector2Set, VectorClear, VectorSet, VectorScale, Vector4Set, Byte4Copy, LittleShort, LittleLong, FloatFromBits) then a side-bytes plane helper at 10001900. Used I_sel/I_min/Vector2Set/VectorSet/Vector4Set/Byte4Copy and R_SetDpvsPlaneSides: R_GetLumpElemCount at retail 10001940; same-offset 249193 -> 250489. Still missing FloatIdentity/LittleShort/LittleLong/FloatFromBits uses; our extra Com_ParseInternal copy (parse_inline.h) offsets them.
Drift step 4: R_CopyLightmap (KisakCOD name) at 100019c0 restores R_BuildLightmapCoupling to 10001a20; same-offset 250489 -> 251554.
Gemini batch g1-g6 (reviewed 2026-11-07): +15 bound functions (LerpByte, Material_LoadFile, Material_UsesDx7GridLighting, R_CountMatchingSceneEntities, R_DestroyParticleCloudBuffer, R_FinishAttachingToWindow, R_GetSceneEntDObj, R_ReduceWindowSettings, R_ReleaseAndSetNULL, R_ReleaseForShutdownOrReset, R_SetupWindowParms, R_ShutdownHardware, R_ShutdownStreams, R_SkinRigidSurface, R_UpdateGpuSyncType); cpp 119607 -> 120822; no loss; same-offset 251990 -> 251020 (g6 moved global data definitions into r_init, likely cause; to re-check).
Gemini round 2 (g8 r_bsp_load_obj, g9 r_image log-only, g10 r_shadowcookie, g11 r_rendercmds; reviewed 2026-11-07): +13 bound functions incl. R_GetCommandBuffer, R_GrowCommandBuffer, R_AddCmdDraw{Lines,Points,Triangles}, R_EmitShadowCookieSurfs, R_LoadSunSettings, R_SetDpvsPlaneSides; cpp 120822 -> 122262; no loss; same-offset 251020 -> 251538. g7 and g12 left uncommitted edits only (not taken).
PINNED 2026-11-09 TU split from Mac 1.3 Original path headers: r_model_load_obj.cpp (R_LoadXModelSkins, retail 10020400) and r_staticmodel.cpp (R_GetMaxModelSurfaceCount, retail 100296a0). Gate green, no loss, same-offset 251537 -> 251545.
PINNED 2026-11-09 clamp operand order: retail R_CombineLightmapsForDx7 uses I_min(255, x) (r-255 test, literal 0xff store); I_min(x, 255) burns a register and grows the body. Same-offset 250054 -> 252171.
PINNED 2026-11-11 binder extent blind spot: GetSemanticName (d3dx9 cassembler, 184 B) lost its extent whenever game code shifted, because its retail successor (3-byte D3DXVECTOR4 ctor) was only accepted via whichever candidate hit happened first. bindcheck now also accepts the extent when our next body from the same object matches retail at t+n (masked). On close-bsp: GetSemanticName rebinds, no other binding changes vs gfx/main.
PINNED (2026-11-11, retail r_image_load_obj slots, no callers): 1000f2f0/39 Image_SetupFromFile (Setup with dims, flags, usage 0), 1000fb30/74 Image_Generate2D(image, pixels, width, height, format) = Setup(...,1,3,0,..)+UploadData, 1000fb80/75 Image_Generate3D (depth, flags 0xb), 10010480/21 SmoothStep copy ((3-2t)*t*t), 1000fd60/5 identity float copy (fld [esp+4]; ret), 10010ae0/80 water-texture creation helper without the category check (ours Image_BuildWaterMap, 1000d0f0, has the check). Retail order: ValidateHeader, SetupFromFile, CountMipmaps, ExpandBgr, LoadWavelet, LoadBitmap, LoadDxtc, LoadFromData, LoadFromFile, Generate2D, Generate3D, GenerateCube, LoadRaw, GenerateSpecularity, (identity copy), GetLightmapWeightsForDir, LoadLightmapWeights, GenerateSolidColor, GenerateCubemapFunction, SmoothStep, GetLightGridWeightsForVector, GenerateLightGridWeights, GetSunHalfAngleForVector, GenerateSunHalfAngle, WaterColorForDirection, GenerateWaterColor, LoadBuiltin, Image_Load, water helper, R_CreateWaterMap. A static __forceinline Image_TransformLightGridVector leaves a stray 112 B copy; a macro does not.
PINNED (2026-11-12, r_image_load_obj head): retail 1000f0b0..1000f2a0 holds header inline copies emitted by the first TU that uses them: acos/atan2/fabs (math.h C++ overloads), acosf/atan2f/fabsf, I_fabs (com_math.h), Vec2Multiply 1000f120, VectorAdd 1000f140, an unnamed 4-byte setter 1000f160/20 (eax=out, cl, dl, two stack bytes -> out[0..3]; no callers; not reproduced), and R_QuantizeCachedColor 1000f180/285, the only body of that helper (callers 10010667, 1002b3af SMC_AllocCachedSurface, 1002fec5 RB_ClearScreen). Retail 10010ae0/68 = Image_BuildWaterMap without the category check (Mac r_image_load_obj.cpp line 1180); r_image 1000d0f0 is a separate category-5 wrapper with it inlined, called from R_ReloadLostImages (1000d308).

## 1.0 vs 1.3 renderer diff (2026-11-12, PINNED on both anchors)
Each 1.0 retail function (layout/retail_functions.tsv) searched in the 1.3 gfx_d3d_mp_x86_s.dll .text
with base relocations and rel32 call/jmp/jcc targets masked: 2815 found once unchanged, 239 found
more than once, 178 changed (69,301 B), 25 too small. Changed by TU: rb_backend 42, unowned 36,
rb_tess 16, r_init 9, rb_shade 9, r_rendercmds 8, rb_debug 7, rb_sky 7, rest <= 4. 1.3 .text is
0x10a570 (1.0 0x10a090); 1.2 and 1.3 section sizes are identical. A 1.3 tree = 1.0 source plus
~178 changed functions, concentrated in the backend.
PINNED (2026-11-12, r_material head, no callers): Vector4Compare copy 10016240/67, ret 10016290, ret 100162a0, Material_Alloc 100162b0/11, then 100162c0/198 = R_DX_CALL( dx.device->Create{Vertex,Pixel}Shader( mtlShader->program, &shader->{vs,ps} ) ) on shaderType (its two log strings are the only refs to 0x101945a8/0x10194560). Then Material_RegisterLiteral 10016390.
PINNED (2026-11-12, r_marks): R_MarkFragments skips surfaces whose material stateBits[1] (material+0x30) has 0x30 set (retail 10015ba0+0x24e; Mac r_marks.cpp agrees). r_marks head = Vec2Lerp 10015190/29, Vec3Lerp 100151b0/45 (header copies, first user R_LerpMarkPoints). Retail 10016240..10016390 is r_material head (Material_Alloc 100162b0/11 = ri.Hunk_AllocInternal thunk), not r_marks.
- SUPPORTED (Mac STABS + retail bytes): vec3_colorintensity = {0.299,0.587,0.114} is an unreferenced const in r_bsp at retail 101825c8; without it LTCG emits r_bsp_load_obj/r_buffers/r_caps code strings at the start of game .rdata (w-rdata19).
- PINNED (2026-11-20, R_PrepareStaticModelLightingCache 1002a780/223): size math written on the smodelLoadGlob fields (width loop, height = width, halve) gives retail's height store from the copy register; locals form stored the width register. Bound.
- PINNED (2026-11-20): the gfx image's c2.dll is the client oracle's c2.dll (sha256 bcd28f39...). tools/ra_gfx.sh relinks the
  current objects with the logging c2 (client-1.0/tools/oracle/cave_rd.s, every function) -> workspace/build/ra/TAG.txt; the
  game .text is identical to the normal link (4 bytes differ, all in LIBCMT at 100fe214..). Read one function with
  client-1.0/tools/oracle/split_all.py + cpick.py; local-pick rotation rules: client-1.3 KNOWLEDGE 20.
- PINNED 2026-11-20 R_GetSurfaceSortGroup (100027c0/113): a `const GfxSurface *surface = &surfaces[index]` local
  gives retail's pointer-IV loop and `mov ax,[eax]` return; the indexed spelling was 10 B larger.
- PINNED 2026-11-20 R_SetupDpvsForPoint (1000a3c0/389): fog-plane coeffs via VectorNegate(axis[0], coeffs) (retail fst+fmul reuse); three hand-written negations reloaded.
- PINNED 2026-11-20 R_CreateWaterMap takes unsigned short width/height: the caller's xor eax,eax; mov ax,[M] / mov di,[N] form (R_CreateWaterSetup 1002cd00 matched); int params + casts gave movzx.
- PINNED 2026-11-20 R_AddPointLightSurfaces (10014d90/184): radiusSq hoisted before the loop; test is !(dist > radiusSq) (test ah,41h; je). <= gives jp.
- PINNED 2026-11-21 RB_AddQuadStamp (1003f120/752) & RB_AddQuadStampDx7 (1003f410/515): 4 per-corner position loops, VectorCopy(up, binormal), 4 explicit VectorCopy calls for normal/binormal/tangent, and 4 Vector2Set calls for texCoord match 100% of bytes.
- PINNED 2026-11-21 RB_GetEntityAtlasCoords (1003f620/145): `const Material *material = ent->customMaterial; int rows = material->info.textureAtlasRowCount; if (material->info.textureAtlasColumnCount * rows == 1)` (no `columns` local), separate `uv[0..3]` stores, and `colIndex = ent->materialSubimageIndex % material->info.textureAtlasColumnCount` before `1.0f / ...` matches and binds 100% (`why == []`).
- PINNED 2026-11-21 RB_TransformPointClipW (1003f8b0/48), RB_WorldRadiusToScreen (1003f9b0/250), RB_TessScreenSprite (1003fab0/48), RB_TessWorldSprite (1003fae0/105), RB_TessSprite (1003fb50/72): out-of-line inline helpers RB_TransformPointClipW (1003f8b0/48) and RB_TessScreenSprite (1003fab0/48) match 100%; calling RB_TransformPointClipW and RB_TransformPointClipXY with sequential VectorMA and two-step `xy *= inverseW; screen = xy * 0.5f` matches and binds RB_WorldRadiusToScreen (250 B, `why == []`) and matches RB_TessWorldSprite / RB_TessSprite 100%.
- PINNED 2026-11-21 RB_TessOrientedQuad (1003fba0/519): function-top `float sine, cosine; float width = ent->radius[0]; float height = ent->radius[1];` with VectorScale/VectorMA matches 100% of bytes.
- PINNED 2026-11-21 RB_AddLine (10040580/916), RB_AddLineDx7 (10040920/721), RB_TessLine (10041030/121), RB_TessEntity (100410b0/116): VectorSubtract/VectorScale, RB_CheckOverflow(4, 6), 4 explicit VectorCopy calls for normal/binormal/tangent, and 4 Vector2Set calls for texCoord match RB_AddLine and RB_AddLineDx7 100% and restore `(ebx=start, eax=end)` ABI, matching RB_TessLine and RB_TessEntity 100%.
- PINNED 2026-11-21 RB_RotateParticleCloudDirection (10040ca0/158): `vec3_t matrix[3]; VectorSet(matrix[0..2], ...); MatrixTransformVector(in, matrix, out);` matches and binds 100% (`why == []`).
- PINNED 2026-11-21 RB_TessXModelRigid (100413c0/326): zeroing `args.u.buf.baseIndex`, `baseVertex`, `firstVertexFromBase` before `vertexCount`/`primCount` and hoisting `IDirect3DVertexBuffer9 *vb = xsurf->surfRigid.vb;` before `int stride` matches 100% of bytes.
- PINNED 2026-11-21 R_GetClearColor & R_AddClearCommandsForFrameBuffer (100249c0/97), R_RenderSceneDx7 (10024c80/261), R_RenderSceneFullbright (10024d90/451), R_RenderSceneDebugShader (10024f60/217): `R_GetClearColor` in retail returns `void` (`void R_GetClearColor(float *color)`), not `float *`; because `R_GetClearColor` takes `color` in `eax` and preserves `eax`, LTCG emits `mov edx, eax; push edx` (and `mov ecx, eax; push ecx` at inlined call sites) for `R_AddCmdClearScreen(flags, color, 1.0f, 0)`. All four functions match and bind 100% (`why == []`, +1,026 game C++ B).
- PINNED 2026-11-21 R_AddCmdLightProperties (10021770/195): `Vector4Set(cmd->color, light->color[0], light->color[1], light->color[2], 1.0f)` and `Vector4Set(cmd->ambient, light->u.dir.ambientColor[0], light->u.dir.ambientColor[1], light->u.dir.ambientColor[2], 1.0f)` matches and binds 100% (`why == []`, +195 game C++ B) and unblocks `R_RenderSceneDx7`.
- PINNED 2026-11-21 Material_CacheShaderTextList (1001c8a0/45): `for (int index = 0; index < count; ++index) Material_CacheShaderText(names[index], prefix, &cached[index]);` (indexed `&cached[index]` instead of `++cached`) matches 100% of bytes.
- PINNED 2026-11-21 R_AddShadowReceivers (10027590/304): retail passes `&cookie->shadowViewParms->viewMatrix` (offset `+0x48`), not `viewProjectionMatrix` (`+0xc8`), to `R_SortModelSurfaces`.
- PINNED 2026-11-21 R_InitWorldDynamicData (100015b0/217): a reused `int size` local across the three `ri.Hunk_AllocInternal(size)` calls and the static-model loop makes `size` a colour node in `eax` while the three `rgp.world` loads rotate `eax, ecx, edx`, matching and binding 100% (`why == []`, +217 game C++ B).
- PINNED 2026-11-21 rb_debug.cpp full TU match — RB_AddDebugLine (10034010/184), RB_EndDebugLines (100340d0/22), RB_SetDebugVertex (100340f0/211), RB_DrawPolyInteriors (100341d0/510), RB_DrawPolyOutlines (100343d0/233), RB_DrawDebugLines (10034500/215), RB_DrawDebugStrings (100345e0/277), RB_DrawDebugPlumes (10034700/307), RB_DrawDebug (10034840/170):
  1. `RB_SetDebugVertex(int index, const float *xyz, GfxColor color)` takes `GfxColor` by value on stack (giving `RB_DrawPolyInteriors` its `push ebp; call; add esp, 4` call site) and indexes `((GfxVertexDx7 *)tess.vertexData)[index]` / `((GfxVertex *)tess.vertexData)[index]` directly with `VectorCopy` (+19 `.reloc` entries in `page 0x34000`, matching and binding 211 B).
  2. Removing `__declspec(noinline)` from `R_ConvertColorToBytes` in `r_utils.cpp` allows LTCG to inline it into `RB_AddDebugLine`, `RB_DrawPolyInteriors`, and `RB_DrawDebugStrings` (including the null-color guard in `RB_DrawDebugStrings`) while keeping the single `r_utils.obj` body at `0x1002c0b0`.
  3. `RB_EndDebugLines(bool depthTest, int count, const GfxPointVertex *vertices)` emits at `0x100340d0` (22 B) and inlines into `RB_DrawPolyOutlines` and `RB_DrawDebugLines`.
  4. `RB_DrawPolyOutlines` passes `poly->color` (at offset `+0` of `GfxDebugPoly`, keeping `poly` in `ebx`), not `0`, to `RB_AddDebugLine`, and `RB_AddDebugLine` indexes `vertices[count]` / `vertices[count + 1]` directly with `VectorCopy`, giving `RB_AddDebugLine` retail's `(eax=vertices, stack=count)` convention and matching `RB_AddDebugLine`, `RB_DrawPolyOutlines`, and `RB_DrawDebugLines` 100%.
  5. `RB_DrawDebugStrings` uses two `VectorScale(backEnd.viewParms->axis[1..2], -string->scale, ...)` calls, matching 277 B 100%.
  6. `RB_DrawDebugPlumes` indexes `backEndData->debugGlobals.plumes[index]` directly without a `plume` local, computes `2.0f - (float)elapsed * 2.0f / ...`, and uses `VectorMA(..., origin); origin[2] += (float)elapsed * 0.064f;` with inline `va("%i", ...)`, matching and binding 307 B 100%.

## LTCG per-site inline lever (PINNED 2026-11-22)
`#pragma inline_depth(0)` ... `#pragma inline_depth()` around a function DEFINITION stops LTCG
from inlining anything into that function, and this carries into every copy of it that is
inlined elsewhere. Example: Image_AllocProg wrapped -> R_InitImages (which inlines
R_InitRawImage -> Image_AllocProg) now calls Image_GetAvailableHashLocation out of line, as
retail 1000d8cd does; R_InitImages byte-identical, nothing else moved. Use it when retail calls
a helper from one inlined chain but inlines it elsewhere. `inline_depth(1)/(2)` around the
outer caller had no effect.

## Vector helpers drive x87/store scheduling (PINNED 2026-11-23)
Retail code was written with the com_math inline helpers (VectorSet, Vector2Set, Vector4Set, VectorAdd,
VectorSubtract). Inlined helper calls schedule stores and x87 loads differently from the same math
written per element or in a fused per-axis loop, and a helper argument expression (e.g. -dir[0])
goes through a stack temp. Converting to helper calls made 9 functions byte-identical on 11-23:
RB_DefaultGridColors, RB_GetLightingAtPoint, RB_SetVertex2D/3D/4D, RB_SetLitVertex4D,
RB_DrawSunSprite(Dx7), RB_DrawGridCellBox (vec3 origin + VectorCopy). Index the target directly;
a pointer local adds a lea base. Check this first on any near-miss with per-element vector code.

## .rdata drift steps (PINNED 2026-11-23, retail addresses)
- 10192528/16: r_dpvs portal colour {0,1,1,0.25} is static const in retail (R_VisitPortals passes it in eax to the debug polygon call at 1000a30c). Making it static fixes the -16 here but shrinks R_VisitPortals 922 -> 906 (.text -0x20); lands only in a balanced set.
- 101938c4/48: r_image_load_obj has an unreferenced 4 x vec3 table after "$outdoor": (0,0,1), (0,0.816497,0.57735), (-0.707107,-0.408248,0.57735), (0.707107,-0.408248,0.57735). No .text reference. FIXED 11-24: unused function-local static in R_GetLightmapWeightsForDir (file-scope extern lands in the early group instead).
- Later steps (from datamap): -44/-28/-32 around 10193ae8-10193e58, -48 by 10194260, ~-300 from 1019802c (float constant pool, per-constant LTCG order), .data -96 at 101ab180, -248 by 101ae580.
- 1019761c GUID block (PINNED 2026-11-23): r_texturemem defines GUIDs without WIN32_LEAN_AND_MEAN, in the order initguid.h, windows.h (winioctl device-interface GUIDs), ddraw.h, d3d9.h. The obj emits them in reverse definition order. Block now byte-identical (+1,174 same-offset).
2026-11-23 rb_backend RB_SetClipPlanesCmd: R_DX_CALL stringizes its argument; retail text is "SetClipPlane( planeIndex, cmd->clipPlanes[planeIndex] )" and "(1 << cmd->clipPlaneCount) - 1". Matching it removes the -32 .rdata step at 10197fd4; function stays byte-identical. Same-offset -207 until earlier steps close (structure-true).

## Mac demo STABS = source-shape oracle (PINNED 2026-11-23)
The Mac SP demo binary (dev/refrences/Call of Duty 2 Mac Demo/.../MacOS/Call of Duty 2) has full STABS: params, locals and register locals in declaration order with line numbers, block scopes, and the locals of inlined helpers (which reveal helper calls the PC source also makes). The Steam MP Mac binary has names only. Tool: ~/cod2/lab/tn/macshape.py <macho> <names.txt> <out>; sheet for unmatched gfx fns: ~/gfx_tools/measure/macshape.txt (179 of 376).

## Release link (2026-11-23)
workspace/work/tools/release.mk + release.sh: relinks the current objects as gfx_d3d_mp_x86_s.dll with
/PDB:c:\builds\crc6_v1\pc\cod2\pc\gfx_d3d_mp_x86_s.pdb, timestamp 0x4345dad9 (timepin.so) and PDB GUID
{142974c2-5a6c-48f5-b39a-25c1649e5e89} age 1 (guidpin.so). PINNED: all four now equal retail.
Wine 8 (bookworm image) needs its own shims: libfaketime from bullseye misses __clock_gettime64, and UUIDs
come from one 192-byte getrandom() buffer, not /dev/urandom. Shims build on the host: gcc -m32 -shared -fPIC -O2.
Release same-offset 1,366,442 (gate build 1,366,398).

## Rich header (PINNED 2026-11-23, retail vs ours)
e_lfanew 0x128 vs 0xf8 (retail Rich block has 15 entries, ours 11).
- prodid 100 build 3077 (/GL C++ objects): retail 121, ours 110 -> 11 translation units missing or merged.
- retail has prodid 105 build 2067 x3, 95/2179 x1, 93/2067 x2, 93/2179 x6, 93/4035 x3, 95/4035 x1;
  ours has 95/4035 x2, 93/4035 x11: some library objects in retail come from other library versions.
- 25/9210 x2, 96/3077 x4, 15/3077 x48, 95/3077 x149, 96/4035 x30, 1/0 x120, 92/3077, 90/3077: equal.
- Mac MP gfx_d3d file list (56) vs ours: Mac-only r_xsurface_optimize.cpp; ours-only r_skin_transform.cpp, rb_logfile.cpp. The other ~10 missing /GL objects are outside gfx_d3d (universal/qcommon or code-free TUs). HYPOTHESIS until a data-ownership or name source confirms each.
- .bss: retail d3dxtok_vs (d3dx9 cpreprocessor) at 101ab180, ours 101ab120 (-96). Nothing in retail references 101ab0f0-101ab17f: either 128-byte alignment or an unreferenced global from one of the 11 missing objects. Open.
- PINNED 2026-11-24 (gfx/h4): in rb_state, every USED static helper keeps an uncalled copy at its definition point (Invalidate/Validate/UsingDx7/GetActiveCodeMatrices, the stateBits setters); an unused static, or one used only by an unreferenced static, gets none. A used com_math TU_STATIC inline (VectorMA2) lands at the TU head before them.
- .bss start (PINNED 2026-11-24): the merged .bss group starts at the max alignment of its contributions. With align(128) on the big globals ours starts at 101ab180 like retail; the old -96 (d3dxtok_vs) is gone. cpreprocessor.obj .bss itself is align 8.
- .bss align(128) (PINNED): retail dpvsScene 101ae580, rgp 101d0b00, rg 101d4d00, s_debugFrameGlob 101e4a00, scene 10678500, tess 106d3200, backEnd 1072da00, dxState 10764680 are 128-aligned; __declspec(align(128)) on definition + every extern reproduces it.
- .bss zero-init end group (PINNED): retail tail before CRT commons = s_vc_log, s_vc_logCount, r_logFileGlob, sunFlareState, dxState (all `= 0`), then infoValue, q_shared swap fn pointers (1076a808..), registeredFontCount (1076a82c), alwaysfails (1076a830), lastScreenShotNumber (1076a834), ..., GetRefAPI `re` (1076a880, 432 B; ours used to be a file static after rgp). sunFlareState sits between rb_logfile and rb_state there, so its home TU is after rb_logfile (rb_sky used).
- r_mode, r_displayRefresh: retail slots 101ce688/101ce7fc inside the r_dvars pointer block (PINNED, 4 refs each).
- Unreferenced retail .bss gaps still open: 28 B CRT before s_world (after a_cmp static 101ae268), 8 B before s_world (101ae280), 4 B after s_world, 12 B after rgl, 2 dvar slots in r_dvars (101ce660, 101ce6f4). Each upstream byte here moves the 128-aligned chain (dpvsScene needs ours debugGlobals to end past 101ae500).
- PINNED 2026-11-24 (gfx/h4): a used static that only forwards to another used static still gets its own copy (inlined body) at its definition: rb_state 1003c0f0 = wrapper of 1003c0d0.
- PINNED 2026-11-25 (gfx/m1): a byte return with no xor/normalize (`setne al; ret`, `mov al, [Bool field]; ret`) means the retail return type is Bool, not bool. Fixed R_CanRecoverLostDevice, RB_MaterialUsesAmbientLighting; R_ScenePointLightsEnabled (bool) matches as `return int_dvar;`.
- PINNED 2026-11-25 (gfx/m1): under LTCG a callee's register assignment follows its body, not parameter order (RB_PackGridKey swap: identical). But the caller loads register args right to left, so a caller that loads the two arg registers in the wrong order is fixed by swapping the callee's parameter order (R_DrawPointLightSurfs -> R_RenderSceneNormal matched, callee unchanged).
- PINNED 2026-11-25 (gfx/m1): file offset 0x10c204 differs on every build (d1, 9c, 1b, d9, 68 ... over identical-code builds), so same-offset carries +-1 build noise; compare so with that byte excluded before rejecting a change for a 1-byte drop.
- PINNED 2026-11-25 (gfx/m0): `#pragma optimize("p", on)` signature = each float assignment stored and reloaded (`fstp [t]; fld [t]` for a scalar used several times, array terms stored as soon as computed). RB_TessSunBillboardDx7 under p reaches retail size 494 (was 512). R_CubemapLighting is NOT p (matches without it once yCoord is inside the x loop).
- PINNED 2026-11-25 (gfx/m0): a loop-invariant value computed in retail right after an inner loop's guard (`test width; jle` then the work) was written inside the inner loop in source and hoisted (R_CubemapLighting/ForDir yCoord).
- PINNED 2026-11-25 (gfx/m0): .reloc size follows code layout (page counts); moving a block of code by 16 B changed .reloc 0x175dc -> 0x175f8 and cost 47k so. A .text-exact change can still lose so through .reloc.
- PINNED 2026-11-25 (gfx/m0): x87 term order of a float sum follows the source only when the sum is built with separate statements (`float d = a*b; d += c*e; d += ...; return d;`). A single `a*b + c*e + f*g` expression is re-ordered by our compiler (element 0 first / descending), so retail's order there means the original was written statement by statement. Fixed 10 r_dpvs functions at once (the plane distance helpers and every inliner).
- PINNED 2026-11-25 (gfx/m1): R_AddDrawSurf 10024380 takes (entIndex, material, lmapIndex, surface) in source order; LTCG then passes material in eax, entIndex in ecx, lmap in esi, surface on the stack. A test on a reread `*surface` keeps the type value unfolded where the sum uses a local copy of it.
- PINNED 2026-11-25 (gfx/m0): .reloc size = sum over 4 KB pages of (8 + 2 * entries rounded up to even). So one reloc more or less only changes the size (by 4) when it flips a page's entry count parity. Retail 0x135dc / 38356 entries; gfx/one base has 38358 entries but the same size. Any .reloc size change shifts everything after it, about 35-47k so. Tools: /tmp/relocpages.py (per-page counts, two dlls), /tmp/relocfn.py (count in a range).
- PINNED 2026-11-25 (gfx/m2): R_DX_STRING stringizes after macro expansion, so a macro inside an R_DX_CALL argument shows up expanded in the log text. Retail's "FloatAsInt( &bias )" text means a real function call. rb_state uses rb_fog's FloatAsInt (made extern). A static or inline copy in rb_state adds an uncalled copy (.text +0x10).
- HYPOTHESIS 2026-11-25 (gfx/m2): small-helper inlining in r_material_load_obj is decided per call site, and no simple rule found yet. Call counts (retail = ours unless marked; columns are calls to Com_MatchToken / Com_Parse / Com_ParseExt / Com_UngetToken / Com_ScriptErrorDrop; Com_ParseExt calls include inlined Com_Parse bodies):
    fn | retail size MatchToken Parse ParseExt UngetToken ScriptErrorDrop | ours size same
    Material_MatchToken                |   17 1 0 0 0 0 |   17 1 0 0 0 0
    Material_ParseIndex                |   73 2 0 0 0 0 |   73 2 0 0 0 0
    Material_ParseNamedIndex           |   90 3 0 0 0 0 |   90 3 0 0 0 0
    Material_ParseStateValue           |  163 0 0 1 0 0 |  163 0 0 1 0 0
    Material_ParseRuleSetConditionTest |  220 1 0 0 0 0 |  220 1 0 0 0 0
    Material_ParseRuleSetValue         |  375 2 0 1 1 0 |  375 2 0 1 1 0
    Material_ParseRuleSet              |  517 2 0 1 0 0 |  517 2 0 1 0 0
    Material_LoadPassStateMap          |  161 2 0 1 0 0 |  161 2 0 1 0 0
    Material_ParseStreamIndex          |   89 2 0 0 0 0 |   89 2 0 0 0 0
    Material_LoadPassVertexDecl        |  587 5 1 2 0 1 |  586 5 0 3 1 0  *
    Material_ParseArrayOffset          |  103 2 0 0 0 0 |  103 2 0 0 0 0
    Material_ParseSamplerSource        |  211 1 1 1 0 0 |  211 1 1 1 0 0
    Material_ParseVector               |  281 2 0 2 0 0 |  281 2 0 2 0 0
    Material_ParseConstantArrayOffset  |  271 2 0 1 1 0 |  271 2 0 1 1 0
    Material_ParseConstantSource       |  358 1 1 1 0 0 |  358 1 1 1 0 0
    Material_ParseShaderArgumentArray  |  285 1 1 1 1 0 |  285 1 1 1 1 0
    Material_ParseShaderArgument       |  164 1 0 0 0 0 |  165 1 0 0 0 0
    Material_DefaultShaderArgument     |  984 3 0 1 0 0 |  984 3 0 1 0 0
    Material_LoadPassShader            |  266 0 0 2 0 0 |  266 0 0 2 0 0
    Material_LoadPassVertexShader      |   75 1 0 0 0 0 |   75 1 0 0 0 0
    Material_LoadPassPixelShader       |   75 1 0 0 0 0 |   75 1 0 0 0 0
    Material_ParsePassOptionDx7        |  311 3 0 1 0 1 |  311 3 0 1 0 1
    Material_ParseTextureArgumentDx7   |  393 2 0 1 0 0 |  393 2 0 1 0 0
    Material_ParseTextureArgumentsDx7  |  165 3 0 0 0 0 |  165 3 0 0 0 0
    Material_ParseTextureFunctionDx7   |  316 0 0 1 0 0 |  316 0 0 1 0 0
    Material_LoadPassTexCoordDx7       |  364 6 1 1 1 0 |  364 6 1 1 1 0
  Only LoadPassVertexDecl differs (*): retail calls Com_Parse at its 3rd parse site and inlines Com_UngetToken; ours inlines all 3 parses and calls Com_UngetToken. Com_Parse stays a call in ParseSamplerSource, ParseConstantSource, ParseShaderArgumentArray and LoadPassTexCoordDx7 in both builds. Com_UngetToken stays a call in ParseRuleSetValue, ParseConstantArrayOffset, ParseShaderArgumentArray and LoadPassTexCoordDx7. Checked and ruled out as the rule: helper size (same helper is inlined in one caller and called in another), caller size (inlined in big and small callers alike), and call order. Unmatched callers (LoadTechniqueDx9/Dx7, LoadPassSamplersDx7, LoadTechniqueSet) are not in bind.json and are missing from the table.
  Unbound callers (retail starts from int3 boundaries, same columns): LoadTechniqueDx9 1001b810 595 B (ours 600), LoadTechniqueDx7 1001ba70 580 (589), LoadPassSamplersDx7 1001b360 774 (801), LoadTechniqueSet 1001c010 556 (557), LoadPassStagesDx7 1001b670 323 (339), LoadPassDx7 1001b7c0 65, LoadPassDx9 1001aaa0 71, LoadPassOptionsDx7 1001acb0 97 (91), ParseEmptyFunctionCall 1001aaf0 68 (75). The helper call profile is identical in all of them; only LoadPassVertexDecl differs. So with Com_MatchToken noinline, our inlining of the other helpers already equals retail everywhere. The t3 question (why retail keeps Com_MatchToken out of line in ParseRuleSetValue, VertexDecl and TechniqueDx9/Dx7 but inlines it at 3 loop sites) cannot be answered from call profiles.
PINNED 2026-11-25: bindcheck extent blind spot: a private static whose name is duplicated across objects (a_map/a_cmp _strncnt) is missing from cmp, so _memcpy failed 'extent' though bytes and placement equal retail. New unnamed_gap rule (static bytes+relocs equal, closed, following symbol placed alike) binds _memcpy and 26 dependent CRT fns (+8716 library B), zero lost.
- PINNED 2026-11-25 (gfx/b3, RB_InsertGridVisLog): a global reloaded after each store through an unrelated pointer comes from a plain (non-volatile) reference local bound to it (`T *&p = g;`): MSVC 7.1 /GL then treats g as address-taken and aliased by the stores. A volatile ref gives the reloads but flips the SIB operand order.
- PINNED 11-25 (retail 1000d200 disasm): Image_Register enters name in esi, imageTrack in eax (copied to edi at entry), semantic on the stack ([esp+0xc] read with mov bl). `image` lives in edi and is copied to ebx only for Image_LoadFromFile. Ours (1000d1d0, 0x5a vs 0x5e): imageTrack arrives in edi, image in ebx, `push ecx` frame slot. Same statements; register convention only.
- PINNED 2026-11-25 (gfx/lc, lane C): LTCG register parameters follow the callee's own colouring. A parameter arrives directly in a callee-save register R (esi/edi/ebx, R not pushed) only when R holds nothing but that parameter in the whole callee. If any other value is written to R, the parameter arrives in eax/ecx/edx and is copied (`push ebx; mov ebx,eax`), or stays on the stack when its first use is late. Lab /tmp-style 2-TU test: `fA(a,b)` with `a` read-only across calls -> a in edi, no push; `fB` that reassigns `a` -> a in ecx + `mov esi,ecx`. So fix the register that gets written, not the parameter order: the convention follows.
- PINNED 2026-11-25 (gfx/lc): an opaque callee changes the caller. With a known small R_Error body LTCG keeps rgp.world cached in ebx across the call (ebx written -> param copied); a callee it cannot see through forces the reload retail has. Any lab must use the real callees.
- PINNED 2026-11-25 (gfx/lc): `a[code - K].f` with `code` held in a callee-save register is folded to `imul code,code,size` + displacement base-K*size, which writes the register (push + copy, rule above). A named index (`int lightIndex = code - 17;`) gives retail `lea eax,[ebx-0x11]; imul eax,eax,0x44` and leaves code in ebx. RB_GetCodeImage: tuprobe body equals retail except the esi/edi swap of image/samplerState (open, not decl order/default-case order/static).
- PINNED 2026-11-25 (gfx/lc): predictor `workspace/work/tools/tuprobe.sh SYMBOL TU.cpp [TU.cpp...]` compiles the TUs with the real flags, LTCG-links them alone (/FORCE:UNRESOLVED, ~2-8 s) and prints SYMBOL. With the TUs of every callee it reproduces the full-build body (RB_GetCodeImage: rb_shade alone = full build byte for byte). Limit: Image_Register with r_image + r_image_load_obj + r_init (+ all callers) gives retail's convention (imageTrack eax->edi, no push ecx), one `mov ebx,edi` short, while the full build has imageTrack in edi and a padding `push ecx`: some TU outside that set flips it (bisect with prebuilt objs next).
- PINNED 2026-11-25 (gfx/ld): retail has one FloatAsInt (com_math.h inline, const float * param, 100017f0); rb_fog/rb_state use it. RB_DrawLines3D frame 0x8c = KisakCOD locals (xyz[2][4], offset[2][2], v[2]); the double stateBits store comes from two volatile stores of values computed off one non-volatile read.
- PINNED 2026-11-25 (gfx/ld): retail "Viewport is NULL\n" (1019913c) is the dead else of RB_UpdateViewport: `if (RB_GetViewport(&viewport)) { viewportIsNull = 0; RB_SetViewport } else { log; viewportIsNull = 1; }`. RB_GetViewport always returns true, LTCG inlines it and drops the branch (body 0x65 = retail), the literal stays. Explains the otherwise never-set dxState.viewportIsNull. so 1623122 -> 1625758, .text/.reloc exact.
- PINNED 11-25 (gfx/la, tuprobe BASE + fdiff 0 lines): retail RB_FitDirectionalLight computes error intensity inline as one expression through `const float *color = error[i]` (blue, red, green order) at both sites; no helper function (a helper in any linkage leaves a 32 B uncalled copy).
- PINNED 2026-11-25 (gfx/lc): predictor `workspace/work/tools/tuprobe.sh SYMBOL TU.cpp [TU.cpp...]` compiles the TUs with the real flags, LTCG-links them alone (/FORCE:UNRESOLVED, ~2-8 s) and prints SYMBOL. With the TUs of every callee it reproduces the full-build body (RB_GetCodeImage: rb_shade alone = full build byte for byte). Without BASE the other TUs are opaque, so list every callee TU (Image_Register with r_image + r_image_load_obj + r_init alone gives a false retail-like body). With `BASE=<abs path of a build dir>` it links every other TU from that build's prebuilt /GL objs (link line from its build.log, no /DEBUG) in ~10 s: Image_Register then equals the full build (push ecx, imageTrack in edi) and the whole .text equals the gfx-one build at every non-relocated byte (0 diffs outside base relocations). Args `universal/x.cpp` build with the engine flags (e.g. q_parse). Use BASE mode for every probe; the base build must be from the same source except the probed TUs.

- PINNED 2026-11-25 (gfx/lc, tuprobe BASE + q_parse): with Com_MatchToken noinline removed, our LTCG inlines it only at call sites inside loops (RuleSetValue ";" loop exit, VertexDecl x5, TechniqueDx9/Dx7 "}" in the pass loop, LoadPassSamplersDx7 x2); every non-loop site (ParseIndex, ParseNamedIndex, RuleSet, the RuleSetValue passthrough) stays a call. Retail inlines only the 3 loop sites that are unconditional in the loop body (the "," separators and the sampler texture/[/= tokens), and keeps the loop-exit and `||`-second-operand loop sites out of line. Not the cause (probe, call profile unchanged): ";" moved out of the loop (for(;;) + break), definition order, Com_MatchToken body written with an inverted test, TechniqueDx9 loop as goto, a non-Com_Parse token read in TechniqueDx9.
- PINNED 2026-11-25 (gfx/lc): Material_InitPassOptionsDx7 with `unsigned int index != 5` gives retail's inlined copy in LoadPassOptionsDx7 exactly (push ecx; push ebx; mov ebx,eax; xor ecx,ecx; xor eax,eax; jmp; [eax+table+4] index loop to 0x28; stores of cl; then error/finished stored from cl). The 11-24 "identical bytes" note looked at the standalone Init only. Left in LoadPassOptionsDx7: retail tests `error` from memory at the loop top on the first pass too (ours rotates the loop and skips it), the error/finished slots are swapped (+6/+7) and the return is int (`xor eax; test cl; sete al`).
- PINNED 11-25 (gfx/la): RB_SetupPassDx7 Dx7 sampler switch needs `default:` jumping to a different label than case 0/1 (goto past the loop) for retail unbiased 0..5 jump table; with `default: break` MSVC biases it to 2..5 (two fewer .reloc entries).
- PINNED 2026-11-25 (gfx/ld, client-1.0 com_math.cpp form): `((-angles[YAW]) * 0.017453292519943295f)` keeps fchs + the +DEG2RAD dword constant; without the inner parens the front end folds to a -DEG2RAD constant. AxisToAngles 0x13f and AxisToSignedAngles now match, bind 2961 -> 2963, so 1625758 -> 1626295.
- PINNED 2026-11-25 (gfx/ld): string literals of one function land in .rdata in reverse source-text order, independent of block layout. Material_ParseShaderArgumentArray: `if (first < E) goto parseRows; warn "row index..."; return false; parseRows: ...` keeps retail's layout (0x11d, warning block last) and puts the literal first in source: 101952f0 step gone, so 1640236 -> 1640363.
- 2026-11-25 (gfx/ld) float pool 1019bc80..1019bf60: same constants, different order; first-referencing functions do not follow address order in either binary (LTCG pools in codegen order). Open.
- 2026-11-25 (gfx/ld) float pool 1019bcb4 divergence, HYPOTHESIS level: ours pools InfinitePerspectiveMatrix's constants (-0.99950027 from the folded -zNear * k, 0.99950027, 0.017453292f, 90) and then RotationToYaw's 57.29578 right after the 2.0 constant. Retail pools Vec3UnpackUnitVec and the jpeg dct constants there; its InfinitePerspectiveMatrix+RotationToYaw group comes after R_AabbNeedsChildClipping's 0.25, and its DEG2RAD comes right after FFT_Init's pi/128. RotationToYaw follows InfinitePerspectiveMatrix in both binaries even though nothing calls it, which fits a per-module codegen order rather than a pure call-graph walk. Naming each constant after its lowest-address reference is misleading for constants shared by many functions (2.0 has 13 users). The only root is GetRefAPI (roots.txt). Callers of InfinitePerspectiveMatrix are the same in both (r_scene x2, RB_Benchmark3D). Not resolved.
- PINNED 2026-11-25 (gfx/ld): a string literal shared by two TUs lands in the .rdata string block of the first TU (link order) whose SOURCE spells it; literals arriving only through LTCG cross-module inlining stay with the defining TU. Ours spells "MatchToken: %s != %s\n" in r_material_load_obj (hand-expanded Com_MatchToken), so it sits at 1019581c; with those sites written as Com_MatchToken calls it moves to q_parse like retail (1019b8f4). Retail's 3 r_material_load_obj refs (10018851, 1001988b, 1001b652) are inlined Com_MatchToken copies.
- 2026-11-25 (gfx/ld): InfinitePerspectiveMatrix prototype position (r_scene, rb_backend) has no effect on the float pool order (TRIED).
- PINNED 2026-11-25 (gfx/ld, mtprofile.py): Com_MatchToken call counts per run of unmatched r_material_load_obj functions, given as retail / base (noinline, hand-expanded sites) / noinline off with every site a call. RuleSetCondition+RuleSetValue 3/4/2. LoadPassVertexDecl 5/5/0. CodeSamplerSource_r 1/2/2. ParseVector+ParseLiteralVector 2/3/2. ParseCodeConstantSource_r+ParseConstantSource 3/4/4. LoadPassSamplersDx7..LoadTechniqueDx7 4/8/0. ShaderArgument(s), SetPassShaderArguments, EmptyFunctionCall and TechniqueSet are equal in all three. Whole region: retail 69 calls, base 77. So retail inlines 8 call sites that base keeps out of line, beyond the hand-expanded ones, including sites in the recursive _r loops. That corrects the "only 3 loop sites" note above. Our noinline-off build inlines 16 more than base.
- PINNED 2026-11-25 (gfx/ld): across the whole DLL, retail has 5 calls to Com_UngetToken and 6 to Com_Parse; ours has 6 and 5. LoadPassVertexDecl alone accounts for both: retail keeps the source-token Com_Parse as a call and inlines Com_UngetToken. Neither source order nor statement split of those sites changes our choice (TRIED).
- PINNED 2026-11-25 (gfx/ld, c2 decompile + inlprobe.sh): LTCG inline predicate, see client-recon msvc71-c2.md "LTCG inliner". It uses a per-caller budget of clamp(2 * caller instrs, 1000, 35000). Sites are walked in IL order. A site is rejected if callee instrs exceed the remaining budget and 40. Otherwise a cost-versus-site-count test decides. An inlinee's own sites get budget / remaining sites. Ours, LoadPassVertexDecl with Com_MatchToken inlinable: Com_UngetToken is rejected at the loop-exit count 11111112, while every body site (counts 9.2e8..1e9) is taken; retail takes Unget and rejects the body MatchTokens. DISPROVED 11-25 (gfx/vdecl2): retail's flow graph comes from the inner insertion loop shape, see the VertexDecl entry below. Ours, LoadPassSamplersDx7: the nested Com_MatchToken inside Material_MatchToken is taken with share 88 >= 81 (616 / 7 sites); retail rejects it. One more remaining site in retail (616 / 8 = 77) would explain that, but not the ";" call at budget about 434.
- PINNED 2026-11-25 (gfx/lf): Rich lib entries match retail only with VS2003 PlatformSDK/Lib import libs (User32 = Implib 2067, Kernel32/Gdi32/AdvAPI32 = 2179, Uuid = C 2179) and lib order d3d9 d3dx9 DxErr9 ddraw kernel32 user32 gdi32 advapi32 uuid. Rich lists ids in reverse first-use order. Retail Rich area is 16 B longer (24 zero bytes after the key vs 8), so e_lfanew 0x128 vs 0x118 even with equal 15 entries. Region map: docs/nontext_map.txt.
- PINNED 2026-11-25 (gfx/ld, c2inl/hl3.sh): inline cost formula and constants are in msvc71-c2.md. Back-solved retail LoadPassVertexDecl:
  - Unget is inlined, so its site count is > 1.08e8.
  - Every body MatchToken is a call, so the first one runs < 3.32e8.
  - The dest-token Com_Parse is inlined (> 4.0e7) and the source-token Com_Parse is a call (< 4.0e7). The 4 tests between them leave a factor of 0.956, so the retail body count is about 4.0e7..4.2e7, while the exit block runs > 1.08e8.
  - Ours gives body 9.2e8..1e9 and exit 1.1e7 (exit edge 1/90, body x10).
  - DISPROVED 11-25 (gfx/vdecl2): the outer loop CFG is not the cause; the inner insertion loop shape changes the counts (next entry).
- PINNED 2026-11-25 (gfx/vdecl2, tuprobe BASE s9 r_material_load_obj + r_material + universal/q_parse, commit ec6cefd6): retail LoadPassVertexDecl inline choices (source Com_Parse a call, Unget + ErrorDrop inlined) come from the insertion sort written as the CoD4/KisakCOD for loop `for (index = count; index > 0 && routing[index-1].source >= source && (routing[index-1].source != source || routing[index-1].dest >= destination); --index)`. Our while+two-break form gives ours. The freed budget then inlines Material_BuildVertexDecls (single caller, retail calls it): noinline on it. Result: code = retail except .rdata string drift, slot 0x250, relocs 16 = retail. Lesson: inner loop shape changes caller site counts; try reference loop shapes before outer-flow theories. NOTE: workspace/work/tools/vdprofile.sh passes gfx_d3d/r_material_load_obj.cpp, which tuprobe ignores (only universal/ slash paths are compiled), so its probes measured the BASE TU; vdprofile-based TRIED results (gfx/ld rounds 3-6) are suspect.
- PINNED 2026-11-26 (retail 10014ccb push 0x101932d4): R_RegisterLightDef lists loaded defs with "  %s\n" (two spaces), not "%s\n". Fixes the bind of that literal: gate loss on R_ImageList_f/Material_ParseTextureFunctionDx7 gone, release so 1772615.
- PINNED 2026-11-26 (retail 10028120): R_ResetShadowCookies is memset(&shadowCookieGlob, sizeof, 0) (value/size swapped, size 0): the intrinsic leaves only the dead edi/ecx/eax setup. MATCH, so 1772922 -> 1773058.
- PINNED 2026-11-26: the +16 drift 0x10002db0-0x100079d0 closes with R_LoadSurfaces under #pragma optimize("y", off) (1018 -> 1000 B, fits 1008) plus R_PortalClipPlanes 'volatile double nearest' (1418 -> 1426, fits 1440). Release 1779733 -> 1795123. Function bytes of both stay unmatched; offsets now retail.
2026-11-26 PINNED: Material_FixupBinary volatile set (602) + LoadBinary optimize(s) with volatile length/name (165 in 176 slot): release 1795153 -> 1795198.
2026-11-26 PINNED: mtok patch + VertexDecl volatile token/count (577 in 592 slot): MatchToken literal now in q_parse, release 1795198 -> 1819347.
- PINNED 2026-11-26: function-local static tail at 1076a834.. (after alwaysfails): retail order = screenshot counter (a834), Info_ValueForKey statics, ..., com_math a85c, r_scene a860, r_model a864-a874, r_scene a878, one unreferenced slot a87c, r_init a880+. Ours lacked a834 (placeholder q_sharedUnknownTail now fills it) and a87c (open; commons ___mblcid.. still 4 short).
- PINNED 2026-11-26: render command table ids: 6 SetStencilRefValue, 7 StencilPlanes, 8 SetClipPlanes, 9 SetShadowCookie, 30 Points, 31 Lines, 32 Triangles (front-end R_GetCommandBuffer ids).
- PINNED (11-26, dfs_gfx oracle): gfx float pool order = first-user LTCG compile (F) order, no exceptions in 141 constants. A pass walks objs in reverse link order, each obj in reverse source order; a dead `if (0) f()` stand-in to a callee not yet emitted in that pass pushes the caller one pass later.
- PINNED 2026-11-26: x87 sum term order follows statement form, not operand spelling. When retail adds the terms in an order c2 will not produce from one expression, write it as a running sum in retail term order (`x = a*b; x += c*d; out = x + e*f + g;`). Matched RB_TransformPointClipXY; earlier R_TransformRigidVertexDx7 term order. Reorders in one expression never change it.
- PINNED 2026-11-26: an address-taken parameter keeps the stack convention (`fld [esp+4]`); retail's register-param + spill (`push ecx; mov [esp],eax; fld [esp]`) comes from copying the param into a local first and taking the local's address (FloatFromBits).
- PINNED 11-27: a self-recursive tail call that MSVC turns into a loop can duplicate the loop head at the back edge; a labelled dead self-address use inside the function ('if (0) { void *volatile p = (void *)fn; }') stops the duplication and keeps plain stack args (Material_CodeSamplerSource_r, Material_ParseCodeConstantSource_r).
- PINNED 2026-11-27: the I_sqrt wrapper costs one leaf-peel pass (I_sqrt -> sqrt); a caller that retail compiles a pass earlier spells (float)sqrt directly (R_WaterNormalMap, 127.5 pool slot).
- PINNED 2026-11-27: LIBCMT member order follows the LTCG compile (F) order of the first caller of each CRT entry (SinSquaredDeg sin, InfinitePerspectiveMatrix tan, vectosignedyaw atan2); retail compiles SinSquaredDeg after vectosignedyaw.
- 2026-11-27 PINNED unroll-anchor lever: in a 4x-unrolled copy loop, writing both sides as base[index].field (no per-iteration pointer locals) anchors the loop pointers on iteration 1 like retail (R_CreateWorldVertexBuffer exact).
- PINNED 2026-11-27: a size-blocked near-match (probe few lines but a few bytes short of retail's slot) lands with a labelled volatile stand-in that adds exactly the missing bytes: volatile store on an RMW (+4: or [m],r -> mov/or/mov) or a volatile re-read of a float operand (+3). XModelReadSurface walk, RB_ProjectParticleCloudAxis.
- 2026-11-27 PINNED (build): in r_texturemem the TU's string literals come out in caller-first order (R_AvailableTextureMemory strings, then R_VideoMemory with inlined Drastic "static"/"dummy"). A literal used only in a dead store or an out-of-line callback lands last. A labelled `if (0)` use inside R_VideoMemory before the Drastic inline puts "NULL device" at retail 10197600 (release +30).
- 2026-11-28 PINNED: filter tap constants start at codeConsts[35] (RB_SetFilterConstants). Lever: diff reloc immediates into .bss (opcls.py) find wrong array indices that a register-only diff hides.
- 2026-11-28 PINNED lever: a chain of bool steps written as separate 'if (!f()) return 0;' lines ending 'return 1;' reproduces retail's fail block right after the first test; '&&'/'||' chains or 'return f() != 0' tails put it at the end (Material_LoadPassDx9/Dx7, +344).
- 2026-11-28 PINNED lever: when retail computes a flag from a value it also keeps in a register, spell the test as a fresh read of the global field, not the local (RB_SetVertexData, +156).
- 2026-11-28 PINNED: Material_CreateShader clears FP exceptions with inline 'fnclex' after D3DXCompileShader (retail 0x2c1, exact).
- PINNED 2026-11-28 (R_BuildShadowCookieList): a store retail emits only on a loop's normal exit edge, skipped by breaks, comes from 'for (...; cond || (x = v, false); ...)'; 'if (i == N) x = v' after the loop adds a cmp.
- PINNED 11-28 (gfx): an x87 copy (fld a; fld b; op; fxch; fstp; fstp) where ours does an int mov copy comes from an initialized local array (float up[2] = { a, b op c }) then element stores; scalar locals and float casts keep the int copy.
- PINNED 11-28 (gfx): an inlined bool helper whose caller tests the raw int (no setne/test cl) is written 'if (x) return true; return false;', not 'return x;' or 'return x != 0;' (R_ScenePointLightsEnabled, R_SceneDynamicShadowsEnabled).
- PINNED 11-28 (gfx): byte-packing written with '4 *' multiplies instead of '<< 2' changes MSVC's byte-op choice and order (RB_PackGridKey exact).
- PINNED 11-28 (gfx): LTCG custom conventions depend on parameter declaration order; reordering a static helper's params changed which args go on the stack and fixed the caller's size (R_TransformRigidVertex). Earlier 'regs follow use, not order' holds only when all params already fit in registers.

## 1.3 gfx DLL vs our 1.0 source (2026-11-29, PINNED by tool)
`~/gfx_tools/scripts/find13.py` (reloc + rel32 call masked, padding stripped) on our 1.0 release build (so 1829207):
3701 of 3985 fns (818 KB) are found byte-equal in retail 1.3 gfx_d3d_mp_x86_s.dll; 141 match 1.0 only (39 KB:
1.3 source or LTCG changes); 142 match neither (the 1.0 residue); 1 matches 1.3 only (64 B). 1.2 and 1.3 have the same
section sizes (.text 0x10a570). So one source tree covers most of 1.3; a 1.3 target starts from this tree.

## 1.3 build (gfx/13, 2026-11-29)
Switch: `GFX_VERSION=13` make variable -> `/DGFX_VERSION=13` (closed.mk); unset = 1.0. Build `~/gfx_tools/scripts/release13.sh`
(obj dir build/codex_boundsoutside_1016_13), score `so13.py DLL [anchor]`. Map our fns to 1.3: `map13.py MAP DLL` (out ~/gfx_tools/g13/map.txt).
- PINNED: 1.3 R_RegisterDvars adds `r_smp_backend` = RegisterBool(1, 0x2000) between r_skipBackEnd and r_norefresh (name SUPPORTED by KisakBlack).
- PINNED: 1.3 refimport_t = 181 slots: Dvar_FindVar after Sys_LoadingKeepAlive (+4), and 1.0 slot113 becomes 12 thread slots
  Sys_IsSecondThread..Sys_SetEventD (order and names from the SHA-identical 1.3 client CL_InitRef / oc com_math.h). 1.0 slot113 sits where
  1.3 has Sys_IsSecondThread (same common.obj forwarder position 100623e0): SUPPORTED that slot113 = Sys_IsSecondThread.
- PINNED: 1.3 common.obj forwarders after Sys_IsMainThread: IsSecondThread (jmp), ResumeThread(int), CreateThread(fn).
- PINNED: new r_init fn at 1.3 10013040 (64 B, between R_InitModelDObj and R_Init): Printf "Trying SMP acceleration...",
  if (!ri.Sys_CreateThread(10034370)) ri.Error(0, "Failed to create render thread"), Printf "...succeeded." (Kisak: R_InitThreads
  with R_InitRenderThread inlined). Thread main 10034370 is new in rb_backend (setjmp on Sys_GetValue(2), loop on thread events);
  1.3 refexport gains this init fn after UpdateEffectsNonBolt.
- PINNED: RB_IsGpuFenceFinished sits at 1.3 10013380 in r_init (after R_TrackStatistics), GetRefAPI after it.
- .data: raw size equal; bss grows 0x253e00. HYPOTHESIS: a second GfxCmdArray (s_cmdList is 0x249d88) for SMP double buffering.
- Score: 1.0 build vs 1.3 = 38.947%; first GFX_VERSION=13 build (dvar + ri slots + forwarders) = 40.848%.
- Drift profile (1.3 minus ours): r_dvars +32, r_init +464 (StoreDirect3DCaps, CreateDynamicBuffers, ReleaseDynamicBuffers,
  CreateDevice, new SMP init, GetRefAPI, RecoverLostDevice/R_Error), r_rendercmds +~300, total .text +0x4e0.
- PINNED 1.3 render thread 10034370 (setjmp on Sys_GetValue(2), "Error in renderer", WaitEventB/EventAPending/ClearFlag/SignalCWaitA loop)
  and frame helper 10034350 (RB_ExecuteRenderCommands, Sys_SetEventD, RB_EndFrame); R_InitThreads 10013040 tests Sys_CreateThread as a bool (test al).
  Built as RB_RenderThread/RB_RenderFrame/R_InitThreads (names unconfirmed): 41.079%.
- PINNED 1.3 refexport (108 slots, REF_API_VERSION 60): R_InitThreads after UpdateEffectsNonBolt; tail = SyncRenderThread, AbortRenderCommands,
  RB_IsGpuFenceFinished (client SyncGpu), getter returning dx+0x2d60 (gpuSyncDelay; client CL_SyncGpu wait limit), R_SetLodOrigin.
  RB_AdaptiveGpuSyncWait/RB_GpuWaited leave the table.
- PINNED 1.3 DxGlobals grows 0xc after flushGpuQuery (0x2d5c): 0x2d60 delay, 0x2d64 flushGpuQueryIssued (byte), 0x2d68 frame pointer
  (RB_EndFrame InterlockedExchange(&it, backEndData); RB_IsGpuFenceFinished returns 0 while it equals global 101da9e0), 0x2d6c/0x2d6d two caps
  Bools (Caps >>10, >>26), 0x2d70/0x2d74 unknown ints, then anisotropy... +0xc. Field names/types of the new ones not pinned: open.
- PINNED 1.3 r_init critical sections: GetRefAPI first calls InitializeCriticalSection(101d7ea0); uncalled helpers 10013ad0 (init),
  10013ae0 Enter(index), 10013b00 Leave(index), CRITICAL_SECTION array at 101d7ea0 (count not pinned). Not built yet.
- 1.3 RB_ExecuteRenderCommands 100340f0: same flow plus 0x10 larger; R_StoreDirect3DCaps sets hasTransparencyMsaa=0 when a dvar (101ce6e4)
  integer == 1, else inlined CheckDeviceMultiSampleType.
- PINNED 1.3 GfxBackEndData = 0x249d74 (+8): tempSkinBuf/tempSkinPos move out of DxGlobals to +217c7c/+217c80 (after skinnedCacheVb), and the
  frame data is an array of 2 (R_CreateDynamicBuffers/R_ReleaseDynamicBuffers loop stride 249d74, first at 10438800). commands at +219d14.
  DxGlobals 1.3 = 1.0 + 0xc - 8. Built (cod2_defs.h + gfx_types.h + r_local.h all carry DxGlobals/GfxBackEndData copies: edit all three).
  Score dips 41.079% -> 40.863% but drift shrinks (r_init 400 -> 352 B, matched-in-place fns 320 -> 328); kept as retail structure.
- PINNED 1.3 globals 101d49cc (int, toggled ^1 per frame), 101d49d0/101d49d1 (bytes) sit between dx and ri; used by the r_rendercmds hand-off.
- Default build now always passes /DGFX_VERSION=10: `GFX_VERSION >= 13 ? a : b` in expressions needs the macro defined.
- PINNED 1.3 SMP state: 101d49cc smpFrame (frontEndDataOut = &s_backEndData[smpFrame]), 101d49d0 haveThreadOwnership, 101d49d1
  startedRenderThread (Kisak r_glob names). R_SyncRenderThread = handshake when started && !owned; R_ReleaseThreadOwnership 10021000;
  R_ToggleSmpFrameCmd 10021020; R_IssueRenderCommands hands off when r_smp_backend && r_smp_backend_allowed && !deviceLost.
  R_CreateDevice: Dvar_FindVar("r_smp_backend_allowed") -> D3DCREATE_MULTITHREADED, owns the thread, at the end releases it and
  Sys_ResumeThread(1). Built: 41.079% -> 43.885% (1ddf5db9).
- PINNED 1.3 critical section at 101d7ea0 sits in the r_jpeg data, right before r_jpegUnknown (hackSize moves 7ea8 -> 7ec0, +0x18 = one
  CRITICAL_SECTION). Defining it in r_jpeg.cpp puts it at the retail address; the r_init helpers (10013ad0..) and GetRefAPI init are built.
  .text drift falls to <= 336 B everywhere, but the meter reads 42.95% (only 10% of .text same-offset: small residual drifts dominate).
- R_CreateDynamicBuffers 1.3: unsigned loop index over the two frames gives the retail size (176 B) and address: 43.390%.
- PINNED 1.3 r_rendercmds order after R_InitRenderCmds (loops both frames' debugGlobals): R_ShutdownBackendData (loop, 10020de0),
  temp-skin reserve loop (10020e10), temp-skin free loop (10020e40), R_InitRenderThread (10020e80, inlined into R_InitThreads).
  R_Shutdown clears startedRenderThread after rg.registered. Built: 46.924%.
- PINNED 1.3 RB_IsGpuFenceFinished sits in r_init at 10013380 with the GetData test inline (80 B): 50.306%.
- PINNED 1.3 Material_Sort starts with an inlined R_SyncRenderThread; R_LockSkinnedCache always locks with 0x2000 (no gpuSync/lockType
  test); R_AbortRenderCommands no longer frees the temp skin buffer. r_init, r_material and r_rendercmds up to R_GetCommandBuffer now
  sit at retail offsets: 53.462% (6 commits edaa7c21..).
- Next drift: r_model -16 before R_SkinXModelSurface; r_rendercmds -64 before R_BeginDebugFrame (R_BeginFrame/R_EndFrame area).
- PINNED 1.3: the SMP state at 101d49cc/d0/d1 is the tail of DxGlobals (size 0x2de4), not a separate global: with it there, ri lands
  at retail 101d49d8 and vidConfig at 101d4cac. Fields smpFrame/haveThreadOwnership/startedRenderThread (Kisak r_glob names).
- PINNED 1.3 R_EndFrame: no RB_AdaptiveGpuSyncTarget, no temp-skin decommit, tail-calls R_IssueRenderCommands; R_EndDebugFrame syncs
  the render thread before RB_ExecuteRenderCommands. r_init, r_material, r_rendercmds now drift-free (0) end to end; the meter falls to
  49.06% only because the old r_model -16 no longer cancels later drift (r_staticmodelcache onward is gfx-13b's).
- PINNED 1.3 .data growth fully explained: g_skinBuffers[2] (0xa000 each, context-indexed), s_backEndData[2] aligned 128 at 10438800
  (s_debugFrameGlob 101eea00, s_cmdList 10438780 now at retail addresses). .data virtual size == retail 0x821bd4. .text is 0x30 short.
- PINNED 1.3 RB_ApplyLatePostEffectsCmd inlines RB_DrawPostDebug (1003102c..100310b3) and an uncalled copy stays at 10030d20: built as non-static __forceinline under GFX_VERSION >= 13, rb_backend gap there +112 -> -16 B (49.731% -> 50.357% on d75437ca).
- Open: our 1.3 RB_DrawPostDebug and RB_BlurShadowCookieCmd keep an 8-byte aligned frame / push ecx and call the debug draws; retail tail-jumps (jmp) with no frame. LTCG stack-alignment propagation from a callee; source cause not found.
- PINNED 1.3 RB_DrawSunCmd (1002fda0, 96 B) inlines RB_DrawSun (r_drawSun && sun.hasValidData, Set3D if 2D, query + sprite on sunFlareState[i]); 1.0 calls it. rb_sky keeps RB_QuerySunVisibility/RB_DrawSunSpriteForView static; a cross-TU __forceinline declaration in rb_backend is ignored.
- Our 1.3 build has 36 `and esp,-8` frames vs retail 18. The extra ones are RB_ExecuteRenderCommands and nearly every rb_backend -16 B gap (pic/sprite cmds, StencilPlanes, BlurShadowCookieCmd, DrawSunPostEffects/ApplyLatePostEffectsCmd, BlendSavedScreen, DrawPoints/Lines/Triangles, BeginView, DrawTextWithCursor, DrawSurfsCmd) plus rb_tess TessPoly/XModelSkinned/Rigid/Triangles. One shared cause, not found yet.
- 1.3 aligned frames: the extra aligners in ours (RB_TessPoly, RB_DrawPointsCmd, RB_TessTriangles...) have no 8-byte locals of their own; their only shared callee is RB_EndSurface, which is byte-identical in shape to retail 1003ad30 and does not align. Retail aligns RB_TestTransform (~10033d60) and R_WaterHkt (1002c8a3) where ours do not. HYPOTHESIS: ours hoists the alignment into callers instead of the self-aligning leaf.
- PINNED (diagnostic builds, reverted): the 18 extra 1.3 `and esp,-8` frames all come from r_water. Replacing the I_fround calls in R_WaterHkt and R_WaterNormalMap/HeightMap with (int) casts drops our aligners 36 -> 29 (Hkt alone) -> 17 (all); retail 1.3 = 18 with R_WaterHkt self-aligning (1002c8a3). Chain: cmds -> RB_EndSurface -> rb_shade -> RB_UploadWaterTexture -> water helpers. So in 1.3 the water helpers' double need stops at the leaf instead of being hoisted into every backend caller. Source lever not found yet (casts are not the fix: retail Hkt still uses I_fround, 1002c928).
- PINNED 1.3 R_WaterNormalMap (1002ca60) has the same I_fround qword temps as ours but frame sub esp,0x40 vs ours 0x44: ours pads to keep the caller-provided 8-byte alignment, retail does not care. Retail R_WaterHkt self-aligns. So in 1.3 the water helpers no longer get alignment from callers; cause still open.
- PINNED caller-side symptom: our 1.3 RB_ApplyMaterialImageOverride (rb_shade, calls RB_UploadWaterTexture) has push ecx/pop ecx padding and calls where retail 1.3 (10038d70) tail-jumps with no padding. Same alignment-propagation cause as the water frames.
- 1.3 R_PreSkinStaticSurface (1001f4a0, 480 B): bumping tempSkinPos first and taking variant = buf + pos - needed gives retail's in-place add and size; r_model drift 0, 47.672% -> 80.906%. Tried and inert: needed operand/ternary order.
- 1.3 RB_AdaptiveGpuSyncFinal = Kisak form (10033230): decay ClampNonNegative(delay - 20000) / 128 * 127 on an early fence, else Sleep(1) wait, abandon on negative elapsed, grow by elapsed / 32. RB_AdaptiveGpuSyncTarget is gone. rb_backend keeps an uncalled RB_IsGpuFinished (10033140) and a 1.0-body fence test (10033310, name unconfirmed RB_IsGpuFenceFinishedLocal). Gap group now size-exact.
- PINNED (diagnostic, reverted): with the asm kept but the double bias removed from the rounding in R_WaterNormalMap/HeightMap (fld x / fistp only), our 1.3 build has exactly 18 aligners = retail. So the trigger is the 8-byte bias local, not the __asm. Retail 1.3 keeps the same fld qword const / fstp qword [esp+x] copy without aligning, so in 1.3 that copy must be a form the alignment pass ignores (a compiler temp, not a named double). Bias as an inlined-helper double parameter: still 36. Retail call graph and RB_UploadWaterTexture frame (no and esp, no pad) are the same as ours.
- PINNED 2026-11-30 (c2 levels dump on our 1.3 link, ~/gfx_tools/g13/aln/alndbg13.sh + levels.py): the backend aligners come from I_fround being its own call-graph node (own 8-byte flag, level 2) when c2 computes alignment levels: R_WaterNormalMap (3 I_fround sites) L5 -> RB_UploadWaterTexture L6 -> RB_EndSurface/RB_*Cmd/RB_Tess* L7 -> and esp,-8 roots. A leaf self-aligns only when no level-7 root reaches it (c2 codegen path, per-fn option bit 11). Diagnostic (reverted): taking I_fround's address in r_water.cpp (address-taken callees do not count in levels) gives 15 aligners with R_WaterHkt (1002c7b3) and RB_TestTransform self-aligning, the retail 1.3 shape. Retail 1.3 has 18: retail aligners at 10001693, 10013083, 1001f8f3, 10026793, 1002ba63 have no counterpart in that diag build; so in 1.3 I_fround's level counts for those but not for the backend chain. Next: which 1.3 change removes the I_fround edges (or their levels) in water/backend only.
- PINNED 2026-11-30 1.3 aligner fix: R_WaterNormalMap rounds the normal through a 3-step loop (one I_fround call site instead of three; c2 does NOT unroll it, ours 368 B vs retail 400 B with three inlined roundings). Call sites, not loop weight, multiply the c2 alignment level, so NormalMap drops L5 -> L1, RB_UploadWaterTexture below the root threshold, and the whole backend chain stops aligning. Result: 18 aligners at exactly retail's 18 functions (same offsets up to R_WaterHkt 1002c8a3, which self-aligns as retail; RB_TestTransform also self-aligns). 1.3 same-offset 50.831 -> 50.894. NormalMap body itself still differs (retail passes water on the stack, frame 0x40; ours ebx, 0x34): next lead, plus the -0x20 drift after r_water.
- The 5 aligners lost in the address-taken diag were R_LoadWorld, R_Init, R_SkinXModel, R_ScreenShotCmd, R_SkinCachedVerticesForRenderer: their I_fround levels must count, so the fix had to be local to water, not to I_fround.
- PINNED 2026-11-30 1.3 drift after the aligner fix (map13): only two steps remain in .text: R_WaterNormalMap -32 (loop shape, above) and RB_RenderDrawSurfList -16 (retail frame 0x30, TRIED 5648); every fn after RB_DrawSurfsCmd sits at a constant +48. Retail NormalMap has three inlined I_fround (three bias qwords at esp+0x34/3c/44) yet its level stays low enough; the source form that gives three roundings with level <= ~3 is open (level rule: 3 sites x 2 - 1 = 5 is too high).
- PINNED 2026-11-30 1.3 R_WaterNormalMap: the three roundings are written as inline __asm in the function (fld value / fadd bias / fistp, each with its own const double bias, int result and float value local), not I_fround calls. No call edge, so NormalMap no longer lifts the backend chain level. Size 400 = retail, water args on the stack like retail, 18 aligners, r_water drift gone; 1.3 same-offset 50.894 -> 51.558. Left in the fn: water->N load placement (ebx) and dz*scale operand order (scale*dz spelling: no effect). Only drift step left in .text: RB_RenderDrawSurfList -16.
- PINNED 2026-11-30 (both builds): retail Image_LoadLightmapWeights has no I_fround call edge; its four roundings are inline __asm in the fn (same as 1.3 R_WaterNormalMap). With that, Material_FixupBinary frame 0x48 and Material_LoadBinary 176 B plain /O2 match retail.
- PINNED 2026-11-30 1.3 r_model skin block sizes (retail addresses): R_SkinXSurfaceBlended 1001eb20..1001ec75 is 16 B longer than ours because retail pads its inner blend do-while head (jmp + lea esp,[esp+0]); R_SkinXSurfaceBlendedDx7Sse starts 1001ec80 and is 416 B, i.e. our volatile 'remaining' stand-in only offsets the missing Blended pad. Fix both together (pad in Blended, drop the volatile) for zero drift. Blended's other diffs: R_TransformRigidVertex takes bone in eax and pushes [in+0x20],[in+0x30] (param order), and BlendSkinPosition x term loads in[0] first.
- PINNED 2026-11-30 1.3 R_SkinXSurfaceBlendedSse is an index for-loop (out[vertIndex]); retail frame 0x88 holds bone axis[2] at esp+0x70 and normalIn round-trips through esp+0x10. R_SkinXSurfaceSkinned keeps out in edi and passes it with 'mov ecx,edi' to all five skin calls.
- PINNED 2026-11-30 (gfx/13-e, R_AddBevelPlanes): a DpvsPlane* local that retail does not have (Mac locals) stops c2 from biasing the plane pointer (+4) and swaps fld/fmul of the coeff that FloatAsInt also reads; indexing planes[planeCount] directly with DotProduct gives retail's operand order. Check Mac locals for a missing pointer local before probing operand order.
PINNED (2026-11-30 gfx-b, 1.3 level dump + alnsim.py, 0 of 2205 nodes off): c2 placement aligns an L7 node only if it does not already carry 0x800; an L7 node first reached by an aligned walk ends 0x800|0x400 without and-esp (Image_LoadBuiltin, R_SetSunFromDvars). Root list 0x1087f4b4 is [next,node] pairs in definition order; address-taken renderer entry points are reached through _GetRefAPI's edge list in assignment order.
- PINNED 2026-11-30 (gfx-d): a local declared inside a macro's `do { } while (0)` block shares a stack slot with loop locals whose lifetimes do not overlap. Retail R_SkinCachedVertices/Dx7 keep the upload lock pointer in its own slot, so it was declared at function scope (frame +8, 1.3 0x36c in Dx7).
- PINNED 2026-11-30 (gfx/13-e, XModelReadSurface): advancing a byte walker through a typed pointer local (p = (T *)walk; use(p); walk = (byte *)(p + 1)) keeps retail's per-copy 'add reg,size' in the unrolled loop and the split RMW; 'walk += sizeof(T)' folds the adds into displacements.
- PINNED 2026-12-01 (gfx-a, gfxinl.sh logs): Material_LoadPassVertexDecl site counts. HEAD top-test form: loop-top Com_Parse 5e8 (the top count test is an ordinary if-arm x0.5, not a 1/90 exit), Unget 2.5e8, MT1 2.5e8 (cost 82, call = retail). Bottom-check form: Com_Parse 1.16e8, Unget and MT1 5e8 (MT1 cost 75, inlined). So retail needs exactly one more x0.5 branch above the strcmp than the bottom-check form has, with the bottom-check layout (jae to warn, `xor ebx,ebx; jmp top`, aligned heads). Returns inside the loop are not 1/90 exit edges here; every `||` test is x0.5. The nested budget share (budget / remaining sites) does not gate: share 77 < 81 instrs still inlined Com_MatchToken.
- PINNED 2026-12-01 (gfx-a): an extra short-circuit test in the exit condition halves the body sites below it: VertexDecl `strcmp(token, "vertex") || !*token` puts MT1 at 2.5e8 (call) and keeps the bottom-check 592 B slot. The added test still emits code (cmp/je), so retail has some other x0.5 branch there that leaves no code.
- PINNED 2026-12-01 R_LoadLightmaps (1.0 and 1.3 retail): the group index is a `short` (retail reads it with `movsx edx, word [esp+0x18]` at the loop head and before `s_world.lightmapCount =`, and stores `mov dx, word [esp+0x18]` to merge->index). Source `short groupIndex` reproduces that shape; it still needs the missing 16 B (load in ebp, 0x200 not CSE'd into a reg) before it can land.
- PINNED 2026-12-02 (gfx-c, 1.3 + 1.0 retail read): RB_RenderDrawSurfList has ONE `ignored = 1` block shared by the decal and
  both technique tests, and the inlined RB_HasTechnique has no setne/test al. Ours had two ignore blocks (split 1.3 ifs) plus setne,
  12 B more code in the same 1248 slot. Combined `if (RB_IsDecalHidden(view) || !RB_HasTechnique(view, t))` + helper written
  `if (techniques[t]) return true; return false;` (same out-of-line copy as `? true : false`, scratch-checked) + if/else entity
  decode: the entry zero lands in esi and the nextDepth zero in edi like retail. 1.3 1838266 -> 1839096. Left: the ignore block is
  laid out at the fn end (retail after the `mov cl,1; jmp` edge of the entity test), `cmp eax,edi` operand order, 8 B code.
- PINNED 2026-12-02 (gfx-d, gfxinl log + build): Material_LoadPassVertexDecl exact. Retail's code-free x0.5 branch is the loop
  condition `for (count = 0; count < 16; )` on top of the bottom `if (++count >= 16) { warn; return 0; }`. The inliner counts the
  body behind the top test (Com_Parse 5e8, Unget 2.5e8 inlined, MT1 2.5e8 call), then the test is folded away (entry has count 0,
  the back edge only follows a failed `>= 16` test), so no code and no rotation. `|| !*token` stand-in dropped. 1.3 +411.
- PINNED 2026-12-02 (scratch cl /O2 + 1.3 build): R_LoadSurfaces vertex copy IV bases follow helper calls. Retail biases both
  pointers to tangent[2] (in+0x34, out+0x40): only `VectorCopy(disk.tangent, vert.tangent)` gives that; VectorCopy on two or
  more triples makes c2 unroll the loop x4 (body IL count drops). 1.3 +165. Scratch harness ~/cltest/ls reproduces our build.
- PINNED 2026-12-02 (1.3 build): XSurfaceGetVerts common-matrix loop: `const float *normal = vert->normal;` at the loop top,
  passed to the inlined XSurfaceRotateNormal, renames the normal loads (operand-order naming lever) and moves the fn 42 B
  toward retail; writing row 0 terms in retail order is inert. Residue: vert IV base +0x34 in ecx (ours eax).
  Same normal local in the per-vertex-bone loop: fn diff 228 -> 200 (1.3 99.151%). A pos local for TransformPos: worse (246).
- PINNED 2026-12-02: shared universal code takes the SHA-verified client text (cod2engine/archive/mp-1.3/src/universal). RotatePointAroundVector (rad local, open-coded dot), MatrixMultiply43 (plain left-to-right terms), VectorRotate (no dAngle local), MatrixRotationX and IntersectPlanes (redundant parens) all became exact with the client text verbatim; earlier hand-tuned spellings of the same fns were worse. Check any differing fn against the client/server source before tuning it.
- PINNED 2026-12-02: RB_SetIndexData 1.3 lock flags read dx.dynamicIndexBuffer->used again (as RB_SetVertexData does), not the offset local: the extra load gives retail's late ebx save and edi baseIndex, fn exact (1.3 1839931 -> 1840101). A 1.3-only diff whose 1.0 twin matches is a small edit of the 1.0 text; copy the sibling fn's spelling first.
- PINNED 2026-12-02: function-local statics sit in the .bss tail by function (109be65c.. BoxOnPlaneSide, R_AllocSceneEntity, R_SkinXModel, R_AddRefEntityToScene, RB_RenderThread 109be67c, _GetRefAPI). A data-only diff whose retail address lands in that tail = the variable is a static inside the function. RB_RenderThread exact.
- PINNED 2026-12-02 (fnd side-by-side + gfxow walk, gfx-e): R_SetPicmip's 1-byte diff is NOT a colour choice. Both builds emit `mov eax,edi` (picmip = minPicmip, picmip in eax) right before the store; ours then stores edi (the copy source forwarded into the store), retail stores eax. So the lever is copy forwarding of the store operand, not register priority; the walk's picks are irrelevant here. Next: a source form where the stored value is not a plain copy of minPicmip (store through an expression c2 cannot forward).
- 2026-12-02 PINNED: float pool constants (__real@) of one obj are laid out in REVERSE order of first textual use in the source (rb_imagefilter: source 1.3896, 0.3295, 6.4978, 42.22 -> pool 42.22, 6.4978, 0.3295, 1.3896). Retail r_image pool 1/1048576, 1/1024, 10.0 => in retail source 10.0f is written before 1/1024 in R_ImageList_f.
- 2026-12-02 (gfx-e, tool note): gfxow.sh GAIN=1 runs on gfx 1.3 (R_SetPicmip 661 lines, R_DownsamplePixelData 681 lines; walk link output differs from the release dll only at byte 305 = timestamp). The P/I node ids carry no source names on gfx: client-1.3 tools/c2slotnames13.py (two winedbg passes over c2slots13.sh) is not ported to the gfx link, so a pick cannot be tied to color[0]/color[2]/next yet. Port that first before using the walk for a colouring rule.
- Tool (2026-12-02, gfx-e): `NAMES=1 GAIN=1 bash ~/gfx_tools/g13/ow/gfxow.sh TREE PREFIX` appends the source name ([[sym]+4]) to K/E lines (their extra field becomes 7f); `python3 ~/gfx_tools/g13/ow/ownames.py TREE/workspace/build/ow/ow.txt` prints the I/P/G/X lines with each node's name. Temps and scalar-replaced array elements have no name (`?`). Link output still equals the release dll except the timestamp.
- SUPPORTED 2026-12-02 (named walk, R_DownsamplePixelData 1.3): pop order src (n3 0x242), newSize 0x210, next 0x158, residual 0x150, frac 0x108, then unnamed temps (the color[] elements, 0xec/0xe4). Ours gives `next` a register (edx) at its third pop; retail keeps next in a stack home, so in retail next must rank below the color temps or be spilled. for -> while with next at block scope: same picks (fn unchanged).
- PINNED 2026-12-02 (gfx-e, map size diff vs gfx-13 base): Material_FixupBinary's semantic 3/4 path (`mov [edi],0; mov al,1; jmp` then a shared `test al,al`) comes back when Material_FinishLoadingTexdef has one exit through a `bool loaded` (3/4 arm sets loaded = true, else arm loaded = image != 0). Alone: no size change, FinishLoadingTexdef stays exact, FixupBinary 394 -> 419 (rest of the block still on the old Image_Register layout). With Image_Register's retail form (`image = Image_Alloc(...); if (!Image_LoadFromFile(image)) image = 0;`) as well, the 3 size moves are: R_RegisterBuiltinImages 288 -> 272, R_LoadLightDef 176 -> 192, FinishLoadingTexdef 112 -> 128 (score 46.7%). So the retail shape is these two forms plus whatever keeps those three sizes; next: find the source that restores those three sizes.
- PINNED 2026-12-02 (gfx-e): Image_Register's else arm is `GfxImage *newImage = Image_Alloc(...); if (Image_LoadFromFile(newImage)) image = newImage; else image = 0;`. The ternary gives the sbb form; `image = Image_Alloc; if (!Load) image = 0` moves imageTrack from eax to edi in the LTCG convention (callers re-roll, sizes move). With Material_FinishLoadingTexdef's single `bool loaded` exit this makes Image_Register, FinishLoadingTexdef, R_LoadLightDef, R_RegisterBuiltinImages and Material_FixupBinary exact.
- PINNED 2026-12-02 (gfx-e): R_GetConsoleIcon's push-ecx pad was the `value` spill getting its own slot. Reading the string through a local copy (`const short *text = string;`, return `text + index`) frees the `string` parameter's stack home and c2 spills `value` there like retail (276 -> 234). The same local-copy trick is inert in R_DrawConsoleText, R_DownsamplePixelData and Image_LoadWavelet.
- SUPPORTED 2026-12-02 (gfx-b, 1.3 builds): R_SkinXSurfaceSkinned's incoming registers follow R_SkinXSurfaceBlendedSse's body. A 'GfxVertex *dst = out' copy in BlendedSse (or the index loop) gives Skinned retail's modelSurface=edx / surface=eax prologue. What is left is out vs boneOffset competing for ecx: retail gives ecx to boneOffset (Rigid's argument) and puts out in edi; ours gives ecx to out. Changing Dx7Sse's first reads flips its convention and costs Skinned +18 B.
- SUPPORTED 2026-12-02 (gfx-c): open-coded plane dist + sides blocks in r_dpvs gain when routed through the inline R_DpvsPlaneSetDistAndSides (R_AddBevelPlanes 231 -> 177, R_CreateOccluderEdgePlane 13 -> 11); R_PortalClipPlanes is the exception (2 -> 32). Min/max compare operand order is a lever: R_StaticModelBounds first max as `maxs[0] < dot` gave retail's fcom form (202 -> 40).
- Tool (2026-12-02, gfx-e): `SLOTS=1 bash ~/gfx_tools/g13/ow/gfxow.sh TREE PREFIX` logs c2's stack-slot packer items (hook 0x10790cba) as `S obj id size weight name` in TREE/workspace/build/ow/ow.txt (only F+S hooks are built in this mode). Packer rule (client KNOWLEDGE 1.4): entries ordered by weight*1000/size, densest at the lowest esp offset.
- 2026-12-02 (gfx-e, SLOTS walk) Image_GenerateCubemapFunction ours: right w16, direction w16, up w13, origin w9, rowBase w6 (all 12 B), faceAxis w0x13 (72 B), rowOffset/row w4. Retail's layout (origin 0x14 < right 0x20 < up 0x2c < direction 0x40) needs origin above right and direction below up: retail direction has fewer weighted refs. Forms tried for the row block (direct `direction[i] = rowBase[i] + up[i]*ro`, split copy) change the fn size (-32/-16).
- Tool+rule (2026-12-02, gfx-e): SLOTS=1 also logs packer phase 2: `O off size weight` per entry (frame offset, ebp-relative) and `M off name` per member. Image_GenerateCubemapFunction (ours): entries go to the lowest address in density order (weight/size): inverseResolution 7/4, then direction and right 16/12 (tie, direction first), up 13/12, row/rowOffset 4/4, temps 3/4, origin 9/12, pixelIndex 2/4, rowBase 6/12, faceAxis 0x13/72; no shared entries. Retail order (esp up): inverseResolution, origin, right, up, row, rowOffset, direction, two dwords, rowBase, ..., faceAxis => SUPPORTED: retail origin density > right (origin weight >= 17) and direction weight < 12 (below row/rowOffset), everything else as ours.
- SUPPORTED 2026-12-02 (gfx-e, GAIN=2 on Image_LoadWavelet): dimension's n3 0x24 is 5 referenced points at weight 4 (A +4 each) plus one B 0; the first dims temp (0636de38, n3 0x1c) has only 2 A points (+4) and a def Q +0xe against three B penalties; the second dims temp (0636d3a0) is driven far negative by B penalties (0x2c/0x14/0x10 ...) because it stays live from the header load through the totalSize multiply after the mip loop. levels (0x1a) = Q +6 plus 4 B. So the temps lose to dimension on live length, not on use count. Retail keeps the same live range (totalSize = width*height*bpp after the loop, width eax / height ecx), so the source lever is not the totalSize position; open.
- SUPPORTED 2026-12-02 (gfx-e, GAIN=2 on R_DownsamplePixelData): next's n3 0x158 comes from two A points in the inner loop (edx 0x24 x [n+0x18] 4 and edx 0x14 x 0xa), i.e. its condition and increment sit in the hottest region; the color temps (n3 0xec/0xe4) get Q defs + A points of 0x14..0x24 but larger B penalties. Retail keeps next in memory (load/add/store per inner iteration), so in retail next must rank below the colour temps: a source form whose inner loop references next fewer times (or not in the hottest block) is the predicted lever; the for/while/scope/order forms tried so far all keep 2 inner refs.
- PINNED 2026-12-02 (gfx-e): R_DownsamplePixelData has no `next` variable in retail: the inner loop is `while (residual + newSize - oldSize <= 0) { ...; residual += newSize; }`; c2 then makes the comparison value a spilled temp (load/add/store per iteration) exactly like retail (177 -> 47). The GAIN=2 reading (next ranked too high from 2 hot refs) predicted it: removing a named loop variable whose value c2 can rebuild is the lever.
- 2026-12-02 gfx-e GAIN=2 R_DownsamplePixelData: frac's n3 0x108 is a single Q (def point, edx 0x16) x [n+0x18] 0xc with no live penalties; colour temps get A 0x14x6 + 0x24x2 minus B. So frac outranks them by its def-point weight times its ref count, not live length; no source form tried moves its def to a lighter point (frac before the residual update = 54).
- Tool (2026-12-02, gfx-e): `FMARK=1` in mkc2ow.sh prints `F <mangled name>` at each armed function's compile start, so a short prefix ('?Mat') can cover many functions and you slice one out: `awk '/^F /{on=/NAME/} on' TREE/workspace/build/ow/ow.txt > r.raw; python3 ownames.py r.raw`. FMARK drops the X hook to fit the 688 B cave (with NAMES=1 GAIN=1). Long prefixes (>~8 chars) with NAMES overflow; use FMARK + short prefix instead.
- SUPPORTED 2026-12-02 (gfx-e, FMARK walk): Material_ParseCodeConstantSource_r's ebx/edi swap is a near tie in the callee-saved pass (class 0x2c): text piece n3 0x13 pops before routing piece 0x10 (weight 4 each), so text takes edi; retail has routing in edi. 3 ref-order tries did not flip it (see TRIED).
- PINNED 2026-12-02 (gfx-d, codegen log): `CODEGEN=1 bash ~/gfx_tools/g13/ow/gfxow.sh TREE '?ZZ'` writes every LTCG compile start in order as `F <mangled>` lines in TREE/workspace/build/ow/ow.txt (2154 fns; the link output equals the release dll except the timestamp; mkc2ow.sh backup at mkc2ow.sh.bak).
  Measured on 1.3: the float pool (__real@) slots ascend with the codegen index of each constant's FIRST user, e.g. 6.2832 (RB_SetMaterialTime #1055) be30, 1/65536 (XSurfaceGetVerts #1066) be34, R_WaterHkt #1068 be3c, R_PickMaterial #1069 be40, R_SortGfxAabbTree #1080 be44, R_StoreWindowSettings #1241 be48, R_ProjectPortal #1284 be4c/be50, InfinitePerspectiveMatrix #1333 be54.
  0.125 users in ours: R_ProjectPortal #1284 (first), RB_AverageLightColors #1420, R_CreateParticleCloudBuffer #1506, RB_FitDirectionalLight #1625. Retail be34 means a 0.125 user compiled between #1055 and #1066 (RB_DrawRawSurface, RB_SetVertex*, RB_AdvanceCmd, XSurfaceFreeBuffers, XModelReadBlendInfo, XSurfaceTransfer*; rb_light grid fns sit just before at #1042-1044).
  RB_AverageLightColors' slot: with no stand-in #420 (a leaf, very early; pool and 34 fns change, 1.3 -186); with the XSurfaceTransfer or XSurfaceFreeBuffers dead call #1420 (identical output). So a dead call does not put a function next to its callee.
- PINNED 2026-12-02 (gfx-d, CODEGEN log): the c2 LTCG compile order runs in LEVELS. A function's level comes from its callees: a call that gets inlined adds no edge. Within one level the objs run in REVERSE link order (rb_tess, rb_state, rb_sky, rb_shade, rb_logfile, rb_light, ..., rb_debug, rb_backend, r_xsurface, ...), and functions in source order within an obj.
  Evidence: the level at #1027-1066 runs rb_state/rb_sky (1027-1035), rb_shade (1036-38), rb_logfile (1039-40), rb_light grid fns (1042-44), rb_backend (1055-61), then r_xsurface (1062-66). RB_AverageLightColors has a dead call to XSurfaceTransfer (#1065), which puts it one level up, in the rb_light run of the #1383-1431 level (#1420). A dead call to an inlined leaf (RB_IsLogging) adds no edge, so it lands at #420 with the leaves (= no stand-in).
  Consequence for 0.125 (retail be34, between 6.2832 from RB_SetMaterialTime #1055 and 1/65536 from XSurfaceGetVerts #1066): the first retail user is in that level AFTER RB_SetMaterialTime in rb_backend, or in r_xsurface BEFORE XSurfaceGetVerts. None of our 0.125 users (r_dpvs, rb_light, r_init) can sit there: rb_light comes before rb_backend in the level, r_init after r_xsurface. HYPOTHESIS: retail had an rb_backend or r_xsurface function using 0.125 that was compiled and then dropped by /OPT:REF (every call inlined, nobody kept the body), while its __real COMDAT stayed. Do not invent one; look in the Mac STABS / Kisak for an rb_backend or r_xsurface helper with a 0.125 (or /8) term.
- PINNED 2026-12-02 (gfx-d, c2.dll static read; c2.dll at ~/gfx_tools/g13/ow/build/ra/c2.dll, base 0x10700000). Partial map of alignment padding:
  - Emission: pad tuples have opcode 0xa9. In the emitter's opcode switch (jump table 0x107b2718, case 0 at 0x107a7e32) the pad length comes from the tuple byte +0x16 (or arg [esp+0x34]); the bytes are copied from the nop table: pointer array 0x10870c5c[len] -> nop strings 0x10870c9c..0x10870d1b (8bff, 8d4900, 8d642400, eb03 8d4900, 8d9b00000000, 8da42400000000, eb068d9b00000000 ...).
  - Creation: 0xa9 tuples come from 0x10734477, 0x107a7eb3, 0x107c4d9f and 0x1082f16c (fixed len 1) via the tuple allocator 0x107a7dd8.
  - Label alignment: the case at 0x107c4d85 (layout pass, switch on the label pseudo-op [edi+4]-0x2c8 via 0x107b0d3c/0x107b1190) computes pad = (align - offset) & (align - 1) from label field [edi+0x18] = required alignment. It pads only when that is non-zero and the frame flag [esp+0x58] is set, then tags the pad tuple flag 0x2.
  - Open: which pass writes the label's +0x18 alignment (the frequency/loop decision). No `mov dword [reg+0x18],16` immediate exists, so it is a computed store. Next step: a cave at 0x107c4d85 logging (label tuple, [edi+0x18], offset) per function, then a write watchpoint (winedbg) on [label+0x18] to find the decider.
- PINNED (gfx 1.3, 2026-12-02): R_PreSkinXSurface `int needed = (r_rendererInUse==2 ? 36 : 64) * vertCount` written as `int stride; if (...) stride = 36; else stride = 64;` swaps the eax/ecx pick for frontEndDataOut vs needed and makes the fn exact (+204). Ternary into its own int is inert; the if/else is what matters (same as lane D's fresh-local if/else lever).
- PINNED 2026-12-02 (gfx-d, c2.dll static read): how c2 decides to pad a branch-target label to 16 (the compiled-code path; 0x107c4d85 is only inline-asm ALIGN, 8 hits in the whole dll, all CRT/Com_Memcpy).
  - Decider at 0x1078a5c4.. (layout pass, per label; ebp = current code offset).
  - Global gates: [0x108b0258]==0, [0x108a91e0]>=6, [0x108a9208]!=0, [0x108a91ec]!=0 (target/option flags).
  - Per label: skip if (offset & 15) == 0. Call 0x107a448f(mis = offset & 15, label). Then it requires esi == [[esp+0x10]+0xc] (identity of the label's block, unread yet). Pad = (-offset) & 15, emitted via 0x107a7ead (0xa9 tuple, len in +0x16).
  - 0x107a448f(mis, label) = the fetch-line heuristic: return 1 at once if mis > 8. Otherwise walk the label's following instructions (length byte +0x16), and stop at a call/branch (opclass bit mask 0x140000, class 0xf or 0x10) or after 16 bytes. edi = instructions that would fit in 16 bytes if aligned, ebp = instructions that fit before the current 16-byte line ends. Return 1 if ebp < 3 && edi > ebp.
  - Consequence: a join whose first instruction is a call (R_RecoverLostDevice's RB_CalcSunSpriteSamples call) is padded iff its offset & 15 > 8 and the per-label gate passes. Retail's join sits at offset 0xa9 (& 15 = 9), so it pads 7. Ours has the same bytes before it but no pad, so the per-label gate (esi == [[esp+0x10]+0xc]) or a global gate differs for that label in our build. Next: log at 0x1078a5f2 (offset, label, esi, [[esp+0x10]+0xc]) for R_RecoverLostDevice and R_LoadXModelSkins.
- Tool: ALIGNLOG=1 mode in mkc2ow.sh (backup /tmp/mkc2ow.pre_align.sh) hooks 0x107c4d85 (inline-asm ALIGN labels; logs every label with align > 1, no arming). In ALIGNLOG mode the GAIN/SLOTS/walk caves are left out to fit the 688 B cave. The link output still equals the release dll.
- PINNED 2026-12-02 (gfx-d, c2 log hook at 0x107b1041): correction to the decider entry above. The 16-byte pad check (0x1078a5b9 onward) only runs for labels whose block has flag byte [block+0x3f] & 4 (block = [label+0x1c]; the gate is at 0x107b1041: `test byte [eax+0x3f],4; jne 0x1078a5b9`).
  - R_LoadXModelSkins: its aligned labels (0x23, 0x69, 0x9a, 0xb0) carry the flag. In R_RecoverLostDevice none of the 4 labels do, including the join at 0xa9 that retail pads. So our build never reaches the fetch-line heuristic for that join.
  - Writers of the flag (`or [x+0x3f],4`): 0x10718a2e and 0x1074dd12 (both create a new 0x2c3 label tuple and flag its block), plus 0x10728e89 and 0x10731249 (both copy the flag on from another label's block). So retail's join is a label the compiler made itself, or one that inherited the flag. Which pass owns 0x10718a2e/0x1074dd12 is still unread.
  - The 0x107c4d85 path is for inline-asm ALIGN only. 0x107db0e9 `push 0xa9` is an assert line number, not a pad creator.
- PINNED 2026-12-02 (gfx-d, writer hooks W1..W4 on the four `or [blk+0x3f],4` sites, whole-dll run): W4 at 0x1074dd12 does almost all of the flagging (1801 hits; W3 191, W1 19, W2 10). W4 creates a new block (label tuple 0x2c3, block flags +0x30=3, +0x31=0x20) and flags the following block. It runs after checks on block +0x9c, the word at +0xa4 and the bitset at [[blk+8]+0x90] (natural-loop header/membership), so it is the loop-preheader pass: it flags loop headers, and those are the labels later aligned to 16.
  - The flagging in R_LoadXModelSkins is all W4 (4 hits). R_RecoverLostDevice gets no flags at all. RB_RenderDrawSurfList gets one W3 and one W4.
  - Consequence: retail's padded join in R_RecoverLostDevice must have been a loop header when the preheader pass ran. A trivial do/while(0) or a one-trip for around the RB_CalcSunSpriteSamples store is inert (c2 drops those loops first).
- PINNED 2026-12-02 (gfx-d): RB_RenderDrawSurfList has exactly one loop-header label flagged for alignment in our build, and both retail and ours carry exactly one loop-head pad there. Its 234 B diff is block layout, not alignment.
- SUPPORTED 2026-12-02 (Mac decompile, cod2-mp-macho r_init.c:950-962): R_RecoverLostDevice ends with R_ReloadWorld (if world), Material_ReloadAll, R_ReloadLostImages, R_OptimizeAllModels, then the RB_CalcSunSpriteSamples store. The Mac version has no loop near the join; its only loop is the AA-sample probe inside the inlined reset. Switching our call to R_OptimizeAllModels is inert.
- PINNED 2026-12-02 (gfx-d, c2.dll static read): the two minor align-flag writers.
  - 0x10718a2e (19 hits in the whole dll): it unlinks two tuples (the edges [edi] and [edi+4] of a two-way branch), then builds a fresh block plus a label tuple 0x2c3 and flags it, then builds a second block. This is loop restructuring (rotating a top-tested loop), so it only fires on real loops.
  - 0x10731249 (191 hits): inside a block-merge loop at 0x107546f3..0x1075473e (calls 0x10762fb7 and 0x1075f0c1). When a flagged block is folded into another label, the flag is copied to it.
  - So a label that is not a loop header can only get aligned by inheriting the flag from a folded loop header. For retail's R_RecoverLostDevice join, that needs a loop that existed when the preheader pass ran and was folded away afterwards. No reference (Mac decompile, opencod2, KisakCOD) shows a loop on that path. R_RecoverLostDevice is PARKED (34 B, a single 7 B pad).
- PINNED 2026-12-02 (gfx-d, side diff): in RB_RenderDrawSurfList retail keeps `mergeable` in cl. On the same-entity path it sets cl=1 and jumps, and it tests cl last, after the material/lightmap/technique/materialTime compares (the float compare branches on jp). Ours keeps it in al and tests it before the material compare. Six source forms of mergeable (int, both arms, order, if-form, ternary) all made it worse (TRIED R28).
- SUPPORTED (gfx 1.3, 2026-12-02): R_SkinXSurfaceBlended and BlendedDx7Sse take the matched Dx7 twin's weight loop form `--weights; R_BlendSkinPosition(...); ... } while (weights);` (+112 and +342). Not in BlendedSse (worse).
- PINNED 2026-12-02 (s1, RB_ExecuteRenderCommands exact, 1.3 +349, 1.0 +22): retail tests the global again (`if (dx.deviceLost && !R_RecoverLostDevice())`) while the copy `touchImages = dx.deviceLost` is kept for the later use. Two webs: the test value stays in al across the merge (c2 forwards the first load and the stored 1 into it), the copy gets bl after the test (`test al,al; push ebx; mov bl,al`). Testing the copy makes one web in bl from the start. Lever: when retail tests in a scratch reg and only then copies to a callee-saved reg, test the original expression, not the local.
- PINNED 2026-12-02 (gfx-a, 1.3 build): R_PreSkinStaticSurface's 1.3 temp-skin block is the same text as its exact twin R_PreSkinXSurface (stride if/else; `variant = tempSkinBuf + tempSkinPos; tempSkinPos += needed;` then commit), giving the RMW `add [ecx+0x217c80],eax` and the variant reload. With it, PreSkinStatic takes surfPos in esi (retail) and its caller R_SkinXModel colours index edi / surfPos esi: both exact (+479). A `pos` local instead flips the registers but loses the RMW (size change).
- PINNED 2026-12-02 (gfx-a): fnd.sh side = left ours, right retail. In 1.3 retail R_SkinSceneDObj keeps obj in esi and surfaceCount in ebx through the matOffset loop (no reloads), stores surfCount after the memcpy, and passes obj to R_DebugModelSurfaces; R_SkinXModel's xdebug passes the `model` local. Earlier rows that kept sceneEnt->u.obj / surfCount re-reads read the diff reversed.
- PINNED 2026-12-02 (gfx-a, e3553ca23): R_SkinXSurfaceBlendedDx7Sse local order decides its register contract and the caller's allocation. `dst; in; remaining` (the order exact twin R_SkinXSurfaceBlendedDx7 uses) gives Dx7Sse 329 -> 316 and R_SkinXSurfaceSkinned 172 -> 154 in 1.3, and +32 in both 1.3 and 1.0. `remaining` declared before `in` is a size change. Copy the twin's declaration order before trying anything else on the sibling skin loops.
- PINNED 2026-12-02 (gfx-a): R_PreSkinStaticSurface's stride if/else and R_TransformRigidVertex's running-sum text are correct for 1.0 too (the 1.0 and 1.3 retail bodies are identical): 1.0 PreSkinStatic 26 -> 0, TransformRigidVertex 86 -> 49.
- PINNED 2026-12-02 (gfx-c, scratch ~/cltest/oc oE/oF + 1.3 build): a pointer IV biased to a non-zero field (`lea eax,[in+0xc]` kept in a slot) comes from INDEXED array access, not a walking pointer. R_LoadOccluders written with diskOccluders[occluderIndex].x / occluders[occluderIndex].x everywhere (Mac locals have no in/out pointers) gives retail's +0xc in IV and +4 out IV; `++in` walking pointers stay unbiased whatever the statement order. Before chasing an IV bias, check the Mac locals for missing in/out pointers and index the arrays.
- PINNED 2026-12-02 (gfx-c): R_FinishLoadingAabbTrees_r exact with `ExpandBounds(tree->children[childIndex].mins, tree->children[childIndex].maxs, tree->mins, tree->maxs)` and no child local (Mac has no child/axis locals). The helper's pointer params give the [edi+eax] child addressing; the same helper on a `child` local was inert.
- PINNED 2026-12-02 (s1, R_DownsampleMipMapBilinear exact, 1.3 +264, 1.0 +264): a single-TU lab (callee + a one-line caller in work/src/gfx_d3d/zz_lab.cpp, tuprobe.sh, about 3 s) reproduced our real-tree body line for line, so statement-order sweeps scored against the retail listing find the shape fast (~/gfx_tools/g13/lab/gen2.py, sw4.py). Two findings: (1) which parameter arrives in eax depends on where it is first used; a param read late stays on the stack and the early-read one takes the register. (2) The fix was the Mac shape: `if (dstWidth == 0 || dstHeight == 0) { degenerate } else { 2x2 }` with a dstRowPitch local, and the order srcPos, dstPos, dstWidth, srcRowPitch, dstHeight, dstRowPitch after the 1x1 test. Other orders of those six lines move one register or spill (2-4 lines).
- PINNED 2026-12-02 (gfx-a, lab head offsets vs retail objdump): the missing loop-head pads in the skin loops are offset effects, not missing loop-header flags. c2 pads a flagged head only when offset & 15 > 8, or when fewer than 3 following instructions fit in the current 16-byte line (KNOWLEDGE fetch-line heuristic above).
  - BlendedSse: our outer head is at +0x20, already 16-aligned. Retail's is at +0x30 behind a 10-byte pad, because its prologue is longer (frame 0x88 needs an imm32 `sub esp`; ours 0x48). Fix the xmm spills/frame first, then the pad follows.
  - Dx7Sse: our inner head is at +0xd3 (mis 3, no pad). Retail's sits before a 3-byte pad (mis 13), because ours has extra movaps register copies earlier in the body.
  - Blended with the weighted branch first: our inner head is at +0x95 (mis 5; movzx/movsx/add fill the line, so no pad). Retail's is at +0x97 (mis 7, pad 9: `jmp; lea esp,[esp+0]`). The 2 bytes come from the R_TransformRigidVertex call: retail passes bone in eax (`mov edi,[ebp+8]; ...; add eax,edi`) and pushes binormal. Ours pushes bone (`add eax,[ebp+8]; push eax`) and passes binormal in edx.
  - So the weighted-first Blended (25 lines from retail) waits on the TransformRigidVertex contract. That contract is also R_TransformRigidVertex's 49 B and part of Rigid's 26 B.
