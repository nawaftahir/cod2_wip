# r_bsp_load_obj.obj chunk sweep and 3 newly bound functions - 2026-11-07 (worker g8)

Matched and bound 3 additional functions in `r_bsp_load_obj.cpp` (`why == []` in `bind.json`, net +3 bound functions: 2703 -> 2706, `same_file_offset_equal_bytes`: 251020 -> 251207, +187 B):
- `R_SetDpvsPlaneSides` (`0x10001900`, 54 B): removed `inline` and matched positive-sign ternary formulation (`FloatAsInt(plane->coeffs[i]) > 0 ? (12 + i * 4) : (i * 4)`), matching all 54 bytes (`why == []`).
- `R_GetDebugGroundLightColor` (`0x10003180`, 38 B): removed `static` and called from `R_LoadMiscModel` while preserving `Vector4Set` (`0x100018a0`) emission, matching all 38 bytes (`why == []`).
- `R_LoadSunSettings` (`0x100037e0`, 45 B): removed `static` and removed `__declspec(noinline)` from `R_ParseSunLight`, matching all 45 bytes (`why == []`).
Also achieved 100% byte match on `R_LoadMiscModel` (`0x100031b0`, 626 B, `hits: ['0x100031b0']`, blocked only on cross-TU `R_CreateStaticModel`).

Remaining `r_bsp_load_obj.obj` chunks in `docs/CHUNKS.md` logged as not source-fixable:
- `0x10001810` (`FloatAsInt`, 16 B) and `0x10001820` (`ByteToDir`, 48 B): `FloatAsInt` is <20B (`cmp.py` threshold); `ByteToDir` differs in `com_math.h` register allocation.
- `0x10001b10` (`R_LoadLayeredMaterials`, 640 B), `0x100022a0` (`R_CopyLightmap`, 240 B), `0x10002390` (`R_BuildLightmapMergability`, 480 B), `0x10002570` (`R_LoadLightmaps`, 784 B): register allocation / instruction scheduling differences.
- `0x10002880`, `0x10002900`, `0x10002960` (`R_ParseEntities`, 2112 B): LTCG custom register convention and loop register allocation differences.
- `0x10003430` (`R_ParseParams`, 496 B), `0x10003990` (`R_LoadPrimaryLights`, 336 B), `0x10003ae0` (`R_LoadLightRegions`, 288 B): register allocation / stack frame layout differences.
- `0x10003c00`, `0x10003c40`, `0x10003cc0`, `0x10003d20`: LTCG custom calling convention (`eax`/`ecx`) on static light helpers.
- `0x10003d40` (`R_FinishLoadingAabbTrees_r`, 403 B) and `0x10003ee0` (`R_LoadAabbTrees`, 164 B): `R_LoadAabbTrees` is 100% byte-matched (`hits: ['0x10003ee0']`), blocked only on `R_FinishLoadingAabbTrees_r` which has a 1-byte register/SIB difference at `+0x106` (`mov ecx, [esi+0x2c]; add ecx, edi` vs `mov eax, [esi+0x2c]; lea ecx, [edi+eax]`).
- `0x10003f90` (`R_LoadBsp`, 240 B), `0x10004170` (`R_LoadPortals`, 400 B), `0x10004300` (`R_LoadCullGroups`, 224 B), `0x10004430` (`R_LoadOccluders`, 480 B), `0x10004610` (`R_LoadWorld`, 144 B), `0x100046a0` (`R_LoadWorldInternal`, 2288 B): register allocation / frame layout differences or blocked on callees.
# r_image.obj chunk sweep - 2026-11-07 (worker g9)

Swept all 26 `r_image.obj` chunks in `docs/CHUNKS.md` (lines 113–138). All remaining chunks in `r_image.cpp` belong to non-source-fixable classes or are blocked by cross-TU callees / slice-based unit tests:
- `0x1000c7b0` (`Vector2Copy`, 16 B), `0x1000ddf0` (`Image_AllocTempMemory`, 16 B), `0x1000de00` (`Image_FreeTempMemory`, 16 B): <20B helpers below `cmp.py` 20-byte indexing threshold (with LTCG `eax` register convention on the temp memory wrappers).
- `0x1000c8e0` (`R_HashAssetName`, 48 B) and `0x1000c970` (`Image_GetMipmapResolution`, 64 B): cross-TU helpers owned by `r_utils.obj` / `r_image_load_obj.obj` placed near `r_image.obj` in retail LTCG layout.
- `0x1000c9d0` (`Image_TrackFullscreenTexture`, 149 B): 160 B slot matches except 3 instructions at `+0x10` (`mov eax, [vidConfig.width]; mov ecx, esi; dec ecx` vs retail `mov eax, esi; dec eax; mov eax, [vidConfig.width]`); calling `Image_GetPlatformScreenWidth`/`Height` causes loop strength reduction (`or ecx, -1`) expanding the function to 224 B. Restored.
- `0x1000cba0` (`Image_SetupFromFile`, 48 B), `0x1000ccb0` (`Image_AllocProg`, 89 B), `0x1000d3f0` (`Image_UpdatePicmip`, 82 B): LTCG custom register calling conventions (`eax`/`edx`/`ecx`) and out-of-line calls to `Image_GetAvailableHashLocation` (`0x1000cb40`), which must remain `static` in `r_image.cpp` per `work/tests/test_image_shutdown.py`.
- `0x1000cd10` (`R_ShutdownImages`, 336 B) and `0x1000d200` (`Image_Register`, 94 B): exact size matches differing only in register allocation (`al` vs `cl` in inlined `R_HashAssetName`; `ebx` vs `edi` in `Image_Register`).
- `0x1000d450` (`Image_Reload`, 42 B) and `0x1000dd70` (`R_LoadWaterSetup`, 122 B): 100% byte-matched (`hits` in `cmp.json`), blocked only on cross-TU callees `Image_LoadFromFile` (`r_image_load_obj.obj`) and `R_WatersEquivalent` (`r_utils.obj`).
- `0x1000d510` (`R_InitRawImage`, 80 B), `0x1000d560` (`R_RegisterBuiltinImages`, 276 B), `0x1000d880` (`R_InitImages`, 124 B): `R_InitRawImage` and `R_InitImages` inline `static int Image_GetAvailableHashLocation` instead of calling it out-of-line (`test_image_shutdown.py` slices `static int Image_GetAvailableHashLocation`); `R_RegisterBuiltinImages` differs only in `mov ebx, 1; push ebx` vs `mov bl, 1; push 1` from LTCG `bl` parameter convention on `Image_Register`.
- `0x1000d680` (`R_SetPicmip`, 510 B): 510 B matches across all branches except 1 instruction at `+0x169` (`mov [imageGlobals.picmip], edi` vs 5-byte `mov [imageGlobals.picmip], eax`); probed chained assignment `imageGlobals.picmip = picmip = minPicmip` and direct `imageGlobals.picmip` use (flips `eax`/`ecx` allocation). Restored.
- `0x1000de10` (`R_DownsampleMipMapBilinear`, 352 B): LTCG custom register convention (`eax`=`dst`, `edx`=`srcWidth`, `ecx`=`texelPitch`).
- `0x1000e140`..`0x1000e550` (`std::sort` template helpers, 8 chunks): <20B template helpers (`_Dist_type`, `_Val_type`, `_Iter_cat`, `_Rotate`) below `cmp.py` indexing threshold or duplicate COMDAT hits (`pair`, `iter_swap`, `swap`).

# Material_ParseSamplerSource match - 2026-11-07

Material_ParseSamplerSource (retail 10019620, 211 B; chunk 10): Com_ParseInternal reproduces inlined first token parsing while preserving out-of-line Com_Parse on material name path. 211 bytes match 100% at retail 10019620. Referees and all 2526 checkpoints passed.

# Material_CodeSamplerSource_r probe - 2026-11-07

Material_CodeSamplerSource_r 100194f0/303 (chunk 9): probed Com_ParseInternal and while(1) loop structures. Compiler duplicates the loop condition and clones exit paths via jump threading, emitting 352 B vs retail 303 B. Non-source-fixable block layout class. Restored.

# Material_LoadPassStateMap match - 2026-11-07

Material_LoadPassStateMap (retail 10018ee0, 161 B; chunk 7): Com_ParseInternal reproduces inlined parse token unget check and call to Com_ParseExt. All 161 bytes match 100% at retail 10018ee0. Referees and all 2526 checkpoints passed. same_file_offset_equal_bytes increased from 251990 to 253184 (+1194 B).

# Material_ParseRuleSet probe - 2026-11-07

Material_ParseRuleSet 100188e0/505 (chunk 6): Com_ParseInternal brings inner parsing loop into byte-level alignment up to call site. Caller argument passing to Material_ParseRuleSetCondition requires pushed 'text' arg decided by unverified callee convention (LTCG callee ABI), and return path block layout differs. Restored per non-source-fixable callee ABI rule.

# Material_ParseRuleSetCondition probe - 2026-11-07

Material_ParseRuleSetCondition 100185b0/346 (chunk 5): Com_ParseInternal inlines token parsing and brings candidate from 192 B to 336 B vs retail 346 B. Remaining differences belong to non-source-fixable classes: retail aligns the do-while loop to 16-byte boundary with 7-byte lea esp,[esp] NOP padding, uses edx/ecx register allocation swap in token unget restoration, and differs in return block layout. Restored.
# r_model.obj chunk sweep and 3 newly bound functions - 2026-11-07 (worker g3)

Matched and bound 3 additional functions in `r_model.cpp` (`why == []` in `bind.json`, net +3 bound functions: 2688 -> 2691):
- `R_SkinRigidSurface` (`0x1001f000`, 37 B): extracted non-static wrapper calling `R_GetRigidTransform((const DObjSkelMat *)((const byte *)bone + xsurf->boneOffset), origin, axis, scale, boneAxis)`.
- `Material_UsesDx7GridLighting` (`0x1001f280`, 24 B): extracted non-static helper returning `byte` (`technique->passArray.dx7[0].gridLighting`) and inlined into `R_PreSkinStaticSurface`.
- `R_GetSceneEntDObj` (`0x1001f6b0`, 34 B): extracted non-static helper selecting `sceneEnt->u.obj` (`reType == 0`) or binding `sceneEnt->u.model` to `rg.modelDObj`, inlined into `R_UpdateXModelBounds`.

Remaining `r_model.obj` chunks in `docs/CHUNKS.md` logged as not source-fixable:
- `0x1001d800`..`0x1001d820`, `0x1001f100`, `0x1001f6e0`, `0x1001fd90`, `0x1001ffb0`, `0x10020370`, `0x100203d0`..`0x100203f0`, `0x10020520`: <20B helpers below `cmp.py` 20-byte indexing threshold.
- `0x1001da80` (`R_XModelDebugBoxes`), `0x1001de60` (`R_XModelDebugAxes`), `0x1001e220` (`R_DebugModelSurfaces`): register allocation differences (ebx vs edi for ent/sceneEnt).
- `0x1001e260`..`0x1001ee00` (`R_TransformRigidVertex*`, `R_BlendSkinPosition`, `R_SkinXSurface*`): previously logged x87 / SSE register scheduling and frame differences.
- `0x1001f030` (`R_SkinXSurfaceSkinned`), `0x1001f480` (`R_SkinXModelSurface`), `0x1001f4d0` (`R_SkinXModelCompoundSurface`), `0x1001f520` (`R_SkinRigidXModelCmd`), `0x1001f5b0` (`R_ConvertSurfaceBones`), `0x1001f610` (`R_SkinXModelCmd`): LTCG custom register convention difference on `R_SkinXSurfaceSkinned` (`ecx, edx` vs retail `eax, edx`) and `R_ConvertSurfaceBones`.
- `0x1001f120` (`R_PreSkinXSurface`), `0x1001f2a0` (`R_PreSkinStaticSurface`), `0x1001f6f0` (`R_SkinXModel`), `0x1001fa70` (`R_SkinSceneDObj`), `0x1001fd70` (`R_SkinSceneEnt`), `0x10020400` (`R_LoadXModelSkins`): register allocation / stack frame layout differences and cross-TU `R_ProcessFrontendCmdInternal` (`r_rendercmds.cpp`) calling convention.
- `0x10020350` (`R_ReleaseAllModels`), `0x100203a0` (`R_FinishLoadingModels`): already 100% byte-matched (`hits` include `0x10020350` and `0x100203a0`), duplicate COMDAT/small-body hits with `r_init.obj`.
# r_scene.obj chunk sweep and LerpByte match - 2026-11-07

LerpByte (retail 10024050, 37 bytes): extracted non-static helper `byte LerpByte(byte from, byte to, float frac)` using `I_fround` and inlined into `R_GetVisLightsMask` / `R_LerpEntityData` in `r_scene.cpp`. Matches retail 0x10024050 byte-for-byte (37 bytes, why == [], net +2 bound functions on gfx/g4 alongside R_CountMatchingSceneEntities).

Remaining r_scene.obj chunks in docs/CHUNKS.md:
- 0x100219c0..0x10021fd0 (`R_UncullAllSceneEntities` .. `R_LinkBModelEntity`): already emitted in `r_dpvs.cpp` / `r_scene.cpp`; chunks in CHUNKS.md are either <20B helpers (`0x10021c10`, `0x10021e30`, `0x10022d20`, `0x100243d0`) below `cmp.py` indexing threshold or cross-TU boundary functions (`r_dpvs.obj` / `r_scene.obj`) where register allocation / inlining differs.
- 0x10022a60 (`R_AddBModelSurfacesCamera`, 528 B) and 0x10022c70 (`R_AddBModelSurfaces`, 176 B): register allocation / loop induction variable differences (esi/edi/ebx) in surface bounds / technique checks; non-source-fixable.
- 0x10022d30..0x100238a0 (`R_UpdateSceneEntBounds`, `R_SkinSceneEntities`, `R_ClearScene`, `R_GetDefaultNearClip`): register allocation / x87 stack scheduling differences or blocked on external callees (`R_UpdateXModelBounds`, `R_SkinGfxEntity`).
- 0x10024080 (`R_UpdateEntityLighting`, 944 B) and 0x100244b0 (`R_RenderScene`, 1968 B): large multi-loop functions with register allocation and frame layout differences (`RB_GetLightingAtPoint` / `R_SetupViewProjection` inlining context); non-source-fixable.

# R_AddRefEntityToScene and R_ShortSortDrawSurfs linkage / ABI matches - 2026-11-07

R_AddRefEntityToScene (retail 10023db0, 209 bytes) and R_ShortSortDrawSurfs (retail 10024460, 70 bytes): removing static from R_CopyRefEntityToScene restored standard 3-stack-argument ABI in caller R_AddRefEntityToScene, achieving 100% byte match (209 bytes at 0x10023db0). Removing static from R_ShortSortDrawSurfs gave it a distinct symbol in the map and verified extent at 0x10024460 (70 bytes, 100% byte-identical, why == []). Passes full gate and checkpoint regression.

# R_AddModelRefEntity / R_DumpSceneEntities register allocation probes - 2026-11-07

R_DumpSceneEntities (retail 10023920, 464 bytes): exactly 464 bytes in both ours and retail. Differs only in prologue register shrink-wrapping across qsort (push ebp before qsort vs after) and register choice (ebx/edi for ent/sceneEnt). Non-source-fixable register allocation class.

R_AddModelRefEntity (retail 10023cc0, 128 bytes): emits 129 bytes (padded to 144) vs retail 128 bytes. The single 1-byte difference is opcode 0x10: retail emits 5-byte A1 mov eax, [scene.def.entities] while ours emits 6-byte 8B 0D mov ecx, [scene.def.entities]. All other instructions through ret match identically. Probed sceneEnt declaration ordering and pointer arithmetic. Restored. Non-source-fixable register allocation class.

# R_CountMatchingSceneEntities out-of-line helper match - 2026-11-07

R_CountMatchingSceneEntities (retail 100238d0, 80 bytes): restored out-of-line helper in r_scene.cpp matching retail 100238d0 exactly (80 bytes, 100% byte-identical, why == []). Passes byte referee, binding referee and checkpoint regression. Net +1 bound function, same_file_offset_equal_bytes 251990 -> 252264 (+274 bytes).
# r_init.obj chunk sweep and 9 newly bound functions - 2026-11-07 (worker g6)

Matched and bound 9 additional functions in `r_init.cpp` (`why == []` in `bind.json`, net +9 bound functions: 2688 -> 2697):
- `R_ReleaseAndSetNULL` (`0x10011420`, 41 B): removed `static` and implemented non-null `alwaysfails` Release loop + `ri.Printf(0, "%s (%s) released\\n", ...)` when `r_logFile->current.integer`.
- `R_DestroyParticleCloudBuffer` (`0x10011e10`, 72 B): matched via `R_ReleaseAndSetNULL`.
- `R_FinishAttachingToWindow` (`0x100120c0`, 60 B): bound once `R_CreateDevice` (`0x100128b0`) called it.
- `R_ReleaseForShutdownOrReset` (`0x10012210`, 269 B): bound once `R_ShutdownHardware` (`0x10012db0`) and `R_ResetDevice` (`0x10013690`) matched.
- `R_UpdateGpuSyncType` (`0x10012880`, 39 B): removed `static` and called from `R_CreateDevice` / `R_UpdateFrontEndDvarOptions`.
- `R_SetupWindowParms` (`0x10012b90`, 133 B): extracted non-static `void R_SetupWindowParms(GfxWindowParms *wndParms)` at `0x10012b90`.
- `R_ReduceWindowSettings` (`0x10012c20`, 91 B): extracted non-static `bool R_ReduceWindowSettings()` at `0x10012c20`.
- `R_ShutdownHardware` (`0x10012db0`, 168 B): extracted `R_DestroyGameWindows` (`0x10012a90`), matched `R_ShutdownHardware` 100% and bound.
- `R_ShutdownStreams` (`0x10013030`, 68 B): removed `static` from `R_ShutdownStreams` (68 B, `why == []`).
Also achieved 100% byte matches (`hits` in `cmp.json`) on `R_SetUpWindow` (`0x10012ac0`, 64 B), `R_InitHardware` (`0x10012c80`, 289 B), and `R_ResetDevice` (`0x10013690`, 319 B).

Remaining `r_init.obj` chunks in `docs/CHUNKS.md` logged as not source-fixable:
- `0x10011640` (`R_StoreDirect3DCaps`, 960 B): 100% byte-matched (`hits: ['0x10011640']`), blocked only on external callee `R_CheckDxCaps` (`0x100114f0`).
- `0x10011f00` (`R_ResetGamma`, 16 B): below `cmp.py` 20-byte indexing threshold; emitting out-of-line shifts downstream `.text` by 16B and unbinds `d3dx9:cassembler.obj` (`GetSemanticName`) extent.
- `0x100123d0` (`R_EnumerateDisplayModes`, 741 B vs retail 738 B): 3-byte register allocation difference (`ebx` vs `edi` induction variable for `resolutions` array after `std::sort`).
- `0x100128b0` (`R_CreateDevice`, 272 B): 100% byte-matched (`hits: ['0x100128b0']`), blocked only on `R_EnumerateDisplayModes` in caller `R_CreateDirect3D`.
- `0x10012a90` (`R_DestroyGameWindows`, 48 B): <20B body (`19 B` before padding), below `cmp.py` 20-byte indexing threshold.
- `0x100137d0` (`R_CanRecoverLostDevice`, 24 B vs retail 20 B): MSVC 7.1 emits `xor edx, edx; cmp eax, 0x88760868; setne dl; mov al, dl; ret` (24 B) instead of `cmp eax, 0x88760868; setne al; ret` (20 B) for both `static bool` and non-static `bool`.
- `0x100137f0` (`R_RecoverLostDevice`, 201 B vs retail 203 B): 2-byte difference at `+0x0ab` where retail has `jmp +3; lea ecx, [ecx]` inside the inlined `R_FinishLoadingModels` tail.
- `0x10013fd0`, `0x10014020`, `0x10014030`, `0x100141e0`, `0x10014370` (`std::sort` template helpers): already emitted at exact sizes (`iter_swap`, `swap`, `_Dist_type`, `_Val_type`, `_Iter_cat`, `_Rotate`); `iter_swap`/`swap` have duplicate COMDAT hits (`0x10013fd0`/`0x100141e0`) and `<20B` helpers are below `cmp.py` threshold.

# RB_SetupPassDx7 jump-table and loop probe - 2026-11-06

RB_SetupPassDx7 (10039b40, retail 1124, ours 1104): probed semantic switch 0/1 cases in inlined RB_ApplyMaterialImageOverride (stays 1104, compiler optimizes out empty cases matching default), early return from case 0/1 (collapses pass loop into 937 bytes by dropping trailing sampler/texcoord setup), and pointer-incremented sampler iterator (stays 1104, strength-reduction arithmetic still generates 4-entry jump table and different loop frame). Restored.

# RB_UpdateViewportConstants deferral - 2026-11-06

RB_UpdateViewportConstants (retail 1003e690, 366 bytes; our size 315 bytes at rb_state.cpp:975): unbound in referee because 1003e690 is cataloged as FUN_1003e690 with NO_SOURCE_OWNER in retail_functions.tsv, leaving the symbol unbound in BLOCKERS.md. Called from RB_BeginViewCmd (100321f0) and RB_SetRenderTarget (1003ea30 in our source, though retail 1003ea30 does not call it). DEFER per instructions until ownership/layout binding is established.

# Material_Register shrink-wrap probe - 2026-11-06

Material_Register (10017100, retail 144): probed if (!found) block structure, __forceinline helper for load path, and forward goto load (all emit 144 bytes by placing found-return at function exit, but push esi remains in prologue at entry rather than deferred/shrink-wrapped into the load block as in retail; byte referee rejected). Restored.

# RB_EndSurface structure probe - 2026-11-06

RB_EndSurface (1003a8d0, retail 202): probed early return with !RB_IsTechniqueDrawable (stays 206, clear block placed after draw requiring 6-byte near jump), forward gotos with clear before draw (emits 150 bytes, tail-calls un-inlined RB_LogPrint instead of inlining), and inverted RB_IsTechniqueBlocked predicate (stays 206, compiler reorders clear block after draw causing 6-byte near jump 0f 84 instead of 2-byte short jump 74). Restored.
# RB_TessXModelSkinnedCached size probe - 2026-11-06

RB_TessXModelSkinnedCached 10041140/276: ours emits 277 bytes vs retail 276.
The single byte difference is instruction 64: retail emits 5-byte A1 opcode
mov eax, [backEndData] while ours emits 6-byte 8B 0D mov ecx, [backEndData].
Probe 1: separate renderer local variable. Emits 277.
Probe 2: explicit intermediate skinnedCacheVb pointer variable. Emits 277.
Probe 3: hoisted buffer declaration at function scope. Emits 277.
All three probes fail byte matching and are restored. Max 3 probes reached.

# DX7 direct-expression follow-up - 2026-11-05

R_TransformRigidVertexDx7 explicit six primary-derived expressions under local
optimize("p",on) stays151 but changes operation scheduling without matching.
Adding local optimize("g",off) destroys the register ABI/frame and fails.
The same explicit expressions under the original fast-FP profile also fail.
All three source variants restored exactly; no coverage credit. Native32-bit
skinning fixture passes the explicit-expression variant (512 scalar/SSE/cache
cases plus XSurface routes). Logs:proof/latest/nov05_dx7_explicit_{precise,
no_global,fast,native}.log. The final local DLL belongs to a rejected probe;
use the canonical clean-CI meter, not that diagnostic build.

# Additional bounded source probes - 2026-11-05

Screenshot downsampler100259a0/363: noinline stays369; three-element accumulator
with blue-first assignments stays369; channel accumulation/quantization loops294.
All fail byte matching and are restored. Resampling native fixture passes.
Moving vector helpers into r_model as forceinline with noinline wrappers leaves
310/151/124/101-byte helpers unmatched; TU list, fixture and layout restored.
Local optimize("a",on) on rigid vertex wrappers fails and is restored.
The two manually tested float-pointer orders (position,tangent,normal,binormal)
and (position,tangent,binormal,normal), followed by bone/output, fail. A finite
search covers the remaining22 orders in that same subset. Read its results at
build/vertex-order/results.jsonl; do not repeat it. This is not all720 possible
six-parameter signatures. Source is restored automatically when none passes.

Standalone VC7.1 optimize("p",on) preserves parenthesized sum grouping without
intermediate stores, but still reverses multiplication evaluation. Listing:
workspace/build/codex_boundsoutside_1016_02/tmp/precision_probe.asm. This is
compiler evidence only, not a renderer match or a production flag change.

Additional rounding probe2026-11-05: original VC7.1 /O2 /QIfist emits
FISTP QWORD for biased int, long, unsigned, short, local-int, volatile-int
and output-pointer conversions. Target I_fround uses FISTP DWORD. No source,
flag or assembly-accounting change retained. Listing:build/tmp/round_probe.asm.
Do not repeat these seven scalar/storage variants.

# Rigid/model boundaries and compiler FP probe - 2026-11-05

GetRigidTransform's arithmetic was correct; definition-level noinline reproduces
retail's stacked output pointer and scale while keeping the real ECX/ESI/EDX
inputs.399 bytes pass both local referees and all retained extents; clean CI
is required before reporting new progress. Frozen row:rigid_transform_20261105_warm_bind.json.
Cached model skinning's16-byte aligned bone plus shared input captures reproduce
the254-byte extent/prologue, but register allocation and child kernels differ.
No credit for that draft. Native skinning and model draw fixtures pass.

Cache caller comparison/positive-block form stays195/193. Skin helper noinline
batch fails; it outlines the135-byte command into59 bytes. Vertex helper
noinline tests fail; noinline removal and early capture in the skinned dispatcher
also fail. Restored all of those probes. Bare noinline on original fullscreen,
cube, shader text and lighting-cache helpers retains every match but adds none;
all four attributes restored. Never repeat this batch as new work.

Original VC7.1 rejects _clearfp as an intrinsic (C4163); a valid standalone
probe tail-jumps to __clearfp. Material_CreateShader needs target FNClEX and
other stack layout work. No assembly added and no compiler-impossibility claim.
Compiler listing/log:build/tmp/clear_probe.asm and proof/latest/nov05_clear_intrinsic_probe.log.

Two complete source snapshots are added from successful byte/binding evidence:
r_dvars and r_splitscreen. R_ClearFlares is not promoted under the snapshot's
unique-raw-hit gate: its empty body is independently binding-certified instead.
TU accounting now retains that existing short-body certificate rather than
silently discarding it. This counting correction is not new code recovery.

# Material and near-match probes - 2026-11-05

Material_Register explicit else scope remains145 versus target144; rejected.
Function-local optimize("s",on) produces124 with a different frame; rejected.
Both restored. Material_CacheShaderText commuted pointer-add operands remains
173 with the wrong SIB operand order. Swapping width/height declarations in
R_PrepareStaticModelLightingCache remains222 with the wrong store register.
Both restored. Logs:nov05_material_scope/size and nov05_nearby_operands under
workspace/work/proof/latest. No bytes accepted from these probes.

Sun settings826: a volatile reference to the existing blind-fadein dvar pointer
keeps its load after the preceding sun stores, matching all bytes.144 native
sun routes pass. Binding remains blocked by Material_Register145/144, then
Material_LoadBinary183/171 and material fixup dependencies. Zero coverage credit.
Do not repeat register selector syntax sweeps; the cache index load-order fix
is independently accepted and retained by both guards.

# Fullscreen default selector replay - 2026-11-05

Explicit default switch emits144 rather than149 bytes and again loses the
protected10022b90/10022c30 bodies. Restored. This duplicates the recorded
November3 selector failure; do not retry it. No source coverage gained.
Log: workspace/work/proof/latest/nov05_tracking_default.log.

# Predicate cohort results - 2026-11-04

Explicit blind/glare zero/one/fraction branches match352 bytes at1003bda0
AND every binding. Source avoids preloading zero before the min-dot test;
no flags, ABI, assembly, helper copies or link-order changes for this body.
The sun-loader base pointer initialized after the clear matches208 bytes at
10029230 but remains blocked by the unmatched SetSunFromDvars826 dependency.
Neither its raw match nor the benchmark201/fill918 raw matches earn coverage.

EndSurface local size optimization outlines helpers (93 bytes). Forcing the
real technique/logging helpers inline under that setting gives173, not202.
Explicit logging expansion plus goto under original flags gives206 again.
All are rejected; restore the original surface source and its native fixture.
Never repeat these branch/size/inline variants without new TU-level evidence.
Point comparator int return/precision probe emits215; contiguous deltas,
canonical dot order and reversed equivalent comparison still215. Restore its
original source. Glow early-return spelling remains212 and is restored too.
Set2D retains its actual scene-viewport correction and float/store structure;
854/847 remains unverified. Native864 matrix/8 overflow/240 quad/109 query,
631 point-light,119 late-post,94 sun-render and144 sun-command cases pass.
RB_IsLogging global forceinline declaration is removed with the failed surface
probe; the fresh regression must retain the new352-byte sun body afterward.

# Backend return widths and viewport structure - 2026-11-04

Same-size draft scan found Benchmark2D201 and TestFill918 differed only in
float/double constant operands. A float Benchmark2D return, with a float-zero
fallback, reproduces both complete byte bodies. Binding still requires the
DrawStretchPic393 -> Set2D -> EndSurface chain; raw matches are not credit.
The single existing RB_Rdtsc assembly definition is byte-for-byte unchanged;
the backend source fingerprint is re-pinned after reviewing only real C++ edits.

PINNED Set2D1002e020 branch at1002e066 loads1072dde0/dde4/dde8/ddec, i.e.
backEnd.sceneViewport x/y/width/height at3e0..3ec. The previous draft and its
native oracle incorrectly used the separate backEnd.width/height fields.
The fixed fixture seeds scene333x199 and output640x480 to distinguish them.
Full viewport uses dxState renderTargetWidth/Height at1076671c/720.
Viewport struct copy plus local precision-on yields the target9c frame and
its complete float setup sequence. Draft801/847 still differs in zero store
and cache/loop scheduling. Grouped-zero memset emits rep stosd, but retail
uses eleven scalar zero stores then five one stores; use that actual order.
Retail also clears projection flags1/2 with one unaligned16-bit store and
flag3 with one byte store. This is an observed PC operation, not a new ABI.
Positive-if/else EndSurface still206/202; restore its original source and
probe local size optimization once. No other functions receive this setting.

# Shared cubemap generator - 2026-11-04

Target10160/786 is pinned by the genuine43-byte light-grid caller's call at
1069f. Public callback targets104a0/465 and106b0/256 already bind. Do not use
101e0 (middle of this function) as its start. Original candidate754 has a98
frame versus target9c and keeps row+0.5 in x87 instead of target float slot.
Local precision-on emits757 with a4 frame, extra conversion rounding and
integer bit-pattern stores for conditional float constants; reject it.
Original flags restored. Next grouped source test makes the three vector
stores/address calculations explicit and spills only the observed row offset;
no ABI/flags/assembly/root changes. That grouped version emits761/786; frame9c
and the prologue register/table initialization now agree, but independent vectors
occupy different stack slots, chained zero assignments emit reverse stores, and
VectorMA consumes its volatile scalar argument once. Next test uses a contiguous
3x3 axis aggregate, ascending zero stores and explicit scalar row expressions,
with row-base calculation inside the observed positive-resolution branch.
Contiguous axis storage gives770/786 with the full frame and axis offsets
correct; remaining differences are row-base x87 retention, two loop-control
slots, callback argument registers and final cube-call scheduling. Early row
initialization aligns its store. An explicit face pointer/count loop also770
but moves the descriptor cursor to its third component; reject that loop and
restore the simple face-index loop. VectorCopy plus scalar += does not restore
retail x87 row-base retention under this LTCG context. Do not repeat these
copy/precision/operand-order forms without new caller or TU evidence.
Existing134 procedural cases cover six
axes, sizes0/1/2/3/16/32/64, callback arguments and output guards.

# Lightmap weight row lifetime - 2026-11-04

Retail Image_LoadLightmapWeights1000fe90/605 retains image in EBP, row index
in memory, pixel cursor in EDI, x in EBX. Original589-byte draft keeps row in
EBP and loads image only after loops. A volatile row plus load-once tail gives
644 bytes and the correct1060 frame/image lifetime, but makes all four array
subscripts reload the volatile row. Native1024 directions/4096 packed bytes
pass. Next use the target-observed sequential pixel cursor and confine volatile
row access to the tail, preserving ordinary row reads in the direction formula.
Scoped volatile tail plus an ordinary row read and explicit sequential pixel
cursor reproduces all605 bytes; binding/regression still required before credit.
R_GetLightmapWeightsForDir279 and Vec2Normalize107
are already independently bound; the builder blocks Image_LoadBuiltin519.

# Fixed-function image expansion - 2026-11-04

Full retail pass10039b40 ends10039fa6 (1127 bytes), not the865-byte
candidate length. Retail expands material-image lookup and BOTH stage-state
wrappers. Forceinline on GetMaterialImage grows candidate865->1104, retaining
the standalone90-byte lookup and all2521 protected extents. Pass remains
unverified. Do not infer boundary from a candidate-length-truncated fdiff.
Retail override10038920 has six switch slots at10038984: return,return,
color,normal,specular,water. Source case order color/specular/normal/water
fixes emitted block ordering; explicit empty0/1 cases still compact to four
slots and retain the subtract2. Current helper116 remains unmatched; its
instruction stream otherwise agrees up to the switch range operation.
Function-local optimize("g",off) changes helper116->172, standalone lookup90->91
and pass1104->942. This is rejected; restore the original optimization flags.
Independent native fixture covers200 real lookup/override routes, pointer-key
misses and empty tables. No credit for tests or partial pass similarity.

# Bounds component/helper structure - 2026-11-04

Component loop using existing int i gives443/441 and passes324 independent
geometry cases. Existing MatrixTransformVector+AddPointToBounds calls give475,
also pass324, and are rejected. Shared helper definitions stay untouched.
Restore the committed443-byte matrix-typed draft and its fixture. No new
coverage. Do not repeat component unrolling or shared-helper source forms.
Next investigate another dependency rather than more floating expression
permutations in this function.

# Gamma ramp publication - 2026-11-04

Moving gamma index increment after the word store changes counter register
to targetEDX but leaves induction updates late. An explicit linearValue ramp
(+257 before store), then index and entry increments, produces exact157-byte
body10011f10. Existing I_fround assembly remains excluded. Its four callers
add475 pure C++ bytes. All2521 extents pass;20 retention negatives and576
capture/35 gamma cases pass. Sun pointer/field volatile views and alpha word
memcpy do not fix pointer scheduling; all sun edits are restored. Water
parameter cursor and delayed log2M initialization fail to resolve FFT data
promotion. Top-level volatile FFT input changes VC7.1 decoration (PAU toRAU),
needs matching declarations, but still emits529; both declarations restored.
Do not repeat these interface/source variants. FFT keeps only its observed
frame-pointer policy. Receipt:nov04_gamma_capture_checkpoint.json.

# Bounds and FFT structural probes - 2026-11-04

Static bounds1002a360/441: local volatile matrix pointer gives433 versus
original406 and matches stack frame size. Scoped matrix/index memory lifetimes
and one surface lookup per iteration give443 with the target stack slots and
retained vertex-buffer base. Matrix-typed axis replaces the flattened pointer
at both declarations and its actual instance-axis caller; code stays443.
Target-order scalar accumulation, including explicit two-step sums, does not
resolve the optimizer's product reassociation. Remaining: matrix increment
register, surface-entry scheduling, x87 product/compare choices, final-free
register.324 independent bounds cases pass (empty/multiple meshes, bones,
NaN/infinite ordered extrema, allocation/free order, guards). No byte credit.

FFT target1005ee60 endsRET1005f073:532 bytes. Frame-pointer-only pragma gives
529 versus original556; this isolated requirement was not covered by the
older aggregate-save plus/Oy-562 trial. Explicit bit-reversal scan pointer
gives545 and is rejected; original scalar source plus frame-pointer policy
retained.168 independent transform/stride cases pass. Caller1002c570/165
passes data on stack and log2 inEDX; current recipe promotes data inESI,
forcing a different water-wrapper register layout. No ABI/signature change is
justified by this alone. Next inspect caller/callee metadata; do not repeat
scan-pointer or scalar-product spelling sweeps. Whole-file/C++ goal unchanged.

# Static-model texel cache - 2026-11-04

Renderer-load reordering leaves356/341 unchanged and is removed. Per-texel
height read stops cached-stride induction and yields341 bytes, differing only
in increment order. Advancing component before column matches341 completely.
Both byte and binding referees accept it; all prior2514 extents survive.
The285-byte quantizer also resolves but contains unchanged I_fround assembly,
so only341 bytes enter C++ accounting. Protected extents now2516. Native
lighting fixture passes; eight retention negatives reject regression. No
compiler flags or assembly source changed. Receipt:nov04_static_lighting_checkpoint.json.

# Per-TU filtering and shutdown policies - 2026-11-04

Non-/GL rb_imagefilter source emits538, still not the543-byte target, and
loses21 protected extents (mostly shared rounding instances) across the DLL.
REJECTED; exact original profile/source restored. No fake roots or gate changes.
SaveLightVisHistory target10037790/94 is established by matching shutdown
callsite100130d7. Original100-byte body differs only in two immediate-zero
stores versus XOR ECX/shared-register stores. Local size policy emits93 with
wrong frame/call shape; memset and shared pointer-zero casts remain100.
All source/policy trials restored. Do not repeat these combinations.
_ReadWriteBarrier is accepted byVC7.1, but in the isolated LTCG cache probe it
retains a single cached pointer and emits94 bytes, not target111. Do not assume
an accepted intrinsic establishes the desired memory-order code generation.
Current grid111-byte draft remains uncredited; full regression now rerunning.

# Filter pass-pointer lifetime - 2026-11-04

GenerateGaussianFilterChain538/543: delayed initial pointer assignment makes
no difference. Reusing curPass at symmetric2D call changes to514 but causes
LTCG to pass filterPass inEAX, unlike the target stack argument. Both source
trials rejected and original restored. The target public-helper ABI motivates
checking this TU without/GL; no conclusion until all existing gates pass.
Draft source snapshot: build/tmp/filter_pass_lifetime_trial.cpp.

# Isolated grid compiler probes - 2026-11-04

Two actual cache routines reproduce the three remaining SIB mismatches in a
small pinned-image LTCG DLL. No renderer relinks or new production roots.
G5/G6/G7, integer-address view and word-pointer view do not change them.
Original source compiled asC, union word/byte view, and alias-policy a/w/aw
all retain the99-byte cached-pointer shape. Disabling global optimization
changes frame/argument ABI and is rejected. Explicit byte serialization emits
six byte stores, not three words. Global volatile declarations alter the
pre-call reads and register assignment and are rejected. No coverage added.
Receipt: proof/nov04_grid_isolated_compiler_trials.json. Probe files are in
build/tmp/grid_*; these exports exist only in isolated diagnostic DLLs.
Stop repeating these policies/source representations. The production111-byte
draft remains three SIB bytes away; next inspect real TU/caller metadata.

# Light-grid insertion memory order - 2026-11-04

RB_InsertGridVisLog target10035bd0/111 versus original99. Target reloads
s_vc_log for each ushort write, then reads/increments s_vc_logCount. Fixed
memcpy stores alone remain99. Function-local volatile pointer reads produce
111 but count load moves before last store. Local volatile count read/update
restores all target instruction ordering. Current111-byte draft differs ONLY
in three SIB encodings: [eax+esi] versus target[esi+eax], likewise EDX/ECX.
Volatile destination stores and integer-address addition did not fix encoding;
original ushort indexing also retains the three differences. No credit and no
referee masking changes. Native135 cache cases,54 boxes and1152 visibility
routes pass. Do not repeat these address/store spelling trials.
Raw matched GridVisLogIndex129 and GetValidGridPoint188 remain blocked by
this leaf. Physical build is diagnostic; last V3 checkpoint is5fcfc0e.

# Viewport vector grouping - 2026-11-04

PINNED matching RB_SetRenderTarget tail jump1003ec0f->1003e690 establishes
viewport target366 bytes. Vector2Set/Vec2Scale/Vector2Add/VectorMA2 form emits
354 versus scalar315. Sequential width reciprocal before height conversion
agrees with target instruction ordering but remains354. Separate origin and
center arrays do not change it; local precision policy emits422. All rejected;
original source restored.240 behavior cases pass for the initial vector form.
Snapshot retained only in build/tmp/viewport_vector_trial.cpp, no coverage.
Do not repeat these helper/precision combinations.

# Screenshot dependency group - 2026-11-04

R_LevelShot159 and R_TakeResampledScreenshot150 are exact raw hits, blocked
by R_ResampleImage. Resampler target10025d10/360 versus draft364 calls
Downsample100259a0 with stride on stack; draft passes stride inEDX.
Downsample target363 versus draft369; blue-first source assignment leaves
369 and the ABI unchanged. Rejected and restored. Original upsampler497
versus target503 at10025b10 also differs. Next inspect the sampling helpers'
argument liveness/arithmetic as a group, not isolated caller formatting.
Native fixture execution hit sandboxSIGSYS; rerun elevated before claiming
behavior verification. No coverage added; physical build is diagnostic.

# Fullscreen tracking dependency - 2026-11-04

Image_TrackFullscreenTexture149 at1000c9d0 blocks the2102-byte raw match
R_InitRenderTargets. Its original draft differs only in the first selector's
register/load order. Existing dimension helper calls and direct ternaries
both emit216; two offset switches198; width-only offset switch146;
width-default branch144. All fail. Restore original149-byte source; no new
coverage. Existing fullscreen and setup fixtures pass1152 allocation cases,
three usage paths and48 wrappers for the helper-call version. Do not repeat
selector-spelling sweeps; investigate original TU/inlining context instead.
Also failed 11-04: vidConfig width/height hoisted into locals before the
platform loop; regression lost checkpoints 0x10022b90/0x10022c30. Restored.

# World vertex copy grouping - 2026-11-04

Vector-copy helpers emit446/472, grouped fixed-size memcpy emits188/472,
and position helper with scalar texture coordinates emits461/472, identical
to the original indexed form. All are rejected; original source restored.
72 actual upload cases pass for grouped copies. No source coverage added.
Do not continue helper/copy spelling sweeps; inspect compiler/TU context.
Physical build is diagnostic;11fee6d remains last full V3 checkpoint.

# World vertex pointer traversal - 2026-11-04

Explicit source/destination pointer iteration emits462 versus retail472
bytes (indexed source461). All72 actual world-upload fixtures pass, but
register assignment and unrolled copy structure differ. Rejected; original
indexed source restored. No coverage added. Physical build is diagnostic.
Next inspect the retail unroll remainder/control flow before more traversal
spellings. Last full passing checkpoint remains11fee6d.

# Recursive parser size-policy probe - 2026-11-04

Function-local optimize("s",on) emits466/540 bytes and changes the frame,
register allocation and instruction forms throughout. Rejected and removed.
This does not justify a global flag change. No coverage added. Next select
another dependency group rather than continuing this compiler-policy sweep.
Physical output is diagnostic; last full passing checkpoint remains11fee6d.

# Recursive parser linkage probe - 2026-11-04

Removing static from Material_ParseCodeConstantSource_r still emits589/540
bytes with the same first discrepancy. Probe rejected; original linkage
restored. No new coverage. Physical build is diagnostic; committed checkpoint
11fee6d remains the last full regression proof. Do not repeat linkage alone.

# Recursive constant-source loop trials - 2026-11-04

Inlining only the evidenced first token read emits589/540. Compiler repeats
the dot-validation failure path on its recursive-tail back edge. Retail
10019b9d jumps10019a85, reusing the original validator/read block. Explicit
goto and scoped-for forms both emit731; both are rejected.136 actual test
paths pass for both. Restored the589-byte recursive draft; it and the358-byte
caller remain uncredited. Do not repeat equivalent loop spelling trials.

# Constant parser dependency cohort - 2026-11-04

Material_ParseConstantSource first-token inline boundary produces the exact
358-byte retail body at10019ca0. The full regression retains2512 extents,
but binding correctly withholds credit: its recursive parser is unmatched.
No source counter increase. Retail calls10019dca->1005fa50 for the second
read; the first expands the parser and calls ParseExt1005f690. Next recover
the recursive parser at10019a80: first token inline, later token public.
Actual136-path constant-parser fixture passes.

## Parser emission trials - 2026-11-04

Rejected /OPT:REF: it drops1140 protected extents. Original NOREF/NOICF
flags restored; no fabricated roots or extra exports. Tiny compiler probes
show that an ordinary cross-TU reader can inline at direct sites while a
constant fastcall pointer preserves the cold ECX call. In the real material
TU this produces534/587 bytes because pushback stays out of line. Forcing
the public pushback definition inline then fails to emit its required public
symbol (LNK2001). Neither trial earns credit. Restored the hash-checked
passing shared-header recipe. No more emission/flag sweeps in this cohort.

The passing recipe emits private helper copies (Com_ParseInternal3,
Com_UngetTokenInternal2); they remain an explicit whole-file layout blocker.
One source implementation is shared; this is not a claim of historical TU
provenance or final DLL structure. Full-body byte/binding gates stay intact.

# Verified material parser and PC parser layout - 2026-11-04

Material_LoadPassVertexDecl587 at100191a0 passes both referees and all prior
2511 extents. C++117113/253580=46.183847307%,722 bodies; new protection2512.
No new assembly. Actual source call is Com_Parse1005fa50, not OnLine1005faa0.
Wrong early callee labels caused unnecessary boundary trials; those labels are
incorrect. Verify target addresses before inferring names from normalized diff.

The active PC type lives in headers/PC/universal/com_types.h, not the inactive
body of common_types.h. Its tokenPos and prevTokenPos order was reversed.
Production offset guards caught the inactive-header mistake; it was reverted.
Both actual declarations now match the target, including line/backup fields.

Caller-local inline_depth0 suppresses required expansions and is removed.
Public noinline Com_Parse plus shared forced-inline core reproduces the audited
mixed sites without duplicating parsing logic. Com_ParseExt must have C++
linkage across TUs; its former static linkage caused a link failure, corrected
without extra DLL exports. Header core uses1 for newline allowance, compatible
with both declaration families; qtrue was unavailable in renderer headers.

The insertion loop uses explicit stop tests and the capacity comparison derives
from sizeof the routing array, producing retail JB/JAE and register warning
argument.97 parser cases (including a newline before the source token),24
actual token/pushback cases, both actual layouts and affected fixture batch
pass. Four retention negatives pass. Counter/retention gates are unchanged
apart from adding the immutable new-body ratchet. Receipt:
nov04_vertex_decl_checkpoint.json. Raw file equality12.903750259%; no V4/V5.

# Small helper source and candidate checkpoint - 2026-11-03

Surface-loader bit-expression probe: explicit reversed-operand assignment
still emits1503 bytes, no full-function hit. Existing blend helper remains
a123-byte raw candidate at1002d420;288 stream fixtures pass. Restored the
clearer compound assignment. This does not prove the selected draft freshly
matched; no coverage added. Avoid further bit-expression spelling sweeps.

XModelReadSurface traversal: move blend-pointer increment after reading the
current record,1548->1503 versus retail1519. All288 native packed-stream cases
pass. First normalized disassembly difference moves to instruction243, inside
unrolled blend records. Separate current-record temporary instead emits1534
and changes early register assignment; rejected. Restored selected1503-byte
trial source. Both probes exit3; ZERO coverage. Physical build is rejected
second trial, not a fresh proof for restored source. See nov03_xsurface_draft.json.

Occluder count-lifetime wave: separate immutable allocation count and mutable
loop countdown changes551->567 versus retail568. Native actual-loader tests
pass. Declaration-only reordering leaves the same567-byte mismatch. Both
byte probes reject; zero new coverage. Keep this connected partial source;
next inspect count/input register lifetimes, not more declaration spellings.

Occluder coefficient wave: explicit stores reload out->planes as retail does.
Candidate542->551/568; byte probe remains unsuccessful. Partial source retained
with zero credit. Added actual-loader fixture for empty/multiple records,
nonzero plane/edge/vertex indices, signed-zero plane-side bits, retail edge
input restart and untouched ignoreStackLevel. No canonical src/ promotion.

Occluder loader cohort: reconstructed retail pointer traversal/countdown.
Candidate587->542 bytes versus retail568; still unverified (probe exit3).
Retained as a partial work/src draft, not promoted or credited. Source removes
outer array indexing, preserving per-occluder input edge restart seen in the
retail decompile. Remaining: allocation/input pointer lifetime and inner plane/
edge address generation. Do not repeat the global parser noinline experiment.

Definition-level noinline on Com_ParseOnLine changes the material parser
599->535 bytes, confirming the caller-only attribute did not propagate through
LTCG. Full protected regression rejected this global boundary change; restored.
Target587 also inlines Com_UngetToken where this candidate calls it. Treat the
two parser boundaries as a coupled problem. No new verified credit. See
latest/nov03_parser_definition_build.log for exact regression losses.

Material cohort: retail100192d1 calls Com_ParseOnLine out of line; a caller-TU
noinline declaration does not reproduce that boundary under the pinned LTCG
build. Parser stays599 versus587 bytes; exact-byte probe failed (exit3).
All96 actual DX9 parser fixtures pass. Restored declaration; zero new credit.
Next inspect the definition and caller/callee compiler group, not pointer
spellings. Sorting differences require a register/value trace before edits.

Bounded probes: cache width/height declaration/publication order and shader
text pointer addition order both failed exact-byte checks (exit3). Restored
both sources. Full verification skipped; zero new coverage. Logs are in
latest/nov03_cache_height_probe.log and nov03_shader_pointer_probe.log.
Physical build is diagnostic;39399f4 remains the verified checkpoint.

Pointer-iterator shadow trial:70 behavior cases pass; exact-byte probe fails
(exit3). Restored source. No full binding/regression run and zero added credit.
The physical build is diagnostic; last verified checkpoint remains39399f4.

C++116526B/721 bodies=45.952362174%;+204B/+7 sincebb21ec4.2511 protected
extents retained. Transparency46 is newly matched source; six shorter-search
candidates add158B from existing C++ source. Six library extents stay separate.
The sole discovery change permits12 fixed bytes instead of16 alongside a4-byte
search run; original binding/byte/data/extent/call gates remain unchanged.
15 newly found candidates yield12 accepted extents. Before/after candidate
receipts prove all prior extents/hits unchanged. New warm files pin all gains.

The direct shadow-plane comparison removes float assignment stores and matches
retail's69-byte length, but its pointer is centered at+8 instead of+4. This
partial source improvement is kept without credit.70 actual shadow cases pass,
including all five planes, three corner offsets and negative/zero/positive/NaN.
Failed model Bool/result-flow variants were restored, as were culling product
spellings. No new assembly. Receipt: nov03_small_helpers_checkpoint.json.

# Verified buffer layout and window settings - 2026-11-03

2026-11-03 helper wave: changing R_CheckTransparencyMsaa's result from bool
to the existing byte type Bool matches all46 bytes at100118d0, including the
AL-only result normalization. Both referees/regression pass; +46 pure C++ bytes.
The actual helper fixture covers30 sample-count/HRESULT pairs, exact COM
arguments, and strict S_OK (positive HRESULTs are false).
Caching fallback values and a shared reduction label produced88/91 bytes;
restored. Culling multiplication spellings/standard dot order produce the
same71-byte mismatch; no gain. Model-name explicit-return and Bool trials
produce56/62 bytes and remain unverified. Shadow receiver one-expression
trial reduces102->88 but still rounds through a float local; no gain yet.

2026-11-03: forcing Image_GetAvailableHashLocation inline lost protected extent
0x1000cc10. Referees ran, regression rejected it; source and fixtures restored.
Width-only platform getter inline lost both protected shadow extents and was
also restored. Neither trial adds coverage.

C/C++116322/253580=45.871914189%,714 bodies; +391B/+9 bodies sincecfe7803.
The neighboring-region rule only narrows existing engine C++ raw hits, requires
both surrounding anchors at one translation, compares the complete intervening
code/padding and HIGHLOW sites, and rejects omitted functions. Independent
certification from a frozen pre-discovery seed and unchanged old-referee replay
reproduce the entire final accepted set.18 removal negatives pass. Dependencies
from the unrestricted81-row preview are NOT canonical progress.

r_buffers now has retail function order and identical offsets0/224/304/336/416/496
in a515-byte span, including padding. All6 bodies pass both referees; the exact
source is in clean src/. Ten complete files/61 emitted functions are verified.

R_StoreWindowSettings now matches208 bytes:190 code +18 table/padding. The
shared case-result labels reproduce retail JE/JGE order and share the forced
aspect stores. The existing I_fround assembly excludes190 from C++ credit;
its18 table/padding bytes are also excluded.36 assembly-bearing bodies/8601 code
bytes are excluded in total. Both ratchets reject deleting this new extent.
R_CreateDevice remains blocked by resource initialization, so adds no credit.

Native126 video cases,1248 picmip policies,1024 lightmap directions and snapshot/
discovery fixtures pass.2498 protected extents survive. The coverage publication
fixture exercises the actual shell fragment: failed producers preserve the prior
JSON; successful producers atomically replace it. No new assembly or workers.

Failed probes: image/G7 leaves fullscreen149 and picmip511 unmatched; restored
profile. Local precise lightmap mode501->581; I_sqrt calls alone unchanged581.
Precise headers break UnGetLeanFraction19; reverted. Volatile normalization
length597; Vec2Normalize593; Vec2Multiply+Vec2Normalize589, still not605. A
channel loop produces472 and is reverted. Existing shared helpers are retained
in the tested589-byte draft. Vec2LengthSq was only declared, not implemented;
its trial link failed and the call was corrected to the real Vec2Multiply.
Fullscreen counter scope and shared shutdown-image local give no match; reverted.
Volatile picmip store, BSP product order and cubemap pointer spellings add zero;
reverted. Do not repeat these exact variants or count size proximity.

Receipt: proof/nov03_buffer_window_checkpoint.json. Whole SHA/GPU smoke unfinished.

# Accepted direct-callee ambiguity resolution - 2026-11-03

Six existing C++ bodies add513 verified bytes: two angle trackers174 each,
Com_ParseFloat74, technique lookup wrappers32 each and DD drastic callback27.
C/C++115931/253580=45.717722218%,705 bodies. Source/library protection now2488
extents. No new assembly. Library/STL gains are accounted separately.

callee_placement only narrows existing raw hits using direct calls to placed
functions and rechecks full masked equality. All original byte, relocation,
binding, data, import, extent and call-closure gates remain. An independent pin
extractor used ONLY previously accepted callees; unchanged old-referee replay
accepts exactly the same set.12 C++ deletion negatives and the discovery fixtures
pass. No compiler rebuild or worker was needed. Whole texture-memory TU passes
all6 emitted bodies; clean src/ now9 complete files/55 functions.

Post-particle trials remain uncredited: fullscreen width-before-height145 and
switch-minus-one146 both lose two protected160-byte cookie initializers; rejected
and reverted. Upload local declaration order keeps282 but misses. BSP cursor
scope/VectorCopy/cross-product trials remain unmatched. Shader _clearfp intrinsic
probe emits C4163 (not available); removed. Moving its entry declaration changes
no bytes. These facts do not prove every C++ matching approach impossible.
Evidence: nov03_post_particle_trials.patch and nov03_clearfp_intrinsic_probe.txt.
Receipt: proof/nov03_callee_checkpoint.json. No pause or goal completion.

# Accepted particle source - 2026-11-03

The final source matches10011bf0/544 fully: UV table declared before the index
table, const ordinary arrays, != loop bounds, three-float xyz local and vertex
increment inside the corner-loop body. All544 bytes and bindings pass. Its real
call site disambiguates R_FinishStaticVertexBuffer10005020/73. Net +617B;
C/C++115418/253580=45.515419197%,699 bodies. Device-resource creation261
remains blocked by R_InitRenderTargets, so it adds zero. Both retention gates
now protect2450 extents and reject deleting either new accepted body. No ASM.

Volatile UVs produce x87 copies absent from retail and were rejected/reverted.
Scalar positions remove a stack slot; UV memcpy makes a countdown loop. Neither
matches. Reversing the two local table declarations alone fixes all remaining
initialization instructions after the position-array and allocator corrections.
No claim is made that the exact historical source spelling has been recovered.

BSP memcpy/side-expression/pointer-cache batch gives portal405 vs389 and
occluder570 vs568; no accepted coverage. All prior protected extents survive.
Fresh coverage snapshot: proof/nov03_particle_cloud_source_coverage.json.
Deletion negatives: proof/nov03_particle_cloud_negatives.json.

# Accepted index allocator and ongoing particle matching - 2026-11-03

Verified C/C++114801/253580=45.272103478%,697 bodies. Added the genuine
R_AllocStaticIndexBuffer10005090/72 in r_buffers, using SDK COM interfaces.
The fresh original compiler, both referees and all2447 prior extents passed.
Both gates now protect2448 extents and reject removing the allocator. No new
assembly. The existing particle fixture passes all3x1024 particles and2 fault
paths using the actual extracted allocator. Frozen coverage and rejection proof:
proof/nov03_index_allocator_source_coverage.json and
proof/nov03_index_allocator_negatives.json.

GetRefAPI ambiguity resolution previously added112 verified bytes, with an
unchanged old-referee replay and four deletion negatives. Old pending-build
entries below are historical; unsigned-byte Material_MatchToken is retained.

Particle trials: != loop exits retain the real4/6 loops instead of unrolling.
UV memcpy introduced a pointer/down-counter loop absent from the target;
restored scalar UV copies. Recovering the allocator corrected its inlined COM
failure flow and index-pointer register lifetime. Const tables + != + scalar
UV copies produce528 vs target544, with nearly identical control/data flow;
remaining stack slots suggest a three-float position local. That lifetime and
vertex-before-corner increment are under test, uncredited. Mutable tables alone,
scoped size optimization, five shader declaration variants and both picmip
assignment-chain directions failed. Failed byte probes stop before slow binding
checks and never refresh accepted coverage.

Lightmap row-cache trial620->601 vs target611 changed global register allocation
and was rejected/reverted. Do not repeat this exact cache form. Existing BSP
source remains unchanged. One build directory, no workers, no token-cost estimate
available. Whole SHA and GPU execution remain unfinished.

# Definition-order follow-up pending build - 2026-11-03

Last accepted C++ meter stays114617/253580=45.199542551%. No net accepted
C++ bytes from these resumed trials. Do not confuse matching own bytes with
call-closure acceptance. The midpoint helper1002a6d0/81 now byte-matches using
ordered volatile Y/Z minimum reads; its callee RB_GetLightingAtPoint remains
unmatched674 vs target784, so BOTH this helper and the626-byte model caller
remain uncredited. A ranking based only on why strings wrongly treated an
unplaced function as a leaf; inspect its actual direct-call graph too.

The image forceinline trial still emitted216 and was reverted. The vector
midpoint trial emitted92 and was replaced by the81-byte source above. The
sun pointer-address read reordered more of the function and was reverted.
The decoder-initialization order made no gain and was reverted.

Material_MatchToken MUST keep its proven unsigned-byte return: changing it to
C++ bool breaks protected18350/17, which the full gate correctly rejected.
Kisak bool is a structural reference, not authority over that PC evidence.
Current bounded follow-up keeps Bool and its original conversion, moves only
its definition below RuleSetCondition (prototype stays at file top), and parses
the token before loading/passing rule. This tests early/late inlining without
extra assembly, exports, roots or gate changes. The state-rule fixture now
includes the same forward declaration, matching the real TU scope.

Two original-build launches were rejected by automatic approval review because
its selected model was at capacity. Neither ran. This is service availability,
not an unsafe-action finding. Current source is pending a fresh original build;
current physical DLL/bind came from the rejected bool trial, not the fixed source.
The committed b26ed3b receipt and root verified-source snapshot remain the
last accepted checkpoint. Do not promote pending drafts or quote stale outputs.

Raw Rich/linker metadata is in proof/nov03_toolchain_header.json. Both images
report linker7.10 and contain build3077 records. Retail product0x64 count121
versus current112 is recorded, not treated as proof of nine missing source TUs.

# Shared-blocker trials - 2026-11-03

Three bounded grouped builds after b26ed3b yielded no accepted new C++ bodies.
Calling the platform-dimension helpers instead of the existing switch changed
fullscreen accounting149->216. Explicit default and intermediate-index forms
changed it144/146 and lost two protected160-byte shadow-target initializers.
Regression rejected both. All image-accounting edits were reverted.
Aspect-ratio comparison reordering retained a208-byte mismatch and was reverted.
Surface early return kept206 bytes; direct goto flow became150 because logging
was no longer inlined. Parser local-bool/arithmetic returns and count snapshots
also failed. Viewport vector intermediates315->362 were closer but not exact366.
These rejected changes are preserved in scratch/nov03_rejected_blocker_trials.patch;
canonical files were restored with the reverse patch, not truncated/overwritten.
Behavior checks passed, but do not turn them or size proximity into byte credit.

Approval review correctly rejected an earlier scripted edit that could have
truncated files; it was never executed. Bounded function patches were used.

Next wave pins actual target midpoint operand order, decoder initialization
order and sun dvar-pointer load timing. Count nothing until the full gate passes.

# Screenshot source wave - 2026-11-03

Recovered actual helper R_ScreenshotFilename10025960/60, full byte/binding pass.
Target has a256-byte level-shot filename buffer: restoring it fixes all159 own
bytes; resampling dependency still blocks acceptance. Restoring the filename
helper, counter while loop, JPEG capture inlining and second switch default
return makes ScreenShotCmd100263a0/567 byte-identical. The default must return,
not fall through into the print guard; the wrong target made a short branch
and shrank the body by4B. Binding gate still rejects the unresolved LevelShot
call chain. No credit for either of these matching-but-blocked own bodies.

Two bounded pixel-filter lifetime/accumulator batches changed code generation
but matched no new filters. Current downsample369, upsample497 and resample364
remain drafts. Do not repeat scalar accumulator, early scaledColor0, early
column initialization or split dst-base forms without new evidence. All1920
independent area/center cases pass, as do63 command cases. Existing I_fround
contains assembly; any future containing matches require separate attribution.

Four screenshot build attempts in the same output; one stale-source receipt
was rejected because source changed during its referee stage. Never compare
a fresh DLL with the prior cmp/map during an in-flight build. Final serialized
build passed all2445 protected extents and source-freshness checks. No new ASM,
exports, roots, link-order changes or compiler-profile switches.

# 2026-11-03 frame pointer ordering regression

Taking a volatile address/view of frontEndDataOut in R_InitFrameBackendData
changes other code under LTCG. The trial lost accepted extents10023af0 and
10020dc0, and the unchanged regression gate rejected it. Reverted that read
immediately; do not reinstate it to force the frame register allocation. The
frame remains unmatched. JPEG callbacks and the complete verified JPEG snapshot
were established independently before this trial; no source promotion depends
on the failed DLL. The fresh recovery build passed all2444 protected extents after the revert.

# JPEG matches and placement follow-up - 2026-11-03

Real source-level wins, separately retained: decoder785/raw image169/raw
material81/API wrapper30, encoder713/screenshot JPEG78. Net1856 C++ bytes.
Additional IJG jpeg_CreateCompress221 is a dependency, never game-meter credit.
All protected extents pass; native actual IJG encode/decode and Pillow agree.

jpeg_memory_src must inline in R_LoadJpg. Inlining alone yielded837B because
repeated cinfo->src reads remained. Capture the manager pointer once, then set
its fields; loader becomes785B and four real callers close. No matching-tool
change was needed. The source manager remains32 bytes, callbacks unchanged.

Compression's prior five-argument API was a reconstruction error. Restored
three-argument constructor and preinitialized cinfo.alloc pair. Scalar callback
preservation matches the standalone constructor221 but not inlined save713;
preserving/restoring struct jpeg_alloc as an aggregate matches BOTH. Real native
encoder and decoder fixtures pass. Do not restore allocator arguments or swap
this aggregate back to two scalar saves to make an instruction diff look small.

Cube facePixels local fixes load timing, but parameter volatile does not fix the
remaining MOV-stride/ADD vs memory-ADD difference. Frame counter/pointer locals
and volatile publication did not fix147 vs143 either. These remain uncredited
working drafts. Do not repeat these exact attempts. Original compiler profile
remains unchanged; no CPU or size pragma survives from rejected experiments.

Whole JPEG TU is NOT yet accepted. Five sparse callbacks lack placements;
root src/ promotion is blocked. A future code-pointer relocation placement pass
must retain existing gates, prove the producer and exact callback extents, reject
ambiguous/invalid pairs and replay the unchanged referee independently. The
specific five callbacks and proposed method are in HANDOFF.md. No such matcher
change was made in this checkpoint. Do not call this already verified source.

# Image/math bounded trials and dependency-ready pivot - 2026-11-02

Eight original builds in one reused output; no workers or new authored assembly.
The first attempted escalation timed out before execution; the simple established
build command succeeded on retry. No build was duplicated concurrently.

Image math trials produced NO newly accepted bodies. All old2432 extents were
retained. Reject/revert all of these; do not burn another matching pass on them:
- Lightmap-only precision mode:501B ->581B; float spills/calls move toward retail,
  but stack locals and register ownership differ.
- Reusing Vec2Normalize/I_sqrt:593B, still different temporary ownership.
- Flat4096B buffer with a sequential pixel pointer fixes the image register/pixel
  base; manual normalization still differs. Retail actually carries normalized
  Y into later columns. Target stores at1000ff06/1000ffbb pin this; the new
  fixture checks all1024 directions/4096 bytes and rejects a per-column Y reset.
- Volatile length/input and explicit sqrt(double), sqrtf and I_sqrt variants:
  best prefix matches retail's1060 stack frame, but conversion temporaries,
  compare order and division operands still differ. No exact605B acceptance.
- Cubemap explicit axis indices, reordered declarations, vector copies, a
  volatile row offset and per-component updates change754 ->761/770B, still
  different array lifetimes/stack ordering and row math. No786B acceptance.
- Fresnel sum operand reversal and size mode do not fix the x87 cleanup;
  size mode also changes frame/constant loading. /G7 on r_utils preserves the
  old accepted set but still gives203 vs target201B. Do not claim impossibility.

The pinned VC7.1 math.h confirms sqrt(float)->sqrtf(float)->(float)sqrt(double).
Extracted declarations are proof/latest/nov02_original_sqrt_declarations.txt.
All image/utility/CPU trial source was reverted before the final build. The
last complete trial patch is scratch/nov02_image_math_trials/final_rejected.patch.
Math regression fixtures remain; they pass the restored source. No guessed
volatile source spelling, CPU flag or extra helper is promoted as retail code.

Pivot: tools/ready.py lists166 zero-open direct GAME-call candidates/47090B.
This ignores imports, indirect/data bindings and calls outside its game ranges.
It is a ranking heuristic, NOT proof that all dependencies verify. For example,
R_InitRenderCmds has zero open calls there but fails binding closure on
R_InitFrameBackendData. Read bind.json reasons before selecting any candidate.
Reused fdiff.py on known source/target pairs; diagnostic ranking is
proof/nov02_nearest_ready_functions.json and scratch/nov02_priority_diffs/.
This ranking was made on the rejected trial DLL, so rerun for fresh proof.
No parser or alternate build pipeline was added. The final source batch tests:
- Material_CacheShaderText: group nameLength+1 before adding the buffer pointer,
  matching the target SIB operand order without changing text ownership.
- R_CullPointAndRadius: reverse only the Y product operands to retail order.
- R_GetModelEntityBounds: keep the existing scene-entity pointer for both reads.
The final build accepted NONE of these three drafts either. All previously
accepted bodies remained. Do not repeat these syntax-only forms expecting gains.
The final referee/coverage receipt decides credit; short instruction diffs are
not evidence of a full match. Existing shader preload and
visibility fixtures pass. Root src/ remains seven verified-only files/39 bodies.

# Verified-only source gate - 2026-11-02

Do not promote r_specularityimage.cpp to root src/ yet. Besides its matched
lookup262B, its real math header emits _logf and ?log@@YAMM@Z (11B), each with
two byte hits at10029300/10029310 and no accepted unique binding. The whole-file
snapshot gate correctly refused it. No file or manifest was changed. Root src/
remains seven fully audited files/39 emitted matches. Do not force a placement
or strip legitimate emitted helpers merely to label the file complete.

# Specular dependency closure - 2026-11-02

PINNED: the lookup needs an explicit double intermediate BEFORE the original
__min(1.0,__max(0.0,normalized)) expression. This reproduces the target x87
comparison direction and order. Both referees accept Image_BuildSpecularityMap
262B, Image_GenerateSpecularity119B, Image_RebuildCosinePowerMap202B and
RB_UpdateBackendDvars207B. The lookup inlines the unchanged header I_fround
assembly: EXCLUDE its entire262B from C/C++ coverage. Net C++528B, mixed790B.
No new assembly was written. Protect all four and preserve the old2432 extents.

The old GLM inventory reports259B for the lookup; direct decoding shows the
real RET at10029425, hence262B. It had omitted the final three-byte add esp.
The referee verifies the full262B, including the RET; do not truncate it.

Rejected: reversing clamp nesting alone277B; adding a double intermediate
with that reversed nesting262B but wrong comparisons. The original nesting
plus explicit double is the winner. Moving cubemap rowBase inside its row
loop and copying rowBase into direction were optimized to the same754B body;
no acceptance gained. Full cubemap precision mode changes integer conversion
and grows other differences: rejected, restore the original source/flags.
Do not repeat these trials. A temporary VectorCopy trial lacked a mock in the
procedural fixture; that draft was removed, and final affected fixtures rerun.

The first trial's final source-accounting check correctly refused source edited
after its DLL was linked. Subsequent trials were serialized through all gates.
The newly matched lookup also correctly tripped the fixed assembly-exclusion
set; its inlined fistp was inspected and added to the EXCLUSION, not C++ credit.
Final accounting35 assembly bodies/8411B; negative attribution tests retained.

# Image and API short-callback pass - 2026-11-02

Final receipt: proof/nov02_image_api_checkpoint.json.10 original builds in the
single existing output, no workers. Net29B verified existing C++ only; no new
algorithm body accepted. Preserve this bounded-failure record to avoid repeats.

PINNED: builtin calls and accepted Image_Alloc show semantic then imageTrack;
Mac r_image.c/r_image_load_obj.c agree on int semantic. Narrowing builtin's
formal semantic parameter to byte added30 MOVZX bytes: rejected. All genuine
callers and native fixture mocks updated together. RGB helper formals restored;
pixel output remains BGRA. Image_LoadBuiltin519B matches instructions at
100108a0 but shared-callee closure fails, so it is deliberately uncredited.
Image_Register91B still differs from retail94B in private ABI/register choices.

PINNED: specular coefficient at1019be08 is abaaaaaa46df713f, float M_PI divided
by720.0, not a full double PI literal. Restored target loop increment/store order.
The lookup at10029320/259 remains unmatched. Macro clamp, std::min/max,
by-value forced-inline min/max helpers and branch boundary variants failed;
all experimental helper/STL additions removed from production. Final source
retains the original simple clamp, corrected coefficient and real loop order.
Retail preserves NaN (target parity branch); the initial claim otherwise was
wrong and corrected. Quantized pixels alone hid the difference; the final
fixture records pow exponents and confirms31*256 NaN exponents for NaN shift.
The wrong NaN-to-upper variant fails. No NaN behavior improvement is claimed.

Water squared-norm operand/assignment-order probes failed. r_water_load_obj.cpp
is restored to HEAD. R_WatersEquivalent240B and R_CreateWaterSetup115B remain
unmatched. Do not narrow their integer fields based on scheduling guesses.

Verification gap found: old placement used direct E8/E9 only. GetRefAPI's real
C7 05 relocated callback stores independently pin six <=12B known functions.
New placement requires both operand relocation pairs, .data destinations,
non-conflicting proposals, exact target inventory start/size and masked equality;
all existing downstream checks remain. No global RET search or gate weakening.
Independent old-referee replay with only those six candidate addresses supplied
accepts exactly the same set as the new checker. Both retention gates reject
removing each of the six (12 negatives). Net29B, not newly written algorithms.

## 2026-10-27 - particle cloud constants and submission

rb_tess now owns the real particle driver and its three shader-constant helpers.
Source uses existing VecNCompareCustomEpsilon and matched Vec3Normalize. PC draw
args4096/2048/0, declaration2,20-byte stream and no DX7 early return are retained.
Axis49/RGBA48 publishing, per-coordinate squared epsilon, signed projection
fallback and Z/Y/X matrix accumulation follow primary. Native494 cases pass.
Original compiler/referees retain2381 extents; new bodies still unmatched.

Primary loads all nine view-matrix coefficients before writes; explicit3x3
snapshot restores alias behavior and moves candidate rotation79 to134 vs158.
GCC native1/255 expression retained excess precision (byte61 gave3e74f4f5 while
retail float factor yields3e74f4f6). Source now spells the exact pinned float
0.003921568859368563f at1019bd54; all256 byte values match. No volatile tricks,
new assembly, source flags, roots, exports or TU. Native epsilon hook checks
actual argument bits3a83126f; a host floating-literal comparison was unreliable.
Full161 fixtures/independent audit pending; zero new byte credit at this entry.

## 2026-10-27 - skinned-model tessellation

rb_tess now has real cached/uncached skinned helpers and public dispatcher.
It reuses matched XSurfaceGetTris1002ce40/120, original backend VB ownership,
buffer binding, flush/overflow/log/copy/draw helpers. Actual empty TessBad is
pinned at1003ef20; no placeholder fills another dispatch role. The shared
r_vb_state_t+8 field is corrected from a function-pointer placeholder to the
real typed Windows vertex buffer, matching r_local and the producer; size12
and field offset8 unchanged. Full original build retains2381 extents.
Native1255 paths pass; no new byte acceptance. Candidates cached274/276,
uncached278/304, dispatcher20/38, bad1 unplaced. No syntax/register sweeps before
restoring the full real tess table/caller context. All160 fixtures and independent2349-code/9387-data union audit pass.
Receipt: proof/skinned_tess_checkpoint.json.

Next entity table1004110c is read directly: type4 sprite1003fb50,5 rail10040c00,
6 particle10040f30,7 quad1003fba0,8 line10041030,9 cylinder DX7=100401a0/other=
1003fdb0. Physical block order differs; do not map by linear disassembly order.
PC particle draw args are4096 vertices/2048 primitives/baseIndex0; reference's
zero counts/baseIndex2048 and DX7 early return are wrong for the PC driver.

## 2026-10-27 - restore rb_tess and shared Windows vertex-buffer ABI

New original rb_tess.cpp TU, located after rb_surface in the current source
order, restores polygon, optimized world-triangle, cached-model and rigid-model
drivers. rb_state owns the original public matrix-stack push. Raw Mac STABS
confirms all names/TU owners. Primary PC confirms world68/DX7world32 vertices,
polygon declaration1/fan indices, separate ordinary/optimized counts, cached
source2/65536 vertices and count publication BEFORE Com_Memcpy (world triangles
publish AFTER). Native2129 surface and386 rigid routes pass. Original byte/binding gates and all159 fixtures pass. RB_PushMatrixStack
adds46 C++ bytes at1003e480; all2380 old extents survive and ratchet2381 rejects
its removal. Independent union audit passes. Explicit matrix stores reduce
rigid512 to417, still unmatched; no further syntax/flag sweeps. Other three
drivers remain unmatched. Receipt: proof/tess_surfaces_checkpoint.json.

First cached build caught Material's actual info.name member. Rigid linking
then exposed an existing union/struct vertex-buffer tag mismatch across TUs.
The real SDK declares a struct COM interface; active reference headers requested
PAT union while RB_ChangeStreamSource supplies PAU struct. Corrected all three
active header declarations together and removed the matrix-shaped Mac fake
payload: usage is opaque pointers only. No casts, ABI wrappers or roots. The
inactive common_types.h #if0 body was not changed. Always read active
cod2_types/cod2_defs/PC headers, not that disabled legacy body.

## 2026-10-27 - PC text command graph

PINNED primary RB_LookupColor10032370/76, cursor10032400/144,
text10032560/743 (inventory740 omits three epilogue bytes), quad10032890/440, space10032a50/442 and commands
10032c10/73,10032c60/51. Two text handlers now have actual source and existing
vertex/surface/matrix helpers. Raw Mac STABS confirms source owner, static
RB_DrawTextWithCursor, one function-local color_table and public glyph lookup.
The PC has one foreground/shadow/cursor pass, BGRA output with original alpha,
signed time/256 cursor blink, count+2 color escapes and no glyph budget cost for
newlines/CR. The reference's extra .25-pixel draws and alpha-low-byte path were
rejected. Space quad uses ushort index cursor even above65535, and reversed
3,0,2 / 2,0,1 winding. First header placement collided with r_init's later gfx
include; command records moved into their backend consumer, Font/Glyph shared
through r_font.h. No root/export/TU or duplicate table added. Original glyph
lookup body unchanged, static linkage corrected to its actual public role.
Native1207 routes and all157 fixtures pass; all2380 extents and independent
coverage audit pass. Zero new verified bytes; emitted bodies remain unmatched,
static2D/handlers await the real command table. Receipt: proof/text_graph_checkpoint.json.

# Reconstruction attempts

## Model/record ordering trials and real backend dvar dependencies

Two bounded debug endpoint trials (explicit per-endpoint sum and then local
precise math) retain2380 extents but fail985/959-byte matching; both reverted.
Moving entity/scene pointer declarations before copy makes both helpers129
bytes, still unmatched; reverted. An early Python native fixture read the DLL
during link and got SIGBUS; discarded that run and serialized its passing rerun.
Evidence in scratch/codex_1026_model_order/result.json and
scratch/codex_1026_entity_order/result.json. No impossibility claim.

Restored real Image_RebuildCosinePowerMap202 and backend dvar-update207 source
in r_image/rb_backend, reusing existing lookup generator/texture/state helpers.
422 native routes and all156 fixtures pass. Incorrect initial activeStateBits
assert0x88 was caught at compile; actual arrays/header and matched DxState base
pin0x2008. Existing assembly-bearing backend file is an unchanged prefix plus
C++ only; source_coverage hash reviewed with exact prefix/no-assembly proof.

Candidate sizes200/202 differ from retail202/207 in stack/call cleanup. One
8-byte lookup-buffer alignment hypothesis makes body187 and loses protected
Image_Create2DTexture; rejected and restored ordinary byte[8192]. Mac STABS
also confirms that byte array and double baseInterpolant/exponent locals.
No filler/padding/extra roots/TUs/exports/assembly are retained. Alignment and
all prior failed trials are saved, not progress credit.

PC backend table has33 nonnull entries; only entry0 is NULL.26 handler source
definitions exist, but seven remain missing. Static handlers mostly disappear
from the official link until a complete real table/driver exists. Reference
NULL placeholders must not be imported. Current inventory is in
scratch/codex_1026_model_order/backend_source_roles.json and backend_primary_heads.json.

## Ref-entity callback and unique short returns

Real source10023db0/209 and two128-byte helpers is in r_scene, reusing the real
allocator/model/draw graph. Native2708 routes pass; full155 fixtures pass.
Candidate sizes201/128/125 remain unmatched. Token2 is four writable bytes
before the existing stride table, not the Mac six-element array. No extra roots.

Existing R_GetMaterialName is exactly the sole retail seven-byte sequence but
fell below the discovery threshold. First global short rule was too broad:
1/3/5-byte ambiguous hit lists truncated at8 prevented old caller placements,
and the2376-extent guard rejected it. Final discovery only adds unique,
unrelocated6/7-byte straight-line returns. All1/3/5-byte, ambiguous, masked and
control-flow short bodies retain caller placement; all old acceptance predicates
remain unchanged. Four new leaves13 C+++13 SDK bytes; all2376 retained and2380
protected. Existing short fixture keeps old assertions and adds negative cases.
Failed/final evidence: scratch/codex_1026_refentity/short_discovery and
proof/ref_entity_discovery_review.json. No failed-trial credit is retained.

## Model publication, frontend dispatch and draw path

Restored real R_SkinSceneDObj and R_SkinXModel, the two original entry wrappers,
R_SkinGfxEntity, all eight frontend cases, R_DrawModel and R_AddXModelSurfaces
in their original source owners. Reused cache/upload commands, DPVS state,
R_AddDrawSurf, debug rendering and colorCyan. The temporary skin buffer cap is
0xa00000; material cap4096 and surface-byte cap0x20000 use PC conditions and
warning strings. No extra root, export, TU, assembly or dispatcher stub.

Mac STABS distinguishes R_ProcessFrontendCmdInternal(type,data,context) from
R_AddFrontendCmd(type,data). The first draft conflated these names; corrected
the dispatcher and its context-zero wrapper, all callers and native fixtures
before sealing evidence. No erroneous name received accepted byte credit.

One source/signature trial restores Mac debug argument order (scene,entity,obj)
and static pre-skin/model helpers; original public skin wrappers keep the static
model body in the real graph. Packed index postincrements give the retail82-byte
size but no byte hit. Debug Box985/Axes959 now differ only in a single normalized
floating-point expression ordering each; bindings still do not close. This is
not a compiler-impossibility conclusion. A bounded caller-local /Op pragma
trial still gives no hit and preserves all2376 extents; reverted its unnecessary
flags. Packet: scratch/codex_1026_cache/debug_precision_trial/result.json.

Target table101a5a30 is eight writable bytes, not const rdata. Corrected owner
s_XModelSurfaceSize in r_scene and added a linked-section/byte check. Target
100246dd calls the existing draw helper, so retain a separate helper with
noinline; this reduces the candidate submission399->293 bytes (retail286).
The helper's body remains unmatched; native polygon and model tests pass.

## DPVS owner and cache publication

PINNED DPVS STABS size 108 and PC fields replace eleven split owners, not a
new padded buffer. First compile collided with reference DpvsGlobals/Debug:
use DpvsState and the existing correct five-byte Debug type. All old extents
survive; actual PDB configuration displacement is +108. New ABI/flags fixture
brings the suite to 149. Receipt: proof/dpvs_state_checkpoint.json.

PINNED cache bodies 1002acd0/215, 1002b790/82, 1002b7f0/193 and 1002b8c0/87
restore actual allocation, packed copies, upload and LRU. No stub dispatcher.
First compiler result accepts only the 87-byte LRU; others are 215,72,200 bytes
versus 215,82,193 retail. Register/prologue and pointer scheduling differences
remain; no compiler-impossibility claim. All 150 fixtures pass; new protected
extent and independent coverage audit pass. Native tests give no byte credit
to the other three bodies. Receipt: proof/cache_publication_checkpoint.json.


## Resumed for full retail identity: raw-image API and decoder group

PINNED raw registration chain10017290/29,100172b0/30,100171f0/81,
1000fc30/169 and10014940/785 restored in r_material/r_image_load_obj/r_jpeg.
Actual PC default predicate returns the raw pointer on equal resources, unlike
Mac source. The JPEG loader preserves original ownership/failure paths and
backward BGR expansion. Original IJG6b decoder modules come from the same
SHA-pinned upstream archive as the encoder; only decoder creation preserves
CoD2's per-object allocator pair. PC memory-source callbacks/32-byte record are
reconstructed, not replaced by a stdio or streaming adapter.

First compile exposed duplicate a1_d3d/r_local types and Windows INT32 vs IJG;
use the shared r_local definition and a TU-local IJG type rename. Missing upstream
jdhuff.h produced C1083; the failing container was stopped and the authenticated
header added before a fresh build. No concurrent compiler-input edits.

The combined codec exposes two symbol-loader defects: C statics with equal
names overwrite one another, and the LTCG map itself can report the wrong owner.
PDB lproc VA owners distinguish jccolor/jdcolor grayscale_convert, and source
ldata now gets module identity like archive data. Empty PDB labels must stay
empty. Predicates still require exact bytes, relocation/import agreement,
one-to-one data binding and closed real callees; no mismatch is accepted.
The first rejected full bind had398 old extents missing; scoping restores the
encoder graph. Empty-label qualification was rejected when it fabricated a
single module-wide anonymous symbol and broke image upload proofs.

A remaining library regression is primary-proved decoder drift in memmove:
linear disassembly enters three HIGHLOW pointer entries and emerges misaligned,
inventing a jump to1255ddb7 outside the image. Shared instruction decoding now
skips data when an instruction starts inside a relocation operand, then resumes
at the next byte after that pointer run. Real relocated instructions and real
external calls remain checked. Retail/candidate memmove and synthetic positives/
negatives cover this. It is an instruction-discovery correction, not a new rule
allowing unmatched code or an external-call bypass.

After those corrections2461 binding rows passed with every1987 prior row's
address/extent preserved; the source meter correctly stopped on an additional
I_fround instance10001810/33. This unchanged allowed header assembly body must
be excluded too: preserve all31 previous exclusions, then add this33-byte body
(32/7820 total), never credit it as C++. Final source accounting remains gated.

Unique placements from every codec TU establish their non-overlapping retail
order. All codec TUs are now in that evidenced order, including inverse DCT
AFTER jerror/forward DCT and quantizers AFTER memory manager. See
proof/jpeg_contributor_order.json. Final build/gates/full fixtures pending;
intermediate counters above are diagnostics, not the accepted final checkpoint.

## Whole-file checkpoint: discovery and private-symbol ownership

PINNED short RET/constructor leaves were omitted by the six-byte discovery
threshold, blocking genuine original-library caller graphs. Including all short
bodies also disturbed24 old library proofs through E9 jump thunks; rejected that
trial (scratch/codex_1026_wholefile/short_all_trial). Kept the original specialized
five-byte E9 route and enabled other nonempty short bodies. All old rows survive.

PINNED PDB module records store actual COFF member first, archive second. Bare
private ldata names conflate distinct memcpy.obj/memmove.obj UnwindUpVec tables.
Qualifying only archive-local ldata by archive/member fixes identity without
changing public/source symbol names or binding predicates. Accepted _memmove829,
___sbh_free_block792, _free113 and connected original SDK graphs now close.
All1496 old rows retained;1987 accepted;152145 added dependency extent bytes.

Read-only retail_coverage.py replays the unchanged referee, freshly rechecks code,
counts only closed roots and bounded initialized data, and derives HIGHLOW entry
credit. Unknown zero-only objects/trailing padding, BSS, headers and authored asm
are excluded. Frozen proof/retail_50_coverage.json gives55.382328540% of the full
1851392-byte retail file; exact same-offset equality remains9.461367447%.
All144 fixtures pass; final freshness guards reject stale DLL/binding proofs and
pass the final focused test plus complete report replay. Independent union/byte
audit agrees. Paused at requested checkpoint; no new compiler source/layout wave.

## 2026-10-23 sun commands and JPEG dependency boundary

PINNED28cd0 ends29009 (826 bytes, not inventory832): sprite material/default,
sprite size, flare material/default, half flare min/max sizes, float degree
factor1019bd8c, six cosines, six float seconds*1000 then biased I_fround values,
forward AngleVectors and hasValidData1. Material track is6. Size factor0.5,
time factor1000, rounding bias2^-30 are primary constants. Existing assembly
helpers are reused with no new definitions; this body is unaccepted. Any later
matching inline expansions MUST be separately attributed, not added as C++.

Load291c0/102 uses sun/%s.sun; missing reads warn/return without free. Zero
length still parses. Parse true populates before free; parse false still frees.
Load command29010 checks argc2, sv_cheats101ce6bc, then rgp.world. Save29080/101
serializes21 named dvars to8192 bytes, then writes strlen bytes; write status
is ignored. Save callback290f0/46 only requires argc2. Both save bodies pass
both referees (+147 C++), all99 fixtures pass, and both new loss controls reject.

JPEG next: active source has no R_SaveJpg14670/713 or JPEG library TU. Existing
R_LevelShot in r_screenshot_capture.cpp must be reused, not rewritten. Primary
R_SaveJpg inlines object/error setup:368 bytes cleared; allocation callback
14610 stored at cinfo+18, free callback14620 at+1c (source14610 forwards RI
Z_MallocInternal;14620 forwards Z_FreeInternal). The plain reference PC/jpeg-6
header reports IJG6b/version62 but lacks those per-object fields and has a
one-argument jpeg_std_error. This is NOT proof of a drop-in ABI. The old verified/
Mac draft's hard-coded offsets are not primary evidence. Recover the actual
small header/allocator/error modifications, then compile/reuse original IJG
members in a bounded batch; do not hand-reverse the whole library or silently
replace it with modern libjpeg-turbo/D3DX JPEG. No files copied/added for JPEG yet.

## 2026-10-23 material/cache command closure

PINNED Material_ReloadTextures17640 ends17702,195 bytes, not the oversized
inventory range. Snapshot ushort textureCount once, then select each unique
non-water/non-null image by unsigned descending address; reload the live
texture-array pointer on each scan. Reuse Image_Reload/Image_Release/file load,
not duplicate memory accounting. ApplyPicmip17730 ends17894,357 bytes; skip
water/null, noPicmip forces two zero bytes, otherwise reuse Image_PicmipForSemantic.
ONLY changed platform0 releases, assigns both bytes, loads and raises ERR_DROP
if necessary. The05290 callback is a separate5-byte tail call, not a dummy.

Reload command178b0/137 requires argc2 and an already registered material.
Missing-name printing uses va's output as the Printf FORMAT, as primary does;
do not quietly fix that behavior during original reconstruction. Bind16 white
samplers first using LIVE state/white pointers (3ec50/33), then sorted reload.
The white binder and existing-cache stats2bb90/84 pass both referees (+117 C++),
all1284 old extents survive and1286 are now protected. Both removal negatives
reject lost bodies. All98 fixtures pass (26 material-command +48 stats routes).
No source/flag spelling sweeps; other new bodies remain unmatched.

## 2026-10-23 higher device and hardware startup

PINNED128b0/271 captures HWND BEFORE presentation setup; calls CreateDeviceInternal
with40h, then _controlfp(20000,30000) and(8001f,8001f) even on failure. Success
clears deviceLost, uses multiGpu101ce6b0/gpuSync101ce6c8, stores window settings
and backEnd.sceneViewport.width/height1072dde8/1072ddec. Do NOT create anonymous
viewport globals or confuse these fields with dxState. Resources must succeed
before Dvar_ClearModified(gamma101ce62c), systems12040 and window publication.
Source changes do not establish historical helper names/TU grouping.

PINNED12c20/91 reduces AA if>1, else refresh index if>0 and live Hz>60,
else mode index if>0 and(width>640 OR height>480). Thresholds are strict.
Hardware12c80/289 checks dx.device only on ENTRY. It calls existing systems
and returns for a cached device, otherwise ignores CreateDirect3D's return,
loops setup/create-window/create-device, lowers settings or prints four exact
messages then Sys_DirectXFatalError. A returning fatal continues the loop.
Success hides splash, sets targetWindowIndex0, ShowWindow(hwnd,5). No added
window/device cleanup, fake success or authored assembly. Native tests cover
48 higher-device +361 hardware cases, plus all1204 retained creation cases.
All96 fixtures and1284 protected extents pass; these source bodies are NOT V2.

Next PINNED registration52c0/151 commands/targets, in exact order:
screenshot052a0, screenshotJpeg052b0, imagelist0d940, r_applyPicmip05290,
reloadmaterialtextures178b0, r_loadsun29010, r_savesun290f0,
r_smc_stats2bb90, r_smc_flush2bbf0 (all addresses have10000000 base).
Do not attach unrelated callbacks merely to retain the table. R_Init12f80
also calls global init12e70, command/backend setup20b50/29430, hardware12c80,
font registration0bce0, sin/FFT tables, actual collision import and timing
benchmark3a9d0. Recover their shared fields/callees before exposing the API.

Reinspection of current source AND bind.json confirms existing accepted
R_InitGlobalStructs12e70/109, R_InitSinTable12ee0/43, R_InitModelDObj12f40/51,
RB_InitBackendGlobalStructs33f80/64. Existing asserts pin rg31a0, rgp10f0 and
backEnd36b60. These are NOT missing reconstruction; reuse rather than re-derive.
ImageList0d940/1070 and actual cache flush2baf0/111 already match too. The
command entry2bbf0 is a separate five-byte jump to that real cache flush.
Stats2bb90 ends2bbe3 (84 bytes), reads existing s_cache.stats allocated/used,
prints allocated*(100/65536) and, if allocated!=0, used*100/allocated. Target
single constants1019bd60/5c are0.00152587890625/100.0; no new stats globals.

## 2026-10-23 material/system startup closure

PINNED Material_Init173e0/124 clears materialGlobals299c, preloads shader text,
registers28 entries1018e988 and optional12 at1018ea68 (r_testFillEnable101ce79c),
then raw helper17190/88 and name-only rebinding into rgp.rawTexdef10e4.
Native32 tests independently compare all40 names/destinations to primary data.
Helper17350 is71 bytes through17396, not the inventory's64. All four new
bodies (three material helpers + systems12040/116) have byte-shaped candidates
but rejected callee bindings. Do not turn those into credited matches.

PINNED systems12040 calls image init, material init, resets real rg water count,
registers light_dynamic, clears five32-byte fogs and84-byte NORMAL debugGlobals,
then fogIndex and five limits, registered=1. It does NOT call reference-added
R_InitFonts. Fog starts146c, fogIndex150c. All94 fixtures/1284 prior extents pass.
Higher device128b0 is next: controlfp(20000,30000), controlfp(8001f,8001f),
gpuSync0 when multiGpu otherwise r_gpuSync, video/target sizes, resources,
clear gamma dvar modified, systems and window publication. Reconfirm ownership
and exact prototypes before implementing; no new anonymous DAT storage.

## 2026-10-23 renderer-owned water setup storage

Following material fixup1c4e0 exposed a real ownership defect: water loading
used standalone sceneWaterMapSetupsCount/sceneWaterMapSetups globals, while
the retail storage is INSIDE rg at+1028/+102c (101d5d28/101d5d2c). Startup12040
clears that rg count. Separate globals therefore disconnect map resets and
material-created water. Remove those two duplicate source allocations; all
load/reuse/shutdown accesses now explicitly use rg's original fields.
Compile assertions pin sizeof(water_t)=68, count1028, array102c, fog146c.
No new buffer, compatibility alias, root/export, TU, flags or assembly.

Native40 actual-source routes cover lookup reuse, capacity16, creation into
the renderer-owned slot, incrementing the LIVE count after creation callbacks,
and count-only shutdown leaving all16 records untouched. Existing water math/
NaN fixtures still pass. A larger .data size gap after removing a duplicate
is correct progress: section-size similarity was never proof of real ownership.

Next material source is now bounded: binary fixup1c4e0/603 -> file loader1c740/
171 -> existing hash/add/duplicate helpers plus register17100/144. Use common
MaterialInfo.name/refImageName offsets0/4, textureCount34/constantCount36,
techniqueSet38/textures3c/constants40. Texture entries stride12; constants20.
Semantic5 relocates MaterialWaterDef, builds water_t and calls the real owner-
repaired R_LoadWaterSetup. The zero store at1c57e [esp+58] occurs AFTER pushing
the water pointer: it initializes water.image(+40), NOT writable.floatTime.
Do not invent a zeroed aggregate. DX7 skips image semantics3/4; other image paths
use the real Image_Register, with track from the material caller. Reuse existing
interning, cached technique loading and Material_ValidateTechnique rather than
creating parallel caches or guessed success paths. No new material loader has
been claimed complete here; these are pinned implementation constraints.

## 2026-10-23 shader-source cache preload

Preload1c930 ends1ca4f:288 bytes, not282. Reuse the EXISTING8-byte mtlLoadGlob
and12-byte GfxCachedShaderText entries in r_material_load_obj.cpp. List hlsl
under materials/shaders/ and materials/shaders/lib/ with behavior0/track20;
publish the combined count/table, load root then lib files, sort, free LIB list
before ROOT list. The output base is captured for each loading loop, reloaded
between loops and before sort, matching primary ownership rather than caching
a whole stale snapshot or making another database.

File helper1c7f0/173 builds a64-byte materials/shaders/%s%s path, opens with
unique1, and allocates ONE align1 block for prefix+name+NUL+text+NUL. Publish
name/text before FS_Read, close before the final NUL/textSize stores. The target
does not check open/read results. Native tests preserve short-read tail bytes
and the negative-open calls instead of silently adding new failure handling.
The table allocation uses Hunk_AllocInternal; entries use Hunk_AllocAlignInternal.

Comparator1c8d0 ends1c922:83 bytes. It is bool(const entry&,const entry&) using
CASE-SENSITIVE strcmp<0. Existing binary lookup10018250 uses _stricmp; mixed-case
sort/search can therefore miss an existing entry. Preserve that original quirk.
1ca80 is VC7.1 std::_Sort, NOT another game algorithm to reverse. Use actual
<algorithm>/std::sort with that function-pointer comparator, just as the existing
display-mode reconstruction reuses compiler-library templates. Any matching
std helper is dependency coverage, never newly authored game credit.
Nine native scenarios include0/1/2/33/80 root files, library prefixes, all text
ownership/termination, lookup, empty lists, short/negative reads and the original
case-sensitive sort mismatch. New source has no flags/TU/global/root/assembly.
The first compile exposed legacy global typedefs named min/max in common_types;
VC7.1 xutility cannot parse its function declarations after those aliases.
Include <algorithm> BEFORE the legacy view. The retry compiles without changing
that reference header, adding macros/flags or implementing a replacement sort.
That retry binds the83-byte comparator plus THIRTEEN std templates /2696 bytes
through both unchanged referees, with all1270 previous extents retained. Only83
is new authored C++ credit. Preload/file helper source remains unaccepted.

## 2026-10-23 image startup publication

R_RegisterBuiltinImages1000d560/276 publishes white/black first. DX7 (renderer2)
registers water color and returns, leaving DX9-only image fields untouched.
Other renderers register identity normal, specularity, light-grid0, light-grid1,
then lightmap weights in that order. All use track0/semantic1. Reuse the real
Image_Register; its known-name lookup/builtin/error paths are the same source
steps inlined by the primary for white/black. No special placeholder allocator.

R_InitImages1000d880/124 calls existing R_SetPicmip then those registrations.
It binds16 samplers using the LIVE dxState.samplerState and LIVE rgp.whiteImage
on every call, NOT backEnd state (10766764 is dxState+20e4). Then reuse existing
Image_AllocProg(12,4) for $raw and publish rgp.rawImage/rawTexdef. Set sampler32h,
semantic0 and union image; preserve rawTexdef's name and padding bytes.
The primary field stores and array bounds are fixture-pinned. New compile
asserts check common-view dxState sampler20e4, rgp white1008/raw1098/water10a4/
rawTexdef10e4, and texture-definition offsets4/5/8. No new global/header/TU.
Native44 routes cover renderer changes during registration, live sampler/image
mutation, error order and untouched branch fields. Existing576 capture/gamma
paths still pass after narrowing that fixture's extraction to its actual source.

Next material initializer173e0/124 clears0x299c bytes at101d7fc8, calls shader
source setup1c930 (lists hlsl in materials/shaders/ and materials/shaders/lib/),
registers28 table entries at1018e988 and optionally12 at1018ea68, then17190.
Its final raw-material texture fixup compares offsets38/3c/40 on raw/default
materials and reuses rgp.rawTexdef; do not guess it is a generic reload loop.
Registration helpers17350/64 and17190/88 both call17100. Those closures need
actual recovery before adding Material_Init or finalization12040 with unresolved
links. This evidence is a next-source map, not newly accepted reconstruction.

## 2026-10-23 builtin/file image and light-definition closure

The519-byte builtin dispatcher selects exactly ten case-sensitive names:
$white,$black,$identitynormalmap,$specularity,$outdoor,$lightmapweights,
$lightgridweights0,$lightgridweights1,$watercolor,$sunhalfangle. The primary
does NOT select a checker/default generator. Reuse the already restored solid,
specularity/lightmap/light-grid/sun creators. Identity-normal BGRA is255/128/
128/128, not alpha255. Water BGRA starts77/64/51/255; callback replaces alpha.
Unknown builtins print through actual Com_Printf10061c80 and returnnull before
allocation. Image_Register1000d200/94 then raises the normal failed-image error.
Cache hits return unchanged; ordinary files allocate category3 and use the real
Image_LoadFromFile. On failure the published allocation is not silently removed.
Builtin category is1. Input track is int, semantic narrows to a byte only for
the builtin call. This is pinned by Image_Alloc stores+0xa semantic/+0xc track;
the earlier note calling light argument5 a semantic was wrong and is corrected.

Water callback107e0/98 normalizes the direction through existing Vec3NormalizeTo,
copies all four packed color bytes, then computes existing FresnelTerm(1.0f,
1.333f,normalZ)*255 and uses the old I_fround for alpha. The float payload is
3faa9fbe. Constructor10850/70 uses a16-resolution cubemap,6144 stack bytes and
passes packed color BY VALUE. No pointer into a transient color stack record.
Native54-route fixture compares the actual float bits: GCC i386's extended-
precision comparison against a decimal float literal was a fixture artifact,
not a production source bug. No production flag/rounding sweep was made.

Outdoor lookup20950/201 writes512x512 bytes into the EXISTING OutdoorGlob.pic.
Rows/columns use the prior texel-center helper, trace height, scaleZ/addZ and
clamp0..255. Candidate reuses I_fround(encoded-.5f); original instruction shape
subtracts double(.5-2^-30) before FISTP. Exact instruction tuning stays deferred.
Eight complete native maps check clamped pixels against that primary conversion
model in four rounding modes, every trace coordinate, guards and ownership.
This bounded behavior evidence is NOT byte equality or all-FP-status proof.
Image creator20a70/136 allocates262144 hunk-temp bytes, uploads L8 withflags3
and frees the CURRENT global pointer afterward. Upload uses the pointer saved
before Image_Setup. Retain the global's dangling value; no extra clear/reset.

The single light registry at101d7eb0 is260 bytes (count and64 pointers). New
r_light.cpp owns it. Shared24-byte GfxLightDef/8-byte GfxLightImage view replaces
the shader's private duplicate; offsets4/12/20 are asserted. Packed loader
150e0/172 allocates the24-byte definition and name separately, reads a leading
type byte and two sampler+NUL-name entries, then copies/lowercases the owned
name and frees the file. No new file-format guard/version check exists in the
primary. Empty file is freed; negative read is not. Image entry15090/68 skips
empty names, otherwise Image_Register(name,track5,semantic1).

Registry14c60 ends14d52:243 bytes, not235. Comparisons call CRT _stricmp at
100f78cf, not strcmp; cache reuse is case-insensitive. A missing name retries
light_dynamic without inserting a missing-name alias. Missing default raises
the actual ERR_DROP. At capacity64 print all loaded names then call R_Error.
PINNED original bug: the capacity format expects name and count but the target
pushes ONLY count after the format/code. Source preserves that call, with an
explicit note; the native error mock verifies the one-argument contract without
dereferencing64 as a string. Do not silently repair retail while reconstructing.
Native21 routes check packed fields, missing/zero files, hunk ownership, case
reuse, repeated fallback and both error branches. The92 image routing cases and
54 water cases pass. Source needed for real startup is restored; only unchanged
referees may turn any of these bodies into accepted coverage.

## 2026-10-23 video configuration and monitor fallback

Monitor dimensions10011560/132 uses adapter monitor bounds only in fullscreen.
Successful GetMonitorInfoA returns its raw width/height without validation.
Failure tries GetSystemMetrics0/1; use them only when both positive, otherwise
fall back to the current video mode. Windowed mode does not query the monitor.
Source belongs to existing r_monitor.cpp; no new imports or globals required.

Video storage100115f0 has190 code bytes through116ad, two padding bytes and a
four-pointer selector table116b0..116bf. Table order is auto,4:3,16:10,16:9.
The auto path computes float16*height/width, NOT16*width/height, then uses the
PREEXISTING I_fround bias9.313225746154785e-10. Rounded values<10 select16:9,
==10 select16:10, >10 select4:3. Invalid selectors preserve prior window aspect.
Pixel aspect is modeHeight*windowAspect/modeWidth. Mode size/frequency/fullscreen
are stored before the monitor query. Existing r_init.cpp owns vidConfig; no
new authored assembly definitions. If this body matches, its old-helper inline
assembly must be excluded and its18 non-code bytes treated separately. Native
tests use a target-biased nearest-round model, not a byte-match claim, and cover
126 finite video/monitor paths. Do not tune FP instructions under structure-first.

Important startup naming correction from primary:10012040 calls1000d880 image
initialization and100173e0 material initialization, NOT generic reload helpers.
Its next asset literal10194250 is light_dynamic;10014c60 registers a GfxLightDef,
stored in rgp.dlightDef+1028. Do not guess Material_Register or defaultMaterial.
The existing full material/image initialization and light-loader closures still
need recovery. The light registry is count101d7eb0 plus64 pointers101d7eb4.
Confirm complete loader150e0 and registration RET boundaries before implementing.
Registration's RET is14d52:243 bytes, not inventory235. Loader150e0/172 reads
lights/%s; negative read returnsnull, zero read frees the buffer then returnsnull.
Two packed image entries each contain a sampler byte and a NUL-terminated name;
15090/68 calls Image_Register(name,track5,semantic1) only for nonempty names.
Image_Register1000d200/94 calls existing lookup, then either builtin108a0/519
or category3 allocation plus real file loading. Builtin failure/file failure
raises the same primary error, not a placeholder fallback. The builtin dispatcher
at that checkpoint still needed outdoor/water creators alongside the restored
solid/specularity/lightmap/light-grid/sun helpers. No default checker is selected
by this PC dispatcher. Do not introduce unresolved light source
or silently skip $ names to make a partial startup graph link.

## 2026-10-23 actual device resources and GPU buffers

Dynamic VB10011a40/129 and IB10011ad0/129 initialize used0/totalBytes, create
DEFAULT-pool buffers with usage208, and use the existing fatal-init warning
path on negative HRESULT. Index format is101(INDEX16); VB FVF0. Both pass the
first incremental build unchanged referees, retaining1267 old extents.
R_CreateDynamicBuffers10011b60/143 allocates one32768-vertex dynamic pool and
two131072-vertex skinned pools, with36-byte DX7 or64-byte DX9 vertices. Reload
the renderer dvar for each allocation, publish existing pool pointers, create
2097152 index bytes, then Z_VirtualReserveInternal(10485760). Do not commit
that arena here or reset tempSkinPos. Native fixtures cover24 routes.

Particle creator10011bf0/544 allocates81920 vertex bytes through the EXISTING
R_AllocStaticVertexBuffer. Static indices12288 bytes use usage8, format101,
pool0. Four20-byte vertices and six ushort indices represent each of1024
particles in8x8x16 order. Three rand calls per particle use exact float
1/32767, XY scale.25, Z scale.125, offset-1. UV order00,01,10,11 and index
order0,1,2,2,1,3 come from primary stack initialization, not a guessed quad.
Finish index then vertex through existing helpers. Native tests check all
vertices/UVs/indices for three RNG streams,3072 calls, guards and ownership.
PINNED original bug: index creation/lock failure still reaches writes through
null; lock failure releases without clearing dx's pointer. The reconstruction
preserves it, not a silent bug fix. Two isolated child tests expect SIGSEGV,
with core dumps disabled; this is not a proposed renderer repair.

Resource initializer10012100 ends12204:261 bytes, not inventory152. It calls
real render targets, cache vertex creation, existing SMC_ClearCache, dynamic
buffers and particles in that order. Clear flushGpuQueryIssued, CreateQuery8;
negative result prints the actual Event query creation failed literal and
returnsfalse. SUCCESS CONTINUES past12198 into4x2 CreateQuery9 sun queries at
107645b4/b8+view*48, with issued flags+44/45 cleared even on failure. Those
failures log but do not abort. Then print Setting initial state and call
RB_SetInitialState1003c2a0 before returningtrue. Never accept a truncated
early-success reconstruction from the152-byte inventory. Sixteen native routes
cover event failure, every occlusion slot, pointer outputs and existing fields.
Shared sun record/header asserts48 bytes/query36/issued44 in both compiled
type views; global storage remains solely r_sky.cpp. No duplicate query arrays.

The initial full resource link failed on the preexisting Mac-union versus SDK-
struct IDirect3DVertexBuffer9 mangling at R_AllocStaticVertexBuffer. Fixed the
single shared source interface to void** (like the existing void* finish helper),
and updated BOTH real callers and their fixtures. Keep actual device-handle
types inside each owning TU. No alias symbol, duplicated allocator or forced
ABI wrapper. This interface repair must retain the existing222-byte allocator
extent as well as all prior matches. Native world/particle fixtures still pass.

## 2026-10-23 D3D device/presentation source

PINNED AA10011460 ends100114c3 (100 bytes, not112 including INT3 padding).
It probes adapter0/DEVTYPE_HAL/format21 regardless of dx.adapterIndex, with
windowed=!fullscreen, decreasing samples until1. A successful HRESULT>=0
publishes qualityLevels-1 as unsigned DWORD; zero levels therefore wraps.
No probe for samples<=1, no reference-only logging/validation/reflection flag.

Presentation100114d0/137 clears56 SDK bytes, uses format21(A8R8G8B8), one
back buffer, discard1, AutoDepthStencilFormat75(D24S8) but disables auto depth.
Primary global101ce7dc is r_swapInterval, pinned by registration string
10192b74 and the matched dvar registration. Do not copy CoD4's r_vsync name.
Any nonzero bool selects interval1; zero selects80000000. Fullscreen preserves
the requested Hz, windowed forces0Hz. Existing dx holds multisample state.

CreateDeviceInternal100126d0 ends12740 (113 bytes; inventory106 truncates RET
and epilogue). Each batch prints once, tries HAL twenty times and sleeps100ms
after EVERY failed call including the twentieth. Success is any HRESULT>=0.
After a failed nonzero adapter batch, publish adapter0 and try one more batch;
after adapter0 fails, return the last HRESULT. No extra resets/cleanup/REF
device fallback. The device output pointer is the real existing dx.device.
Native32 actual-source fixtures cover1204 AA/presentation/retry paths, including
success at1/19/20/21/39/40, total failure, and quality0/1/7. Behavior tests alone
do not establish byte match, real GPU operation or complete startup.
The first normal-profile build accepts all three complete bodies through both
unchanged referees:100+137+113=350 C++ bytes. All1264 prior extents survive.
No register/flag/source spelling sweep or new roots/assembly was needed.

Next higher device caller100128b0 also needs video configuration100115f0,
resource creation10012100 and registration finalization10012040. Resource
creation calls real render targets10022d20, two static-model cache helpers
1002b920/1002b9a0, buffer constructors10011b60/10011bf0 and CreateQuery type8.
Its success tail begins10012198: the inventory152 omits that tail. Video config
has a real selector table at100116b0 after its RET; never decode/count the table
as instructions. Full hardware startup10012c80 and its retry dvar logic remain
missing, not replaced with fake returns merely because these helpers match.

## 2026-10-23 real game-window creation

PINNED100129c0/248 takes the36-byte PC GfxWindowParms record. Fullscreen is
a byte at8, x/y12/16, width/height20/24, aaSamples32. Any nonzero fullscreen
byte selects WS_EX_TOPMOST8 and WS_POPUP80000000; the windowed style is
WS_CAPTION|WS_SYSMENU00c80000, not a generic overlapped/minimizable window.
The target ignores AdjustWindowRectEx's return, obtains GetModuleHandleA(0),
creates class CoD2 with the multiplayer title, then stores the returned HWND
even on failure. No added cleanup/retry or offset compensation belongs here.
Primary IAT1010c1e4/1010c07c/1010c1d8 pins these exact Win32 imports. Source
uses the existing SDK/windows types and original libraries, no compatibility
implementation. Thirty-six native32 routes check both outcomes of rectangle
adjustment and creation, arbitrary nonzero fullscreen, negative/zero/positive
positions, call order, literals and unchanged non-HWND fields. Tests are not
GPU/runtime or byte-match evidence. No local spelling/flag sweep authorized.

The same TU restores refresh choice10012b00/131 and parameter preparation
10012b90/133. Binary search compares width, height, then Hz with signed
differences. A missing exact rate uses the preceding rate only if resolution
matches, otherwise the next insertion-point rate. Preserve the primary's
unguarded preceding/next probes; do not invent a new invalid-mode fallback.
The caller enumerates modes first; tests use that valid startup domain and
model the preceding storage to exercise first-resolution requests below60Hz.
Native tests cover900 refresh selections and27 full parameter setups. The
actual PC setup forces fullscreen1, clears HWND and leaves tileCount alone.
It parses mode/refresh enum strings before reading position and AA dvars.
Do not replace that force with a read of r_fullscreen merely because a
windowed branch exists in the window creator. Source tests are not byte proof.

## 2026-10-23 normal-frame storage and initialization

PINNED normal GfxBackEndData base1042e780, size249d6c, commands219d0c,
debug249d18. This is distinct from s_debugFrameGlob's embedded record.
R_InitFrameBackendData10021040/143 increments the frame before unlock,
uses signed remainder for the double buffer, reloads frontend ownership after
unlock and preserves command counters and all but three debug counts.

R_InitRenderCmds10020b50/126 clears84 debug bytes, sets limits4096/512/4096/
16384/4096, allocates two0x200000-byte buffers through import101d49d4, then
selects the normal frame only if the current frontend is null. Otherwise it
clears only the three current command counters. Storage1072d9b0/b4 belongs
to existing tess106d3200; secondaryIndices is a descriptive field name.
Primary100415b0 and10041636 index that second buffer with a two-byte stride;
do not create duplicate standalone buffer pointers or claim original names.
The pad after that pointer stays opaque. Shared material/count offsets remain
unchanged. The genuine startup caller is10012fab inside10012f80..10013028.
Full R_Init also needs command registration100052c0, hardware init10012c80
and backend init1003a9d0; it is not reconstructed by this smaller source wave.

The restored real frame reduces the .data virtual-size gap2400448 ->768.
No filler/alignment annotation was added. This does not establish final order,
initialized contents or SHA. O2 source compiles both initializers but neither
is credited by the unchanged referees. Stop instruction tuning under the
owner's structure-first direction. Source tests cover ownership changes during
both unlock and allocation; preserved commands/debug fields are checked.

The first concurrent fixture run correctly failed source-coverage freshness
while the build had a newer DLL than cmp/bind. Do not run build-dependent
fixtures against the mutable output during a link/referee cycle. The final
fixture run is serialized after build completion; no freshness gate is relaxed.

## 2026-10-22 structure-first owner direction and outdoor source

The owner explicitly defers new FP assembly and prioritizes whole-file source/
layout structure before individual instruction matching. No new authored ASM.
Do not repeat the local source/flag trials below under that priority.

New r_outdoor.cpp restores the64-byte OutdoorGlob at101da980, actual12-byte
512/512/256 dimension table, bounds/scale/lookup construction and trace height.
Use existing ClearBounds, ExpandBounds and MatrixIdentity44, not duplicate
helpers or a second identity table. Candidate TU is after r_model_lod.cpp;
this placement is not historical link-order proof. Compile assertions pin
world offsets, trace36 bytes and every used OutdoorGlob block.

The ordinary first build accepted R_OutdoorTraceHeight10020590/175. A single
/Os TU trial lost that new match and did not add another accepted outdoor body;
the flag is removed. Ordinary code initially unrolls scale to187 vs82; hand-
written axis loops make bounds569 vs329. Shared original helpers replace those
loops; no further tuning now. Numeric native tests use rational tolerances
for scale intermediates: primary FST retains extended precision before inverse
division; comparing an expression against a reloaded rounded float is not a
valid bitwise oracle. Bounds/guards/trace routing remain exact fixture checks.

Test-only VC7.1 /QIfist probe in tests/fixtures/float_conversion.cpp accepts the
flag and generates FISTP QWORD, with bias3fdfffffff000000. The outdoor target
uses FISTP DWORD. This probe is insufficient, not proof no C++ solution exists;
no production /QIfist flags are kept. Shader FNCLEX remains deferred too.

Primary structure discovery: normal backend starts1042e780; its debug block
starts10678498, commands start1064848c, usedTotal/usedCritical/lastCmd at
1067848c/90/94. Typed GfxBackEndData uses0x249d6c bytes through106784eb;
next scene starts10678500. The20-byte intervening gap does not prove an
alignment annotation or authorize filler. Its frame setup10021040/143 selects
that storage, increments rg.frameCountInternal, unlocks the old skin cache,
cycles the signed frame index modulo2, selects its actual VB, then resets
only the observed draw/entity/poly/view/debug counts. Command counters and
other debug fields are untouched. Frontend ownership is reloaded after unlock.
The debug frame is a separate real object, not an alias for this missing one.

Current import-set inspection: original and candidate have the same d3d9,
DDRAW, GDI32, ADVAPI32 and99 KERNEL32 imports; candidate lacks USER32
AdjustWindowRectEx, IsWindow and ShowWindow. No extra named imports. Their
order differs and still needs genuine startup/window source, not dummy calls.

## 2026-10-22 procedural-image source and material-load dependencies

Accepted solid-color helper100100f0/102 writes input bytes directly in BGRA
order, then creates/uploads1x1 A8R8G8B8. This closes through existing setup and
upload source; not an imported library or authored assembly body. Native32
fixture also decodes all18 local axis stores in primary10010160's prologue.
The reference's uninitialized static axis table is not usable source evidence.

New real source uses cube flags7, per-face source strides,32x256 L8 specularity,
32x32 light-grid cubemaps, and64x64 sun cubemaps. Sun allocates98304 temporary
hunk bytes, uploads all six faces, then frees that same buffer. No stack stand-in.
The direction generator initially builds786 with a different frame allocation;
using existing VectorScale/VectorMA and sequential vector construction builds754
vs primary786, still unaccepted. Keep the reused helpers; no more local spelling
sweeps without the real Image_Load caller/function set. Cube upload84 vs86 and
specularity117 vs119 remain drafts. Light-grid43/sun46 are masked-equal but fail
dependency closure through the generator. One output, no new flags or roots.

Next material path is primary10017100 (registration) ->1001c740/171 (file load)
->1001c4e0/603 (instance fixup). Existing technique validation/cache helpers
are reusable; missing image creators/dispatcher are the current source gap.
Do NOT import the reference's extension aliases, UI fallback or returning a
partially initialized material after fixup failure. Primary returns NULL then.
File open is uniqueFILE=1; negative size warns only for non-$ names; zero size
closes the handle and warns. Positive size uses hunk allocation, read, close,
then fixup, preserving ownership even on failure. Relative pointer fixups and
water/renderer-specific texture handling need exact PC layouts, not raw guesses.

Outdoor primary source facts for that closure: OutdoorGlob base101da980,
bbox[0].z101da988, bbox[1].z101da994, scale.z101da9a0, invScale.x/y9a4/9a8,
add.x/y/z9b0/9b4/9b8, pic9bc. The height trace10020590/175 goes from maxZ+1
to minZ-1 with model0/mask0x2001, zero bounds and36-byte trace initialized
with fraction1. Return is startZ+(endZ-startZ)*fraction, not the reversed
reference interpolation. Image generator10020950 subtracts double
0.4999999990686774 before FISTP then clamps0..255; do not call that plain
floorf without a proof. No outdoor source or new assembly has been fabricated.

## 2026-10-22 real effect and polygon API callbacks

Primary API slots22/23 target10020cb0/10020cc0 are six-byte tail jumps into
ri slots166/165, not the shifted legacy labels178/177. Client cl_main_mp
assigns FX_UpdateBolt/FX_UpdateNonBolt there; FxUtil confirms void/no arguments.
The actual wrappers and import-offset compile assertions are in r_rendercmds.
The unchanged comparator does not search two-byte unmasked anchors, so these
are not accepted matches even though the independent primary-operand fixture
confirms both jumps. Do not loosen the referee or invent retention markers.

Primary API slot25 targets R_AddPolyToScene10023ed0/245. It copies68-byte
GfxWorldVertex records into a2048-polygon/8192-vertex backend pool. The exact
vertex limit is inclusive. A null material uses rgp.defaultMaterial; disabled
registration changes nothing. Full draw-surface storage still consumes the
polygon/vertices. Keep the backend pointer captured across the helper call.
The entity key is scene.polyCount %2048 +2048, NOT &2047: primary preserves
negative signed remainders. Mac reference reloads the backend and uses &2047;
neither reference shortcut is accepted. Compile assertions pin real pool offsets.

Initial ushort/ushort callback builds237 with LTCG's private register ABI.
One genuine interim export retains its external stack ABI (245, still wrong
registers). This is not the final export table: only GetRefAPI may remain at
completion. An int/int spelling with explicit unsigned-short count builds247;
accumulating the surface type inside both sort branches worsens the existing
draw helper108 to119. The latter is reverted; no accepted prior body changed.
Final bounded trial keeps an explicit widened count with ushort formal and
int lightmap index, with explicit narrowing at all uses:244 versus primary245,
still different registers and stack storage, not accepted. Do not repeat these
spelling trials without a genuine caller/TU/function-set change. No new ASM,
compiler flags, checker changes, duplicate outputs or fabricated callbacks.

## 2026-10-22 connected material-pass/technique source

New accepted C++555 bytes: stream index10018f90/89, destination10018ff0/197,
source100190c0/216 and declaration build10016740/53. Keep explicit temporary
created before reloading *declaration: one assignment expression matches MSVC
but GCC may evaluate its destination before a device callback changes the
owner. The native pointer-replacement control detected that real distinction.
Out-of-range stream indices only warn. Cast the index tobyte before adding
the code base, preserving target wrapping without signed-overflow UB.

Restored DX9 pass setup, both technique-file loaders, technique-set loading
and both caches, using the existing Material_TechniqueTypeForName. Do not add
a second label lookup. Primary type mask1018eb34 is34 bytes, zeros27/28/30;
candidate owner r_material.cpp follows the stream source/destination tables.
All other type-mask bytes are1. This is data, not additional code credit.

Primary vertex routes reject exactly16 AFTER its lastsemicolon, not before
parsing it. Route source names use Com_ParseOnLine; destination names use
Com_Parse. Warning-only index bounds and narrowing are not validation errors.
Routing remains sorted by source then destination; equal entries are inserted
before old equals. Reused declarations skip all four device builds.

True technique boundaries: DX9 1001b810..1001ba62 =595, DX7 1001ba70..
1001bcb3 =580. Inventory588/569 truncates instructions. Bothcap four passes
without consuming a fifth; bothfree file data before allocating the result.
DX7 deliberately does NOT write header flags. Technique-set source allocates
its140-byte header+name BEFORE parsing and does not clear omitted pointers.
Entirely unused groups skip loading; mixed groups fill every grouped slot.
EOF with labels pending returns the allocated set, as primary does.

No-inline guards on the real vertex/pixel shader handlers reduce DX9 loader
742 to600 (primary595); actual primarycalls justify retaining them. This does
not prove historical annotations. DX7 loader589 vs580 remains unmatched.
The cached technique's primary has separate branch failure tails; spelling
them separately improves89 to101, fully masked-equal but dependency-blocked.
Cached set79 and shader handlers75 each are also byte-equal but unaccepted.
Vertex routing599 vs587; pass dispatcher71 differs in allocation/convention.

Technique-set source557 vs556 differs in shared colon/semicolon block placement
and one NOP, not its labels/mask/semantics. A targeted explicit shared-separator
goto trial produces565 and is reverted. Do not repeat that trial or declaration
spelling sweeps. No flags, ABI overrides, marker roots or new assembly added.
Native32 source controls:96 stream/pass,50 technique-file and51 techset/cache
routes; original failures, partial writes and cleanup are checked separately
from accepted byte coverage. Source and library counters remain separate.

## 2026-10-22 connected shader creation source

Added real SDK compiler/device creation source in r_material_shader.cpp with
the shared16-byte MaterialShader header. PC request version is NOT clamped.
Actual parser/cache/compiler/cache-insertion caller1001a810 is266 bytes and
has one exact masked placement; its binding remains blocked by creation.
Compiler1001a4c0 source builds708 versus705, with local stack-slot differences
and a5-byte _clearfp call versus2-byte FNCLEX. Do not count either body.
The pass parser expands existing I_fround assembly; account separately if it
later becomes binding-accepted. No new assembly definitions were introduced.

Original VC7.1 /O2 probe with pragma intrinsic(_clearfp) emits C4163 and an
out-of-line jump to __clearfp, not FNCLEX. Retained fixture and local log:
tests/fixtures/clearfp_intrinsic.cpp, build/clearfp_compile.log. Do not repeat.
Replacing a pointer-shaped include object with its explicit4-byte struct
leaves the708-byte body unchanged; keep the clearer typed representation.
Do not sweep declaration/flag spellings without actual source/TU evidence.

Native32 tests cover252 compiler/device paths, including type256 truncation,
negative versions,65540-byte code-size truncation and original failure leaks;
36 parser/cache paths cover hits, failed compiles and insertion. The parser
fixture explicitly stores the scaled version asfloat before rounding, as the
primary does: host x87 excess precision otherwise mis-tests2.05f's boundary.
All1257 protected extents remain. No new library or engine bytes are accepted
in this source wave. This adds source/real linkage, not a claimed counter gain.

## 2026-10-22 shader SDK integration

Material_SetPassShaderArguments is now real compiled source, not a fixture-only
wrapper. It links original Summer2004 D3DX shader members. The217-byte body
still differs in Release/parser register allocation; no game-source credit.
Do not count the SDK bytes as authored game C/C++. The SDK entry itself is
not binding-closed: D3DXGetShaderConstantTable -> operator new remains unverified.

Original nested ownership was NOT relaxed. A proposed equal-string-copy
relaxation was rejected and removed; its test is archived, not active.
The actual failure was a5-byte fabs literal incorrectly owning72 bytes up to
the next symbol. Four unrelated, already-unaccepted CRT refs then poisoned
its target base. Encoded string bounds now reject that attribution. This exposed
two prior false string associations: has_osfxsr_set and RTC_Initialize actually
reference12-byte SEH tables. Linked PDB section contributions and original
VC7.1 LIBCMT COFF symbols independently confirm both spans and their owners.
Anonymous contributions are accepted only where no named symbol occupies the
span; full data/relocation checks remain. Interior filter/handler pointers must
keep an instruction-boundary offset in one uniquely matched enclosing function;
that function is added to the existing verification fixpoint. No gate threshold
or binding ownership exception was introduced. All824 old extents survive.

Next primary source:1001a4c0/705 is the shader compiler/creation routine, not
the reference's combined parse/cache loader. It takes filename/type/version;
PC defines are {"PC", "",0,0}; include vtable is101948ec (Open100182c0,
Close10018310). D3DXCompileShader target10062b59. It restores FP state, reports
compiler messages, checks result/code/constants, allocates16+code+name bytes,
and calls device slot91 or106. Read primary before adopting Mac/web source:
those references include extra HLSL defines, path rewriting and platform fixes
absent here. Unusual failure cleanup/leaks must not be silently fixed.

## 2026-10-21 world/sun/history source gain — paused

Accepted309 new C++ bytes: model maximum-surface helper73, sun reset158 and
grid filename78. Full gate30037 retains all820 protected extents; no assembly
or library credit added. Current99872/253580=39.384809528%;40% needs1560.
Three new actual-source fixtures pass separately. Cold/full-suite replay pending.

The model helper initially had only CMP operand order reversed. Expressing
maxSurfaces < surfaceCount reproduces the primary73. Allocation caller initially
215: naming the actual instance pointer preserves the primary's extra address
calculation and gives217. Early allocation register choices still differ; no
credit for the caller. Its three allocation strides/offsets have compile-time
PC checks;112 native32 source cases verify allocations, LOD maxima and guards.

Four-view sun reset matches158 on its first build. Primary28 stores preserve
query pointers/issued flags, error, cumulative visibility and padding. Native32
fixture checks255 complete byte patterns and repeated resets. Do not memset
the whole state or replace the seven assignments with a broader reset.

Grid filename helper matches78 on its first build. Initialization196 vs194 and
save100 vs94 are drafts; the in-place file-length clamp/shared-global trial
does not improve those lengths. File length is unsigned for divisibility/cap
and final division after rejecting negative reads; invalid-length buffers are
still freed, failed reads are not. A failed save still frees and clears state.
The60-path fixture checks24MiB cap, six-byte records, cleanup and60 name limits.
Save's final two immediate-zero stores differ from retail's shared zero register;
do not add casts, arithmetic, assembly or marker variants to force that tie.

## 2026-10-21 BSP and structural continuation

The earlier BSP/bevel trials added no accepted bytes. R_FilterEntityIntoCells_r
now uses the existing VectorCopy helper for clamped bounds:335 bytes, the
retail length, but still not a byte match. A direct-scalar form also gives335;
the earlier early-return form gives339. Keep the clearer VectorCopy draft.
Do not repeat those forms. R_CellSurfaces' negative-OR comparisons were restored:
the positive ordered decompile changes unordered/NaN behavior. The source
fixture independently checks49 x87 relation pairs plus actual BSP/AABB paths.
The bevel VectorCopy trial gives1081 versus1065; original memcpy restored.
Sessions14130 and43220 both retained all817 protected extents.

Object order: r_bsp.cpp moved alone to first position in session43220, with
all817 protected extents retained and no new game credit. This is retained
as an evidence-backed candidate, not a historical-order claim. The isolated
material_load-after-material trial67761 loses the same protected _cvtdate440
and __isindst_lk391 as the earlier combined trial. The former fails __lpdays
and preceding-symbol attribution, the latter its callee. Restored. Do not
repeat the combined trial or relax the checker. No cosmetic whole-list sort.

Static-model bounds /Op trial14147:459 versus441, no gain, all817 retained.
Original profile restored. This is not evidence of historical per-TU flags.

World-buffer uploader: primary1000120d calls Com_Memcpy, not CRT memcpy.
The actual-source fixture rejects the old copy service and passes72 corrected
uploads. Correcting that call gives461 versus472 and reproduces the real
30-byte reload wrapper, whose binding is still blocked by the uploader.
Using Vector2Copy for both UV pairs gives446, still no match. Both full gates
84894/66590 retain all817 extents and609 game bodies. The final explicit-field
copy trial26915 stays461 and also retains all817 extents. Keep the actual
Com_Memcpy correction, but stop this three-form induction-pointer sweep.
All50 actual-source fixtures plus separate string/accounting checks pass.
Current proof:cpp_checkpoint.json;39.262954492% C/C++, no new accepted bytes.

## 2026-10-21 strict40% C/C++ continuation

Owner milestone is now40% C/C++, then ROADMAP.md. Mixed assembly coverage is
not the milestone. Three memory assembly definitions now request noinline;
the full817-extent gate and bind JSON remain unchanged. This makes their
exclusion auditable without assuming they cannot inline. source_coverage.py
subtracts31 authored-assembly bodies/7787 bytes and records source hashes.
It reports99563/253580=39.262954492%;1869 further C/C++ bytes are needed.
Its scope is authored source, not original compiler/SDK implementation internals.
Current receipt:proof/cpp_checkpoint.json. The source counter pins all reviewed
assembly-bearing files; six negative controls reject altered or unreviewed
assembly. Final build58478 preserves all817 extents and the original cold bind
JSON exactly.48 source fixtures plus separate PDB and counter checks pass.
Eight renderer build trials/restorations in this continuation yielded ZERO
accepted bytes; do not describe this as source-coverage growth. Stop spelling
sweeps; next work needs a different group or real TU/caller structure evidence.

No accepted gains; restored trials:
- Wavelet dimensions/value initialization order, separate zeroing via memset
  then explicit loop:570/553 versus537. Actual-source2048 loader tests pass.
- Viewport /Op alone:399 versus366, all817 extents preserved but no gain.
- Internal code-image argument order:632 unchanged, no gain. All three real
  callers and original signature restored. New actual-source switch test passes.
- Sampler named backward label and in-search missing-name return: still347
  versus303. No gain; original while source restored. Stop loop-spelling trials.
- Direct fullscreen-width ternary:146 versus149, loses both160-byte cookie
  initializers and adds no match. Restored. Stop selector-spelling trials.
- Explicit condition !=0 remains349; conditional final parse returns produce
 143/92 rather than137/87. No gain. Both fixtures pass; original source restored.

## 2026-10-21 roadmap and workspace consolidation

Owner requires45% actual C/C++, then complete source and retail whole-file SHA.
See gfx/ROADMAP.md. All18 obsolete target/agent_* trees and compiler debris
were moved to archive/target_trials_20261021; nothing was deleted. Historical
proof and imported compatibility headers remain required. OpenCoD2 is already
imported, not a source-acquisition task. Use caller/helper cohorts and structure
evidence; do not burn further builds on unchanged single-function hypotheses.

No accepted gains in these bounded trials; all source edits were restored:
- Logical-AND final parser returns produce138/88 instead of137/87 and leave
  branch placement wrong. Actual DX7 wiring fixture passes. Restored.
- Texture-policy global-only assignments produce509 instead of511 and worsen
  allocation. New actual-source test_picmip.py passes1248 threshold/manual cases.
- Fullscreen width default inside switch plus noinline still loses the two
  accepted160-byte cookie initializers, adds no accepted body. Restored.
- State-condition negative guard remains349, not346; fixture and817-extent
  gates pass but gain zero. Restored. No more guard-spelling trials.

## 2026-10-21 DX7 cold checkpoint (active)

609 game bodies /107350 executable bytes MIXED; proper-source upper bound
99563/253580 =39.262954492%, pending full assembly attribution. Seven new C++
bodies add1712 bytes beyond602; unchanged referees and817 protected extents pass.
Frozen pause bind/cmp are in proof/dx7_pause_{bind,cmp}.json. Batch95248 passed
45/45 fixtures. Separate PDB check and cold replay now pass, with all422 frozen
inputs unchanged and bind/cmp identical. See proof/dx7_checkpoint.json.

Accepted: bracketed index73, named index90, DX7 option311, texture argument393,
packed argument list165, operator316 and coordinate generator364. Index-derived
bit shift10+5*index matches165. Named-index helper must return the existing Bool
directly, not renormalize it. Operator lookup uses a found label and a do/while
diagnostic list; a break plus post-loop index test compiled331 instead of316.
Explicit bracket parsing removes the extra Bool conversion from the coordinate
generator369, reproducing364. The option helper's original logical-AND empty-call
wrapper plus !=5 search reproduces311; changing that wrapper to int/bool or
sequential guards worsens its caller. All26 data rows independently match retail.

Cached map: immediate cache-hit return followed by explicit failed-load return
reproduces84 masked bytes, but its unaccepted LoadStateMap dependency still
blocks credit. State condition arithmetic coercion stays349, not346; restored
the clearer ternary. Token-helper TU move gives no gain and is restored.
Display initialization/countdown gives no accepted gain and is restored.
FFT aggregate saves plus /Oy- give562, not532; all source/profile edits restored.
The532-byte true FFT extent ends at1005f073, not the inventory's529. Native168
cases test existing FFT semantics, not a byte match. Option-table TU move also
gives no gain; restored local offsetof-based table and original material TU.

Sampler/stage/pass drafts are genuine source with native wiring/partial-write
tests, but are unaccepted. Never count their approximate sizes or diagnostic
bytes. No raw-code arrays, new assembly, compiler excuses or weakened gates.

## 2026-10-21 clean image-list checkpoint

Proof:image_body_checkpoint.json;601/105263 executable game bytes MIXED.
Adds1775 C++ bytes over592, including1064 in this resumed image wave. All809
protected extents,40 tests,415 input hashes and9 removal negatives pass.
Warm and forced-rebuild cmp/bind are byte-identical. Readable source snapshot:
proof/image_body_20261021_source.tar.gz. Proper-source upper bound38.439940058%;
complete assembly attribution remains pending. No whole-file/GPU claim.

R_ImageList_f is1070 full/1015 code; data55 is independently audited. Reusing
the real SDK cube GetLevelDesc case fixes frame/register placement. Format
case order must match the primary's physical literals AND pointer table:
RGB32,RGBA32,A8,L8,RGB16,AL16,DXT1,R32F,DXT3,DXT5. Bare masked equality
incorrectly hid exchanged case literals; source-order fixes clear the original
binder without a checker change. std::sort uses original compiler headers;
new library helpers are excluded, only comparator49/list1015 count as game.

After this checkpoint, forced-inline platform helpers still give216 rather
than149 and alter the frame/induction structure. All809 extents survive but
there is no gain. Hint/call changes and native macro are restored. Do not
repeat this trial or claim the original used forceinline.

## 2026-10-21 shader and image continuation (active)

Protected shader cohort:596 game bodies /104115 executable bytes, including
627 new C++ bytes beyond the frozen592 checkpoint. Default shader dispatch
receives the name separately, not routing.name. Its128-byte extent contains
24 non-code bytes; only104 count. Accepted lookup188/default50/array285 bodies
are protected by shader_warm_bind.json. Full shader cold replay is pending.

New PC image enumeration47, callback17 and signed track predicate20 match both
referees. Protected image_warm_bind.json retains797 total address-extents;
game meter599/104199 is MIXED, not proper-source coverage. The memory reporter
and list wrapper remain uncounted. List wrapper23 matches diagnostic
instructions, but lacks the unchanged discovery referee's minimum literal
anchor; do not relax that gate just to count it.

TU-local recursive table pointers and typed SDK record pointers preserve all
matches but do not change nested parser347/589 code generation. Inverting the
sampler leaf/recursive branches and moving the leaf outside an explicit loop
also leave347 bytes, not the primary303. Retain the readable source; do not
repeat these trials. Argument-list sampler switch spelling produces849 rather
than retail856; original if/else comparisons are restored.

One structural order trial moved material_load immediately after material and
staticmodel_load before staticmodelcache, supported by primary body ranges.
Game bytes stayed104199, but protected library extents100fc71e/440 and
100fc8d6/391 failed binding. Rejected; original tus.txt order restored. No
verifier change, new build tree or retained order hypothesis.

## 2026-10-21 hash/string/constant-array cohort

Forced rebuild:591 game functions /103338 executable bytes. Adds554 proper
C++ bytes: string registry10016440/246, folded hash1002bfe0/37, constant-array
parser10019970/271. All789 accepted game/library extents are protected;
warm/cold cmp AND bind JSONs are identical. Proof:proof/sampler_checkpoint.json.
Proper-source coverage is AT MOST95551/253580 =37.680810789%; not40% proper C++.

Registry inline draft230 did not match. Restoring the reference-supported
R_HashString boundary in existing r_utils.cpp reproduces the complete246 and
real37-byte outlined helper. The239-byte inventory extent cuts the return
path; final RET is10016535. No new object, root or compiler flag.
Constant-array271 matches on its first build.112 native cases preserve partial
writes on later syntax/range failures and token unget behavior.

Sampler tables:29 actual source rows independently match every primary name,
enum, child binding, count and stride. Tables are not code credit. Caller207
versus211 and nested parser344 versus303 remain UNACCEPTED. Search uses the
reference's found-label form; do not repeat the old353-byte break/null-test
form or502-byte iterative draft blindly.

Referee correction is separate. The old next-symbol extent for the2-byte CRT
underscore string included12 bytes of neighboring unnamed data. Exact compiler-
encoded sizes now check ALL literal bytes and terminators, including wide and
embedded-NUL strings. Pseudo-symbol+offset statics retain the old nonliteral
rules.9660 actual literal objects pass changed-byte/truncation negatives.
Legacy and corrected checks accept IDENTICAL game extent sets. Five library
extents gain acceptance, none counted as game code; no accepted extent is lost.
Legacy report:proof/sampler_legacy_bind.json.

Literal registry10016390/150: first direct copy152 mismatches four x87 operand
orders and pointer address generation. Reversed comparisons plus indexed global
stores159 fix comparisons but worsen stores. Third bounded form keeps a local
destination and indexed return. No credit until its full bind row is clear.
Native tests cover153 table cases, signed zero, four NaN lanes, exact limit and
the observed NO count increment. No new assembly, wrapper or retention root.

Final third form MATCHES150 bytes: keep reversed comparisons, local destination
stores and return materialGlobals.literals[index]. Final forced rebuild retains
all790 extents,592/103488 game bytes;704 new C++ bytes over588. Both referee
JSONs equal the warm versions.31 fixtures and four removal negatives pass.
Current proof:literal_checkpoint.json. Proper-source upper bound37.739963720%.

Baseline: proof/baseline,579 game bodies /101478 executable bytes. Mixed40.018%,
assembly-free AT MOST36.947%. Build only with tools/build.sh from gfx.
Earlier failures: target/scratch/codex_1020_model_attempts.md and the frozen
model/state packets. Do not repeat their rejected forms.

## 2026-10-20 continuation

- Model TU /Op:578 /101008; loses accepted bone-bounds expansion1001fdd0/470.
  No debug pair gained. The checkpoint gate rejected it; flag removed.
- Recompute only endpoint X after MatrixTransformVector, X+Z+Y: behavioral
  model fixture passes, but instruction scheduling worsens on both endpoints
  and later stores.579 /101478; no accepted gain. Removed, baseline restored.
- Fog setter: end-before-start assignments alone do not match. Swapping the
  green/blue store order likewise fails, changing the byte argument loads.
- Fog setter with the Mac reference's local GfxFog pointer, B/G/R ordering
  and branch-local clearScreen stores fails: introduces an extra global-base
  ADD and changes load scheduling. No accepted gain; original source restored.
- These are ordinary source/compiler trials, not progress. Referees and object
  order remain unchanged; a diagnostic instruction diff is never acceptance.
- Fog /G5: no gain; removed. Scoped for-loop/plume-local elapsed: no change to
  the rejected debug-transfer body; restored the preceding source form.

## Fresnel source recovery

New readable function in existing gfx_d3d/r_utils.cpp, supported by the named
Mac r_utils.c reference and PINNED PC1002c370 through RET1002c438 (201 bytes).
PC clamps sinRefracted to+1 before asin; the reference's self-assignment in
that branch is wrong for this target. Final comparisons are float, while the
angle math is double. No handwritten assembly or new TU/order changes.

The double-coefficient/float-result form reproduces all instructions except
one x87 cleanup: candidate FXCH ST(1); FSTP ST(0), target FSTP ST(1). This is
NOT a match or a compiler-impossibility claim. Top-declared locals and /G7 do
not fix it. Local size optimization adds a frame pointer and more differences;
removed. The all-double result form also spills and uses incorrect FCOML
instead of the retail FCOMS. Do not repeat these forms blindly.

Float reflection coefficients and an isolated genuine C compilation both
retain the SAME cleanup mismatch. C mode is not an escape hatch here; the
temporary C TU was folded back into r_utils.cpp and its profile rule removed.
Only one source implementation remains. Original tus.txt/profile.mk restored.
No evidence proves source matching impossible; new caller/compiler evidence is
needed before spending another sweep on this one instruction.

test_fresnel.py runs96 independent optical-formula cases, sign symmetry and
edge cases. Preserve the retail formula's NaNs at exact normal incidence and
its zero at grazing total reflection; this is reconstruction, not a physics
bug fix. Native numerical tests are not byte-match or GPU proof.

test_debug_plumes.py adds1,458 actual-source cases for expiry/removal/transfer,
plus exact swapped-last order, null source and allocation behavior. This is
regression protection, not additional reconstructed bytes.

## Bounds callback and matrix continuation

- Recovered the genuine API bounds callback at10020cd0/12 and its internal
  worker10023d40/47 in r_scene.cpp. The callback calls the worker out of line;
  noinline preserves that observed call rather than inventing a register ABI.
  The worker body matches, but its R_UpdateXModelBounds binding is pending.
  The12-byte callback has too few literal bytes for the unchanged discovery
  anchors. Neither body adds accepted coverage yet. Actual-source tests pass96
  callback/worker routes, nonzero entity bases and untouched-record checks.
- RB_ChangedWorldMatrix: moving the renderer local does not change scheduling.
  Existing validation/renderer helpers worsen registers and prologue. Restored
  rb_state.cpp. Actual-source matrix tests now cover this function as well.
- PINNED RB_ProjectionMatrixChanged1003e130 ends at RET1003e212:227 bytes,
  not the old inventory's220. Do not claim a partial-prefix match.
- Viewport early constant43 publication still mismatches. Adding /Op and
  double-width expressions produces an unwanted double spill; integer-width
  form adds FILD/reloads and another spill. Restored rb_viewport.cpp and profile.
- A subsequent fresh build retained all774 checkpoint extents and579 game
  bodies /101478 bytes. These trials add ZERO accepted bytes.
- Endpoint helper sweep tested all six X-component term orders, leaving the
  start transform and Y/Z math unchanged. Every actual-source test and full
  gate passed, but all six retained579 /101478: ZERO accepted gain. Removed
  the helper, restored r_model_bounds.cpp and passed the full gate again.
  Expression permutation alone does not resolve this LTCG scheduling residue.
- Fullscreen image accounting: moving the width default into the switch loses
  two160-byte shadow-cookie initializer matches; rejected. Calling the existing
  platform-dimension helpers preserves the checkpoint but worsens this body's
  frame/loop and adds no accepted bytes. Restored r_image.cpp. Copied the two
  existing image/render-target actual-source fixtures into work/tests and fixed
  their source roots;256-track and1152-allocation fixtures pass.
- Water equivalence1002ca50/240: reversed norm assignments plus product order,
  then original assignments with reversed product, both failed to match. The
  first preserves all774 checkpoint extents; actual water fixture passes.
  Restored the original source and passed the complete gate. No accepted gain.
- PINNED static model bounds1002a360 ends at RET1002a518:441 bytes, not
  the inventory's438 (which cuts the final stack adjustment). Its isolated-TU
  comment mentions /Op, but the active profile does not set it. No compiler
  provenance claim follows from that comment; target retains x87 values.
- Explicit platform-minus-one local in fullscreen accounting compiles146 bytes
  rather than retail149, with a different loop/prologue. No body match. Removed
  it and passed the restored full checkpoint gate. Stop this spelling sweep;
  future work needs new caller/compiler structure evidence.
- Separate endpoint temporaries in both model debug functions: actual-source
  model fixture and774-extent gate pass, but accepted coverage stays579/101478.
  Boxes frame grows from0x3a8 to0x3b4 and many stack operands change. Rejected;
  restored the original shared point temporary. Do not repeat this lifetime form.

## Accepted source expansion after resume

Nine new game extents add1306 genuine C/C++ bytes over579/101478:
polygon197, box240, string131, scaled string145, literal-vector170,
array-offset103, scalar-sampler123, serialized-constant123 and existing
Com_ParseInt74 newly disambiguated by the real array-parser caller.
Fresh gate:588/102784, all783 game/library extents. Warm/cold bind and cmp are
identical; see proof/material_checkpoint.json and its nine negative controls.

- Box: signed edge loop emits237 bytes; unsigned indexing reproduces the
  byte-offset/JB loop and complete240-byte target. The inventory's231 cuts
  the loop branch/epilogue. One shared line writer was moved, not duplicated.
- Literal dispatch: memcmp form differs only in count-register scheduling;
  strcmp generates the complete170-byte match. Preserve recognized-type
  success even when Material_ParseVector returns failure.
- Serialized constants: primary call10019464 targets CRT printf100f620f,
  NOT engine Com_Printf10061c80. The strict binding checker rejected the
  wrong first declaration; the corrected123-byte source is accepted.
- Vertex writers: local-pointer versions149/191/206 versus target217/255/270.
  Direct indexed globals produce217/259/274. Store scheduling and the x87
  final product still mismatch. Three real source bodies and2016 native cases
  are retained, UNACCEPTED. No emitted bytes, assembly, root or checker change.
- Image lookup: direct branch154 versus181; typed range predicate plus I_sel
  gives173, with the first54 diagnostic instructions matching. Last predicate
  normalization/selection differs. Native hash/collision/wrap/program-range
  fixture passes; source remains UNACCEPTED.
- Nested sampler: recursive draft353 versus303; explicit iterative walk502.
  Both additionally lose the old library underscore-literal bindings at
  100f7b8e/220 and100f7c6a/78. Neither is accepted. The353-byte draft is saved
  in target/scratch/codex_20261020_sampler_source_deferred.cpp, outside active
  src. Its99-case test is explicitly DEFERRED and tests no active function.
  Remove/reinsert inside the material TU when retrying; a new TU is not the
  recorded experiment. Original passing material source is restored.

## API graph wave - 2026-10-22

- BeginDebugFrame10021ff0/73 accepts first build. Use the actual
  dx.skinnedCacheLockAddr, not the reference's dynamicBufferFrame guess.
  GfxDebugFrameGlob owns saved pointers, byte flag and embedded backend data.
  Compile-time checks pin data+12 and commands+219d0c; full historical global
  extent still requires independent layout proof.
- View setup10025570/286 accepts with output-first private signature and three
  explicit VectorCopy axis rows. Initial memcpy/AxisCopy forms produce247/286
  bytes but different register/base use. This is not historical signature proof.
- LodOrigin100256c0 remains UNACCEPTED. Three bounded forms:215,203,212 bytes.
  Latest212 differs by FMUL qword rather than dword at the degree/radian factor;
  no byte-match credit. A double promotion after the half-FOV preserves two
  multiplies but changes literal width. Do not repeat syntax sweeps without new
  compiler/TU/caller evidence.192 actual-source view/LOD routes pass, including
  lock transitions and NaN near planes. The reference's baseline tangent
  constant is wrong: retail double1019bf08 is0.6981317400932312, promoted from
  float arithmetic, not0.69813170079773179.
- Four empty API callbacks are real primary RETs, not placeholders:1000bad0,
  1000ce60,1000ce70,10020cf0. Sun reset10001280 jumps100013d0. Sources are
  restored for eventual GetRefAPI closure, without credit from address-only
  attribution. noinline on UpdateLights preserves the real outlined helper.
- Retail CodeView: RSDS GUID142974c2-5a6c-48f5-b39a-25c1649e5e89, age1,
  path c:\\builds\\crc6_v1\\pc\\cod2\\pc\\gfx_d3d_mp_x86_s.pdb.
  Reused candidate PDB has a different GUID and increasing age; repeat links
  alone cannot prove deterministic whole-file output. No metadata patch used.

## Cubemap API closure - 2026-10-22

- New accepted bodies: BGRA vertical flip100266f0/97 and hardware gamma
  upload100307e0/91. All822 earlier extents retained. Byte-offset locals
  calculated BEFORE either swap store avoid a redundant dimension reload;
  unsigned-word pointer/index forms produced111/96 bytes and wrong registers.
  Hardware ramp copies one256-ushort GfxGammaRamp into all three SDK channels,
  then SetGammaRamp(targetWindowIndex,0,&ramp). No retry/logging belongs here.
- Cubemap begin10026a50/28 and clear100269c0/115 have exact bytes. Binding
  remains blocked by RB_SetRenderTarget -> RB_UpdateViewportConstants.
  Early constant43 publication plus /Op still399 vs366. Both changes reverted;
  no new viewport gain. Do not repeat this profile/publication combination.
- Added the real end/capture chain. Capture100268b0/99 has exact bytes but
  waits for software gamma. End10026a70/20 has no unique discovery anchor.
  Capture ignores readback failure, flips, then applies gamma only when
  overbrightBits>0 and deviceSupportsGamma. Native tests cover576 routes.
- GfxGammaRamp is the real512-byte one-channel type (common_types.h6594), not
  D3DGAMMARAMP's1536-byte three-channel type. Restoring the actual second
  caller R_SetColorMappings10011fb0 and the typed producer input fixes the
  producer argument to ECX, and makes mappings38 and software gamma82 byte
  equal. Their bindings still wait for the157-byte producer10011f10.
  The producer differs in its index register/update scheduling at the loop
  tail. Pointer/array forms, typed structs, both callers and indexed/countdown
  loops were tested. Indexed common-store139 loses those two caller matches;
  restored typed countdown157. Stop register/loop spelling sweeps pending
  different original-TU/function-set evidence. Current size-first software
  gamma signature is a matching candidate, not historical prototype proof.
- Restored full save/copy/Fresnel-alpha source from primary265e0..26aae.
  Writer154 and public wrapper30 have exact bytes. Copy89 differs in one
  SIB base/index encoding for its zero-channel store; source-first argument
  order fixes all other register allocations. Pointer-local and direct-index
  versions retain that one mismatch. Alpha262 vs266 changes x87 spills and
  also depends on the unaccepted FresnelTerm. No save-chain coverage credit.
- TGA resolution is cached AFTER allocation and BEFORE header zeroing. This
  matches the target's single ushort load and shared high/low bytes, unlike
  four global byte loads. Saved face pointers remain dangling after both
  frees; failed writes still free both buffers. Native tests cover144 saves,
  including257-pixel dimensions, six faces, both write outcomes and alpha rays.
- Gamma producer and alpha reuse the PREEXISTING I_fround inline assembly.
  Neither is accepted, so the strict31/7787 exclusion set remains unchanged.
  If either later passes both referees, separately audit and exclude its
  assembly expansion before reporting C/C++ credit. Do not just relax counts.
  Backend source hash changed only for the new ordinary C++ gamma uploader;
  existing assembly definitions were not edited. Six counter negatives pass.
- build.sh now invokes the existing source counter on EVERY successful link;
  assembly attribution is a mandatory gate, not an optional reporting step.
- PINNED material closure2026-10-23: fixup1001c4e0 ends at1c73a (603 bytes).
  All serialized pointers relocate from the material base, including zero.
  Texture interning has no null branch; constant interning does. DX7 semantic
  3/4 clears the image and succeeds. Water width reads ushort, gravity800,
  image=0; other unassigned water fields remain untouched. Techniques iterate34.
  Loader1c740/171 closes zero/positive handles, ignores read return, retains
  permanent allocation on failed fixup; only missing '$' paths are silent.
  Registration17100/144 reuses hash/add/duplicate. Its byte-shaped body still
  fails loader binding and is NOT accepted coverage. Do not tune spelling now.
  Actual Material_Init173e0 clears0x299c, preloads, registers28 entries plus12
  when r_testFillEnable101ce79c is enabled, then raw setup17190. Helper17350
  ends17396 (71 bytes, not inventory64). Raw setup compares textures/constants/
  techniqueSet, rejects non-default raw with textureCount!=1 via Printf3,
  then init redirects only the texture-name pointer into rgp.rawTexdef.

### JPEG command closure - 2026-10-23

Reuse authenticated IJG6b; do not repeat archived broad compiler sweeps. Restore
the actual allocator pair at cinfo+18/+1c and error callbacks at+84/+88, Windows
boolean and BGR order. Compression368/decompression440/error140 bytes, dest28.
Pinned-compiler integration failures fixed before final successful build: use
minimal ri.h to avoid Windows INT32 conflict, declare existing vidConfig in the
common-view screenshot TU, and expose existing unsigned Com_sprintf signature.
Native fixtures require -malign-double to model MSVC double alignment. Original
exhausted-destination and screenshot numbering quirks are intentionally retained.
Final build/referees/full103 fixtures pass; four engine bodies252 bytes and136
IJG bodies38859 bytes accepted, all old1288 retained. Registration linked audit
also rejects wrong callback/RI slot. Source spelling sweeps were not pursued.

### Common PC backend view - 2026-10-23

The live common include is headers/cod2_defs.h plus PC/gfx_d3d/rb_backend.h.
common_types.h contains an inactive historical copy after its initial include;
do not edit or use that copy as proof of the compiled type. Existing actual
SDK backend view already has twelve matrices and explicit MSVC alignment.
The common view had an extra OGL matrix and COD2_ALIGNED is empty under MSVC.
Remove the OGL field in the live definition and explicitly align only this
matrix type under MSVC. The first preflight (only field removal) failed the
layout assertion; after alignment, the pinned compiler verifies all six pins:
matrix110, framecd0, stack4e0, level2b50, debugFont36b58, backend36b60.
Primary R_Init writes10764558 and RB_InitBackendGlobalStructs clears0xdad8
dwords at1072da00 and sets resolved targets10730554/58. Native fixture checks
both actual matrix declarations and rejects restoring the extra OGL matrix.
No extra global/backend wrapper or code-coverage credit.

### Surface setup structure - 2026-10-23

Primary BeginSurface1003a5f0 stores zeros to tess offsets5a7cc,5a7b8,5a7d0,
5a7d4,5a7d8,5a7dc, then publishes material/type/lmap. It does NOT clear
materialTime or optimizedIndexCount. Restore the actual remaining fields in
the shared header so later calibration/draw work never accesses beyond the
sole tess allocation. Diagnostic callee10037930 constructs35 pointers on stack;
all strings recovered independently from its immediate operands, no guessed
technique aliases. Existing Mac/open-source BeginSurface omits logging. PC calls
va then existing RB_LogPrint before mutating tess, conditionally on r_logFile.
Preflight passes. Do not add guards for invalid type/material absent from retail.

### Dynamic upload source - 2026-10-23

Primary index upload100386b0/282 and vertex upload100387d0/282 use actual SDK
buffers and existing Com_Memcpy/RI fatal callback. Ref vertex draft is wrong:
PC has no null-buffer guard, no color conversion and NO gpuSync dependency in
vertex lock flags (nonzero offset means NOOVERWRITE). Index rollover clears the
current slot and redirects to the pool if used is zero. Both functions reload
the live state after unlock/bind callbacks before publishing used. Error prints
two exact messages and calls RI+54; if that void callback returns, retail proceeds.
Native2064 normal routes plus4 failures pass, including callback pointer changes.
First preflight mounted test/sdk instead of dev/sdk and reported missing d3d9.h;
only that failed preflight container was stopped. Correct SDK is dev/sdk/sum2004,
matching build.sh. Do not interpret that mount failure as a compiler limitation.

Upload preflight rejected an incorrect RI+5c assertion: the locally pinned
refapi_pinned.json and primary GetRefAPI establish import base101d49c8, not
101d49c0. Absolute fatal address101d4a1c is therefore RI+54. Correct the pin,
not the table order; production callback member and behavior were already right.

Original compiler and both referees accept RB_SetIndexData282 bytes and the
shared lock-failure sequence as a genuine49-byte out-of-line primary function
100113e0 (retail uploads inline that same sequence). Both new extents are protected.
Vertex source compiles to282 bytes like retail; fdiff records changed registers
and alignment NOPs, with the same control flow. No source spelling/flag sweep,
new assembly or manual credit: restore genuine caller groups first. Shared
error source stays descriptive; a matching helper is not proof of its old name.

### Light-grid helper batch - 2026-10-23

GLM data/decomp contains useful primary decompiler output; src/f contains broken
assembly wrappers/_emit and is NOT source reconstruction. Use data/decomp plus
retail instructions, not naked wrappers. Restore141-byte lookup10035fb0 with
packed high/low coordinate keys, signed comparison after wrapped subtraction,
sun bit ignored and predecessor-on-miss. Its callers10036320 deliberately consume
that predecessor without checking found or lower bounds. Test with a guarded
prefix record to observe the original below-first behavior without hiding it.
The old Mac draft says insertion point and has a different nearest-lookup gate;
PC gate is (world && r_showMissingLightGrid) OR empty grid -> no fallback.
Packed colors are3x8 coefficients accumulated into24 floats; not per-direction
RGB. Default24 stores are recovered directly from primary100362d0. The other
three helpers are10036100/100361e0/10036320. No flag/spelling sweep; only search
gets V2 credit so far. No new assembly. Coordinate interpolation and visibility
helpers remain real work before SetupEntityLighting/DrawTechnique can link.

### Light-grid visibility/cache source - 2026-10-23

Primary source inputs: GLM data/decomp35bd0/35c40/35ac0/36040 plus instructions.
Use the existing s_vc_log/s_vc_logCount owners in rb_light_derive.cpp. Entries are
three unsigned shorts (6 bytes), capacity0x400000. Existing keys are returned
without insertion; misses may memmove/insert at the lexicographic lower bound.
Debug boxes use actual backEndData.debugGlobals+249d18 and existing shared colors.
Grid cells are32x32x64; sample boxes have radius0.5. Visibility skips tracing
when corner's needsTrace bit is clear (green radius0.9 when shown). Otherwise
normalize(sample-point), trace from sample to point+0.01*direction with zero
extents/model, oldHit0, brushmask2001 through RI.CM_BoxSightTrace+168. Clear
trace draws yellow radius1; blocked draws red1.1. Read showLightGrid AFTER trace
callback. Native135 cache,54 box,1152 actual visibility cases pass.
First test used an x87 extended temporary as expected box bound; corrected the
fixture to compare stored float32 arrays byte-for-byte, without tolerance.

Keep RB_GridVisLogIndex insertion control as int: primary35c40 tests a full
dword. Native0/1/-1/256 cases exercise that ABI. Do not narrow it to bool.
RB_DrawGridSampleBox must directly construct its blue0.5 box: the primary118-byte
body calls AddDebugBox, not the generic106-byte point-box helper. A19-byte
wrapper introduces a foreign call edge and needs correction before checkpoint.

The blue sample helper now directly computes its bounds and calls AddDebugBox,
preserving primary call structure. All1433 previous extents survive the final
source build, but no new body is V2 accepted. No manual credit or flag sweep.
Native trace mutation also changes grid.points: GetValidGridPoint reloads it
after visibility, as primary360ef-360f3 does. No snapshot pointer publication.

### Interpolation/entity/lighting/draw caller group - 2026-10-23

Primary363a0 uses bias DOUBLE0x3fdfffffff000000 =0.4999999990686774,
not exact0.5 (Ghidra rounds its printout). The existing I_fround adds2^-30.
Use the existing helper after subtracting0.5 for source interpolation; no new
authored assembly definitions or /QIfist flag. Native65536 interpolation routes
compare cells with the primary biased rounding expression across all256 occupancy
masks, four rounding modes and x8724/64-bit precision on bounded in-world inputs.
That is NOT proof for every IEEE input or instruction identity. Exact FP
spelling stays unresolved; if this body ever matches, audit/exclude its inlined
existing assembly from C++ credit, never merely relax the source gate.

Restored actual entity sampling366b0, lighting3a340 and draw dispatch3a580 using
existing shared world/backend/entity layouts. Original compiler confirms world
lightGrid11c, entity origin3c, lighting104, backend viewCount3b4. Entity publishes
viewCount before sampling and updates returned sun visibility afterward. PC
lighting writes code constants5/18/24/25 (Mac's0x85 alias is wrong). Reload
currentEntityLighting after callbacks. DX7 cached-tech15..17 returns untouched.
Draw dispatch updates viewport, runs lighting for6..17 and fog for3..26, reloading
the technique between phases. DX7 lightprobe9..14 uses actual16-byte override
10190690 [-1,-1,40000000,0]. No invented fallback/guard/default callback.
Native7 entity,2240 lighting and420 dispatch cases pass, including callback
changes to current lighting, technique and renderer and exact constant guards.

### Surface,2D,calibration,font and R_Init source - 2026-10-23

Shared GfxDrawPrimArgs is now one20-byte header for device/pass/surface callers.
Ordinary3a7b0 snapshots draw args before index upload, samples capacity afterward,
keeps its pre-upload stride, then reloads declaration for draw. Optimized3a690
chooses world VB+30 via rgp.world109c or smodelCacheVb; strides32/68 and24/64.
EndSurface3a8d0 captures the technique before viewport callback, clears only three
counts on skip and reloads ordinary count after optimized draw. Native1168 routes.

Set2D2e020 preserves unused cache slots/worldScale, builds orthographic transform,
and copies the primary normalized-world-view-projection slot from WORLD, not
projection. Normalized cache behavior is pinned, not a mathematical repair.
Use the existing identityMatrix44 global, shared colors and real D3D methods.
Packed PC stretch-pic has8 floats and unsigned color, not Mac stats parameter.
Overflow preserves declaration and may flush again if Begin leaves optimized
work. Native864 matrix/8 overflow/240 quad/109 query cases pass. Blue query
calibration3a9d0 captures sunFlareState[0].sunQuery[0], whiteMaterial at rgp1038,
begins/clears/issues/draws16x16/ends, polls S_FALSE with Sleep0 and returns256
on other failure. No CPU benchmark, no query status injection, no inScene write.

Font loaderc6a0 uses real FOpenRead unique1, handles -2 separately, closes short
files, allocates fileLen+4, reads16 header bytes then tail at runtime+20, closes
before pointer fixups/material lookup. Read return counts are ignored. Serialized
name/material offsets gain4; glyph pointer is runtime+20. Existing font registry
owner is reused for RegisterFontbce0, max16/case-insensitive cache. Errors that
return leave original publication behavior. Native60 file/registry routes pass.

R_Init12f80 now calls the actual13 retail steps with fonts/smalldevfont track1,
FFT arrays and final calibration publication. Native32 order/exception routes.
First FFT offset pin used the wrong rg base and was rejected by preflight.
Primary12e70 clears rg at101d4d00 (NOT101d4e70), so trig2510/bitswap2d10.
All final original-compiler pins pass, including FS imports13c/154/158, default
material102c, debugFont36b58 and dx.sunSpriteSamples2c2c. Never fix a failed pin
by adding padding or weakening it; read the primary base/field evidence.

### Shutdown source - 2026-10-23

Primary10012210..1001231c does NOT write alwaysfails at1076a830. GLM's
decompile fabricates that store and a repeated particle-index-buffer store;
raw instructions at100122a1..100122d7 only read the flag and clear owned
resource pointers. Keep the original retry loops, including their null-pointer
second iteration if that diagnostic flag is nonzero; do not invent recovery.
Native resource checks cover normal flag0, not that crashing diagnostic path.

Primary10023560 clears13 target records/260 bytes, then zeros the cached
single-sample depth pointer WITHOUT another Release. Surface releases happen
before reading each live image pointer. Primary1000cd10 retains the complete
programmable-image address range and rehashes retained entries in table order;
texture-null ordinary images still lose tracked memory but retain cardMemory.

Primary10013080 gates stream cleanup on device present AND deviceLost false,
clears the light/font counts without clearing their arrays, clears the complete
299c-byte material owner after Material_Shutdown, and clears world AGAIN after
image callbacks. Hardware teardown precedes RI+88 UnregisterSystem(2000h).
Primary10005360 removes ten names, including r_vc_stats not registered by the
nine-command startup. Do not repair that original asymmetry.

Primary10012dd0..10012e11 reloads windowCount/hwnd after IsWindow and
DestroyWindow. No cached stale index/handle, extra validity guard or separate
depth-alias release is equivalent. Shutdown uses the existing pools, sun query
records, normal debug frame and registries; no replacement state is allocated.

### Console API source - 2026-10-23

Primary API59 slots78/79 are ConsoleTextWidthc390 and DrawConsoleTextc4b0,
not GLM's shifted DrawTextInSpace/ConsoleTextWidth labels. The actual client
refexport declaration uses int width/void draw. PC code has no Mac ResolveFont
or null-font guard. Width adds unscaled fractional icon width, then converts
the final float to int. Draw copies the input color before testing the string;
it preserves alpha, carries RGB edits between runs/icons and still emits an
incomplete icon with null material. Do not invent fallback/validation guards.

String helperc0f0 starts color7; types13/16/17/18 start icons,10/11/12 update
RGB, other changes emit caret/color then the low character. It caps input
entries at1023, NOT expanded output bytes. Trailing-space trim is suppressed
at an icon boundary. Native cases stay within output capacity; these tests
are not a memory-safety claim for malformed packed text. Icon helperc250
uses13..15 RGB,16 width,17 height,19 flipped width and18 material; only18
consumes the input limit. RI slot168 returns a name; nonempty registers track7,
empty reloads the existing default material after the name callback.

Primary width function ends atRET1000c44f:192 bytes. GLM inventory186 cuts off
its ADD ESP,414h/RET footer. Icon helper's code ends1000c367 before its seven
switch pointers; future code-credit accounting must not count that table.
No instruction spelling/flag sweeps attempted; source structure remains first.

### Frame start - 2026-10-23

Primary16890 compares unsigned byte Material+13 first, then subtracts the
TechniqueSet pointers and divides by140 with signed magicEA0EA0EB/shift7.
The Mac reference's corrupt-pointer guard and raw address difference are NOT
in the target. Material_Sort16e70 calls the original VC7.1 std::_Sort and then
writes sortedIndex+10 for every live material. Both referees accept87 bytes
through RET10016ec6; inventory80 cuts off its tail. Using the original std::sort
also matches ten dependency extents/1830 bytes, not authored game credit.

Primary21db0 selects0.0 for the forced LOD and0.001f for OTHER levels, the
opposite of the Mac source. Default branch reads each of four distance dvars
immediately before RI+184.21e50 clears zFeather before checking DX7/current
enable and target6.colorSurface; GPU modified flags are captured before both
clear calls, then current multiGpu/gpuSync values are reloaded. Internal names
R_UpdateLodDistances/R_UpdateFrameDvars are role labels, not historical claims.

21f40 clears materialLoaded before sorting, then settings, client flush RI+12c
and a fresh skinCache test/lock0. No extra command-list reset from the Mac wrapper.
Primary registrationaaf0 identifies the dvar globals used by all these branches.
Native4105 routes include callbacks rearming materialLoaded, changing cleared
values, replacing world, updating subsequent LODs and flipping skinCache during
client flush. Matching these source bodies is deferred until structural closure;
no source-spelling/flag probes were run. All existing matches remain required.

### Device recovery - 2026-10-23

Primary13690 snapshots window0 hwnd/size, video hz/fullscreen and current AA
before114d0 present setup and12210 release. x/y are zero; unused tileCount is
not initialized or consumed. Reset reloads the current device afterward, then
calls _controlfp(20000h,30000h) and(8001fh,8001fh) BEFORE failure handling.
If fatal returns, it still clears deviceLost and calls resource initialization;
a second failure can call fatal again. R_ResetDevice is a role name.

Primary137f0 only defers for HRESULT88760868; every other result enters recovery.
It releases models/images/vertex declarations/shaders, conditionally releases
world, resets, conditionally reloads the LIVE world, rebuilds declarations/shaders/
lost images, conditionally optimizes models and publishes sun samples last.
Do not use Material_ReleaseAll: it clears the routing information needed by
Material_ReloadAll. Existing R_FinishLoadingModels has the exact optimization
guard/enumeration and is reused. Recovery is206 bytes through RET100138bd;
inventory203 omits MOV AL,1 / POP ECX / RET. No new byte credit is claimed.

Primaryd0f0 only rebuilds category5: width/height are unsigned shorts; dynamic
usage200h/pool0, DX7 mip1/format16h, DX9 mip0/format32h. d2e0 visits categories
>=5 with null textures outside the13-image program range; categories>5 remain
untouched by d0f0. This is not Image_LoadFromFile. Native checks cover both ends
of the program array, all category bytes and live table/renderer changes.

SDK permanent-state views now share r_permanent.h; one rgp allocation remains.
Cold build and all123 fixtures pass. Native reset tests mock COM/controlfp calls
to check args/order; they do not establish real Direct3D execution or FP state.
No byte tuning, new flags, duplicate storage or authored assembly was introduced.

### Backend commands/presentation - 2026-10-24

Primary table10190518 has34 slots: zero stop plus33 non-null handlers. Only
ClearScreen had source before this wave. New roles1/2/3 are Goto/Call/Return at
2eb60/70/90;4 material color31f10;13 viewport32310;14 target320e0. The three
state handlers capture command pointers BEFORE EndSurface, read payload afterward
and reload live execState->cmd for advancement. Mac reads the command after flush
in several wrappers; do not copy that ownership timing. State size16/return slots2.

Rejected split-TU, externally linked control helpers emitted EAX workers matching
interiors2eb64/8B,2eb74/26B,2eb94/14B. These are not the actual table entries;
no ledger/ratchet credit was taken. The six functions now stay static in the
original backend TU until the real table references them. Never add fake marker
arrays, temporary exports or partial retail tables just to force an ABI match.

Backend presentation33b20 calls Present once with five zeros. DEVICELOST skips
the error callback; other negative results report ERR_FATAL before setting lost/
flushing cache. Returning errors still continue. Reset the LIVE index pointer,
projection2D4bd, then logging. If either gamma flag is modified, clear BOTH and
read current ignore/support flags afterward. Existing color mappings are reused.

Command structs move verbatim to rb_commands.h; the smaller backend tess view is
replaced by the existing full schema. Reversing only include/declaration moves
restores the entire prior backend source exactly. Old pin61f816fe... becomes
c2d33a39...; no existing function/assembly instruction changes and no new authored
assembly. Source accounting still requires the same exclusions and fail-closed
negative controls. No TU/order edit remains. A test filename collision was fixed
by restoring test_backend_frame.py verbatim and adding test_backend_presentation.py;
the entire final suite is rerun, not accepted from the overwritten-fixture run.

### Backend 2D command records - 2026-10-24

PINNED primary2ebb0/2ec00/2ee80/2f0c0: stretch, rotate, arbitrary quad and
fullscreen wrappers. Quad/rotation publish counts before vertex setters and use
ushort base indices with3,0,2,2,0,1 ordering. Capture material after Set2D but
before EndSurface; advance from live exec cursor after callbacks. Fullscreen
uses signed dxState target dimensions, without Mac viewport or clamp additions.
Rotation uses the existing FastSinCos helper, not newly authored assembly.

New2D section removal reconstructs the entire prior backend source exactly;
reviewed pin c2d33a39... ->17082ec5..., unchanged31 exclusions/7787 bytes.
The host x87 fixture's literal UV comparison rejected correct serialized floats;
exact memcmp against the input UV bytes fixes the test without production edits
or compiler flags. Original build retains1447 extents and all126 fixtures pass.
No V2 gain: genuine command-table reachability is still absent.

### Backend light/stencil/shadow/clip payloads - 2026-10-24

PINNED primary31f60/371B captures light payload BEFORE EndSurface. Ambient,
color, specular, definition and position publish in that order; constants use
position3+i, ambient7+i, color5+i and specular9+i, preserving raw bits. PC2fa50/156B captures stencil payload before flush, reloads its value on
each R_DX_CALL retry and publishes cache from payload only after the call.

Primary2f990/185B instead takes the live shadow packet AFTER EndSurface. Copy
matrix to backEnd.shadowLookupMatrix, invalidate stack ZERO shadow.valid[0..3]
regardless of active level. Shadow-cookie target4 signed width feeds44=(w,w,
1/w,1/w),45=(0,0,0,fade); no zero-width or negative-width guard exists.

Primary2fd60/271B never flushes tess. Plane count is live across SetRenderState
and SetClipPlane callbacks/retries; enable mask uses x86 low-five-bit shift.
Cache publication reloads the packet count after SetRenderState. Matrix/plane
records live in rb_commands.h; four original functions are static in backend TU.
No new state allocation, source assembly, roots or TU/order change.

Focused test oracle initially expected retry-mutated clip count2 even when the
final callback changed it to1; correcting the expected publication order leaves
production source unchanged. Native424 routes pass. An initial full suite was
started before fresh cmp/bind reports: dependency-origin freshness guard rejected
it correctly. Repeat the entire suite only AFTER the original build completes;
never weaken freshness or accept that initial failed run.

### Backend begin-view and 3D setup - 2026-10-24

PINNED primary321f0/274B:48-byte packet, sceneDef4/16B, viewParms14h,
lodParms18h/20B and viewCount2ch. Packet captured BEFORE flush; copy view count,
scene, view pointer, LOD, viewport and viewProjection. Publish tile0/1 and live
vidConfig dimensions, update viewport constants only for behavior0, then actual
32120 frustum helper and2e380 Set3D. No Mac nextPow2/pixel-dimension scaling.

PINNED2e380/230B: flush pending work, clear projection2D, identity world matrix
at the current codeMatrixStack level, call existing ChangedWorldMatrix(1.0f),
then existing SetMatricesForView using live viewParms. Reload viewParms AFTER
that callback for origin/axis constants11..14 with w=1/0/0/0. Do not cache the
view pointer before matrix callbacks or restore a different stack's identity.
The prior code and assembly source restore exactly by removing the new view
section; no new assembly, roots, globals, flags or TU entries are introduced.
Native checks cover240 begin-view and240 direct3D setups; COM/matrix side effects
are mocked, so this is not complete GPU or game execution proof.

### Typed scene/LOD and image-residency chain - 2026-10-24

PINNED scene/LOD packet extents and offsets at321f0; shader399d0 reads scene's
float time at+4. Field names/types agree with active common/Mac GfxSceneDef and
GfxLodParms (SUPPORTED); consumed offsets are compile-pinned. r_scene_records.h
now shares16/20-byte SDK records; backend and command use them directly. Replace
the shader's raw scene+4 load with sceneDef.floatTime. Reverse only the two
struct-copy spellings to reconstruct all prior backend source after removing
the new image command; existing assembly is unchanged. Common/SDK ABI fixture
now checks both records and rejects a double-width floatTime.

Primary35850/56B comparison prioritizes SECOND image semantic==0, returning-1
including when BOTH semantics are zero. Do not normalize it into a conventional
reflexive comparator. Then first-zero returns+1; otherwise signed platform0
memory descending, semantic ascending. Pointer-array entries are real GfxImage*.

Primary35890/171B reuses registry iteration (excluding13 program images) and
original CRT qsort. Stop at semantic0; draw only mapType3 through LIVE
rgp.feedbackReplaceMaterial with(0,0,8,8,0,0,1,1,ffffffff), EndSurface per image,
then clear backEnd.currentFeedbackImage. Do not add an initial flush, restore a
prior feedback pointer or clear it on an interrupted draw. Primary31ef0/20B
calls traversal then advances the LIVE command cursor.

ImageList actual shared size is0x2004 (count4 +2048 pointers8192);
retail35890 stack probe0x2008 includes an extra local/alignment slot. Never
inflate the struct to the stack allocation. Registry sole storage is unchanged.
New rb_imagetouch.cpp TU follows backend in CANDIDATE order, supported by Mac
ownership; this placement is not proof of original object/link order.
Native196608 comparison cases,144 registry/command traversals and60 interrupted
draws pass, reusing actual registry iterator source. These mock drawing; no GPU
texture-residency result is claimed.

### Raw-frame command: primary evidence - 2026-10-24

PINNED command17=2f260/53B forwards x4/y8/wc/h10/cols14/rows18/data1c
from a32-byte packet, then advances live execution cursor. Actual2f110/331B
helper calls IDirect3DDevice9::CreateOffscreenPlainSurface(cols,rows,
X8R8G8B8=22,DEFAULT=0,&surface,0), NOT Mac's CreateTexture/GetSurfaceLevel
substitute. Creation failure returns immediately. LockRect(&locked,0,DISCARD=
2000h) is retried via the existing logging/alwaysfails path; HRESULT ignored.
Copy rows of RGBA to BGRA (swap R/B, preserve G/A), destination stride=Pitch,
source tightly packed. UnlockRect is NOT a logged/retried call. StretchRect
uses current dx.renderTargets[0].colorSurface, no source rect, destination
(x,y,x+w,y+h), LINEAR=2. Release the one surface once. No command-start surface
flush, extra texture object, invented clamp or error-reporting callback exists.
Helper original name remains unconfirmed; use a role name when reconstructed.
Raw-copy target keeps one advancing destination pointer and adds Pitch-4*cols
after each row. With cols<=0 the inner loop is skipped but that signed skip is
still applied; do not replace it with row*Pitch if testing artificial successful
creation for invalid widths. Creation uses HRESULT>=0 as success; no separate
null-surface guard is present. Device/target are read live for final StretchRect.

Raw-frame source now lives in rb_backend.cpp: private role helper RB_DrawRawSurface
and actual RB_StretchRawCmd. Pixel reads capture G/A/B/R before stores R/G/B/A;
this preserves target ordering even when a source pixel aliases its destination.
R_DX_CALL stringization reproduces the pinned rawSurf/lockedRect/DISCARD log.
The32-byte command schema is shared in rb_commands.h. Removing only the new raw
section reconstructs all prior backend executable/assembly source exactly.
Native4320 direct/command routes pass with actual R_DX_CALL macro: positive and
failed creation, zero dimensions, pitches, canaries, lock retries, failed lock/
unlock/stretch results, changing COM device/target and live command packets.
The tests mock COM and do not prove GPU execution or arbitrary input overlap.

### Typed frontend/API follow-up - 2026-10-24

PINNED existing matched writer22220/118B is currently named R_BlendSavedScreen
in this tree, but emits command0xb/28B. The primary handler table maps0xb to
ClearScreen2ff50; its fields match mask/stencil/depth/color, not a screen blend
rectangle. Current raw-bit int/pointer prototype is NOT proof of a genuine API
name/type. Before wiring API59 slot55, confirm client call sites and recover the
actual clear-command signature; do not propagate the legacy label into a typed
public table. Likewise21890/108B DrawSurfs writer's three opaque int payloads
need pointer/count/tech typing from primary consumers before genuine render-scene
source calls it. Existing byte matches stay protected while types are corrected.

### Genuine PC frontend types and names - 2026-10-24

PINNED client anchor SHA8caf434c9509020b9c94720d0407a31d61411312996dab9964f46865f070900e.
40f147 copies108 words to re=60f080. Client41332a/413351 calls clear at60f15c
(slot55);402238 calls viewport60f160(slot56);402261 calls blend60f158(slot54).
Those pair with renderer22220/118B,21bf0/98B and222f0/93B respectively. Client
source prototypes agree (SUPPORTED): clear(int,const float*,float,int), viewport
four ints, blend(int). Caller table positions are primary proof, not Mac labels.

R_ClearScreen(int4) was actually the viewport writer; rename R_AddCmdSetViewport.
R_SaveScreen(int) was actually blend; rename R_AddCmdBlendSavedScreen. Existing
R_BlendSavedScreen(byte,int*,int,byte) was the matched clear writer, while the
same TU also contained an UNMATCHED typed R_AddCmdClearScreen draft with an
extra allocation-null guard. Consolidate into one typed clear writer, preserving
the primary's unguarded allocation and raw float payload bits; remove the duplicate
root. Do not introduce a casted API callback or keep two implementations.

21890's actual20-byte DrawSurfs packet is order4/pointer8/countc/tech10. Use the
existing common GfxCmdDrawSurfs and enum/pointer types; PC has a fourth order
argument beyond the Mac reference's three-argument declaration. Allocator failure
still returns early. Blend12-byte packet writes only fadeMsec4; extra word8 stays
untouched. Viewport20-byte packet and clear28-byte packet remain unguarded.

The old no-argument R_RenderScene draft merely appended a null-target Goto, had
NO referee hits (candidate81B), and had no source caller, only a temporary root.
It is removed from the active source/root, recoverable in git. It must not stand
in for actual API36 RenderScene257a0, which remains missing. No verified extent
or completion credit is discarded by retiring that draft.

Native typed-writer fixture passes840 clear/81 viewport/10 blend/120 draw-surface
cases with actual common records; masks/stencil truncate, float bits survive,
allocator mutation changes live colors, padding/unused words stay untouched and
only the original checked allocations accept null. Primary client copy/calls
calibrate the API slots; this is not end-to-end client/renderer execution.

The first typed-clear probe used one16-byte memcpy for color and a4-byte depth
copy. Native cases passed, but original compiler produced120B vs protected118B
and changed source/base registers and copy scheduling; regression rejected ONLY
22220. New viewport, blend and draw-surface types survived. This was NOT accepted.
Failed source SHA79657186e7934765489508787214f900fa925bdffc323d3a263a59be420d4136.
Next bounded structural probe uses four explicit4-byte color copies, preserving
the primary word-copy shape and raw float bits. Do not relax the118-byte gate or
claim the prototype change matched before both unchanged referees pass.

The second typed-clear probe (four4-byte color copies) passes BOTH referees at
the original22220/118B. Correctly typed viewport21bf0/98B, blend222f0/93B and
DrawSurfs21890/108B also pass. The full1448 accepted address/extent set is
identical to the frozen image-residency baseline. No old match was waived.
Temporary exports drop159->157 by consolidating the unmatched typed clear and
removing the unmatched null-jump RenderScene draft. This is not GetRefAPI closure.

### Screen copy/save/blur/blend group - 2026-10-24

PINNED2eaa0/186B: Image_GetSurface followed by retried/logged StretchRect from
LIVE dxState.renderTargetSurface, LINEAR, no rectangles; release of the captured
surface is also retried/logged. Reuse the existing Image_GetSurface; no second
buffer, texture allocation, device cache or COM ownership rule is introduced.
Save command10=30c90/58B flushes pending work, copies target7 image, THEN publishes
live backEnd.sceneDef.time to rgp.savedScreenTime10e0 and advances the live cursor.

Blur is command28=309a0/113B, NOT table7. Its30920/122B pass captures signed
width/height and target5 image BEFORE copy; after callbacks, assigns that captured
image as feedback and reads LIVE shadowCookieBlurMaterial1054. Draw(1,1,w-2,h-2)
with white, EndSurface. Pair UVs are3/256..255/256 then1/256..253/256. Outer
loop reloads sc_blur pointer/integer AFTER BOTH passes; do not snapshot Mac's
blurCount or stop after only one pass when a callback changes it to zero.

Blend command29=30cd0/257B captures original packet before EndSurface and Set2D.
32-bit wrapped sceneTime-savedTime must be nonnegative and strictly below the
original packet's fadeMsec. Pow base is(double)0.01f, exact bits3f847ae140000000,
not double literal0.01. Clamp only >float0.99, multiply255 and store float BEFORE
existing I_fround. Primary bias3e10000000000000 is2^-30, agreeing with the existing
helper, not a new half-bias. Pack low24 white/high8 alpha, use target7 image and
shellShockMaterial10d0; signed target dimensions, UV0..1. No Mac power-of-two
ratios, low-byte alpha, post-draw flush or feedback clear. Existing inline ASM
reuse stays uncredited and requires attribution audit on any future V2 match.

New code is in original backend TU with shared12-byte fade packet. Removing
only the screen-command section restores every prior backend source byte; no new
assembly definitions. Native fixture uses ACTUAL Image_GetSurface and R_DX_CALL,
COM mocks and a native rounding model. It checks48 copies/48 saves/240 blur/
1536 blend routes; not GPU residency or exact MSVC x87 instruction identity.
Fixture setup initially sliced Image_GetSurface to an EARLIER R_SetPicmip
prototype; start-relative end lookup and body assertion fix the empty slice.
A fixed image1 expectation was wrong after a callback changed target7; the oracle
now checks the live target7 resource, matching primary. Production code unchanged.

### Next geometry group: stencil-plane evidence - 2026-10-24

PINNED command7=2faf0..2fd5a is StencilPlanes, not shadow blur. Header4, nearDist4,
planeCount8, float distances atc. Use existing stencilPlaneMaterial1034, technique3,
lightmap31, standard strict4/6 overflow and existing RB_TessOverflow. Read plane
geometry AFTER overflow callbacks; each RB_SetVertex4D call uses live vertexCount.
Vertices(-d,-d,d-near,d),(-d,d,d-near,d),(d,d,d-near,d),(d,-d,d-near,d), UV0,0,
white. Indices0,1,2,2,3,0 relative live base; counts publish AFTER writes. Count is
reloaded after each plane. EndSurface even for no planes, then live cursor advance.
No Set2D or Set3D call occurs. New source is still required; this is input evidence.

### Stencil planes and packed triangles - 2026-10-24

PINNED command7=2faf0/619B, command32=31e90/93B and its actual31d20/361B helper.
Do not use the earlier unverified assumption that31cc0 is triangles: PC31cc0
is line dispatch (count4/width6, vertices8; 2D31470(count,verts), 3D31780 with
count,width,verts,1). PC31420 is point dispatch (2D30de0,3D31070), command30.
The Mac command table leaves several of these primary slots empty.

Stencil packet is header4/nearDist4/planeCount8/float distancesc. Capture packet
and rgp.stencilPlaneMaterial before the initial material/technique flush. No Set2D/
Set3D. Reuse strict4/6 capacity and actual RB_TessOverflow; geometry is read AFTER
that callback. Four RB_SetVertex4D calls reload live vertexCount each time while
keeping distance/depth fixed within the quad. White/UV0,0, winding0,1,2,2,3,0.
Counts publish only afterward, vertex before index. Reload planeCount per loop;
EndSurface even for zero planes and advance the live cursor after the final flush.

Triangle prefix16 bytes: material4,tech8,signed short indexCountc/vertexCounte.
Payload arrays: xyzw16*n, normal12*n, color4*n, UV8*n, then u16 indices. Wrapper
computes these from the original count before calling31d20. The helper captures
scalar counts/material/tech by value across callbacks; only the array contents
remain live. Flush pending, switch to3D IF projection2D is true (Mac draft's
condition was reversed), then original material/tech handling and capacity.
Copy base-shifted indices BEFORE vertex calls; each RB_SetLitVertex4D uses live
vertexCount+i and the original packet color pointer. Add signed counts AFTER all
writes, index then vertex, and EndSurface unconditionally before live advancement.

New source reuses the actual overflow helper and existing verified vertex writers.
SDK header now pins stencil/triangle and future point/line packet records; the
latter two are structure evidence, not restored handler credit. No new state,
flags, roots, TU/order or assembly. Native2160 stencil and8640 direct/packed
triangle cases pass, including changing packet payloads/counts, pointer/counter
changes during vertex calls, original packed offsets, late publication, index
wrap/guards and nested overflow declaration restore. GPU submission and full
vertex encoding are covered by separate existing helpers, not claimed here as
new hardware evidence. All1448 old address/extents survive the original build.

### Point command closure - 2026-10-24

PINNED primary command30=10031420..10031465 dispatches projection2D true to
10030de0/655B and false to10031070/931B. Both consume the original signed-short
packet (count4,size6,16-byte vertices8), then the wrapper advances the LIVE cursor.
The two helpers capture whiteMaterial/pointMaterial before a mismatch flush and
BeginSurface(technique3,lightmap31). Size is captured AFTER surface setup. Count
is reloaded each iteration; vertex counts remain live per setter. Original
RB_SetVertex4D receives the packet color address, not a packed-color copy.

2D computes half-size once, overflows BEFORE reading current point geometry,
writes indices1,0,2,2,0,3 and publishes indexCount+6 BEFORE the four setters.
Each setter rereads current XYZ; vertexCount+4 publishes afterward. No final
EndSurface, even for empty/negative counts. Do not copy Mac's extra final flush.

3D writes identity projection at the current matrix-stack level, calls existing
RB_ProjectionMatrixChanged and RB_SetViewMatrix(identity), then captures the
current viewProjection pointer and signed size/render-target scales. Transform
four components with z*m2+y*m1+x*m0+m3; store clip coordinates/offsets and
clipZ-=clipW*0.001f BEFORE overflow. The current quad retains this math across
callbacks, while subsequent points use the captured matrix's live contents.
Winding3,0,2,2,0,1; index count early, vertex count late. Always EndSurface and
restore the FRESH backEnd.viewParms, including empty/negative counts. No world
matrix reset, W guards, clipping or new assembly. Existing r_init owns rgp,
rb_state owns matrices/state and r_sky owns tess; no new allocation or TU.

Actual-source native fixture covers7776 routes:2D/3D, negative/zero/positive
count/size, signed target widths, exact/overflow limits, material/technique
mismatch, pending optimized indices, setup/overflow/setter/final-flush callbacks,
size/geometry/count/matrix/view/cursor mutations, original overflow declaration
restore, early indices and late vertices. Surface/matrix/vertex calls are mocked;
this is structural behavior evidence, not x87 instruction, GPU or byte acceptance.
Test corrections retained conceptually: capacity is cumulative across points,
and an overflow on any point freezes that point's expected clip math; the first
fixture incorrectly assumed overflow could only occur before the first point.

PINNED next line chain:2D10031470/760B takes(count,verts), NOT a width argument;
3D10031780/1332B takes(count,width,verts,bool depthTest). Command31=10031cc0/91B
sign-extends count4/width6, passes vertices8 and depthTest1 for3D, then advances
LIVE cursor. Direct calls into3D also exist at34034,340da,3449f,3456e,345bd;
retain the real depthTest parameter for later debug closures.

Both helpers normalize a stored float squared length via original sqrt and
TEST AH,44/JNP after comparison to zero. Equal has masked40 (odd parity), skips;
ordered unequal has00 (even parity), normalizes; unordered has44 (even parity),
normalizes. Thus the source predicate is length!=0 (including NaN), not length>0
or an ordered/non-NaN guard. Existing Vec2Normalize has this predicate and sqrt.
2D then scales by0.5. Geometry offsets are calculated BEFORE overflow but actual
XYZ/color are read afterward and per setter.3D retains transformed endpoint
coordinates across overflow, scales normalized perpendicular by width/target
size and endpoint W, and has NO point-style Z bias.

PINNED2D vertex writer1002e550..1002e634/229B is XYZ/UV/color-pointer, distinct
from existing packed-color2D and homogeneous4D writers. DX7 stride36/raw XYZ;
DX9 stride64/XYZW1. Normal+Z,binormal+Y,tangent+X. Three independent call groups
at3169c..3173f,32989..32a3c and33398..33488. Do not route through a differently
shaped helper just because the output is usually equal.

3D line startup captures lineMaterial before mismatch flush/Begin; after Begin
reloads rgp.lineMaterial for depth edits. If depthTest0, clear bitsE at+30 and
store, then OR2 and store. On exit EndSurface then restore LIVE view, reload
LIVE lineMaterial, clear bitsE/store then OR4/store. Do not restore saved bits or
saved material. Preserve the two target writes explicitly; no claim that volatile
was present in historical source. All this is pinned research, not source credit.

### Line source closure - 2026-10-24

Restored the preceding pinned2D/3D helpers and command31, plus the actual XYZ
vertex writer1002e550/229B. All are in existing rb_backend.cpp;3D remains public
for the real debug callers, with no artificial root/export. Existing Vec2Normalize
supplies the target's sqrt/zero predicate; no new authored FP-status assembly.
Shared GfxPointVertex remains16 bytes. A named material-state VIEW pins stateBits
at2c/30 over the sole existing material, not a duplicate Material allocation.
Volatile on the two local write sites preserves the two PC stores; historical
volatile source provenance is not claimed. Direct3D depthTest consumes a byte,
as target317ce and31c87 show; the inactive reference header's int is not authority.

Initial VC7.1 build rejected offsetof(View,stateBits[1]) as nonconstant (C2057/
C2466). Replaced only the assertion with offsetof(View,stateBits)+sizeof(uint),
which pins the same30h field and changes no executable source. No flag trial.

Native17280 actual-source line routes cover direct/command dispatch, signed
count/width, zero/negative counts and widths, material/tech mismatch, exact and
exceeded capacity, original normalize/overflow source, NaN/infinite/degenerate
endpoints, setup/overflow/setter/restore mutations, fixed scalar arguments, live
color/XYZ/cursor, retained clip math/offsets, fresh line-material depth restoration
and early index/late vertex publication. Existing vertex writer fixture expands
to2688 full-buffer DX7/DX9 cases including the XYZ writer; no GPU/x87 byte proof.

Next connected target PINNED: command25 early-post10030c10/126B already calls
our actual CopyBackBufferToSurface1002eaa0. Flush pending ordinary/optimized
indices first, then set backEnd.resolvedPostSunTarget=14. Copy target1 image
(dx target image101d4834) if r_distortion enabled OR (renderer!=2 AND
hasSeparateAlphaBlend AND r_glow enabled AND !r_fullbright). Only after copy
returns set resolvedPostSunTarget=1; always advance LIVE cursor afterward.
The OR short circuit bypasses every glow/capability test when distortion is on.
Primary registration pins r_distortion101ce650 (literal10192818,call1000b751,
store1000b763), r_glow101ce71c (literal10192810,call1000b768,store1000b787),
r_fullbright101ce6d0 (literal10192ed4,call1000abb2,store1000abc9). Existing typed
hasSeparateAlphaBlend offset2d7d is101d496d; loader already asserts that offset.
No new helper body or state allocation needed for this next handler.
Remaining table entries after point/line source:19=2eff0 sprite,21=32c10 text,
22=32c60 text-space,23=2f900 surfaces,24=2f970 sun,25=30c10 early-post,
26=30ba0 late-post,27=30b60 sun-post. Table10190518 is primary, not Mac holes.

### Early post-effects source - 2026-10-24

Command25 now uses the primary126-byte behavior pinned above. Existing enum
NONE14/RESOLVED_POST_SUN1 and existing RG/dvars/device state are reused. Current
source adds only a private handler and r_distortion declaration, not a new table,
allocation, root or flag. Native3076 routes extend the existing screen fixture,
which still executes real Image_GetSurface and R_DX_CALL retry/logging code.
All16 flag combinations and four renderer values exercise ordinary/optimized
flushes, three retry counts and callback mutations. Tests check NONE throughout
the surface calls, final target1 after copy even if Release mutates the field,
live target after initial flush and live cursor after COM. Null skipped dvar
pointers prove distortion/capability short circuit rather than eager evaluation.
Prior48 copies/48 saves/240 blurs/1536 blends remain in the same fixture.

Next sun closure primary: draw command24=2f970/27B calls3bff0(viewIndex); sun-post
command27=30b60/60B flushes then calls3c050(viewIndex), both live cursor afterward.
3bff0/87B gates on r_sun101ce684 and world.sun.hasValidData at+160; sets3D only
if projection2D, then3b550(state) and3bf00(state). State=existing10764590+48*index.
3c050/96B reads scene time1072ddb8 and state.lastTime+12 BEFORE gating; delta10
if lastTime0 or lastTime>now, otherwise wrapped int subtraction; always stores
now first. Then same sun/world gate and calls3bce0(state,delta),3bf60(state).
Do not copy Mac's return type into PC void wrappers or omit disabled timestamp
updates. Helpers3b550/3bf00/3bce0/3bf60 and their actual geometry/query/filter
callees still need source; wrappers alone do not close these command chains.

Late-post helper10030a40/111B is AL-only RB_NeedsSceneCopy(float), ALREADY
accepted by both current referees. Preserve existing source: primary TEST AH,41
accepts only ordered >0 for either blur value; NaN does not independently request
a copy. GLM's relational reconstruction obscures this. Existing >0 predicates
are correct; no rewrite/FP-status assembly is needed. Late command26's other
helpers30ab0/308c0 and their glow/blur/debug chains still need source.

### API-first sequencing audit - 2026-10-24

Owner challenged the time spent on small backend waves. Stop using individual
command coverage as the execution priority for stages1-3. Real API/startup/world/
scene ownership and dependency closure are the priority; keep already verified
commands and helpers, and batch further implementation before the next full pass.
No text source/header changes were made during the research preceding this audit.

Fresh bind identifies SIX API callbacks with matching bodies but open callee
bindings: slot0 R_Shutdown -> RB_SaveLightVisHistory;1 R_BeginRegistration ->
R_Init;47 R_BeginFrame -> R_UpdateFrameDvars;61 R_RegisterFont -> R_LoadFont;
64 R_BeginCubemapShot -> R_ClearForCubemapShot;66 R_SaveCubemapShot ->
R_WriteCubemapShot. api_callbacks.tsv now records these actual candidate symbols,
source TUs and exact referee reasons. These are NOT six missing callback bodies
and are NOT binding-accepted credit. The other38 unverified callback slots still
need source/ABI classification; never call all44 missing implementations.

Verified source gaps directly relevant to GetRefAPI: current compiled source has
no R_LoadWorld10001690 or actual R_RenderScene100257a0. Material_Register10017100
already exists in r_material.cpp, but API wrapper R_RegisterMaterial10017290 does
not. Raw-image API100172b0 also needs its actual171f0 helper, which calls image
loader1000fc30; this is NOT existing IWI Image_LoadFromFile1000fa40. Raw loader
fc30 calls14940, image setup ee30 and format-dependent ec00/ea20 before freeing
both temporary allocations. Do not hook it to the IWI loader by a similar name.
These primary traces explain connected missing-source work; do not fabricate a
complete GetRefAPI table to bypass it. Preserve ABI inputs (both API material
wrappers have three args; baseImageFlags is unused on PC). No function flag/
spelling sweeps are authorized by this audit.

### Codex 2026-10-24 command-file move

The original build and both referees retain all1448 protected extents with
R_RegisterCmds/R_UnregisterCmds in r_cmds.cpp. The first fixture replay
stopped in test_begin_registration.py: its slice ended at the old moved
10005360 marker. Repointed the boundary to R_UnregisterCmds's declaration
in r_init; test registration/shutdown sources read r_cmds directly through
the fragment map. No compiler-input or referee change was needed. The old
fixture is preserved under scratch/codex_1024_structure/before_cmds/tests.

The second replay reached test_renderer_systems.py and found one more old
end marker (R_ScreenShot_f's moved declaration). Repointed it to the new
R_RegisterCmds declaration and checked all moved callback names in tests.
Both failures were fixture slicing, not source or extent regressions.

### PINNED static-model chain boundaries, 2026-10-24

Primary RETs: entity loader10003880..10003d3d is1214 bytes, not the GLM
inventory's1206; it omits the last POP, stack adjustment and RET. Lighting
cache writer1002a570..1002a6c4 is341 bytes, not335. Float lookup10002e80/72,
vec3 lookup10002ed0/115, hex lookup10002f50/192, validation10003030/328,
misc-model loader100031b0/626, grid sample1002a6d0/81, ground sample
1002a730/79, cache prepare1002a780/223 and cache finish1002a860/214. These
are primary boundaries, not new V2 credit. Caller100032b2 reads RI+198
(101d4b60), which is XModelGetFlags; GLM incorrectly labels it GetName.
At10003296 the caller loads modelscale_vec[2]; scalar modelscale fills all
three entries only when modelscale_vec is absent. Evidence: scratch/
codex_1024_structure/static_model_primary.asm plus the retail tail at3d2d.

### Static-model caller group, bounded trials1-4 (Codex 2026-10-24)

All four original builds retain all1448 protected extents. Vec3 lookup
10002ed0/115 and hex lookup10002f50/192 pass BOTH byte and binding referees:
307 provisional new C++ bytes. Native spawn, entity and lighting fixtures
pass on trial3; final full-suite replay is pending the settled batch.

- R_RegisterModel expanded into validation, growing it to488 vs328. A
  noinline declaration in the caller TU did not prevent this under VC7.1
  LTCG. The primary-justified annotation on its actual r_model definition
  reduces validation to349 and preserves all protected matches. No historical
  annotation provenance is claimed. Moving vars to the final parameter alone
  still produces349. Trial5 changes the model-name lookup join shape.
- Float lookup double/early-return and float/early-return both produce65,
  vs retail72. An explicit guarded scan with float return produces81.
  Trial5 tests that guarded scan with double return; caller ABI and every
  accepted extent remain guarded. Do not infer /GL impossibility.
- Grid midpoint: scalar fields produce81 with Y/Z add operands reversed
  from retail; reversing source operands does not fix it. Vec3Add followed
  by Vec3Scale grows to92, rejected; restored scalar form in trial4.
- Ground lighting: inherited cached-value loop unrolls to97 vs79. Two
  Vector4Set calls with an ordinary for loop unroll to145. Explicit eight
  assignments with do/while(++index !=3) produce a rolled73-byte body;
  trial5 uses Vector4Set with that retained-loop form.
- A real local rounded-color copy belongs at10029780 (same retail bytes
  as1000f180). First local signature produces285 bytes with no byte hit,
  vs the shared helper's already accepted285. Trial5 reverses only the
  local helper's argument order and its caller. Existing I_fround is reused;
  no authored assembly definition or accounting guard has changed.

Source snapshots and referee JSONs: scratch/codex_1024_structure/static_trial*;
validation side-by-side: proof/latest/static_validation_trial3.diff. The new
source lives in the existing retail files; no TU/root/export/flag was added.

### Static-model trials5-6 and settled source

Both builds retain all1448 protected extents and the two new accepted leaves.
The full139-fixture suite passes on trial6; two accepted-leaf binding checks
now have ten target/length/owner/closure/removal negatives. No referee or
assembly accounting gate changed, and no authored assembly was added.

- Guarded float scan stays81 with either float or double return. Restored
  the simpler double-return scan65; the retail72-byte double-exit layout
  remains DEFER. No compiler/TU impossibility claim.
- Index/value join lookup reduces validation349->336; original parameter
  order plus explicit found-label reduces it to332 vs328. Misc-model
  caller becomes625 vs626; loader stays1232 vs1214. These remain drafts.
- do/while(++index !=3) retains the ground loop; Vector4Set yields78 vs79.
  Post-incrementing the output pointer also yields78. Remaining difference
  is index/pointer scheduling around the first four captured channel loads.
- Grid array loop stays81 vs81 but does not match normalized bytes. Color
  helper with reversed parameters stays285 without a byte hit. Cache
  writer stays356 vs341. All remain uncredited drafts. The new private
  color copy reuses existing I_fround and receives no C++ credit.

The bounds1002a360 helper also moved into r_staticmodel_load_obj before
1002a520, with unchanged flags/signature. Its old /Op comment was stale.
Original build/referees retain all1448 extents and307 new C++ bytes; bounds
remains406 vs441. Final fixture replay: codex_static_bounds_merge_fixtures.log.


### Codex recovery and image caller group - 2026-10-25

Claude stopped at bdacf3c (Image_Reload artificial root removed), leaving two
r_image.cpp edits: a direct lookup ternary and an unsigned lost-image index.
The old handoff was not updated. Fresh original build, both referees,1448
protected extents and all139 fixtures pass before further changes. Recovered
C/C++107742/253580 (42.488366590%),638 bodies; same-offset9.483296892%.
The frozen starting accepted set has1479 source/library address-extents.
Claude added world-loader/source and matching BSP/static-model/light helpers;
these are preserved. No commits or staging by Codex.

Trial1: native C++ bool for private Image_IsCodeImage matches1000cc80/23 and
unlocks Image_FindExisting1000d140/181. The previous unsigned-char Bool emits
MOV AL,1 and XOR AL,AL; retail uses EAX for both constants. The lookup's rest
already agrees. Both unchanged referees accept204 new C/C++ bytes, no starting
accepted extent lost. Three actual-source fixture slice markers follow the
private type change. The lookup fixture now covers all13 program images and
checks both exact binding rows/owners, not only a masked byte hit.

The same trial splits Image_BuildWaterMap1000d0f0 into the primary's separate
DX9/DX7 Create2DTexture calls. It grows68->74, the exact retail extent, but two
MOVZX word loads differ from retail MOV AX/CX. This is a source-restored draft,
not credited bytes; no type/ABI change or compiler-impossibility claim.

Trial2 reads the just-stored image width/height in CreateTexture instead of
casting the input dimensions. The113-byte creator remains matched, but the two
caller loads are unchanged. Reverted this unproductive callee edit. No flags,
TU/order, roots, globals, SDK or referee/accounting changes. Snapshots and cmp/
bind rows are in scratch/codex_1025_resume; logs proof/latest/codex_image_resume_*.
The final source keeps trial1 plus the primary citation and fixture guards.


### Completing the five placement exceptions - 2026-10-25

DPVS trial1 moves the2317-byte corner helper and117-byte brush culler into
r_dpvs.cpp, bracketing only these definitions with VC7.1 pragma optimize("p",
on/off). The compiler accepts the pragma without warnings. The corner helper
still passes both referees; all1481 starting accepted address-extents survive.
The culler's existing R_FilterEntityIntoCells_r binding is still open, so no
new credit. Final source places the section after the cell filter, before
portal helpers, and updates the affected BSP fixture boundary.

Light-grid trial1 merges the465-byte callback into r_image_load_obj with the
same local precise region. It matches both referees in its proper owner and
retains the9 old floating-point extents that a whole-TU /Op move lost. However,
the unchanged gate rejects two CRT rows: _cvtdate440 and __isindst_lk391.
This is a real layout dependency to resolve, not accepted placement yet.

PINNED: _cvtdate indexes month tables from __lpdays-4 and __days-4. Retail
FloatFormat is101a54a8, the original five code-page records start101a54c8,
__lpdays is101a55bc. The trial puts code-page records10189538 before the CRT
float-format contribution10189628/48 (FloatFormat at10189640), then __lpdays
10189660. The negative table base now resolves to FloatFormat+1c and fails
binding. Testing the original intrncvt.obj from the pinned LIBCMT before
archive extraction restores the evidenced contribution order, without filler,
byte patching or referee edits. The original linker /lib mode extracts it;
lib.exe is not installed. The first make attempt used an uppercase Linux file
prerequisite; corrected to actual libcmt.lib. No candidate release proof from
that failed build. Snapshots: scratch/codex_1025_placement/lightgrid_trial1.


The CRT single-object trial still fails: the month-table negative base is then
unresolved padding beside the code-page contribution. Primary bytes identify
9876 immediately before __lpdays as the original matherr flag. Linking all four
original objects in retail data order (intrncvt48,mbctype248,matherr4,days104)
produces an exact404-byte block at candidate10182040 vs retail101a5490 and
restores both CRT bindings. No original object contents were edited. Four
vendor objects are build artifacts, not authored source/credit. The first group
extraction used the wrong archive prefix for matherr; link /lib /list confirms
it shares the '..\build' prefix with intrncvt. Retried with an output-existence
check. placement_lightgrid_crt_group_retry_build.log passes every gate and all
1481 starting accepted extents. Original archive SHA:
6e2b3742e58245de52149137f64281b73db1487a07a31e165fff269fbf9b2ee8.

Math trial1 moves the existing anim wrapper to com_math and locally disables p
for the two inline definitions via a private source macro. Under global /Op,
ConvertQuatToMat still grows181->253, and both accepted quaternion bindings
are lost. Rejected; the shared header is restored byte-for-byte and no macro
is kept. Trial2 parses com_math headers without /Op, enables p for its source
math definitions, and disables it for the anim wrapper. Both181/105-byte shared
instances match in com_math.obj, and all1481 starting extents survive. The old
xanim_matrix TU is retired. Generated ownership map has zero disagreements.
No historical pragma spelling is claimed. Snapshots: math_trial1/five_accepted.

The next cell-filter trial enables p over its335-byte definition; no byte gain.
Reverted this change, retaining the five accepted placements. An overbroad
cleanup removed rgp's declaration from r_surfbounds although its cached-model
bounds callback still uses it; compile caught this and the declaration was
restored before retry. No failed build is a release proof. Three focused native
checks pass (3072 brush routes,404-byte CRT block and512 model corner oracles).
Added exact owner/binding guards for the accepted quaternion and brush helpers.

Next source trial follows the primary wavelet loop's shift-before-count update,
replacing the earlier count-before-shift for loop. The existing2048-route native
wavelet fixture covers the same mip allocations/uploads/free order. No type or
ABI change and no invented callback. The final full-suite replay follows the
settled source trial. Source before trial: image_load_before_wavelet.cpp.


Wavelet loop-shift trial and independent-field initialization-order trial both
remain539 bytes, without a byte hit; all old extents survive. Reusing the actual
Image_CountMipmapsForFile helper instead of spelling out the count produces553
bytes, also unaccepted, while retaining the helper's own47-byte match. All three
image experiments are reverted. No signature/ABI or assembly change. The original
539-byte draft remains, with no new byte credit or impossibility claim. Snapshot
folders wavelet_loop_trial, wavelet_init_trial, wavelet_shared_count_trial retain
cmp/bind evidence. The final forced rebuild and141-fixture pass certify only
the settled five placement fixes and original CRT data order.


The forced final rebuild also accepts six existing C/C++ header instances:
I_fsel10023630/27, I_fmax10023650/31, VectorLength10005bb0/33,
I_fclamp10058220/59, Vec2Length1003edf0/22 and Vec4LengthSq100582e0/42.
Total214 new authored C/C++ bytes, independent of the source moves. Nine original
CRT bodies add1519 library bytes separately. All1481 starting extents survive;
C/C++108160/253580=42.653206089%,646 bodies. The full141-fixture suite passes.
An EOF-only whitespace cleanup then receives a fresh build/referee pass and
focused brush/BSP/model/CRT/layout/source-attribution rechecks; no logic changes
or additional source trials are included. No tests or referee policy relaxed.


Next API source lead, pinned directly during this wave: slot4 callback
10017290 is29 bytes; slot5 callback100172b0 is30 bytes. Both dereference name
at stack arg1, return the current pointer at101d1b2c for an empty string, and
ignore stack arg2. Slot4 forwards arg3 to Material_Register10017100; slot5
forwards name/arg3 to the missing raw-material helper100171f0. Do not implement
these as unconditional tail forwards or confuse the raw loader with IWI.
No API callback source was added in this placement wave.

### Next connected API group: scene entity submission (primary notes)

PINNED API20 at10023db0/209 dispatches signed reType<2 to10023cc0/128.
Higher types first check StatMon at101ce624 and entityCount>7364, warning with
(type5,duration3000,"gfx/2d/warning@models.jpg"); invalid signed type<0 or>9
uses ERR_DROP. Full backend buffer (>8183) warns once per frame using a separate
warnCount1076a878 and returnsNULL. Otherwise it calls existing allocator23af0,
then23780(index,refEnt,model) and returns scene.def.entities[index].

23780 copies116 bytes, changes exactly-zero scale to1 (NaNs unchanged), clears
52-byte scene record, then either emits the real SF_ENTITY surface101a5a2c for
reType>3 or stores the GfxModel union for types2/3. Model helper23cc0 performs
same copy/scale/clear, stores model+cent pointers and calls DPVS8330 on type1.
Current shared headers already describe these116/52-byte records; existing
R_AllocSceneEntity is the allocator, not a substitute copied allocation policy.

The remaining blocker for implementing this as a linked connected group is
real R_DrawModel8330 and its bounds/skin/surface dependency graph. Its byte flag
101ce5ef belongs to DPVS state, which current active source only partly owns;
do not invent a new independent draw flag or omit the call. It invokes1ffc0,
then1f6f0(sceneEnt,ent,-1) for type1 or1fa70(sceneEnt,ent), sets cullState5 and
calls24680(index). Primary assembly is in scratch/codex_1026_api/
scene_entity_primary.asm. Restore real owners/helpers before wiring API20.
Mac's large combined AddRefEntity source and warning texts differ from this PC
split; no wholesale reference import. Full API/RenderScene/frame closure stays
open. This research added no source, filler, roots or byte credit.

### Raw-image batch final acceptance - 2026-10-26

Final original build after codec-order correction retains every previous1987
accepted row's target/extent and passes the1448 historical gate. Current2461
rows/2375 unique extents are frozen as api_raw_warm_bind.json and added to the
ratchet, so future builds must retain them all. Negative removal/size controls
fail. Raw/JPEG/procedural/encoder tests pass; all148 full fixtures pass. Two
fixture slices were narrowed around the new raw registration block, and CRT
FloatFormat lookup now respects its qualified private name/actual intrncvt
owner; their original behavioral/404-byte block checks remain intact.

Fresh complete coverage replay and independent byte/relocation/interval audit
agree on1,268,945/1,851,392=68.540049865% address-normalized file spans. Audit
rechecks2424 code regions and9388 data regions with symmetric relocation and
branch masks, all32 assembly exclusions and HIGHLOW record credit. Authored C++
remains108160/253580=42.653206089%; same-offset8.812450308%. This is not100%,
V4 or V5. Exact source bodies still pending: R_LoadJpg724 vs785 bytes and the
API wrappers' final address-taken context. No speculative spelling/flag sweep.
Receipt proof/api_raw_checkpoint.json seals artifacts, tools, fixtures and logs.
The full-retail objective remains active; next connected API research is above.

The corrected private-symbol reader also exposes23 retail extents with86 extra
candidate procedure rows (proof/api_raw_duplicate_extents.json). The coverage
union counts each retail byte once; these are not86 extra recovered functions.
Many are TU_STATIC static-inline math copies. Inspect actual candidate addresses
and real caller targets before consolidating shared helpers. Preserve all2375
retail extents, not every redundant candidate instance. Test bounded source/
linkage groups and log failures; final single-instance ownership is required for
whole-file identity, regardless of current binding acceptance.

## Shared math helper ownership trials - 2026-10-26

The completed raw-image packet exposed13 physical VectorCopy copies. Changing
only its linkage from TU_STATIC (static inline) to C++ inline leaves one copy
and retains all2375 protected retail extents. A second group does the same for
Vector2Copy, VectorCopy4, Vector4Set and integer I_min/I_max/I_sel: all seven
now have one physical definition (46 original instances ->7), and all2375
extents still pass. Both runs correctly stop at source_coverage's whole-header
hash because com_math.h also contains reviewed assembly. No checker bypass or
hash acceptance has occurred; exact diffs contain no body/assembly changes.
Evidence: scratch/codex_1026_helpers/{vectorcopy_trial,copy_integer_trial}.
The broader same-macro shared-math linkage trial is running next; if its strict
callee/byte gates fail, retain the verified seven-helper group and record why.

Next API research confirms current R_UpdateXModelBounds already represents
1ffc0. Missing skinning builders1f120/1f2a0 and main1fa70/1f6f0 connect through
frontend dispatch20be0 and model-cache upload2b690; don't duplicate the existing
bounds/rigid/SSE kernels or replace the real dispatcher with direct calls for
only two kinds. Call inventory: scratch/codex_1026_helpers/
model_skin_call_inventory.json. Reference DObj atomic claim arguments are
reversed; primary1fa70 uses InterlockedCompareExchange(state,3,2).

### Shared helper final result

The broad macro trial loses exactly Vec2Length1003edf0/22,
VectorLength10005bb0/33 and UnGetLeanFraction100615e0/19. Candidate lengths
become56/73/30 and all call CRT sqrt. r_shadowcookie's whole-TU /Op parsed
shared inline definitions in precise mode. Parsing gfx.h before enabling local
precise math restores the intrinsic header instances and every2375 extent;
no source body/assembly spelling or ABI was changed to bypass a mismatch.

All remaining matched alias groups also consolidate under the2375 gate.
Vec3Add/Scale, WindingDot3 and HullDot2 use the actual shared math definitions;
RotateVec2, TransformBounds/extra GetRotatedBounds and the three axis-transform
variants collapse to the supported original owners. Source prototypes/callers
and affected native slices are updated. Final clean build/gates, all148 fixtures
and independent coverage audit pass. Macro/prototype-only header review pins
unchanged assembly bodies at the new hash; source-meter mutation negatives stay.
Record: proof/shared_helpers_checkpoint.json.110 physical copies/2695 extent
bytes removed; C++ no gain; all2375 unique extents retained. File spans68.539509731%
(-10 data bytes); exact offsets8.828870385% (+304 bytes). This is not V4/V5.

Next primary/type discovery: original Mac dpvsGlob is108 bytes, debug at100,
not the port's224-byte padded representation. Raw typed records and13 PC
initializer-field instructions are in scratch/codex_1026_helpers/dpvs_*. The
existing queue/free-list/view/fog/near/far/occluder/projection globals already
cover100 bytes of the real record. Fold them into one owner and supply the
five real flags, not a duplicate108-byte allocation. Actual natural alignment
accounts for the remaining three bytes; no arbitrary tail. The4-byte cullDist
configuration remains separate. This research has not changed DPVS owner source.

## Sprite/oriented-quad dispatch dependencies - 2026-11-01

Owner authorized obsolete build-output cleanup and step3. Cleanup receipt is
proof/nov01_old_build_cleanup.json:32966 generated files/2481555665 bytes removed
only from inactive target/build dirs and archive/old_renderer_builds_20261020.
Objects/debug/link artifacts and generated gfx.dll/gfx.lib only; no sources,
maps/logs/proofs/symlinks or active output removed. Active DLL hash preserved.

PINNED sprite family source now appended in existing rb_tess.cpp: quad stamps
3f120(DX9)/3f410(DX7), atlas3f620, builder3f6c0, screen-to-world3f930,
world-to-screen3f9b0, minimum-size wrapper3fae0 and sprite3fb50. Oriented quad
3fba0 reuses the same stamps/atlas and existing accepted MakeNormalVectors597d0.
Old source restores exactly by removing the appended section and separator;
particle fixture only narrows its source slice. No old assertions removed.

Primary stamps: strict4/6 capacity then original overflow before geometry reads;
indices0,1,3,3,1,2. Vertex base truncates to ushort. Corners are sum+origin,
origin-difference,origin-sum,difference+origin where sum=left+up,difference=left-up.
Normal is negative LIVE view.axis0. DX9 W1/binormal=up/tangent=-left; DX7 has no
W/tangent/binormal. UVs(s0,t0),(s1,t0),(s1,t1),(s0,t1). Counts publish vertex+4
then index+6 after writes. No invented normal normalization or vertex helper.

Atlas uses material bytes e(rows)/f(columns), frame signed division by columns,
no new zero-dimension guard. Product1 returns full UVs. Color is BGRA, alpha
HIGH, unlike the modified Mac draft. Sprite lifts originZ by radiusY for flag1000.
Rotation uses stored single-precision radians(rotation*0.017453292f), cosine and
sine through C++ calls; no authored fsincos assembly. World sprite minimum-size
path enters only for ordered-positive minScreenRadius: NaN SKIPS it. Projection
helpers reject ordered W<=0 but ACCEPT unordered W (TEST AH,41/JP). Screen flag
2000 yields one world radius for both axes. Oriented quad ignores sprite flags
and minimum-screen-radius, uses entity.axis0 with real MakeNormalVectors, then
same material atlas/BGRA and renderer selection. Existing rgp/tess/state owners
unchanged; no new TU, export, root, compiler setting or partial dispatch table.

Focused native evidence:72 complete quad buffers +10800 sprite routes +54
oriented quads, both formats, all vertex/index guards, positive/negative atlas
frames, rotations, lift/screen/minimum sizing, zero/negative/NaN W and mutation
on overflow. MakeNormalVectors is mocked only for oriented-quad call routing;
its production148-byte body is an existing independent accepted dependency.
No GPU or byte-match claim from native tests. New source remains a dependency
batch toward genuine dispatch; the full tess/command/API tables are still open.

Original MSVC link caught MakeNormalVectors's declaration shape: raw pointers
produced ?MakeNormalVectors@@YAXPBMPAM1@Z, but the existing accepted definition
uses const vec3_t/vec3_t parameters and symbol ?MakeNormalVectors@@YAXQBMQAM1@Z.
Corrected the declaration in rb_tess to the exact existing definition. No ABI
adapter, alternate body, symbol alias, old-source change or compiler flag trial.
This is an observed cross-TU declaration requirement in13.10.3077; GCC's native
compatibility did not catch it. Keep actual array declarators on this boundary.

## Line, rail, cylinder and complete surface dispatch - 2026-11-01

PINNED RB_AddLine10040580/DX710040920, rail10040c00 and line10041030:
normalize cross(start-view,end-view) for tangent, normalize end-start for
binormal, normal=cross(tangent,binormal). Compute frame before overflow, read
positions after overflow. Both formats use the full integer vertex base;
DX9 writes W1/T/B/N and DX7 only N. UVs(s0,t0),(s1,t0),(s0,t1),(s1,t1),
indices0,1,2,2,1,3; publish counts late. Rail uses r_railCoreWidth and
length/256, line uses radius0 and the genuine material atlas. BGRA high alpha.
Native3888 routes check geometry/guards/NaNs/negative widths/overflow mutation.

PINNED cylinder1003fdb0/DX7100401a0: choose8..32 segments from midpoint
LOD before overflow using the existing I_fround; then normalize origin-endpos
and call existing MakeNormalVectors after overflow. Radius1 belongs to start,
radius0 to end. Existing FastSinCos supplies ring recurrence, no new assembly.
Only position/W,color,UV are written; normal/T/B remain untouched. Seam copies
position fields only. Two triangles per segment, late vertex count publication.
Native468 cylinder/entity routes exercise both formats, clamp/degeneracy,
post-overflow mutation, guards/seam, all selector cases and live currentEntity.
Host lrintl/sin/cos validate structure, not retail x87 bit identity.

PINNED entity selector100410b0 routes4 sprite,5 rail,6 particles,7 oriented
quad,8 line,9 renderer-specific cylinder; all other types return untouched.
Backend entity10041130 ignores surface input and reads backEnd.currentEntity.
All real targets now have source. rb_backend owns the complete8-slot surface
table, unique retail sequence at file offset1904f8: Bad,Poly,BackEndEntity,
Skinned,Rigid,StaticCached,Triangles,NULL. No placeholder function/root/export.
Shared r_tess_dispatch.h preserves the existing enum values and typed calls.
Removing ONLY the table and its include restores the exact prior backend hash,
so the reviewed rdtsc body is unchanged; source-meter hash updated accordingly.
This table is not the34-slot command table or a completed GetRefAPI.

## Genuine sprite command caller - 2026-11-01

PINNED command19 table slot10190564 points1002eff0 (204 bytes). Primary
instructions, unlike the Mac draft, call RB_Set3D when projection2D IS set.
Capture packet before callback; capture material after Set3D. Change surface
on material/technique3 mismatch; EndSurface only for index/optimized counts,
BeginSurface(material,3,31). Zero the real116-byte entity and fill reType4,
flags+4,origin+60,material+84,RGBA+88,radii+100/+104,minRadius+112.
All fields are read from the captured packet after surface callbacks. Call
the real RB_TessEntity, then advance LIVE state->cmd by its own ushort length.
Do not copy the Mac reference's inverse projection predicate or byte-array
entity draft. r_entity.h exposes the exact existing SDK-compatible record,
with shared layout assertions also compiled against the common-type version.

Native120 sprite command routes pass: full116-byte zero/field comparison,
projection/material/technique and both count kinds, mutation at Set3D/End/
Begin/Tess callbacks, captured packet versus live cursor and preserved stack.
The existing text fixture narrows its end to exclude the appended sprite block;
its assertions and production text code remain unchanged. All17 affected
backend/entity fixtures pass. No full-suite/GPU claim from these native checks.

First original build found GfxCmdDrawSprite redefinition in the Mac PC backend
header when gfx.h follows the SDK headers in r_init. Applied exactly the
existing COD2_SDK_TYPES guard pattern to that one real declaration in
headers/PC/gfx_d3d/rb_backend.h. Non-SDK declaration tokens unchanged; no ABI,
compiler flags or function implementations altered. Rebuild is mandatory.

## Sorted drawing driver and real lighting storage - 2026-11-01

PINNED text_graph_drawsurf_primary.asm:1002f330 selects technique,1002f430
walks8-byte records in either direction,1002f900 advances the packet BEFORE
callbacks. Both sort layouts, 2046/2047 sentinels, >=2048 fallback, same-sort
skip runs, stateBits[1]&30 decal filtering, missing techniques and ordered/NaN
material-time comparisons follow the target. Existing fog/matrix/depth/overflow
helpers are reused. The real backend entityLighting[2046] occupies exactly the
old33f30-byte opaque block,104-byte stride at backend+2be8. SDK view parms now
include the real near-clip float at148; other field offsets remain unchanged.

Original build caught the duplicate local GfxEntityLighting definition in
rb_shade. Removed only that identical definition; rb_backend.h owns it, with
COD2_SDK_TYPES guard on the original Mac header declaration. No shader body
was edited. Saved failed-build log nov01_drawsurfs_failed_build.log. Original
compiler/both referees then passed all2381 protected extents, unchanged C++
credit.750 native driver cases and full lighting-chain fixtures pass. No new
root/temporary export/TU/flag. Private command/driver source remains unretained
until the complete command table is restored; no claim of a working game path.

## Full sun drawing dependencies and two command handlers - 2026-11-01

Primary: nov01_sun_driver_primary.asm and nov01_sun_quad_dx7_primary.asm.
New code in existing rb_sky.cpp: two billboard formats, collision fallback,
query visibility, two directional sprite formats, flare draw/update, blind/glare
calculation, per-view sprite, fullscreen blend and the two public sun drivers.
RB_DrawSunCmd24 and RB_DrawSunPostEffectsCmd27 live in rb_backend.cpp. No
new TU, roots, exports, global-state copy, compiler flags or authored assembly.
Only existing I_fround/FastSinCos assembly helpers are reused where applicable.

PINNED sun params96B at world+160; direction+1b4. DX7 billboards project using
viewParms->viewProjectionMatrix, divide by W, and subtract .001 from Z. DX9
uses backEnd.viewProjectionMatrix, keeps W and adds -.001*W to Z. Both install
identity projection/view and use the existing real quad helpers. Directional
sprites use technique1, scale0.001311093*spriteSize, Z^2>.99 polar fallback,
normalized cross product and a second unnormalized cross. DX9 W0; DX7 switches
view W0 then W1 around flush. No invented geometry bounds or direction guards.

Query slot=tileIndex*2+signed(frameCount%2). Missing query uses the existing
screen fraction then import90 CM_BoxSightTrace (old hit, point sweep, model0,
mask2003, sun direction*262144). Zero fraction skips trace; NaN enters. Existing
query result uses GetData flags1, Sleep0 while S_FALSE, sticky status/sample
errors; accumulate tile visibility, clamp only ordered >1 and publish only
when the final tile is error-free. Issue2, flush, Issue1, issued flag, pop.
No logging wrappers on the direct query methods: none occur in target bytes.

The Mac draft gets several critical details wrong: flare intensity fades toward
LAST VISIBILITY, then multiplies angular alpha; it does not fade angular alpha.
Flare packed color uses RGB intensity/opaque FF alpha. Fullscreen effect uses
RGB glare and alpha blind, with integer truncation. Post-effect time publishes
even when sun is disabled. DrawSun only switches to3D when projection2D is set.
Sun post command captures the packet before flushing and advances LIVE cursor
later; draw-surfs advances cursor before rendering.24 native sun-command cases
and94 full sun geometry/query/post-effect cases pass, with target-pinned fields.
Original-build result is recorded in the next checkpoint, not inferred here.

## Late-post dependency chain and complete command table - 2026-11-02

PINNED primary files: nov01_late_post_primary.asm (backend) and
nov01_filter_apply_primary.asm (filter drivers). Restored17 real routines in
existing rb_backend.cpp/rb_imagefilter.cpp and all34 command-table entries at
retail10190518: NULL terminator plus33 genuine handlers. No partial slots,
marker callbacks, new root/export, TU/order/flag or authored assembly.

Filter application: passCount0,16x98-byte passes at4,sourceImage984,final988,
ping-pong98c/990. Existing identical GfxImageFilter in Mac/mac_types.h is used;
removed an accidental duplicate declaration after original compiler caught it.
Added missing existing backEnd/dx/vidConfig externs, no new storage. Prior
failed original-build log retained as nov02_late_post_failed_build.log.

PINNED constants are uploaded to codeConsts33+i, not35+i. Source feedback
comes from the previous ping-pong target; final output uses finalTarget. No
vertical-swap branch or fabricated global pass counters from the port. Blur
radii scale with unsigned viewport height/480 and pixel aspect; source is
resolved-scene. A zero/empty glow chain returns SOURCE, not destination. The
resolved-scene glow setup uses full0..1 UVs; radii compose by variance. Existing
Gaussian generation is reused unchanged, no library/dependency additions.

Glow state replaces the exact20 opaque bytes after fog/color with real fog,
first-index/count and two image pointers; offsets4cc/4d0/4d4 remain pinned.
Active radii sort ascending; return index tracks the associated intensity.
Images remain in filter order while intensity index alternates. Sky bleed is
zero when no sky image exists; material choice tests exact zero, not positivity.
Bloom desaturation is a float. No global pass counters occur in target.

Import145 at101d4c0c is now the typed float(float) service called with3 by
10030719 (reference name GetVirtualWidthFromRealWidth). Pointer size and table
ordering unchanged. Retail blur uses a MINIMUM filter radius: smaller blur
uses high-byte alpha I_fround(radius/minimum*255), then filters at minimum.
Large/equal/unordered values keep full alpha and the original radius. Port's
opposite clamp and low-byte-alpha behavior were rejected by primary bytes.

Post debug paths are exclusive: framebuffer channels1 even inDX7; thenDX9
resolved channels2, float-Z, shadow in priority order. Float-Z gates on its
colorSurface, not image. Mixer constant27 is saved/restored bit-exact; shadow
mix is3eaa7efa/3eab020c/3eaa7efa. GCC's native x87 excess-precision comparison
against decimal .334f/.001f failed despite correct stored floats; fixture now
asserts retail bit patterns instead. Source wasn't changed to accommodate the
fixture. Diagnostic saved in nov01_late_post_failed_test.log.

Command26 captures packet before the flush, captures restore target after it,
resolves if needed, glows before blur, restores target before debug, and advances
LIVE cursor. Native34 real filter cases and119 real late-post cases pass,
including zero radii, ping-pong/constants guards, ordering, alpha, debug priority,
constant restoration and callback mutation. Complete command source-order test
passes. Fresh link/referees and linked-pointer results belong to the checkpoint,
not to these native-test claims. Step3 still needs executor and RenderScene/API.

## Executor dependencies: original debug TU - 2026-11-02

PINNED nov02_debug_render_primary.asm: eight actual bodies34010/340f0/341d0/
343d0/34500/345e0/34700/34840. Added rb_debug.cpp after rb_backend.cpp in tus.txt,
matching the original file identity from Mac STABS and the contiguous retail
body interval, before rb_fog/imagefilter.112 TUs now; no existing TU moved.
No new shim/table framework. Reuse real frame/debug/vertex types and existing
line/text/surface drawing; no new global state or authored assembly in this TU.

Target differs from the Mac combined draft: debug BGRA color conversion
TRUNCATES color*255 (no rounding/clamp), null line color is white, polygon
outlines are white rather than fill color, fan order first/current/previous.
Live counts/frame pointers reload after callback groups.2725-vertex line batches
flush on capacity or depth-test changes. Signed nonzero string/line counts
still perform setup/teardown even if negative, as the primary branches do.
Plume endpoints are inclusive, with original float012566371/064 and4 constants;
second-half alpha fade, sideways sine, vertical drift. Debug strings use live
backend camera/font, distinct from the plume helper's camera argument.

Native57 cases pass: full vertex fields/guards, fans, null/color packing,
capacity/depth groups, negative/zero counts, strings, plume lifetime/position and
frame-owner replacement. Original build and both referees retain2385 extents.
The next batch then adds the actual executor/benchmarks; not yet a V4/V5 claim.

## Actual command executor and genuine benchmarks - 2026-11-02

PINNED nov01_executor_primary.asm (33d20/608) and nov02_benchmark_primary.asm.
The zero-initialized flag word at101d0a8c is read only by this target instruction;
reference name g_disableRendering is SUPPORTED, not recovered PC debug naming.
It is outside the currently modelled image-registry fields (registrybase101cea68,
modelled end101d0a7c), rg/rgp/dx/material allocations. Candidate source owner is
rb_backend.cpp; original object ownership is unproved, not a historical claim.
No zero-constant substitution, copied byte padding or duplicate known state.

Executor clears backEndData before any early return, tests cooperative level
only if not already lost, captures the touch-images flag before recovery,
publishes the frame only after success, then updates dvars/begins scene/touches
images before dispatch. Uses genuine34-slot table and producer-owned two-level
call stack. Command array starts frame+219d0c, checked in r_rendercmds.
CLEAR is in the SKIP-BACKEND branch only: normal drawing is not cleared after
execution. The Mac combined draft places that clear incorrectly. Flush/debug,
index/stream release, retried EndScene, live benchmark counts then fence follow.
Sync2 finishes/inserts,3 inserts only. All actual runtime paths have source.

Four benchmark routines restored using existing matrix/timer/fence/vertex
helpers.2D default-material alias returns zero, captures count/dimensions before
timing, and returns double count/(ticks/frequency).3D returns float iterations/
seconds/60. It writes all four initial setup corners to vertex ZERO in retail,
then sets count4 and repeats winding3,0,2,2,0,1: confirmed from four xorEAX0
instructions before1002e550 calls, not a mistake to fix during reconstruction.
No fabricated geometry fix or reallocation. Four static/skinned transform
report values really are constant double0 in the target; dynamic values use
the white-material1362-quad benchmark and x4/x2. Exact target report strings
retained, optional two-sided stencil path preserved, settings reloaded live.

Native84 executor cases and28 actual benchmark cases pass, including disabled,
lost/reset/other failures, failed/successful recovery, real goto/call/return,
callback frame replacement, conditional clear/retry/debug/cleanup, changing
benchmark pointer, timer/count capture, geometry/index guards and print ordering.
No GPU proof from mocks. Fresh original build/referees are recorded in the next
checkpoint; do not infer byte credit merely because this source now exists.

## 2026-11-02 frame submission after the actual executor

PINNED nov02_frame_submission_primary.asm:10020d50/111 appends the existing
terminator, resets the live frame counters before execution, presents then
selects the normal frame.10021f90/86 is API59 EndFrame: adaptive sync, unlock,
import74 CL_UpdateDebugData, transfer live debug globals, submit, then decommit
live temporary skin storage. Compile-time import74 check added.10022040/114
ends the debug frame: execute/present before saved-pointer restoration, clear
the relock flag before Lock(1), clear saved pointers after that callback.
Reuse original helpers and owners; no new globals/TUs/flags/exports/assembly.
22 native routes exercise real allocator/end-marker bodies, full-buffer failure,
reset timing, callback pointer replacement and cleanup. Existing frame-start
fixture ended at AbortRenderCommands and accidentally included new EndFrame;
narrowed only that extraction to its actual previous end. No gate weakened.

RenderScene follow-up evidence: nov02_scene_dependencies_primary.asm records
10007d60/93 (point-to-BSP-cell traversal),1000a8d0/399 (DPVS gather driver),
100244b0/301 (draw-surface quicksort) and10025300/126 (render-mode dispatch).
The parent10025380 reads imports142/167 at101d4c00/101d4c64, not guessed
engine routines.167 has a SUPPORTED FX_UpdateAndDraw name;142 is still unknown.
No source/callback identity claim for either until the client import assignment
and target calling convention are confirmed. These direct records prevent
reusing the unrelated Mac scene driver as if it were PC1.0 source.

## 2026-11-02 scene sorting, BSP lookup and missing scene producers

PINNED nov02_scene_sort_primary.asm: shortsort10024460/70 selects the maximum
unsigned key and swaps the entire8B surface. Main sort100244b0/301 uses two
30-pointer stacks and repeats division by8 after pointer subtraction; preserve
that retail partition/cutoff quirk. Stable sorting is not promised. First build
accepts the genuine70B shortsort in both referees. Main sort remains unmatched
at301B; cell traversal98B versus retail93B. No byte credit for either.

Point traversal10007d60 follows the existing world nodes/planes; dot sum is
Z+Y thenX, equality/unordered take child1, and a returning bad-world error
reloads rgp.world.86 native cases cover sort sizes through8192, signed trivial
counts, unsigned keys, duplicate payload identity, buffer guards, cell boundary,
NaN, cancellation, leaf return and callback world replacement.

Four scene producers restored in r_rendercmds using the actual allocator:
light properties10021770/195, target10021840/79, sun10021920/87,
begin-view10021b50/146. No invented allocation failure guard; primary code
assumes allocation succeeded before writes. Exact existing76B/8B/8B/48B records
and reservation classes reused. Scalar light scale101ce638 is pinned by the
registration call at1000aeae, preceding literal r_specularColorScale; primary
nov02_light_scale_primary.asm. Native32 tests33 payload/accounting/copy routes.
Frontend dispatcher fixture previously extracted toEOF, accidentally absorbing
the new producers; extraction now ends at the producer section. No gate changed.

Render mode drivers10024c80/261,10024d90/451,10024f60/217,10025040/694 have
primary instructions preserved in nov02_scene_modes_primary.asm. They are still
missing source; the Mac scene draft's simplified groups are not substituted.

Bounded second source forms after exact instruction diffs: quicksort301B body
otherwise identical; moving the stack-pointer initialization after the count<2
return restores retail's save/restore order. Cell98B body's sole mismatch was
conditional array-index selection; spelling child0/child1 as branches removes
index materialization, matching the target's direct loads. Logs preserve both
first residuals. No compiler settings, ABI, assembly or referee change.
Existing model-draw/ref-entity native fixtures also extracted toEOF; narrow
only those extraction ends to the new independent sort/cell sections.

Second-form diff now has no instruction differences for either quicksort301B
or point-to-cell93B (fdiff's trailing padding/next-function context excluded).
Acceptance still waits for BOTH final referees, never inferred from that diff.
Unmatched light-producer192B residual also saved for later, not endlessly swept.

Final scene dependency build passes original compiler and BOTH referees: six
accepted C++ bodies/776B, including both second-form corrections. Light producer
remains unmatched192B vs195B (x87-copy/scheduling/alpha-multiply residual saved).
All2385 previous protected extents retained. New hash-pinned warm binding packet
strengthens both gates to2391;12 independent deletion negatives reject removal
of each of the six additions.23 affected native/layout/dispatch/PDB fixtures pass.
No authored assembly, compiler/ABI change, fake API, new export/root, or new TU.

## 2026-11-02 clear color and three scene rendering modes

Primary records: nov02_scene_modes_primary.asm, nov02_clear_color_primary.asm,
nov02_frame_clear_primary.asm and nov02_scene_clear_settings_primary.asm.
PINNED: dvar101ce694 is r_zFeather,101ce798 is r_clearColor. MSAA quality
is dx+2c28; renderTargets[6].colorSurface is dx+2cac. Initial build's explicit
layout assertion rejected interpreting rg+14c8 as clearScreen: it is the fog
REGISTERED byte; clearScreen is two bytes later. Corrected the source and made
native fixtures set those two flags oppositely. Failed original build retained
at proof/latest/nov02_scene_modes_build.log. No shared ABI/header changes.

Restored GetClearColor10024920/156, AddClearCommandsForFrameBuffer100249c0/97,
DX7 mode10024c80/261, fullbright10024d90/451, debug shader10024f60/217. Reuse
actual group/packet functions. Clear color reverses fog BGR, preserves dvar RGB,
forces alpha1. Clear flags1 only with nonzero MSAA quality and either shadow
kind1 or DX9+zFeather+floatZ surface; otherwise7. DX7 repeats ordinary clear
selection with shadow0; fullbright opens group4 without closing it here. Native
1152 cases cover independent fog flags, bytes, all clear gates, group branches,
signed draw counts and a callback replacing the world before light emission.

First corrected build passes original compiler/both referees and2391 extents.
R_GetClearColor receives156B of real new byte/binding acceptance. Other four
bodies remain unmatched. Bounded residual correction: select flags in explicit
if/else, then evaluate R_GetClearColor into a local before calling the clear
producer. Target evaluates it before pushing the other clear arguments; the
original nested-call spelling let the compiler push those arguments first.
First residuals saved in nov02_frame_clear_residual.log/nov02_debug_mode_residual.log.
No flag/ABI/assembly/export/root change. Second original build pending.

Second ordered build retains2391 extents; GetClearColor remains the sole new
accepted body156B. Other four scene-mode/clear drivers remain genuine source
with bounded saved residuals, not new byte credit.20 affected fixtures pass.
Both gates strengthened to2392 with immutable scene_modes_warm_bind; independent
clear-color deletion rejected by each. No ABI/flag/assembly/export changes.

Owner requested only verified files in root src/, committed. Exported seven
complete candidate source files after auditing every definition/emitted body:
r_caps,r_cmds,r_surfbounds,r_image_wavelet,rb_logfile,r_image_load_common and
com_convexhull.39 emitted bodies all accepted; source hashes equal pinned build
inputs, no authored assembly or mixed file admitted. Their immutable snapshot
and proof/checker committed as be356f3; unrelated staged index preserved exactly.
These are per-body byte/binding verified files, not standalone DLL/object SHA
proof or a claim of complete historical TU recovery. Mixed r_scene stays out.

## 2026-11-02 connected normal/depth/light/shadow generation

Restored six connected real functions: point-light draw296B, floatZ clear53B,
depth/group setup456B, normal scene694B, mode dispatch126B in r_scene.cpp;
shadow-cookie draw839B in r_shadowcookie.cpp. All four mode branches now have
source and genuine helpers. Shared command9's existing64B matrix word record
moved unchanged into r_scene_commands.h for the real shadow caller; no new
producer, ABI, marker, assembly or root. Tuple matrix/fade copied with memcpy
so arbitrary float payload bits survive without aliasing assumptions.

Static source layout assertion caught material slot104c: it is the existing
shadowClearMaterial, not depthOnlyFillMaterial. Corrected before acceptance;
first failed build retained. Primary10191488 is white1111, not black or zero;
both depth and receiver clears preserve it. Actual shadow records108B/count at
a20 pinned. Scaled producer/table/group helpers reused. Point partitions captured
before callbacks, scene draw buffer reloaded each iteration; group1 empty new
shadow list still selects/clears receiver target. Group4 remains open for later
UI; early post only on newly created group2 end and full-screen, late post per
full-screen view; technique24 only when live zFeather+floatZ surface allows.
120 actual native chain cases pass, including mode precedence, depth fallback,
new/existing groups, eligible/empty/capped shadow lists, matrix/fade bits,
blur/caster/receiver gates, signed counts and callback-mutated point partitions.
These mock engine boundaries, not GPU/byte proof. Original full build pending.

Point-light outer-driver closure: added four real light gathering/selection
routines in r_light.cpp and scene-light culling129B in r_dpvs.cpp. Read primary
nov02_point_light_gather_primary.asm, rather than importing GLM's byte wrappers.
The independent GLM decompile confirms this call graph. Existing matched
R_BoundsForDrawSurf and PointToBoxDistSq reused. Unculled32-light pool, limit
clamping and prefix partitioning, reverse surface walk, inclusive radius test,
nonempty partition compaction and both scene/frame counters retained. Light
comparator stages float distance/radius products, ordered ties true, NaN false.
Culling sums X+Z thenY, tangencies and unordered distances stay visible. Native
631 real cases pass, including all selection counts0..32 and empty partitions.
Light-definition fixture narrowed to exclude the new independent gather section.
Original compile/bind/referee batch pending; no new byte credit yet.

One bounded second source test, then owner requested pause at a checkpoint:
retail light comparator stages float products/distances, so tested precise-FP
pragma only for the new r_light section (candidate, not historical proof).
Restored the reference-supported inlined point/radius classifier returning2/0;
that removes compiler's initial four-plane loop unrolling (328 ->129B). Light
comparator159 ->212B, light partition193B now has its unique retail byte
placement after ordered comparison spelling. Sizes/placements alone are not
accepted coverage; selector/callee bindings still need final referees. Saved
first residuals rather than continuing a tuning sweep after pause request.

Planning/cost lesson: step3 was repeatedly described as a small structural
closure while its actual contract still includes missing visibility, shadow
selection and complete API callback implementations. Repeated small builds,
assertion corrections and reports consumed time before closing that graph.
Resume with larger connected source batches, one build per prepared wave and
one checkpoint receipt. Do not promise step3 completion from just mode/source
presence; do not rename an unclosed graph as a completed step.

Final pause checkpoint: three successful original build/referee passes and one
failed layout assertion in this continuation.27 affected fixtures and the
committed verified-source checker pass. Eleven retail roles now have genuine
source; only R_ClearFloatZ10024a40/53 gains byte/binding credit. Light partition
body has a unique193B placement but is blocked by unmatched selection callees.
Culling129B has one remaining multiply-operand load-order difference; exact
residual saved for a later bounded batch. Comparator212B and selector124B still
have genuine stack/register/branch residuals, no credit. No further tuning after
owner pause. Ratchet2393 in both gates, independent53B-removal negatives pass.
C++109537/253580=43.196229987%,662 bodies;32/7820 authored asm still excluded.
The outer scene visibility/shadow-selection pipeline and actual RenderScene/
GetRefAPI callback graph remain open. Step3 is not complete and is not claimed.

Owner resumed step3 after the pause checkpoint. Visibility closure now uses
original GLM data/decomp C plus pinned instructions, not src/f byte wrappers.
New PC import facts: slots140/141 take centity pointers (CG_CullIn /
CG_UsedDObjCalcPose),142 CG_AddMarks no args. GLM's RI_DObjCalcSkel/Anim labels
at these slots are WRONG; target sceneEnt+8 is cent, not u.obj+4. Client
CL_InitRef assignment and cg_ents prototypes agree. Hi imports18/19/20 are
LargeLocalBegin(int)->int, End(int), GetBuf(int)->void*, confirmed in client.
Canonical import size/slot order unchanged. Existing slot139 pose typing retained.

New visibility code includes stack-stamped box/occluder culling, near-corner
recursion classification, world surface/direct/cull, static-model direct/cull
publication, AABB traversal, cull-group output, broad model bounds/routing,
per-cell model/brush drawing, visible-cell gathering, sky and near/far appends.
Existing shared R_AddDrawSurf made external (same body/noinline) for the real
cross-TU world callers; verify existing117B protection, no duplicate helper.
New routines are NOT accepted by source presence. Original build pending.

## 2026-11-02: genuine API59 graph and temporary-export removal

The initializer now has readable typed source in r_init/r_refapi.h. All98
callbacks are real source, ten reserved slots zero; copy imports before API
check and preserve retail store order. R_SkinGfxEntityCmd12 and model-skin
loader278 added from primary instructions. First linked initializer passes
both referees1051B; retained all2393 old extents, C++110731/253580.

Single-export link built cleanly but strict regression rejected it.179
previous accepted extents lose bindings (83 in game regression): two newly
placed masked shapes cause contradictory shared-data bindings. Primary
diagnosis, not a compiler excuse: R_CreateDevice uses ClearModified slot37
but target calls SetModified slot38 at101d4a60. Corrected actual call and
fixture now explicitly asserts the primary operand. RB_DrawGlowImage's two
zero stores appear in reverse field order from chained assignment; both
values are zero, behavior was equal, but relocation binding must preserve
actual fields. Split into field1 thenfield2 statements, no volatile/asm.
No gate relaxed. Failed receipts nov02_api59_single_export_{bind,cmp}.json and
latest/nov02_single_export_losses.json retained. Rebuild required.

Single-export correction retained all2393 old extents. No assembly was added
or altered: inverse substitution of the two glow statements reproduces the
previous reviewed backend SHA exactly. Water160 and FFT_Init169 now match
with their existing inlined I_fround/FastSinCos assembly; BOTH containing
bodies are excluded.34 exclusions/8149B, never added to C++ credit.
C++111616/253580=44.016089597%,670 bodies.26 new code/library extents, ratchet
2419; both gates reject an independently removed GetRefAPI1051 body.

Full-suite repair1: dependency-origin fixture removed now-protected41850;
it now keeps every real row and chooses an unoccupied inventoried address
for synthetic dependency-accounting input. Repair2: light history fixture's
EOF slice included newly appended visibility debug code; narrowed at its
explicit section boundary. Repair3: strict assembly fixture now expects the
two newly retained existing asm-bearing bodies, still tests all six rejection
cases. Linked API fixture reads loaded BSS rather than nonexistent raw bytes.
Earlier passing fixtures are retained and execution resumes at failures to
avoid repeated native builds. No production requirement weakened.

## 2026-11-02: callback matching batch1

Bounded /Os source pragmas on fog, light-history save, material fixup/load
retain all2419 extents but NONE reproduce target bodies (139/93/335/156B).
Removed all four probes, not adopted as historical flags. Frame dvar branch
requires boolean bitwise OR (target OR AL,BL);232B now placed, blocked on sun.
LOD numerator uses the existing float pi/180 factor; denominator must use
existing DEG2RAD macro's float evaluation, target double0.6981317400932312, not previous0.6981316804885864. Full macro on variable
numerator produces an extra multiply; keep folded factor, macro on constant.

A prior Image_Register comment inferred never-inline from12 direct calls;
primary Material_FixupBinary603 contains the image registration path inline.
Remove the unsupported noinline restriction and test the actual caller group.
Sun826 has two opposite material-name branch layouts; reverse conditional
arms to match retail empty-name fallthrough. Other sun schedule difference
remains unclaimed until original referees accept. No roots/assembly added.

Callback batch final: FOV212 accepted by both referees after folding the
variable factor M_PI/180 and preserving DEG2RAD constant evaluation. All2419
old extents retained; ratchet now2420 with independent removal negatives.
Frame232 is byte-placed but still blocked on sun826. Branch-arm reversal
removes both sun branch differences; one pointer-load scheduling difference
remains. Do not spend a rebuild only on it.

Image_Register's unsupported noinline restriction removed; actual registration
path now inlines into material fixup as retail does. Explicit error return0
preserves the returning-error path. Material fixup now holds texture/constant
cursors across callbacks and uses one shared load-result check, matching
primary control flow.78 native cases pass, including replacement of BOTH
table owners during callbacks; the previous indexed implementation fails that
new case. Candidate600 vs retail603 still differs substantially in register
allocation/control flow; size proximity is not acceptance. Material loader183
vs171, image-register93 vs94 remain unmatched. Save these real source fixes
without fake credit; avoid repeating the rejected /Os probes.

## 2026-11-02: small clear-log checkpoint

PINNED push at1002fefb references10197f40: retail log uses
"dx.device->Clear( 0, 0, clearFlags, nativeColor.packed, depth, stencil )\n".
Restore a four-byte local color union instead of array+separate DWORD. Both
instructions and diagnostic data now match: Clear211 and command44 accepted.
All2420 previous extents pass, ratchet2422, four removal negatives pass.
Backend source hash re-reviewed for this function-only delta; existing asm
unchanged. An early attribution run correctly rejected pending build timestamps;
only the post-build passing attribution is checkpoint evidence. One build, no
full-suite repeat, no GPU/whole-SHA claim. Total C++112083B/44.200252386%.

# Unlocker probes - 2026-11-05 (session 2)

Material_Register145/144: the residue is shrink-wrap. Retail pushes esi only
after the found early return; ours pushes it at entry. A static helper for the
load path (name, imageTrack, hashIndex) is not inlined: 73 bytes; rejected.
RB_EndSurface206/202 (unblocks 11 bodies/1441 B): same instructions, the clear
block is placed last (long je) instead of after the drawable checks. Positive
if/else, early-return form and a single return expression for the flags&2 test
all stay 206; rejected and restored.
Image_TrackFullscreenTexture149/149 (worker w1, gfx/w1 ac04d6d8): retail tests
platform into eax before loading vidConfig.width; ours loads first. Ternary and
switch(platform-1) lose push edi; height-first order gets closest (load still
precedes dec, eax/edx swapped). Next idea: width read after the test via an
inlined helper.

# Image_TrackFullscreenTexture, w1 - 2026-11-05

First diff: retail loads vid width AFTER "mov eax,esi; dec eax" (flags temp in eax,
then eax overwritten by the load); ours loads width first (mov eax,[w]; mov ecx,esi; dec ecx).
Height block already matches in shape. Probes (all fail, source restored):
1) width as ternary "platform - 1 ? width : 640" (height switch kept): lea eax,[esi-1]/test
   form, loses edi push; no match.
2) height switch emitted before width switch: first selector becomes load edx; mov eax,esi;
   dec eax (flag temp now matches, load still precedes dec); no match, closest shape.
3) "switch (platform - 1) case 0" on width: same lea/test form as probe 1; no match.
## R_CopyCubemapShot 100267e0 (w3)
Only diff: 3rd store is [eax+ecx+0x12] in retail, ours [ecx+eax+0x12] (operand order; everything else identical, 89/89). Tried, all still ecx+eax: (targa+18)[offset]; (offset+targa)[18]; *(targa+18+offset)=*(source+offset). MSVC canonicalizes these; try other structure (pointer/stride form) next.
# RB_InsertGridVisLog SIB order (w4) - 2026-11-06

Still 111 bytes, only the three 16-bit stores differ. Retail esi = index*6
(byte offset, kept across the call) and eax/edx/ecx = reloaded log pointer, so
retail is [offset+ptr]; ours is [ptr+offset]. Three more spellings, all
unchanged (still [ptr+esi]): (1) struct {ushort x,y,z} through a volatile
pointer, log[index].x; (2) byte* rec = (byte*)(index*6), then
*(ushort*)(rec + (int)log [+2/+4]); (3) unsigned off = (unsigned)index*6 with
*(ushort*)(log + off [+2/+4]). Not repeated: other address spellings.
## R_XModelDebugBoxes (w5)
Diff: retail +0x292 start-transform sums p0*m0 + p2*m2 + p1*m1. Probes: (1) static inline helper for both transforms: 894 bytes; (2) __forceinline helper: 894; (3) helper for start only, original MatrixTransformVector for end: 985 bytes, bytes still differ (remaining diff not inspected). Reverted.
R_WatersEquivalent240B (w6): retail squares mag0 (ecx pair) before mag1 (edx pair) and keeps dot on the FP stack; ours squares mag1 first. 3 probes, all 240B same bytes as before: (1) mag0/mag1 computed before dot, (2) I_sqrt(mag1Sq*mag0Sq), (3) inline Vec2Multiply(w0)*Vec2Multiply(w1), locals removed. Compiler picks the order regardless of source order.
## RB_GetGlowRadii (100305d0), w7
Tail differs: retail je X; return 0; X: swap; return 1. Ours jne X; swap; return 1; X: return 0 (size 212 both). Tried, codegen unchanged each time (return-0 stays last): (1) if(!(cond)) return 0; swap; return 1; (2) if(r1==0 || (r0!=0 && r0<=r1)) return 0; swap; return 1; (3) two early-return ifs. Untried: int result var, ternary.
### RB_DrawRawSurface channel swizzle (w8, 1002f110) - 2026-11-06
Retail: loads [1],[3],[2] (spill [1]), then [0] at store; stores out2,out1,out0,out3. Same size 331 in every probe.
1. g,a,b temps, out[2]=data[0] direct: loads 2,1,3, stores 1,2,0,3. No match.
2. r,g,b,a temps in order, stores 2,1,0,3: loads 3,1,2, stores 1,2,0,3. No match.
3. g,a,b,r temps, stores 1,2,0,3: loads 0,3,2 then [1] late, stores 1,2,0,3. No match.
Next idea: not decl/store order; try pointer-offset or struct/uint32 channel form.
RB_SetVertexData282/282 (worker g1, unblocks 199 B): retail loads offset into ecx (dxVb->lpVtbl into edx), computes flags in eax, and uses ecx/edx for Com_Memcpy; ours loads offset into eax (vtable into ecx), computes flags in edx, and uses eax/ecx for Com_Memcpy. Probe 1 (inline flags ternary directly into Lock call) stayed 282 bytes with identical register choice. Probe 2 (load offset before dxVb) stayed 282 bytes but reordered dynamicVertexBuffer load before imul and kept eax. Probe 3 (r_vb_state_t *vb local pointer) grew to 296 bytes due to extra register preservation. Baseline 282 B restored.
# RB_SunSpriteScreenFraction probe attempts - 2026-11-06

Target RB_SunSpriteScreenFraction (1003b310, 407 B). Retail uses `sub esp, 0x2c`,
evaluates clipX first (st(0)), clipY second (stores to [esp+0x2c]), then computes
1.0f/clipW and multiplies with clipX on x87 stack before evaluating left and top.
- Probe 1 (407 B): Reordered clipW (_24+_34+_14), clipX, clipY and inverted bounds
  check `if (right <= left || bottom <= top) return 0.0f`. Bounds check and tail
  fidivl matched retail, but prologue stayed `sub esp, 0x24` and compiler evaluated
  clipY before clipX, spilling clipY to [esp+0x20].
- Probe 2 (407 B): Reordered to _1k+_2k+_3k terms for clipW/X/Y. Still produced
  `sub esp, 0x24` with clipY evaluated before clipX and clipW evaluated across
  prologue as _24 then _34.
- Probe 3 (407 B): Replaced explicit invW with `clipX / clipW` and `clipY / clipW`
  (matching KisakCOD). Produced identical 407 B assembly with `sub esp, 0x24`.
All 3 probes failed byte matching and were restored.
# R_CellSurfaces matching probes - 2026-11-06 (worker g3)

R_CellSurfaces (retail 0x100155a0, 412 bytes, unblocks 146 bytes): retail allocates
cell to edi across the whole function and pushes edi at entry before early return,
holding rgp.world in edx across cull group bounds checks to load world->surfaces
directly into edx at +0b7. Ours placed cell in edx and hoisted rgp.world into edi.
1. Removing surfNodes and using direct pointer traversal (`surf = &rgp.world->surfaces[...]`,
   `++surf`): stays 412 bytes, same 46 differing instructions (edx/edi swapped).
2. Explicit markCount caching (`markCount = rg.markCount`) and reversed bounds test
   (`surfListSize <= *surfCount`): stays 412 bytes, 47 differing instructions (inverted jle).
3. Local `world = rgp.world` and `tree = cell->aabbTree` at function scope: emits 412 bytes
   but changes stack layout and outer loop preamble (127 differing instructions).
All probes restored to original clean source.

# RotatePointAroundVector probe trials - 2026-11-06 (worker g4)

RotatePointAroundVector (retail 0x10059530, 525 B; ours 525 B).
Difference was instruction scheduling between +0ce and +14b: retail schedules fstp [esp+0x7c] at +13b (between zrot[2][2] and zrot[1][1]) and lea edx, [esp+0x34] at +14b, whereas our build spilled ST(0) at +0ce right after rep movsd.
- Probe 1: Direct assignment of im from vr, vup, vf (KisakCOD/cod2map). Stays 525 B; fstp remains at +0ce. Exit code 3.
- Probe 2: Separate zrot[2][2] = 1.0f; zrot[1][1] = 1.0f; zrot[0][0] = 1.0f;. Stays 525 B; fstp remains at +0ce. Exit code 3.
- Probe 3: Adopted client-1.0 structure (float rad; declared at top, rad = (degrees * 0.017453292519943295f); FastSinCos(rad, ...); with im from m). This eliminated the +0ce..+14b scheduling diff completely! Stays 525 B. Residual diff at +1b2..+202: DotProduct inlined function evaluates terms in reverse order vs expanded rot[i][0] * point[0] + rot[i][1] * point[1] + rot[i][2] * point[2]. Max 3 probes reached; com_math.cpp restored.
# R_FilterEntityIntoCells_r bounded probes - 2026-11-06 (worker g5)

R_FilterEntityIntoCells_r (10008600, target 335 bytes) bounded probes on gfx/g5:
- Probe 1: Replacing VectorCopy with intrinsic memcpy(localMins, mins, sizeof(localMins))
  and memcpy(localMaxs, maxs, sizeof(localMaxs)) emits extra pointer staging moves
  (mov edx, ebx and mov eax, edi), producing 339 bytes (rejected).
- Probe 2: Introducing cplane_t *plane = node->u.node.plane local variable inside while
  causes MSVC LTCG to cache plane across loop iterations in callee-saved ebx,
  collapsing the body to 329 bytes and scrambling all register assignments (rejected).
  Declaring plane inside if (side == 3) similarly allocates callee-saved ebp.
- Probe 3: Baseline VectorCopy with direct member accesses gives exactly 335 bytes and
  matches retail 1-to-1 in instruction count (129 insns) and control flow, differing only
  in register choice between ecx and edx for plane at +0x6e and rgp at +0x43. Swapping
  declaration order of local variables (localMaxs/localMins, back/front) and tail-recursive
  vs while forms do not change the register allocation. Source restored to clean baseline.
# RB_DrawTextWithCursor probe - 2026-11-06 (worker g6)

Target `RB_DrawTextWithCursor` (retail `0x10032560`, 740 bytes):
- Baseline ours: 740 bytes (matches size, but differs in prologue scheduling, color packing, and register allocation).
- Probe 1: Applied `black = (color >> 24) << 24`, inline `ColorIndex` helper, direct byte stores into `newColor`, `(float)((style != 3) + 1)` int cast, and `x += glyph->dx * xScale` before char counters. Size: 742 bytes. `ColorIndex` returning `int` emitted 3-byte `cmp eax, 7` instead of 2-byte `cmp al, 7`. `color` remained pinned in `esi` while retail held `material` in `esi`.
- Probe 2: Changed `ColorIndex` return type to `byte` (matched `cmp al, 7`) and attempted `black = ((color >> 24) & 0xff) << 24`. Size: 741 bytes. MSVC still folded `black` shift into `and ebx, 0xff000000` because `color` is `unsigned int`.
- Probe 3: Split `black = color >> 24; ... black <<= 24;` around `newColor = color;` to disrupt shift-fold pattern. Size: 741 bytes. MSVC scheduled prologue differently, keeping `color` in `esi` across the loop rather than dedicating `esi` to `material`.
All 3 probes failed byte verification. `rb_backend.cpp` restored to baseline.
TU move (2026-11-06): rb_surface.cpp body appended to rb_shade.cpp right after
RB_BeginSurface (retail order Begin, DrawOptimizedTess, DrawTess, End; Mac has no
rb_surface.c) and rb_surface removed from tus.txt: RB_EndSurface stays 206/202.
TU membership alone does not fix the block-layout class; restored.

# Image_LoadWavelet probe - 2026-11-06 (worker s2)

Target `Image_LoadWavelet` (retail `0x1000f380`, 537 bytes, ours 539 bytes):
- Probe 1: Replaced open-coded mip calculation loop with `Image_CountMipmapsForFile(fileHeader) - 1`. Size increased to 553 bytes due to extra `lea ecx, [eax - 1]` and compiler splitting branch epilogue rather than sharing `--levels` / `dec edi`.
- Probe 2: Restructured mip counting loop with `while (dimension < decode.width || ...)` and `--levels`. Size: 539 bytes. Instruction sequence matches retail closely but emits a 2-byte loop alignment NOP (`mov edi, edi`) before final hunk deallocation loop.
- Probe 3: Changed outer mip loop from `for` to `while (decode.mipLevel >= ...)` with `--decode.mipLevel` at loop bottom. Size: 539 bytes; alignment NOP persisted.
Failed byte verification (539 vs 537 bytes); source restored to baseline.

# R_StaticModelBounds probe - 2026-11-06 (worker s2)

Target `R_StaticModelBounds` (retail `0x1002a360`, 438 bytes, baseline ours 443 bytes):
- Probe 1: Replaced volatile variables and manual break loop with natural `for (int surfIndex = 0; surfIndex < surfaceCount; ++surfIndex)` and non-volatile `mat`. Size dropped to 406 bytes; MSVC allocated 0x14 stack frame instead of retail's 0x18 and pinned `surfIndex` in callee-saved `ebp` instead of stack slot `[esp + 8]`.
- Probe 2: Retained `volatile int surfIndex` in standard for loop header. Size was 447 bytes due to duplicated reload and test on `surfIndex`.
- Probe 3: Pinned `verts` via `const float * const v = verts;` to encourage MSVC to dedicate `ebp` to `verts`. Size: 433 bytes; stack layout still differed from retail's 0x18 frame.
Failed byte verification (retail 438 bytes); source restored to baseline.
# RB_GetLightingAtPoint probe - 2026-11-06 (worker s3)

Target `RB_GetLightingAtPoint` (retail `0x100363a0`, 784 bytes, ours baseline 674 bytes):
Diff showed retail unrolls 3 coordinate axes (X, Y, Z) instead of looping over axes, and inlines default colors.
- Probe 1: Unrolled 3 axes with I_fround(f - 0.5f) and updated RB_DefaultGridColors to float array layout. Size grew from 674 to 792 bytes.
- Probe 2: Marked RB_GetNearestGridColors static to test internal calling convention propagation. Size stayed 792 bytes; separate fsub 0.5f before I_fround vs retail fsub [0.4999999990686774] prevented byte identity.
- Probe 3: Tested (int)floor(f) for axes calculation. Emitted CRT floor calls, resulting in 740 bytes.
All 3 probes failed byte verification. rb_light.cpp restored to baseline.

# XSurfaceOptimizeRigid probe - 2026-11-06 (worker s3)

Target `XSurfaceOptimizeRigid` (retail `0x1002da90`, 186 bytes, ours baseline 182 bytes):
Diff showed retail receives 2 parameters (surface, surfVerts) without model, preserving surfVerts in ebp across COM calls.
- Probe 1: Removed unused XModel *model parameter from declaration, definition and call site. Size: 182 bytes; ebp was still reused as scratch during CreateVertexBuffer.
- Probe 2: Added register keyword to surfVerts. Size: 182 bytes.
- Probe 3: Extracted vertexStride computation prior to CreateVertexBuffer call to free up scratch registers before loading dx.device. Size reached 185 bytes (1 byte off retail 186).
All 3 probes failed byte verification. r_xsurface_optimize.cpp restored to baseline.
# R_FinishLoadingAabbTrees_r probe trials - 2026-11-06 (worker s4)

Target `R_FinishLoadingAabbTrees_r` (retail `0x10003d40`, 403 bytes + padding to 410; ours baseline 400 bytes, unblocks 164 bytes).
Diff: retail updates `totalTreesUsed += tree->childCount` in-place and directly loads `[esi + 0x2c]` (`tree->children`) into `eax` after recursion, using `fcomp [edi + eax]` and `lea ecx, [edi + eax]`.
- Probe 1: Replaced `int nextTree` with in-place `totalTreesUsed += tree->childCount` and reuse of `totalTreesUsed`. Preamble matched retail perfectly, eliminating alignment nop and reducing size to 402 bytes (1 byte shy of retail 403 due to `add ecx, edi` vs `lea ecx, [edi + eax]`). Exit code 3.
- Probe 2: Replaced `child` local variable with `tree->children[childIndex]` in bounds expansion loops. Grew to 450 bytes due to repeated index evaluations. Exit code 3.
- Probe 3: Declared `GfxAabbTree *child = &tree->children[childIndex]` before the recursive call and passed `child`. Emitted 405 bytes. Exit code 3.
All 3 probes failed byte verification. `r_bsp_load_obj.cpp` restored to clean baseline.

# R_ResampleImage probe trials - 2026-11-06 (worker s4)

Target `R_ResampleImage` (retail `0x10025d10`, 360 bytes; ours baseline 364 bytes, unblocks 150 bytes).
Root cause of 364 vs 360 size diff was `R_DownsamplePixelData` calling convention: retail LTCG passed `stride` on stack (`push 1` / `push edi`), whereas ours passed `stride` in `edx` (`mov edx, 1` / `mov edx, edi`).
- Probe 1: Re-structured `R_DownsamplePixelData` to align with Mac 1.3 / retail x86 register pressure (`accB/accR/accG` initial assignments, `residual += newSize - oldSize; while (residual <= 0)`). This matched the retail stack ABI for `R_DownsamplePixelData` completely, reducing `R_ResampleImage` from 364 to 360 bytes (exact size match!). Diff was narrowed to only the 4th branch (`oldHeight < newHeight`) register choice (`ebp` vs `ebx` for `data`). Exit code 3.
- Probe 2: Reordered `dst` arithmetic to `data + bytesPerPixel * (newWidth - 1)` and loop decrements to `dst -= bytesPerPixel; src -= bytesPerPixel;`. Size stayed 360 bytes. Exit code 3.
- Probe 3: Computed `src = data + bytesPerPixel * (newWidth - 1); dst = src;` and loop decrements `src -= bytesPerPixel; dst -= bytesPerPixel;`. Size stayed 360 bytes; only 5 instructions in the 4th branch prologue differed in `ebx` vs `ebp` staging. Exit code 3.
All 3 probes reached; `r_screenshot.cpp` restored to clean baseline.

# R_GenerateOutdoorLookup probe trials - 2026-11-06 (worker s4)

Target `R_GenerateOutdoorLookup` (retail `0x10020950`, 201 bytes; ours baseline 211 bytes, unblocks 136 bytes).
Diff: retail sets up double bias 0.4999999990686774 in prologue, then performs inlined truncation via `fsub qword ptr [esp+0x1c]; fistp dword ptr [esp+0x18]`, whereas our build without /QIfist emits either helper calls or inline asm `I_fround`.
- Probe 1: Used `(int)floor(encoded)`. Emitted 194 bytes; MSVC generated stack alignment prologue (`and esp, -8`) and called CRT `floor`. Exit code 3.
- Probe 2: Used `(int)encoded`. Emitted 186 bytes; called runtime helper `_ftol2`. Exit code 3.
- Probe 3: Used `I_clamp(I_fround(encoded), 0, 255)`. Emitted 215 bytes with inline-asm scheduling differences. Exit code 3.
All 3 probes reached; `r_outdoor.cpp` restored to clean baseline.

# R_InitFrameBackendData deferral - 2026-11-06 (worker s4)

Target `R_InitFrameBackendData` (candidate `0x10021040`, 143 bytes; ours baseline 147 bytes, unbound `?` in BLOCKERS.md):
DEFERRED per worker brief instructions.
Reason: Function is unbound (zero byte hits across retail text). The candidate extent at `0x10021040` is 143 bytes vs our 147 bytes. Preamble/double-buffer scheduling differs by 4 bytes (`lea ecx, [eax+1]` vs `inc eax` and register scheduling of `s_cmdList = &data->commands`). Previous attempts to alter register allocation via volatile references caused regressions in accepted extents `10023af0` and `10020dc0` under LTCG. Not easy to bind safely without deeper whole-TU register allocation analysis across `r_rendercmds.cpp`.
# Material_LoadTechniqueDx7 probe - 2026-11-06 (worker s5)

Target `Material_LoadTechniqueDx7` (retail `0x1001ba70`, target 580 B vs draft 610 B):
- Probe 1: Added `__declspec(noinline)` to `Material_LoadPassStateMap` to prevent inlining into technique loader; emits 510 B with `call Com_Parse` out of line. Exit code 3.
- Probe 2: `while (count < 4)` with `Com_ParseInternal(&text)`; changes prologue frame to 0x1bc with ebp hoist; emits 589 B. Exit code 3.
- Probe 3: `do ... while (count < 4)` with `Com_ParseInternal(&text)`; preserves 0x1b8 frame; emits 589 B vs target 580 B due to pass-loop register scheduling. Exit code 3.
Source restored to baseline.

# R_CubemapShotAlpha probe - 2026-11-06 (worker s5)

Target `R_CubemapShotAlpha` (retail `0x100265e0`, target 266 B vs draft 262 B):
- Baseline ours: 262 B (differs in x87 register scheduling for direction[0] accumulator across u/v blocks).
- Probe 1: Component accumulation with scoped `u` and `v` blocks (`direction[0] += axis[1][0]*u`); size: 262 B. Spills direction[0] to stack early. Exit code 3.
- Probe 2: Three single-expression formulas with `u` and `v` declared ahead of direction; size: 222 B. Exit code 3.
- Probe 3: Separate `dir0` scalar accumulator kept in ST(0) across `u` and `v` blocks; size: 242 B. Exit code 3.
Source restored to baseline.

# FresnelTerm probe - 2026-11-06 (worker s5)

Target `FresnelTerm` (retail `0x1002c370`, target 201 B vs draft 203 B):
- Differs in one x87 cleanup instruction after `(rp*rp + rs*rs)*0.5`: candidate emits `FXCH ST(2); FXCH ST(1); FSTP ST(0); FSTP ST(0)` (8 B) vs target `FXCH ST(2); FSTP ST(1); FSTP ST(0)` (6 B).
- Probe 1: Direct `result = (float)((rs * rs + rp * rp) * 0.5)` without reflectance intermediate variable; stays 203 B. Exit code 3.
- Probe 2: `result = (float)((rp * rp + rs * rs) * 0.5)` term ordering; stays 203 B. Exit code 3.
- Probe 3: Explicit early returns on clamp (`return 0.0f; return 1.0f;`); stays 203 B. Exit code 3.
Source restored to baseline.
# RB_DrawFrameColorDebug probe - 2026-11-06 (worker s6)

Target `RB_DrawFrameColorDebug` (retail `0x10030190`, 286 bytes):
- Baseline ours: 235 bytes (used literal dword hex colors 0xffff0000, 0xff00ff00, etc., while retail constructs colors via byte array stores).
- Probe 1: Applied byte color[4] array with color[0..3] byte assignments. Size: 286 bytes (exact match). Instruction count 92 vs 92. Differed only in register allocation (ours used eax for 0 and cl for 0xff; retail used ecx for 0 and al for 0xff).
- Probe 2: Reordered byte stores to write 255 values first (color[2]/color[1]/color[0] then color[3] then zeros). Size: 286 bytes. Kept eax/ecx inversion across initial float setup.
- Probe 3: Deferred quarterWidth/quarterHeight calculation to after initial color setup to match retail FPU stack schedule. Size: 286 bytes. Register allocation unchanged.
All 3 probes failed byte verification. `rb_backend.cpp` restored to baseline.

# VectorRotate probe - 2026-11-06 (worker s6)

Target `VectorRotate` (retail `0x1005df90`, 273 bytes):
- Baseline ours: 255 bytes. Retail inlines an x87 double `fsincos` sequence (`push eax; push ecx; fld ...; fsincos; ...; fstp qword ptr [ecx]; fstp qword ptr [eax]; pop ecx; pop eax;`) in `SinCos(dAngle, &s, &c)`, whereas our pure C baseline calls CRT `sin`/`cos`, resulting in 255 bytes (missing 18 bytes).
- Probe 1: Baseline verified; calls CRT `sin`/`cos` via `com_math.h` `SinCos(double, double*, double*)`. Result: 255 bytes.
- Probe 2: Attempted float arguments with `FastSinCos`; rejected by signature.
Matching retail requires double inline assembly `__asm { fsincos }` in `SinCos`, which is forbidden by repository rules ("no inline asm/_emit/byte arrays/pragma hacks" and C/C++ game coverage excludes assembly-bearing functions). Source restored to clean baseline.
RB_EndSurface MATCHED (2026-11-06): the technique null test lives inside the inlined
drawable helper, so every false exit merges and the clear block falls through.
RB_DrawOptimizedTessSurface MATCHED: stream set and RB_DrawTechnique(1|3) are written
per branch, stride computed before buffer. Both still wait on RB_DrawTechnique binding.
RB_GetLightingAtPoint 784/784 (2026-11-06, lead): retail = 3 unrolled axes using an
inlined asm floor helper (fld x; fsub (0.5-2^-30); fistp), origin - (-131072.0f), and
scalar cellX/Y/Z (frame 0x40 now matches). Kept in workspace src as closer source.
Residual: retail keeps sampleOrigin in ebp and loads r_showLightGrid enabled into bl;
ours uses ebx and cmp mem. Non-const bias and a local bool for the dvar: no change.
RB_TessSunBillboard 544/544 (lead): retail frame 0x64 vs ours 0x50, retail saves only
esi/edi and spills offsets; sum term order is canonicalized by the compiler (swapping
the first two source terms emits the same code). Restored.
RB_GetLightingAtPoint closer source (I_ffloor asm helper, unrolled axes, scalar cells)
was reverted: the gate only accepts __asm in hash-reviewed files. Re-apply it with an
owner-reviewed allow-list entry once the register residual is solved.
RB_DrawSunBlindGlare MATCHED bytes (lead, 2026-11-06): color built as GfxColor byte
array (3x light, dark), same fix as RB_DrawSunFlare; waits on RB_DrawStretchPic/RB_Set2D.
RB_TestTransform 214/214: x4 printf multiply is float (fmul dword), /60.0f; only an
add esp/fmul scheduling swap remains. Kept closer source.
rb_tess entity color (6 fns): retail builds GfxColor bytes [2]=RGBA0,[1]=RGBA1,[0]=RGBA2,
[3]=RGBA3 on the stack; applied to all six (RB_TessRailCore 59 -> 42 diffs). RailCore
residual: retail keeps endpos/origin pointers in ebx/esi; VectorSubtract form is worse (176 B).
RB_BlendSavedScreenCmd MATCHED (lead): alpha is float (float)pow(...); R_CullSceneEntities uses type <= 1 (callee convention residual).
RB_Set2D 864/847: memset(&valid[1],0,3) adds a lea pointer temp (864); chained valid[1]=valid[2]=valid[3]=0 gives 880. Both rejected; zero-register class stays open.
R_SkinGfxEntityCmd 10020ce0/12: ours inlines R_SkinGfxEntity (80 B) cross-TU; moving the wrapper to r_scene and __declspec(noinline) on the callee both keep 80 B. Retail calls it with the entity in edi. Inlining-decision class; restored.
Image_ExpandBgr 1000f350/37 MATCHED (new source): retail keeps the BGR->BGRA loop as its own helper (KisakCOD name); Image_LoadBitmap calls it.
RB_BenchmarkSeconds 10033090/48 MATCHED: parameter order is (start, end).
Image_Load 10010ab0/43 MATCHED (new source, Mac name): $-builtin or alloc+load-from-file; Image_Register inlines the same logic in retail too.
Material_ValidatePassArguments 1001c2f0 (208/196) + Material_ValidateTechniqueDx7 1001c3c0 (64/63): retail passes material in edi, ours ebx (callee register context).
OLDNAMES spelling (stricmp/strnicmp/strlwr for the underscore forms, 22 sites): same-offset 248932 -> 248968 (+36), library binding unchanged; renderer CRT order is not driven by these. Reverted.
RB_UpdateViewportConstants (retail 1003e690, 320 B; blocks RB_SetRenderTarget chain 1.3 KB): float pairs are arrays in memory (renderTargetSize/invRenderTargetSize/halfViewportSize/viewportCenter): 62 -> 41 diffs, same size. Residual: retail frame 0x34 (viewport at +0x24, height float at +8) vs ours 0x28, and the center/half arithmetic order at the end. /Op on rb_state is worse (82). Declaration order of viewport has no effect.
R_FindSpawnVar 10002e40 MATCHED (Mac name): non-static, inlined into R_FloatForKey; Vec3ForKey/Vec4ForKeyHex keep their own inline loop (using the helper there loses them). Its out-of-line copy is emitted at its source position.
R_LoadLightGridColors 100025d0 + R_LoadMaterials 10002690 MATCHED (KisakCOD names): restored from R_LoadWorldInternal inline code as non-static functions at their source positions, reading through a lump_t pointer.
R_LoadLightmaps 1520/1568 (retail frame 0x218 vs 0x210, 418 diffs): retail calls Com_Memcpy directly (R_CopyLightmap inlined there); making R_CopyLightmap non-static does not get it inlined. Needs a dedicated pass.
r_dpvs head helpers: R_DpvsPlaneDistToPoint (10005cb0) MATCHED, used at the portal vertex test. R_DpvsPlaneBoundsTest (10005cd0, Mac name; retail order b[s1]c1+b[s0]c0+b[s2]c2+c3) loses R_IsBoundsOutsideViewNoStack wherever it is used there; dropped for now.
RB_CheckOverflow 1002dfa0/38 MATCHED (Chunk 01, Quake III/coduomp name): non-static helper emitted after RB_TessOverflow; RB_DrawStretchPic calls it inline; same-offset 251990 -> 252150 (+160 B).
RB_SetCurrentFeedbackImage 1002dfd0/6 (Chunk 02): 6-byte body (mov [backEnd.currentFeedbackImage], eax; ret) has only 2 unmasked bytes (a3 ... c3); cmp.py requires >= 4 unmasked bytes for non-return functions to avoid false hits. Non-source-fixable binder threshold.
RB_SetIndices 1002dfe0/18 (Chunk 03): 18-byte body (push esi; mov esi, eax; cmp [dxState.indexBuffer], esi; je; call RB_ChangeIndices; pop esi; ret) has 8 masked bytes (4 data reloc + 4 call disp), leaving 10 unmasked bytes (longest run 5 B); below cmp.py search threshold (len(lit) >= 8 or unmasked >= 12). Non-source-fixable binder threshold.
GfxCmdHeader::Next 1002e000 / GfxRenderCommandExecState::Advance 1002e010 (Chunks 04, 05): 7-byte and 11-byte __thiscall member helpers in ecx (movzx eax, [ecx+2]; add eax, ecx; ret and mov eax, [ecx]; movzx edx, [eax+2]; add edx, eax; mov [ecx], edx; ret); inlined into callers across backend. Shared header methods; cross-TU risk. Logged.

# r_material front-to-back pass - 2026-11-07 (worker g5)
Material_LoadFile 10017940/50 MATCHED: unreferenced out-of-line helper (Mac 1.3 decompile name) to load material via FS_FOpenFileRead. Restored before std::sort templates in r_material.cpp; byte referee and regression pass, bound at 10017940 (why: []).
Material_ClearLiterals (chunk 0x10016430, 16 B slot, 11 B code): probed out-of-line helper; compiler emits 11 bytes with relocation, which has only 7 unmasked bytes; fails cmp.py minimum leaf search threshold (>=8 unmasked bytes or >=12 unmasked for relocated leaves), so referee rejects. Restored.
Material_Init (chunk 0x100173e0, 124 B): probed 3 variants (direct texture/constant/techniqueSet comparisons, non-static builtins). All 124 bytes of logic, constants, rep stosd, and calls match 100%; diff is compiler-generated push ecx / pop ecx 4-byte frame allocation. Non-source-fixable callee frame allocation. Restored.
Material_Register (chunk 0x10017100, 240 B): confirmed push esi shrink-wrapping into if (!found) path is an LTCG non-source-fixable register/block scheduling residual.
Material_ReloadTextures 10017640 (195 B) & Material_ReloadTextures_f 100178b0 (144 B): 100% byte matches; unbound solely because callee Image_LoadFromFile in r_image_load_obj.cpp is unbound.
R_ApplyPicmip (chunk 0x10017730, 347 B): inlines cross-TU Image_UpdatePicmip from r_image.cpp; codegen depends on cross-TU /GL context.
Remaining r_material chunks in CHUNKS.md (0x10016560, 0x10016590, 0x100169b0, 0x100169c0, 0x10016a80, 0x10016a90, 0x10016ba0, 0x10016bd0, 0x10016d40, 0x10016d60, 0x10016fe0, 0x100172d0, 0x100173a0, 0x10017460, 0x10017550, 0x100175f0, 0x10017620, 0x10017630, 0x10017d30, 0x10017f50, 0x10017f60, 0x10017f70, 0x10018070, 0x10018120, 0x10018130): either alignment padding, inlined helpers whose callers are already 100% matched/bound, or std::sort templates already bound.

# r_shadowcookie front-to-back pass - 2026-11-07 (worker g10)
R_EmitShadowCookieSurfs 10027190/27, R_ClearShadowReceiverTarget 100278f0/53, R_DrawShadowCookieOverlay 10027c80/116 MATCHED (+3 bound, 2703 -> 2706; same-offset 251020 -> 251652): restored out-of-line helpers R_EmitShadowCookieSurfs and R_ClearShadowReceiverTarget called by R_DrawShadowCookies, and hoisted size computation before MatrixIdentity44/R_AddCmdId9 in R_DrawShadowCookieOverlay.
Remaining r_shadowcookie chunks in CHUNKS.md:
- 0x100271b0 (R_SetShadowViewParms), 0x10027590 (R_AddShadowReceivers), 0x100276d0 (R_CreateShadowCookie), 0x10027930 (R_DrawShadowCookies), 0x10027f40 (R_BuildShadowCookieList): depend on shared GfxViewParms matrix field order in rb_backend.h / cross-TU R_GenerateShadowCookies caller in r_scene.cpp / register allocation.
- 0x10027540 (R_IsShadowReceiverOutside, 69 B): base-pointer offset scheduling (`add ecx, 8` vs `add ecx, 4`).
- 0x100278d0 (19 B): <20 B clear-screen helper below referee 20 B minimum.
- 0x100280e0 (59 B, R_GenerateShadowCookies): calls R_BuildShadowCookieList with static register convention (`shadows` in `edi`), requiring cross-TU caller update in r_scene.cpp.
- 0x10028120 (R_ResetShadowCookies, 35 B): dead array-init register setup (`mov edi, 0x10696bd0; xor ecx, ecx; mov eax, 8`) before constant stores.
- 0x10028460, 0x10028480, 0x10028560, 0x10028650, 0x10028710, 0x10028780, 0x10028860, 0x10028920, 0x100289e0: <20 B std::sort iterator/pair/tag helpers or alignment tails.

# r_rendercmds front-to-back pass - 2026-11-07 (worker g11)
R_AllocViewParms 100210d0/35, R_GetCommandBuffer 10020e10/107, R_GrowCommandBuffer 10020e80/58, R_ClearModifiedGpuSyncDvars 10021d70/63, R_AddCmdDrawPoints 10022350/245, R_AddCmdDrawLines 10022450/245, R_AddCmdDrawTriangles 10022550/354 MATCHED (+7 newly bound functions, 2703 -> 2710).
R_InitFrameBackendData 10021040/143: removing volatile from dx.dynamicBufferFrame matches size (143 B) and preamble, but hoists lea edx, [eax+219d0c] (s_cmdList = &frontEndDataOut->commands) before drawSurfCount..viewParmCount zero stores; restored.
R_ProcessFrontendCmdInternal 10020be0/144 & R_AddFrontendCmd 10020ca0/16: making R_ProcessFrontendCmdInternal non-static emits custom LTCG register args (ecx, edx, eax) instead of retail stack args + 4-byte push ecx frame; restored.
R_ShutdownBackendData 10020bd0/13, R_UpdateEffectsBolt 10020cb0/6, R_UpdateEffectsNonBolt 10020cc0/6, R_AddCmdTouchAllImages 100226c0/79: already 100% byte-matched to retail; unbound only due to leaf binder threshold / duplicate body at 100131b0.
0x10021900 (16 B), 0x10021910 (16 B), 0x10021980 (80 B), 0x100219d0 (144 B), 0x10021a60 (128 B): unreferenced command helpers with custom LTCG register conventions (edx/ecx/eax, esi, ecx, ebx) that cannot be produced for uncalled C++ functions under /GL.
R_AddCmdLightProperties 10021770/192: x87 float copy and specular alpha multiply scheduling residual (previously logged).
2026-11-09 R_DpvsPlaneSetDist: DotProduct(coeffs, point) and (point, coeffs) emit the same code; retail loads point first. Not source-order fixable, reverted.
2026-11-09 RB_ScreenRadiusToWorld: up[3] temps fit the 120 B slot (kept); y+z+x and z+y+x orders both leave x87 scheduling diff. 3 probes used.
2026-11-09 RB_TessEntity: retail case order kept; code identical, only jump table targets differ; not bound yet, 2401 bound before and after.
2026-11-09 TU hunt: Mac binary not available (main symlink dangling), so no STABS list; all Mac gfx_d3d files covered, no unbound code near com_*/q_*: last 4 LTCG objects (117/121) likely data-only. HYPOTHESIS.
2026-11-09 Image_TrackFullscreenTexture: KisakCOD two-arg helpers (platform, size) with if (platform == 1) merge both tests into one cmp/jne, far from retail (dec form, two tests). Reverted.
2026-11-09 r_init globals: round 1 moved only source position; relative definition order (ri,rg,rgp,dx,vidConfig,r_mode,r_displayRefresh,re) is unchanged, nothing to revert; 970 B same-offset loss has another cause.
2026-11-09 r_bsp_load_obj head: LittleShort/LittleLong/FloatFromBits/FloatIdentity uses and macro-expanded parse token restore retail helper order, no loss. Com_Memset in R_ResetShadowCookies fits R_LoadWorld 176 B slot (offsets at retail through 1740+) but bytes differ. Same-offset 251545 -> 250054 until later size gaps close; NOT merged.
2026-11-09 R_LoadLightmaps: 2 probes. Retail writes widths/heights 512 pairs, 4s, 1, then 1024s; images[] via saved (wide<<20)*high. Explicit stores gave 1504 B (same-offset 250410); saved-count form 1520 B (252161, was 252171). Retail is 1568 with frame 0x218 vs 0x210; 48 B gap unexplained. Reverted. Next attempt needs the retail body read in full, not more spellings.
2026-11-09 R_LoadLightmaps probe 3: rewrite from Ghidra (for-guarded group loop, per-group scaleX/scaleY, row before col, retail store order, (high<<20)*wide): still 1520/1568, same-offset 252146, frame still 0x210. Reverted; 3 probes used. Untried lead: retail inlines an image upload dispatch (image type == 4 selects 1000ec00 else 1000ea20) at both upload sites; R_CopyLightmap inline shape also differs.
2026-11-09 R_LoadLightmaps past limit: inlined upload dispatch alone 408 diffs, 1520 B; plus Ghidra structure 1536/1568 (same-offset 249778); plus inlined copy loop still 1536, frame 0x210 vs 0x218. Saved on local branch gfx/lightmaps-wip, not on recon. 32 B and 8 B of frame still unexplained.
2026-11-09 RB_Set2D: removing #pragma optimize(p) gives 896 B/199 diffs vs 864/153 with it; pragma p is established here (used across matched TUs). Keep. Remaining diff: zeros via xor cx after matrix copy (zero-register class).
2026-11-09 zero-register class, RB_SaveLightVisHistory: inline helper taking the zero as a parameter and chained s_vc_log=(byte*)(s_vc_logCount=0) both still emit two immediate stores. With earlier /G5-/G7 and /Os trials, source spelling and tuning flags are exhausted for this class; do not retry without new evidence.
2026-11-09 RB_UpdateViewportConstants: explicit viewportOffset pair reaches retail slot 368 (was 352); frame 0x28 vs 0x34 and x87 temps still differ, 41 diffs. Declaration reorder has no effect.
   That fit lowers same-offset 252172 -> 250877 (later code leaves accidental alignment); source change backed out. Apply only with the neighbouring drift work.
2026-11-09 r_bsp_load_obj sizes: R_SetSkyImage 128/128 (for-loop with return inside, no post-loop recheck; bytes match). R_CalculateWorldBounds 256/256 and 0 diffs (seed is a 12-byte struct assignment *(Vec3Bits*)mins = *(const Vec3Bits*)bounds, not VectorCopy/ExpandBounds which fold to scalar moves). R_SetSurfaceBoundsAndLmapCoords 256/256 (vert < bounds[0] / vert > bounds[1] compare order; disk lmapCoord read via FloatFromBits(*(int*)&f)); 11 scheduling diffs remain (push ebx placement). R_LoadSurfaces 1008/1008: index lump (9) checks are inline in retail, not a R_GetLumpElemCount call; indices read as fileBase+ofs+firstIndex*2 per surface.
2026-11-09 r_bsp_load_obj order/size pass: source order now retail (Interpret last, SetParentAndCell_r before Nodes, Occluders before OccluderIndices, AabbTrees after Entities). R_IsMissingOrBadModel 10003010 MATCHED (extern Bool, unreferenced, 0 diffs): fills the 32 B gap before R_IsValidStaticModel. R_LoadEntities 1216/1216: Com_Parse expanded inline via R_PARSE_TOKEN and the spawn-var loop as a macro (a static __forceinline function leaves a stray 304-448 B copy). R_LoadCullGroups 208/208 and 0 diffs (Kisak form: firstSurface local, startSurfIndex stored before surfaceCount). R_LoadPortals 400/400 (-plane[3] direct, no FloatFromBits). R_LoadNodesAndLeafs 320/320 (out local then s_world.nodes = out); 33 diffs left.
2026-11-09 R_LoadWorldInternal 1312 vs retail 1264 + 64 B helper at 10004d80 (the if(sunLight) copy of 3 vec3 into GfxLight, regs eax/ecx/esi/edx, no callers): helper added as inline R_SetSunLightVectors but ours takes a stack arg (80 B, retail 64); non-static, static, __forceinline and inline all gave 80 B. LoadWorld excess 48 B is Image_Register inlined into the inlined R_RegisterOutdoorImage (retail calls 1000d200); __declspec(noinline) declaration here plus an explicit copy of the body did not stop it (3 probes, stuck). Skip name scan now starts from s_world.name as retail.
2026-11-11 R_LoadLightmaps: second wideCount read (tile/wide, tile%wide from a separate copy of groupInfo[g].wideCount) + reorder[32]: 1552/1568, frame 0x218 matches, same-offset 253888 (was 251538). Explicit store order, wide0/high0 locals, array declaration order: no codegen change. Local struct {bpp,heights,widths,sunColor} reproduces retail slot layout but CSEs the wide copy: 1536 B. Retail keeps param in ebp and wide0 in ebx; still 16 B short.
2026-11-11 binder blind-spot scan (gfx/main fd5dd1e9): largest blocked library chains trace to two known roots only: __setlocale_lk (data ___lc_category, see KNOWLEDGE) blocks _setlocale -> CPreProcessor ctor -> 15 D3DX compile entry points (3.4 KB); _memcpy extent blocks realloc -> crtsetenv -> wtomb_environ -> getenv_lk -> tzset -> strftime chain (about 5 KB). Retail bytes after memcpy are the private a_map _strncnt (8b4c2404 85c9 740b 49 803800), placed elsewhere in our link: a CRT layout difference, not a binder rule gap. No cheap tool fix left in these two.

# Retail definition order batch - 2026-11-11
retail_order.py moved ~260 definitions in 22 game TUs to retail address order (prototypes added, bodies unchanged): gate green, same-offset 253888 -> 253921, merged (da552d25). Stacking on it R_SetSunLightVectors param order + Image_Register noinline (gfx/w-bsp e7c61e05) and Image_Generate2D/3D/SetupFromFile (gfx/w-imgload 65a41186): gate green, same-offset 250997, not landed. Sizes upstream (R_LoadLightmaps 16 B short) still shift everything after them.

# r_flares/r_fog unnamed helpers - 2026-11-11
Retail 1000bae0 (32 B slot: dst[2]=cl, dst[1]=dl, dst[0]=arg, dst[3]=arg; inlined in R_SetFog colour) and 1000bb00 (16 B: archiveProc thunk, inlined twice in R_ArchiveFogState) are out-of-line header inline copies with no name in opencod2, KisakCOD, Mac generated_syms or Mac r_fog.c. DEFERRED (no invented names): they are the 48 B r_fog drift.

2026-11-11 r_image internal drift (gfx/w-image). Restored 1000c970 Image_GetMipmapResolution (49 B, I_max form; name/shape from KisakCOD, sits dead before Image_GetPlatformScreenWidth), 1000cba0 Image_Construct (45 B, dead, KisakCOD signature) and moved Image_BuildWaterMap 1000d0f0 into r_image.cpp (74 B, mov ax/cx now match once in the r_image TU). Same-offset 252951 -> 254715. Internal drift now -352 (c7c0..cb40 const after Release) / -464 / -416 / -560. Probe 1 (if/else form of mip clamp): 48 B, cmp/jle, not retail sub/js; I_max form fixed it.
DEFERRED, no name evidence: 1000c8e0 (R_HashAssetName(name)&0x7ff, esi in, dead; no Mac/KisakCOD function), 1000ccb0 (dead Hunk_Alloc(*(int*)0x20+6) + literal copy, sets +0x1e=7), 1000cca0 (jmp Image_Release thunk, probably Image_Free per KisakCOD but unproven), 1000ccf0 (Image_Release then call ri slot 49e0). These make up the remaining 112 B gap before R_ShutdownImages; Image_AllocProg 1000cbd0 (56 vs 52 B, unbound), TrackFullscreen, ShutdownImages, Register, Reload still unbound.
2026-11-11 r_image_load_obj reorder to retail order (w-imgload, moves only + Image_Generate2D/3D + Image_SetupFromFile out-of-line, SmoothStep inline, Transform macro): gate 1 (reorder + Generate2D/3D) same-offset 253706 (main 253888); gate 2 (+SetupFromFile, SmoothStep, macro) 251467. Both gates green, no function lost. Generate2D/3D/SetupFromFile bind to retail 1000fb30/1000fb80/1000f2f0 by bytes. SmoothStep (inline, retail 10010480) is not emitted by the compiler. The reorder alone does not pay while TUs before it are off-offset; reordering is now done by gfx/w-order (retail_order.py). Reordered file kept outside git, not committed.
2026-11-11 r_image_load_obj retail-order rewrite (w-imgload2): full retail order, SmoothStep (10010480/21) and Image_IdentityFloat (1000fd60/5, name UNCONFIRMED) out-of-line, Image_TransformLightGridVector as macro with file-scope basis. Gate green. Internal drift -0x5d0 for every function through GenerateSolidColor, -0x5e0 after: Image_GenerateCubemapFunction is 16 B short (ours 770, retail 1000/10160..10472 = 786). r_image_load_common internal drift 0 after adding FormatMinSize (1000eda0/31), GetPicmip (1000ee10/21), CubemapFace (1000ef30/1). Open: retail 10010ae0 water helper (no category check) vs our Image_BuildWaterMap (retail 1000d0f0 in r_image TU).
2026-11-11 r_dpvs head (w-dpvshead): same-offset 253962 (gfx/main) -> 252451 (w-debug2 base 972e0975) -> 254368 -> 268601 -> 269504. PINNED: retail head copies are sqrtf/sqrt/I_sqrt (3 x 16 B), VectorNegate, VectorMA, VectorLengthSquared, VectorLength, VectorScale4, DotProduct4, then file inlines SetDist (c30), SetDist+sides (c50), DistToPoint, near-corner dist 1,0,2 (cd0), far-corner dist (d00), view-origin dot plane (d40, order 1,2,3,0), then R_CreateOccluderEdgePlane (d70), R_GetSidePlaneNormals, three bool corner tests (61d0 <=0, 6210 far >=0, 6260 near >0), R_AppendNearFarPlanes... Uses that emit them: FrustumClipPlanes = VectorScale4(c, 1/VectorLength(c)); PortalClipPlanes VectorLengthSquared(normal) != 0; SetupDpvsForPoint SetDistAndSides; occluder setup view dot; AabbNeedsChildClipping far-corner; IsBoundsOutsideView/IsAabb occluder loops near-corner tests. The four cull helpers and R_Furthest/NearestPointOnWinding (10006660/10006900, callers 10009770 and PortalClipPlanes) must be non-static noinline to stay out of line. Using R_DpvsPlaneNearCornerInFront inside R_IsBoundsOutsideViewNoStack loses 0x100063e0 (gate: checkpoint loss), keep it explicit there (as TRIED 4280). Open: R_IsBoundsOutsideView is 16 B bigger than retail (NoStack lands at 100063f0 not 100063e0).
2026-11-11 Image_GenerateCubemapFunction 770 -> 789 B (retail 786), same-offset 270955 -> 272681. Probe 1 VectorMA(rowBase, off, up, direction): 770, no change. Probe 2 memcpy(direction, rowBase, 12) then += : 789 but direction moved to the first stack slot (retail has axes first, direction at +0x2c after). Probe 3 struct assignment of a 12 B float box: 789, same slots as probe 2. Retail copies rowBase[2] by dword mov and keeps rowBase[0..1] in FPU regs; kept probe 3. Remaining 3 B and the slot order (direction after axes) open.
2026-11-11 r_init: retail 10011f00/14 slot (push gamma dvar; call ri.Dvar_SetModified; ret; no callers, R_CreateDevice inlines it) added as R_SetGammaModified (name UNCONFIRMED) after R_ReleaseDynamicBuffers. r_init internal drift two values (-0x270/-0x260) -> one (-0x270). Same-offset 272681 -> 271541 (later objects shift off chance matches). r_image_wavelet, r_jpeg already constant (-0x220, -0x270); r_specularityimage is one function; r_marks has two values (see next entry).
2026-11-11 r_marks: retail order is ... BoxSurfaces_r, R_BoxSurfaces wrapper (100157e0/65: ++markCount, count=0, BoxSurfaces_r(world nodes, mins, maxs, list, size, &count), return count; no callers), AddMarkFragment, GetMarkFragmentBounds, R_MarkFragments last. Moved R_MarkFragments to the end and added R_BoxSurfaces (KisakCOD name, CoD2 signature). r_marks internal drift two values (-0x2c0/+0x360) -> one (-0x2b0). Same-offset 271541 -> 271555.
2026-11-11 R_IsBoundsOutsideView occluder loop as pointer walk (plane++ with j < viewPlaneCount, like NoStack) closes it to 214 B: same-offset 269504 -> 271588, NoStack at 100063e0. R_AabbNeedsChildClipping as for (; planeCount; --planeCount, ++planes) over the far-corner test: same-offset 271588 -> 254266, worse, reverted (the indexed loop is unrolled 4x, 544 B vs retail 157 B; still open).
2026-11-11 r_image step 2: Image_Free 1000cca0 (jmp Image_Release thunk, SUPPORTED by KisakCOD Image_Free) emitted at the retail slot (below the binder's 20 B floor, so unbound). Image_AllocProg 1000cbd0: probe 1, category as unsigned char (KisakCOD uint8_t) gives retail's cl register argument, 56 -> 52 B, bound, drift const 320 from Release to Image_Alloc. Remaining r_image gaps: 1000c8e0 hash (48 B, before Release), 1000ccb0 and 1000ccf0 (96 B before R_ShutdownImages), all deferred unnamed. Same-offset 268680 -> 271821 after merge.
2026-11-11 r_dpvs walk (unpushed, same-offset 257935 < 271588 because the old figure leaned on accidental alignment downstream): IsAabbOutsideView occluder loop as plane pointer walk with R_DpvsPlaneNearCornerBehind (272 B span, retail); AabbNeedsChildClipping as for (; planeCount; --planeCount, ++planes) over the far-corner test (160 B span, retail; the indexed form unrolls to 544 B); R_Furthest/NearestPointOnWinding at 10006660/10006900 exact. PINNED: retail R_AddWorldSurfaceDirect (10006ba0, 62 B) has no viewCount early-out: it stores viewCount then calls AddDrawSurf; the callers (WithCull at 100080d0, the AabbTree surface loop at 10008205) test viewCount themselves. Source now matches that and Direct sits after NearestPointOnWinding; R_FrustumClipPlanes lands at 10006be0. As macro or __forceinline the standalone copy is still emitted; it is wanted there. OPEN: retail R_FrustumClipPlanes (10006be0, 446 B, one copy shared with r_shadowcookie via call at 100275b5; our two TUs each define a 288 B one) takes (matrix in eax, planes in edx, count and a sides table pointer on the stack, call site pushes 4 and 0x10182948), computes per plane the coefficient rows in order 1,3,0,2 and also stores s*m[idx]+m[3] style values (s = +-1 from i bit 0, idx from bit 1) into a 0xac-byte stack array; semantics of the extra stores unknown, DEFERRED, not rewritten blind.
2026-11-11 R_FrustumClipPlanes decode (10006be0, 446 B). PINNED: callers 1000a9b4 (R_AddWorldSurfacesDpvs), 1000a64b (R_SetupDpvsForDir), 100275b5 (R_AddShadowReceivers) share one copy; the dpvs callers push count 4 and the rdata table 10182948 = {-1,0,0,1},{1,0,0,1},{0,-1,0,1},{0,1,0,1} (KisakCOD standardFrustumSidePlanes, same four rows); our source had a stack copy, now one const table. Dot order per coefficient is sides1*m1 + sides3*m3 + sides0*m0 + sides2*m2 (retail fld order 1,3,0,2). KisakCOD source: Vec4Dot(side, m[term]), Vec3Length, 1/len, Vec4Scale, R_SetDpvsPlaneSides; no Mac/opencod2 source explains the rest. The extra 160 B in retail: per plane it also stores s*m[row*4+idx]+m[row*4+3] (s = +1 if i&1 else -1, idx = (i>>1)&1, rows 0..3) into a parallel stack array laid out like DpvsPlane (stride 0x14, never read afterwards). Source intent unknown: DEFERRED, not invented. Table + dot order: same-offset 257714 -> 258791 (stacked on e8e26378); the function is still 288 B, so ProjectPortal onward stays 0xa0 early. Stack e8e26378 + table/order is below the pushed 273475, not pushed.
2026-11-11 R_FrustumClipPlanes dead-store probe: a local DpvsPlane axisPlanes[8] filled with (i&1 ? 1 : -1) * m[j*4 + ((i>>1)&1)] + m[j*4+3] per coefficient and never read keeps the stores (MSVC 7.1 does not drop them). Function 288 B -> 384 B (array of 5) -> 400 B (array of 8, retail frame 0xac matches 8 planes + 12), retail 448 B span: 48 B short, residue in retail pointer-increment spills and instruction grouping (retail interleaves T_j and c_j stores; moving both into one j loop changed nothing). Same-offset 258791 -> 256724 (5 entries) -> 259307 (8 entries); still under the pushed 273475, not pushed. R_ProjectPortal at 10006d70 vs retail 10006da0.
2026-11-11 r_dpvs past FrustumClipPlanes (local stack, same-offset 257840, published 273475): retail inlines the occluder debug line add (R_AddDebugLine at 10005510 is the same code, called across TUs by LTCG), so R_AddOccluderDebugLine is gone and SetupOccludersForCell calls R_AddDebugLine(..., colorMagenta); standalone 112 B copy removed. R_DrawModel moved to 10008330 (before DrawCellEntities), R_CullSceneLights to its retail slot before R_AddWorldSurfacesDpvs (1000a840), R_IsPortalOccluded after R_AddCellCullGroups (10009700). R_AddStaticModelDirect has no standalone copy in retail (10009570/283 B is one function with it inlined); forceinline/static still emit a copy in this compiler, so it is a macro like the retail-absent copy rule. Drift per object now -1024 -928 -912 -896 -816 -352 (was -5888 ...). Open size gaps: ProjectPortal -0x10, PortalClipPlanes -0x10, SetupOccludersForCell -0x10, AddAabbTreeSurfaces_r (ours 0x250 span incl macro-inlined static model add vs retail 0x1d0; retail calls 10009570 at 100082d1 for clipped static models), R_AddWorldSurfaceWithCull 0x90 vs 0x90.
2026-11-11 static models: PINNED retail 10009480 (234 B, listed as R_PublishStaticModel) is R_AddStaticModelDirect with the publish code inline (viewCount test, cullDist test, publish), called out of line from AabbTree at 100081c7; 10009570 (283 B) is R_AddStaticModelWithCull with the publish code inline; no standalone publish function. Done with a publish macro shared by both. Same-offset 257840 -> 256513 (stack still below 273475, not pushed). Everything through R_AddWorldSurfaceWithCull now sits at constant drift -0x60 (FrustumClipPlanes -0x30, ProjectPortal, PortalClipPlanes, SetupOccludersForCell -0x10 each); R_AddAabbTreeSurfaces_r is 0x190 vs retail 0x1d0 (same call structure; -0x40). Push of the stack branch gfx/w-dpvs-stack was denied by the permission classifier, so the stack is local only at this commit.
2026-11-11 ProjectPortal / PortalClipPlanes probes (local, same-offset 257275, published 273475). R_ProjectPortal: screen pointer (float *screen = screenSpaceWinding[index]) removed the spill temp, +2966 same-offset, size still 0x250 vs retail 0x260; reordering the three-term sums does not change the emitted x87 order (identical bytes), the compiler canonicalizes it, retail differs in register use (index kept in ebx, indexed [esp+ebx*8+8] stores). R_PortalClipPlanes: useBevelPlanes as false-then-if and force defaults first (+27); retail copies the normal with integer moves (memcpy, now used: structurally matches, same-offset -2233, plane copy tail at retail 100079b0-100079c2 still missing: far plane struct copy), nearest > 0.0 vs 0.0f no change (ours compares against a qword constant, retail dword 1019bc84). Drift now -0x30 ProjectPortal, -0x40 AddBevel/PortalClip, -0x10 OccluderBehind..SetupOccluders, -0x20 CellForPoint..AabbTree, -0x60 DrawModel (AabbTree 0x190 vs 0x1d0).
2026-11-11 r_dpvs entity cull (w-dpvshead): PINNED retail 10008750 (66 B, ecx = maxs, edx = mins, returns al) is an unreferenced standalone copy of the "two or more dimensions over 1536" test that R_CullModelEntity also inlines. Added as R_BoundsTooLargeForCellSplit (name unconfirmed) between R_FilterEntityIntoCells_r and R_CullModelEntity; byte-identical to retail with Bool return and if/else returns. Probes (4): `large < 2` sum form (112 B, setl), `||`/`&&` expression form (two copies of the y test), hoisted `bool y` (112 B), ternary form (80 B, but eax returns); if/else with `return 1` / `return 0` matches. Same-offset 257275 -> 257799. Also R_SetupOccludersForCell probe 1: `int occluderIndex = 0;` shared with the count stores: no change (index stays ebx, retail ebp; retail also saves ebx/esi after the first loop test).
2026-11-11 r_dpvs tail order (w-dpvshead): PINNED retail has unreferenced out-of-line copies in the portal walker: 10009740 (heap parent, (i-1)>>1), 10009750 (first child, 2i+1), 10009760 (empty), 100098c0 (hull points alloc, errors "more than %i queued portals"), 10009900 (hull points free), 10009a10 (portal culled test: isAncestor, viewer distance > 0, behind any plane, occluded), 10009bb0 (list[count] = cell, count + 1), 10009da0/10009db0/10009dd0 (queuedParent chain isAncestor = value / true / false), 1000a620 (view planes + point/dir setup, esi = viewParms), 1000a7d0 (ByCell then Sky). Added as plain extern functions (names unconfirmed). R_PortalQueuePush/PopMin moved to retail slots (10009770/10009820), R_UnprojectPoint/R_AddPortalDebugLine are macros (a __forceinline static leaves a standalone copy after R_SetCullDist; retail r_dpvs ends at SetCullDist 1000aac0). Same-offset 257799 -> 273013, r_dpvs drift now -0xf0 (VisitPortalsForCell 0x40 short) / -0xb0 / -0x10 per function, TU end -0x30.
2026-11-11 R_AddAabbTreeSurfaces_r (w-dpvshead): hoisting tree->startSurfIndex into a local in the flat surface loop (retail reads it once before the loop and strength-reduces the surface/viewCount walk) took it 400 -> 448 B (retail 464), same-offset 273013 -> 273152. Remaining 16 B: retail keeps the loop counters in [esp+0x14] and passes stackLevel in eax/edi to the clip tests (4 register/stack args), ours holds the counter in ebx; no source change found for that (not probed further).
2026-11-11 R_VisitPortalsForCell (w-dpvshead): PINNED retail 10009df0 duplicates the ancestor-clear loop in the DONT_CLIP branch (xor ecx,ecx shape, then returns), so the source now has its own clear loop plus return there: 496 -> 512 B (retail 560), same-offset 273153 -> 275759 (above published 273475). Portal skip test is `distance > 0.0f` (retail `je`, NaN not skipped; the old `!(distance <= 0)` was a jp form). Open 48 B: retail evaluates the view distance dot product a second time for the `<= -0.125f` test (no spill, 47 B), ours CSEs it into `fst [esp+0x18]`; writing the expression twice via a macro still CSEs (probe), and `distance` through the R_IsPortalOccluded/R_PortalBehindAnyPlane calls is not reloaded. Retail also passes the cell in ecx to R_AddCellCullGroups (ours eax). R_PortalQueuePush: retail takes its argument on the stack (frame pushes ebp,esi,edi), ours takes edi; `static` did not change it (probe).
2026-11-11 r_rendercmds order (gfx/w-cmds): emission follows definition order within a preprocessor-free span, so the lone #define RC_FIRST_NONCRITICAL was hoisted to the top and retail_order-style sorting applied (keys from retail_functions.tsv symbols, R_AddFrontendCmd 10020ca0, R_UpdateEffectsBolt 10020cb0, NonBolt 10020cc0 from the retail thunks). R_UpdateGfxEntityBoundsCmd (retail 10020cd0, Mac name R_UpdateXModelBoundsDelayed in r_rendercmds.c) moved from r_scene.cpp into r_rendercmds.cpp. Internal drift now -3776 const InitRenderCmds..Process and -3760/-3776 EndOfList..AllocViewParms and DrawStretchPic..LightProperties (was -3744/-4864/-8688/-3472 scrambled). Prototype block at file top does NOT set order. r_scene.cpp cannot take the same prototype hoist (types declared later). Open: R_ProcessFrontendCmdInternal 10020be0 retail uses stack args (cdecl push ecx/ret) and 153 B plus a 32 B switch table; ours is register-passed 144 B. Probe 1: non-static definition, unchanged. Deferred. Retail 21980/219d0/21a60 hold three unnamed dead command writers (ids 6/7/8, custom regs); no name evidence, deferred.
2026-11-11 r_outdoor (gfx/w-cmds): axis loops written `axis != 3` (probe 1, not `< 3`) stop the compiler unrolling them: R_ComputeOutdoorBounds 512 -> 329 (retail), R_ComputeOutdoorScale 192 -> 82, R_ComputeOutdoorLookupMatrix 208 -> 150, all three now match retail sizes. r_outdoor internal drift -3872/-3552 -> const -3872 (Trace..TexelToWorld). Remaining: R_GenerateOutdoorLookup 211 vs 201 (fistp bias form, see 2026-11-06). Same-offset 273472 -> 272790.
2026-11-11 r_rendertarget (gfx/w-cmds): internal drift -4256/-4240/-4000 -> const -4560 (same-offset 272790 -> 272618 after r_outdoor 272790; main 273475). Retail keeps out-of-line copies of inline code, orphans with no callers: 10022a50/10 (mov eax,&dx.renderTargets[0]; jmp R_InitFrameBuffer), 10022b00/46 (RenderTargetImage + Image_TrackTexture(3,fmt,w,h,1), width/height unsigned short), 10022b30/89 (Fullscreen image init, calls 10022a60 out of line), 10022cd0/71 (frame-buffer format log). Names UNCONFIRMED. Probe 1: macros for Cookie/Fullscreen: ShadowCookie bodies became ambiguous in the binder (both hit 22b90 and 22c30), checkpoint loss, reverted. Probe 2: R_InitRenderTargetImage `static inline` (not __forceinline) makes the Fullscreen standalone call it (226 -> 89 = retail). Probe 3: R_InitTrackedRenderTargetImage helper replaces the Cookie helper (standalone 156 -> 46 = retail), cookie fns written out. GetDesktopExtent has no retail standalone: inlined into R_GetFrameBufferExtent. R_InitRenderTargets 2102 unchanged.
2026-11-11 r_scene retail order (gfx/w-cmds): retail_order.py reports 0 moved here (the #pragma intrinsic(tan) pair splits the runs), so definitions were reordered by script to retail order incl. R_AddDrawSurf after UpdateFrameFog, R_AddXModelSurfaces after R_AddBModelSurfaces (retail 10024680/286, the layout row 101a5a30 is the data table), R_SetViewParmsForScene/R_SetLodOrigin after R_ClearScene. Build green, same-offset 272618 -> 272719. Internal drift -5488..-4816 not yet constant. Retail gaps, unnamed (names UNCONFIRMED): 10023670/77 and 100236c0/77 (byte colour unpack RGBA / BGRA, no callers), 10023710/30 (entity index from sort key), 10023730/36 (material from sort key via 101d0b08), 10023760/13 and 10023770/29 (zero 13 / 29 dwords), 10024280/46 (reads 101ce814), 100242b0/46, 100242e0/32 (matrix helpers), 10024310/102 = R_DecomposeSort (Mac r_scene.c order), 10024400/21, 10024420/25 (call R_AddDrawSurf with esi=0x1f), 10024440/25 (swap two dwords), 100247b0/30, 100247d0/32, 10024a30/9 (push eax; call R_AddClearCommandsForFrameBuffer), 10024a80/14, 10024c60/29. Size gaps in ours: CopyRef 129/128, R_AddDrawSurf 108/117, RenderSceneDepth 422/456, AddXModelSurfaces 293/286. Constant drift for r_scene needs all of these.
2026-11-11 r_material retail slot map (w-imgload2, bound = ours known): retail order is RegisterLiteral 16390, [16430/11 helper], RegisterString 16440, ClearStringTable 16540, [16560/39 string hash &0x3ff, esi arg], [16590/35 hash &0x1f, edx=len], BuildVertexDecl 165c0, BuildVertexDecls 16740, AllocVertexDecl 16780, Compare 16890, FindTechniqueSlot/FindTechnique/SetTechnique 168e0.., [169b0/1 ret], ClearTechniqueTable 169c0, TechniqueSet group 169e0.., [16a80/1 ret], ClearTechniqueSetTable 16a90, StateMap group 16ab0.., [16ba0/1 ret], ClearStateMapTable 16bb0, [16bd0/49 hash helper], FindShaderSlot 16c10.., SetShader 16cf0, [16d40/23, 16d60/69 shader release/create helpers], ReleaseShaders 16db0, ReloadShaders 16df0, Sort 16e70, AddToTable 16ed0, Duplicate 16f30, [16fe0/51 default-material register helper], IsDefault 17020, FindHashSlot 17050, [17100/232 register core], RegisterRawImage 171f0, FindRegistered 17250, [17290/29], R_RegisterRawImage 172b0, [172d0/33], GetMaterialName 17300... Ours is in a different order (Clear* tables after Compare, Compare after Sort etc.) and has none of the ~12 helper slots out-of-line; they are LTCG-inlined in ours. Needs per-helper naming (no reference names found) and a reorder; not started. r_init R_ResetGamma name marked unconfirmed.
2026-11-11 r_material retail order + helper slots (w-imgload2). Added (all names unconfirmed unless noted; PINNED retail addr/size in source comments): ClearLiteralTable 10016430, HashName1024 16560, HashStreamRouting 16590, three empty Release*Table slots 169b0/16a80/16ba0, HashShaderName 16bd0, ReleaseShader 16d40, ReloadShader 16d60, ClearShaderTable 16e50, DuplicateDefault 16fe0, ForEachRegistered 172d0 (uncalled in retail), InitRawMaterial 173a0, NoOp17460, ClearAll 175f0, ReleaseDeviceObjects 17620, ReloadDeviceObjects 17630, ReloadTextureImage 17710 (tail call to Image_UpdatePicmip, Mac name, added to r_image.cpp at 1000d3f0/82), plus Image_GetPicmip use. R_ApplyPicmip now calls Image_UpdatePicmip (retail inlines it); unsigned slot counters in ForEachRegistered/R_ApplyPicmip match the retail loops (R_ApplyPicmip now 100% same size). r_init R_Shutdown/R_RecoverLostDevice call the new Material helpers (inlined by LTCG). r_material internal drift six values -> two (-0x350, -0x340 after Material_Register). Open: Material_Register is 145 B, retail 144 (retail pushes esi only after the found check). Probes on InitRawMaterial (local rawMaterial var: worse, extra pushes), reverted.
2026-11-11 Material_Register 145 -> 144 B (retail 144) with the load path inside `if (!found) {...}` and the found lookup last: retail pushes esi only after the found check, which the original early-return form did not reproduce. r_material internal drift now one value (-0x370). Probe 1 of 3, kept.
2026-11-11 retail_order.py gap: fn_name() returned "__declspec" for `__declspec(noinline) T name(...)` definitions, so those functions were treated as unbound and glued to their predecessor, which made the tool report "0 moved" on r_material_load_obj and r_model. Fixed (strip __declspec(...) first). Re-run: r_material_load_obj 47 and r_model 27 definitions moved to retail order; gate green; same-offset 272955 -> 273009. Drift spread: r_model six values within 352 B (was 5800 B); r_material_load_obj still six values (-2752 .. -960). Both still need helper slots between bound neighbours (r_material_load_obj gaps: 352 B after ParseRuleSetConditionTest, 528 after AllocRuleSet, 928 after FixupAlphaBlend, 912 after ParseConstantArrayOffset, 2576 after DefaultShaderArgument, 3040 after LoadPassTexCoordDx7, 2272 after TechniqueTypeForName; r_model: 2608 after R_CalcSceneEntityPose, 1936 after R_SkinVectorSse, 592 after R_SkinRigidSurface, 1040 after Material_UsesDx7GridLighting, 1728 after R_GetSceneEntDObj). Many of those gaps are our own unbound functions of the wrong size, not missing slots; not yet split.
2026-11-11 r_material_load_obj match map (mnemonic-sequence similarity of each unbound function against every retail function start in 10018250..1001c900; ratio 1.00 = same code). Ours -> retail start (ratio, ours/retail instruction count): ParseStateMap 10018bf0 1.00, LoadStateMap 10018d60 1.00, LoadCachedStateMap 10018e80 1.00, LoadPassStateMap 10018ee0 1.00, ParseSamplerSource 10019620 1.00, ParseConstantSource 10019ca0 1.00, ParseShaderArgument 1001a030 .96/69v68, ParseCodeConstantSource_r 10019a80 .94/214v198, CreateShader 1001a4c0 .93, LoadPassTextureStateDx7 1001b270 .91, LoadPassSamplerDx7 1001ad20 .88, ValidateTechniqueDx7 1001c3c0 .88, LoadTechniqueSet 1001c010 .87/160v171, LoadPassShader 1001a810 .85/73v85, LoadTechniqueDx7 1001ba70 .85/165v180, CodeSamplerSource_r 100194f0 .84/107v108, LoadPassVertexShader 1001aa00 .82, CacheShaderText 1001c7f0 .99, LoadCachedTechnique 1001bde0 1.00, LoadCachedTechniqueSet 1001c240 1.00. Worse: ParseRuleSet 100188e0 .63/162v179, SetPassShaderArguments 1001a920 .70/97v90, LoadPassPixelShader 1001aa50 .62, LoadPassDx9 1001aaa0 .70/37v32, LoadPassOptionsDx7 1001acb0 .43/30v35, LoadPassSamplersDx7 1001b360 .64/167v214, LoadPassStagesDx7 1001b670 .49/92v98, LoadPassDx7 1001b7c0 .79, LoadTechniqueDx9 1001b810 .71/173v187, FixupBinary 1001c4e0 .75, LoadBinary 1001c740 .78/69v65, ValidatePassArguments 1001c2f0 .57, ValidateTechnique 1001c400 .76, ParseRuleSetCondition (retail 185b0, 111 instr v ours 198), ParseShaderArguments and DefaultShaderArgument both ~.5-.6 against retail 1001a0e0 (307 instr), PreloadShaderText unmatched. Retail has ~15 tiny stubs (ret / ret N) at 10018320, 10018330, 10018340, 100193f0, 1001a790, 1001a7a0, 1001ab40, 1001ab50 and a 10-instruction 32 B function at 10019780 that ours lacks; ours ParseEmptyFunctionCall/SetPassOptionDx7/InitPassOptionsDx7 have no retail match yet. Unbound functions were moved by this map (39 definitions), gate green, same-offset 272899 (273009 before; structure closer, bytes not yet).

# r_material_load_obj ParseRuleSetCondition/ParseRuleSet - 2026-11-11 (gfx/w-imgload2)

Probe 1 (kept): Com_Parse -> Com_ParseInternal at the three token reads (ParseRuleSetCondition x2, ParseRuleSet x1). Retail inlines the unget check + Com_ParseExt(text,1) there. ParseRuleSetCondition 192 B -> 352 B span equal to retail, ParseRuleSet span equal to retail (608). The 2026-11-07 "non-source-fixable" note is superseded: sizes now match. r_material_load_obj drift -2304 -1824 -1024 -992 -816 -784. same-offset 273070.

# r_material_load_obj shader/pass region - 2026-11-11 (gfx/w-imgload2)

- Material_ParseShaderArguments (1001a160) and Material_LoadPassShader (1001a810): Com_Parse -> Com_ParseInternal (retail has the inline unget check + Com_ParseExt(text,1)). Sizes 794 -> 856 and 211 -> 266, both equal retail; bytes still differ in register choice (retail keeps table in ebx, text in ebp). Kept.
- Reordered ours to retail order: VertexShader, PixelShader, LoadPassDx9, ParseEmptyFunctionCall (1001aaf0), SetPassOptionDx7 (1001ab40), InitPassOptionsDx7 (1001ab50), then ParsePassOptionDx7. Region 1001a0e0..1001ab70 span now short only by the three unreferenced retail functions 1001a790 (7 B, store of vtable 101948ec), 1001a7a0 (1 B ret) and 1001a7b0 (84 B, cache lookup + CreateShader + cache store, no caller anywhere in the image); no name evidence, not added.
- Material_LoadPassOptionsDx7 (retail 1001acb0, 91 B vs ours 75 B): retail keeps the Init loop as a real loop over the 5-entry table (xor eax; mov edx,[eax+10190254]; add eax,8; cmp eax,0x28); ours folds it to five constant stores. Probe 1: extern const decl before the table. Probe 2: extern decl early, table definition moved to end of file. Both: still 18 B Init / 75 B (LTCG sees the initializer). Not tried: non-const table (would move it to .data, wrong section). Open.
- Material_CreateShader: 3 B short only because retail has FNCLEX where ours calls _clearfp (known, see earlier _clearfp entries); stack slot offsets differ.

# r_material_load_obj Dx7 sampler/stage + technique loaders - 2026-11-11 (gfx/w-imgload2)

- Material_LoadPassSamplersDx7 (retail b360, 764 B) and Material_LoadPassStagesDx7 (retail b670, 320 B): Com_Parse -> Com_ParseInternal at 4+1 token reads. 546 -> 801 B and 283 -> 345 B; retail inlines the same five parse sites, so the body now matches instruction for instruction except register choice (retail keeps samplerIndex in bp and text on the stack, ours spills samplerIndex) and a setne/test pair retail keeps around Material_MatchToken. Kept (drift -1904 -1424 -928 -896 -816 -784, same-offset 273465).
- Material_LoadTechniqueDx9/Dx7/LoadTechniqueSet: probe 1 = Com_Parse(&text) -> Com_ParseInternal(&text). Sizes 520/509/498 -> 600/589/557 against retail 588/569/543: overshoot, reverted. The retail gap (68/60/45 B) is not the loop token read.
- Retail 1001b300 (63 B: two calls to 1001b270 with "rgb"/1 and "a"/2, stage bits zeroed) and 1001b340 (19 B: calls 1001ad20) have no caller in the image; not added (no name evidence).

- Material_LoadTechniqueDx9/Dx7/LoadTechniqueSet, token read -> Com_ParseInternal (retraced): Dx9 520 -> 600 (retail 588), Dx7 509 -> 589 (569), Set 498 -> 557 (543). Remaining diffs are register allocation: retail keeps error in bl and count in bp (Dx9), ours keeps name in ebp and spills error to the stack.
- Material_LoadTechniqueSet probe 1 (kept): one shared Com_MatchToken call through a `separator` variable (":" on the label path, ";" on the technique path), matching retail's shared call site (1001c194). 557 -> 565 B (retail 543), same-offset 273465 -> 273634. Probe 2: `static` on Material_LoadTechniqueSet to get retail's register-passed name (retail does mov ebx,eax): no change, reverted.

# r_material_load_obj validators - 2026-11-11 (gfx/w-imgload2)

- Retail has out-of-line copies 1001c290 (34 B, constants[].name == name, count at +0x36, stride 0x14), 1001c2c0 (34 B, textures[].name == name, count +0x34, stride 0xc) and 1001c4a0 (60 B, loop over 34 techniques calling the technique validator with set->name). None has a caller: the image only holds the inlined copies. Added Material_HasConstant (KisakCOD name; there it compares hashes), Material_HasTexture and Material_ValidateTechniqueSet (names unconfirmed), used by Material_ValidatePassArguments and Material_FixupBinary. Bodies reproduce retail: ValidatePassArguments is 196 B = retail, HasConstant/HasTexture auto-bind at 1001c290/c2c0, ValidateTechniqueSet 60 B, FixupBinary back to 601 (retail 603). `return Validate...() != 0` in FixupBinary costs +27 B (setne); `return Validate...()` does not. ValidatePassArguments moved before ValidateTechniqueDx7 (retail order). same-offset 274317 (+842 over gfx/main 273475).
- Not added, no caller and no name evidence: 1001a790, 1001a7a0, 1001a7b0 (pass-shader area), 1001b300, 1001b340 (stage helpers), 1001c8a0.

- Material_CodeSamplerSource_r (retail 100194f0): Com_Parse -> Com_ParseInternal; the body then matches retail instruction for instruction except the shared match tail. Kept: drift -1216 -1184 -848 -816 -752 -736, same-offset 275234.
- Material_LoadBinary (retail 1001c740, 171 B vs ours 183 B): retail defers stack cleanup after ri.FS_FCloseFile/FS_Read into one `add esp,0x1c` / `0xc`; ours cleans up after each indirect call. Source statements are the same; no probe found yet.
- Material_CodeSamplerSource_r (347 B vs retail 303): retail loops back to the "." match at the loop top with one jmp and no entry jmp; ours rotates the loop and duplicates the match call plus failure epilogue (+44 B). Probe 1: while(MatchToken) -> for(;;){ if(!MatchToken) return 0; ... }: byte-identical output, reverted.

# r_model order - 2026-11-11 (gfx/w-imgload2)

- R_ReleaseModel (retail 10020330, 30 B) and R_ReleaseAllModels (10020350, 21 B) sit after R_DObjReplaceMaterial and before R_OptimizeModel (10020380), not after R_FinishLoadingModels. Moved in r_model.cpp; the 1001d8c0..1001d8f0 span now equals retail (48 B). Drift groups unchanged (-2416 -2304 -2288 -2256 -2096 -2064: uniform shift), same-offset 275235.
- r_model size table vs retail (ours -> retail): R_SkinXSurfaceBlendedSse 575/552, R_BlendSkinPosition 104/337 (ours is a different body split), R_SkinXSurfaceBlendedDx7Sse 399/408, R_PreSkinXSurface 336/347, R_PreSkinStaticSurface 451/479, R_SkinXModel 906/886, R_SkinSceneDObj 835/766. Unbound retail bodies not in ours: 1001da80 (985 B), 1001de60 (959 B), 1001e260 (310), 1001e3a0 (151), 1001ec20 (324), 1001ed70 (137), 1001ee00 (105), 1001f030 (195), 1001f5b0 (84), 10020530 (33). Not started.
2026-11-11 r_dpvs (w-dpvshead, after merging gfx/main e18c3986): R_AddVisibleSurfacesInCell now 240 B = retail (startSurfIndex hoisted into a local in the flat loop). Probes not kept: R_AddCullGroup same hoist 192 -> 256 B (retail 224, extra spill; reverted); R_PortalQueuePopMin using the global count and a while loop 192 -> 176 B (retail 160, retail reloads the count after node stores, ours keeps it in a register; same-offset fell, reverted). Same-offset 274772 on merged base (gfx/main 275235): not above the bar; sizes still short: R_FrustumClipPlanes 48, ProjectPortal 16, SetupOccludersForCell 16, AabbTree 16, AddCullGroup 32, VisitPortalsForCell 48, PopMin +32, PortalClipPlanes +48.
2026-11-11 r_screenshot (gfx/w-cmds): definitions put in retail order (layout/bind, unbound glued), R_TakeScreenshotJpeg as `static __forceinline` leaves the standalone copy retail has at 10026240/78 while ScreenShotCmd stays 567 (probe 1 plain `inline` un-inlined it into the call: 512, worse). Retail 100259a0/363 is R_DownsamplePixelData (frame 0x44, bias double at [esp+0x28]; ours 369, frame 0x38), 10025d10 is R_ResampleImage (calls 100259a0). Internal drift const -3472 from Filename through Jpeg; -16 after Downsample (6 B too long), then missing orphans: 10026760/65 (capture tail: GetFront+Flip+gamma), 100267b0/46 (TGA header init), 10026f60/~100 (R_GetDirForCubemapPixel copy), still open. r_sky already const (-3664). r_shadowcookie order already retail; drifts -3776/-3744/-3600/-3728 need per-function size work, not started.

## 2026-11-12 smodel/utils offset pass (gfx/w-smodel)
- retail_order --across --write: no-op on r_staticmodel, r_staticmodel_load_obj, r_staticmodelcache, r_surfbounds, r_texturemem; r_utils moved 2 definitions (drift 4 values -> 3).
- r_staticmodel_load_obj R_AddStaticModelToCell: swapped parameter order to (smodelInst, cellIndex, world) to get retail registers (eax=cellIndex, ecx=inst). No size change; build still pushes ebx/edi and is 3 B bigger. Drift steps (16 B each) at R_FilterStaticModelIntoCells_r (build 274 B vs retail ~268 B, ends 0x1002a35c) unresolved.
- r_staticmodelcache: R_SkinCachedVertices (PINNED 1002adb0) is 830 B vs retail 784 B max (R_LightCachedVertex at 1002b0c0); not probed yet.

2026-11-11 R_CopyRefEntityToScene 129/128 (gfx/w-cmds): retail 10023780 passes material in eax, entIndex in ecx, 31 in esi, &surface on stack, into R_AddDrawSurf 10024380 (117 B); ours passes entIndex in eax, material in ebx. Probe 1: swapped the first two R_AddDrawSurf parameters (entIndex, material, ...) at all 6 call sites. Result: CopyRef 126 B (worse, different prologue), R_AddDrawSurf still 108 B, same-offset 273920 (below the 275239 bar). Reverted. Next: the retail R_AddDrawSurf body also differs (push ebp/pop ebp around the r_ dvar load, entIndex-0x1000 via add ebx,0xfffff000 after the dvar test), so a source change inside R_AddDrawSurf (e.g. entIndex-2048 computed per branch) is more likely the lever than parameter order.

2026-11-11 R_AddDrawSurf body probe (gfx/w-cmds): changed `(unsigned int)entIndex - 4096` to signed `entIndex - 4096` in the fx_sort branch. Build exited 2 with an empty log (not a source verdict, not measured); reverted. Still open. Committed d75ca34e (uncalled retail copies): R_DecomposeSort 96 B (retail 102), R_AddDrawSurfLmap31 21 (21), R_AddWorldSurfaceDrawSurf 27 (25), R_SwapDrawSurfs 25 (25); same-offset 274641.
# rb_light/rb_shade/rb_sky/rb_imagefilter/rb_imagetouch retail_order (2026-11-11, w-rblight)
retail_order --across --write: only rb_shade moved (4 defs); the other four were already in retail order.
rb_shade drift: -7424 step gone, new -6192 step appears (5 steps, was 5). Same-offset 275244 (bar 275239).
Remaining drift: rb_light -6160 -6096 -6064 -6000 -5808 -5376; rb_sky -8064 -7552; rb_imagefilter -5056
(non-/GL emits 538 vs 543, see above); rb_imagetouch -5424. No size probes run (time limit).

2026-11-11 gfx/w-front2: r_fog helpers 1000bae0/32 (R_PackFogColor) and 1000bb00/16 (R_CallArchiveProc) added as static __forceinline, used by R_SetFog / R_ArchiveFogState; both emitted standalone at the retail slots, r_flares/r_fog/r_dvars now one drift (-160). r_font: retail has two uncalled copies after R_DuplicateFont, 1000bf20 (empty, 1 B) and 1000bf30 (registeredFontCount = 0, 11 B); added as R_FontNoOp / R_ResetRegisteredFonts; r_font now constant -144. Same-offset 274087 (fog step), 274943 (font step); below the 275244 bar. r_image gaps are the already deferred 1000c8e0 / 1000ccb0 / 1000ccf0 helpers (no name evidence). r_dpvs not touched.
2026-11-11 gfx/w-front2 r_image: added Image_HashBucket (1000c8e0, uncalled retail copy of R_HashAssetName & 0x7ff) after R_GetMinSpecImageMemory; lands at retail address, r_image drift now -96 +0 +32, same-offset 275431. 1000ccb0 (Hunk alloc using a global read at address 0x20, literal copy) and 1000ccf0 (Image_Release then call of ri import 0x101d49e0) still deferred: no name or body evidence.
2026-11-11 R_AddDrawSurf probes 2-3 (gfx/w-cmds, after merging gfx/main d883dd2c): the earlier "exit 2 empty log" was a paren typo in the signed probe (r_scene.cpp C2143), not a compiler verdict. Probe 2: entIndex + 0xfffff000u computed inside the fx_sort branch, material index hoisted. Probe 3: ent/mat locals hoisted before the test. Both build green with identical output (ours: entIndex on stack, surface in ebx, 112 B in objlist; retail: material eax, entIndex ecx->ebx, lmap esi, surface on stack). Source shape does not change the LTCG register convention. Reverted. 3 probes used on this function; DEFER.
# rb_light: move RB_ShowLightVisCachePoints to retail 10035cd0 (2026-11-11, w-rblight)
Retail 10035cd0..10035f6d (669 B, calls GridVisLogIndex 10035c40) is Show; ours is 607 B. Moved it (move only,
no __asm line touched, source_coverage hash refreshed) between RB_GridVisLogIndex and RB_FindGridPoint.
Internal drift span 784 -> 352 B (-5552 -5488 -5456 -5392 -5376 -5200), same-offset 275165 (below 275244: not landable alone).
Still missing: Show is 62 B short; retail 10035f70 (58 B, packs x/y/z grid key into 2 outputs, LTCG regs, name unconfirmed) has no body;
RB_GetLightingAtPoint still 776/784. No size probes (time).

# rb_light: 58 B key-pack at 10035f70 (2026-11-11, wrl)
Retail 10035f70..10035fa9 (edx=x, eax=y, ecx=z, two pointer outs) = RB_FindGridPoint's key packing as its own copy. Added
RB_PackGridKey (Name unconfirmed, PINNED 10035f70/58 B, layout row added); body 58 B + pad to 64 as retail.
Probe 1: static __forceinline helper used by RB_FindGridPoint: copy emitted at the end of rb_light.obj (+81632) and
FindGridPoint lost its checkpoint (call, not inline). Probe 2: extern helper called by FindGridPoint: slot right, FindGridPoint
still lost the checkpoint. Kept: extern uncalled copy, FindGridPoint keeps its own inline expression (checkpoint retained).
Drift span still 352 B (-5488 -5424 -5392 -5376 -5328 -5136): the 6 values shifted by +64 for the helper, Show still 62 B short.
Show probe 1: "origin - -131072.0f" instead of "+ 131072.0f" for the center cell (retail uses fsub): no size change.
Retail Show also builds the three (x-4096)<<5 / (z-2048)<<6 floats before the x bounds test (hoisted); ours builds them later.
Same-offset 274181 (bar 275244, not landable alone). rb_sky -8000 -7488 not touched (time).

# rb_light: RB_ShowLightVisCachePoints to retail size (2026-11-11, wrl)
Retail hoists a vec3 origin initialised from the centre cell before the loops; z centre is I_ffloor(z - -131072.0f) >> 6
(fsub qword), dz loop is dz <= 1. Source: origin declared once outside the loops, centre-cell init, I_ffloor, <=.
Show now 184 insns = retail; one register-load order diff remains (not a size diff). Same-offset 275037 (bar 275244).
rb_state order (w-state): RB_UpdateViewportConstants moved after RB_PopMatrixStack (retail 1003e690) and RB_ChangedWorldMatrix after RB_InitImages (retail 1003de30). Drift steps -6960/-6976/-7088 collapse to -7312..-7808. Probe: FloatAsInt as a #define macro (to drop the 16 B standalone copy) lost the RB_ChangeState_1 match (gate red, 273702); kept the static inline. Retail thunks 1003e220 (64 B projection copy then jmp 1003e130), 1003ec20/1003ec30 (esi=0 calls to 10038430/100384a0) have no direct callers (scan of E8/E9 in .text).

2026-11-11 gfx/w-logfog (rb_logfile / rb_fog / rb_state):
- RB_TechniqueName (retail 10037930/304) sits between RB_LogPrint and RB_LogBlend: moved from rb_shade.cpp into rb_logfile.cpp (non-static, layout row re-pointed). rb_logfile now one drift (-5664 at that build). Same-offset 277270 -> 277266 (drift step only).
- rb_fog +64896 step: R_ConvertPackedColorToFloat was a duplicate of r_scene's Byte4UnpackBgra (retail has ONE copy at 100236c0, called by RB_SetIteratorFog). Removed the rb_fog copy, rb_fog calls Byte4UnpackBgra (made noinline, retail calls it). rb_fog now one drift (-5296). The file is 80 B shorter, so every later object moves -80 and same-offset reads 276911 (the old duplicate was masking real misalignment).
- RB_ChangeState_1 "32 B short" was not in the function: retail 1003d210/29 is an uncalled out-of-line copy of the texture-arg decode (table 10190860, |0x10 on bit3, |0x20 on bit4). Added RB_DecodeTextureStageArg (static __forceinline, Name unconfirmed), used by RB_ChangeTextureStageState: same-offset 277269, rb_state drift steps +32.
- RB_ClearAllStreamSources: retail 1003edb0 is 50 B, ours 50 B (no gap). The 62 B function at 1003ee10 is a Vec3 epsilon compare (not rb_state; no owner).
- RB_UpdateViewportConstants (1003e690, 366 B vs 346): x87 scheduling and frame 0x34 vs 0x28, 41 diffs; not probed again (see 2026-11-06 / 2026-11-09 entries).
- RB_ChangePixelShader/VertexShader/VertexDeclaration/SetFVF/DrawIndexedPrimitive (10038430..100386b0) are physically between rb_logfile and RB_SetIndexData, Mac rb_state.c has none of them: moved to rb_shade.cpp ahead of RB_SetIndexData.
- rb_state reorders: FloatAsInt definition moved to the end of the object (standalone copy no longer before RB_ChangeState_1; gate stays green, ChangeState_1 still matches), RB_DecideDefaultSamplerState at retail 1003d840 (between ChangeGenTexCoords and SetAnisotropy), RB_GetActiveCodeMatrices at 1003de10, RB_InitSceneViewport at 1003e610. Added RB_SetEntityWorldMatrix (Name unconfirmed, PINNED 1003dde0/44: MatrixSet44 on the current world matrix + RB_ChangedWorldMatrix(scale); uncalled in retail, emitted here as a plain function so the convention differs). Same-offset 277359 at that step.
- Still open in rb_state (retail small functions with no callers or inlined copies): 1003e220/64 (copy 16 dwords into codeMatrixStack[level] then jmp RB_ProjectionMatrixChanged), 1003e630/80 (viewport getter: returns bool, fills 4 ints from 10766724 ? 1076671c/10766720 : backEnd 1072dde0), 1003ea20/16 (s_viewportBehaviorForRenderTarget[dxState.renderTargetId] getter), 1003ec80/36 (loop SetSampler(i, dxState sampler byte, 101d1b08) x16), 1003ec20/30 (esi=0 calls to ChangePixelShader/VertexShader), RB_UpdateViewportConstants 346/366 (x87), RB_ProjectionMatrixChanged 227 vs 220, RB_SetMatricesForView 371 vs 364.
- Final gfx/w-logfog step (same-offset 277946): the 1003dde0 copy is Mac's RB_SetWorldMatrixForEntity (renamed), added Mac-named uncalled retail copies RB_SetProjectionMatrix (1003e220), RB_GetViewport (1003e630, bound), RB_BindDefaultImages (1003ec80, same body as RB_BindWhiteImages). rb_state drift now -7712 -7648 -7632 -7584. Remaining rb_state gaps: 1003e270/40 (copy 16 dwords to global 10764518 and zero 4 bytes at 1072e980; no name), 1003ea20/16 (viewport behaviour getter), 1003ec20/30/40 (esi=0 thunks to ChangePixelShader/ChangeVertexShader/SetFVF), RB_UpdateViewportConstants 346/366, RB_SetRenderTarget 486/480.

2026-11-12 w-sky rb_sky: RB_SunSpriteScreenFraction (1003b310/407) lived in its own rb_sunsprite TU; retail has it between Billboard and Trace inside rb_sky. Moved it, rb_sunsprite.cpp dropped (tus.txt). Same-offset 277755. RB_TessSunBillboard probe 1: per-component xyzw stores instead of memcpy(16) per vertex: size 543 -> 594 (retail 580), no more ebx/ebp pointer temps, same-offset 279368. Kept.
2026-11-12 w-sky RB_TessSunBillboardDx7 probe 1: z -= 0.001f fused per vertex instead of a separate loop: size unchanged (512, retail 496), same-offset 279367. Reverted.
2026-11-12 w-sky rb_imagefilter: retail RB_GenerateGaussianFilter2D = 10034fe0/448 B (ours 252): inner ix loop unrolled, 5 strength-reduced tap pointers spilled to stack, outer loop steps a byte index by 4 to 8. Probe 1: explicit taps[][] element stores instead of Vector4Set: still 252 B. Reverted; Chain 351a0/543 (ours 538), then SetFilterConstants slot 353c0. Open.
2026-11-12 w-sky rb_imagefilter: retail 10035430/80 (pass target select, ecx=filter, esi=index, tail-jumps RB_SetRenderTarget) and 10035480/1 (empty) were missing; added RB_BindFilterPassTarget + RB_FilterNoOp as uncalled copies (shared macro with RB_ApplyFilterPasses). Helper 78 B. Same-offset 279684, rb_imagetouch drift -5728 -> -5648.
2026-11-12 w-imgobj2 r_image_load_obj head/tail: retail 1000f0b0..1000f2a0 = 7 math.h/com_math copies (acos, atan2, fabs, acosf, atan2f, fabsf, I_fabs), Vec2Multiply, VectorAdd, an unnamed byte setter (1000f160/20) and the shared R_QuantizeCachedColor body (1000f180/285, called from r_image_load_obj, r_staticmodelcache, rb_backend). Restored I_fabs in GetLightGridWeightsForVector, VectorAdd in the cubemap loop, R_QuantizeCachedColor as a gfx.h inline (one COMDAT, lands in r_image_load_obj), Image_BuildWaterMap moved here per Mac (10010ae0/68, no category check; r_image 1000d0f0 is now R_RebuildLostImage, name unconfirmed). Object drift -864/-944 -> one constant -512; same-offset 279684 -> 279707. The inline in com_math.h trips source_coverage's assembly hash lock (also on rb_backend.cpp): use gfx.h.
2026-11-12 w-scene3 r_scene: the 10023670..10024440 gaps listed above were already restored on gfx/main; the real remaining gaps were 100245e0/30 (renderer!=2 && sc_enable), 10024600/5 (jmp qsortDrawSurfs), 100247b0/30 (world && cells -> R_AddWorldSurfacesDpvs tail jump), 100247d0/32 (zFeather && rt6 ? 0x18 : 0x15), 10024a80/14 (!dx.multiSampleQuality), 10024c60/29 (renderer!=2 && r_dlightLimit, bool), 10025690/46 (R_RenderScene options setup). Added all as "Name unconfirmed" helpers; the four with callers are used by R_GenerateSceneCommands / R_RenderSceneNormal / R_RenderScene (caller bytes unchanged). 100245e0 needs the early-return int shape (&& form gives 33 B with mov eax,1); now byte-identical. 10024c60 early-return bool: 30 B in the 32 B slot (ours zeroes eax first), size OK.
2026-11-12 w-scene3 R_DecomposeSort probe 1: test `sortValue & 0x80000000` (held in edx) instead of `(int)sortValue >= 0`: 96 -> 102 B, byte-identical to retail 10024310. Kept.
2026-11-12 w-scene3 R_CopyRefEntityToScene probe 1: sceneEnt pointer computed after the entity copy: 129 -> 128 B (retail size; scheduling still differs). Kept.
2026-11-12 w-scene3 R_RenderScene probe 1: floatTime from scene.def.time (retail reloads the global with fild [abs]) instead of refdef->time: 368 -> 371 B, retail size; only an eax/ecx swap left near the end. Kept.
2026-11-12 w-scene3 R_AddClearCommandsForFrameBuffer probe 1 (96 B, retail 97: retail copies the R_GetClearColor result to edx before the push): pass R_GetClearColor(color) straight as the argument. The call moves after the pushes and the copy is still missing. Reverted. The same missing copy sits in the inlined copy in R_RenderSceneFullbright (448, retail 451).
2026-11-12 w-scene3 R_GenerateSceneCommands probe 1 (384 B, retail 386; retail keeps dynamicShadowType in edi, ours on the stack): set dynamicShadowType = 0 in an else branch instead of at the declaration. Output unchanged. Reverted. After the revert, with the CopyRef/AddClear/rename edits in, the function builds at 386 B (retail size, tail differs: retail ends in a jmp). Its size flips on unrelated edits, so treat it as a tie.
2026-11-12 w-scene3 R_RenderSceneDepth (432 B slot, retail 456): this is an inlining decision, no probe spent. In branch 1 (zFeather) retail inlines R_BeginDrawGroupLoop and calls R_EndDrawGroupLoop out of line; ours calls both out of line. Branch 2 inlines both in each build. The draw-group bodies live in r_splitscreen.
2026-11-12 w-mat3 r_material head (retail 10016240..10016390, 0x150 B, all uncalled): Vector4Compare copy 10016240/67 (from Material_RegisterLiteral using it; needs com_math.h), two 1-byte ret bodies 10016290/100162a0, Material_Alloc 100162b0/11 (Mac name), shader create helper 100162c0/198 (string-proven params mtlShader/shader->vs/ps; MaterialShaderPtr union named per Mac STABS). Added all but the two ret bodies: .text +0x130, r_material drift -1168 -> -864 (r_marks -784), no binding lost, +2 bound. Not added: the two ret bodies match LittleShort/LittleLong (q_shared order after com_math, as in r_bsp_load_obj 100018d0/e0), but no use site in r_material.cpp can be confirmed; deferred. Rest of the r_marks -> r_material step is R_MarkFragments 1637 B vs retail 1686 (r_marks, last function).
2026-11-11 r_screenshot (w-shot3, on gfx/main 4b7b29b1): took w-shot2's capture tail (10026760) and TGA header (100267b0) copies. Retail 10026a40 (7 B: xor eax,eax; jmp RB_SetRenderTarget, no caller) added as R_RestoreFrameBufferTarget (name unconfirmed) used by R_EndCubemapShot; lands at retail slot. R_GetDirForCubemapPixel (10026ab0, no caller) now used by R_CubemapLighting and R_CubemapLightingForDir: the copy is emitted at the retail slot. Drift -3488 -3264 -3152 -3136 -> -3248 -3168 -3152 (Downsample probe 3 below included), .text +240 B; same-offset 279443 (bar 279684).
- R_CubemapLightingForDir 784 (retail 816) / R_CubemapLighting 336 (retail 384) unchanged by GetDir as static __forceinline (probe 1) or extern (probe 2). Retail keeps faceIndex as an int (lea [i*9+9]; shl 2 per y row, pixels[faceIndex] via [eax+ecx*4]) and passes all 6 Lighting->ForDir args on the stack; ours turns faceIndex into a stepped axis pointer and passes one arg in a register. Open.
- R_DownsamplePixelData probe 1: color2-first + `residual += newSize - oldSize; while (residual <= 0)`: 352 B, stride still in edx. Probe 2: original residual loop + color2-first + `stride * bytesPerPixel`: byte-identical to baseline (369). Probe 3 (kept): Mac shape (color2 first, single residual, `frac` added G,B,R, then I_fround(colorScale*color0)): stride now on the stack like retail (first 0x50 B match), but ~350 B vs 363 because retail keeps the two-variable residual loop (ebx = residual+newSize-oldSize, esi = residual). Next: probe 3 with the original residual loop.
- Same-offset is noisy here: the same tree with Downsample 369 B (32 B more .text downstream) measured 276500, with 352 B 279443.

# r_model offset pass - 2026-11-12 (gfx/w-model4)
- Correction to the 11-11 size table: 1001da80/985 and 1001de60/959 are R_XModelDebugBoxes/Axes; ours already has both out of line at the same slot sizes (992/960), unbound only for registers. Not missing.
- Correction to the layout pin: R_BlendSkinPosition is retail 1001e440/104 (no callers, an out-of-line copy), not 1001e920. 1001e920/344 = R_SkinXSurfaceBlended, 1001ec20/330 = R_SkinXSurfaceBlendedDx7, 1001ed70/143 = R_SkinXSurfaceRigid, 1001ee00/105 = R_SkinXSurfaceRigidDx7, 1001e260/310 = R_TransformRigidVertex, 1001e3a0/151 = R_TransformRigidVertexDx7 (matched by body and by R_SkinXSurfaceSkinned's six call targets).
- Reordered every r_model definition to retail order by an explicit body-identified map (retail_order.py cannot place unbound functions). Hunk_AllocXModelPrecache(Coll) are 1001d810/1001d820, right after R_ConvertAnimMatToSkelMat.
- Added missing retail bodies: Mac R_ShutdownModels 10020310/21, Model_Alloc 10020370/11, R_OptimizeAllModels 100203a0/33 (same body as R_FinishLoadingModels; retail has both); out-of-line copies 1001f100/19 (XModelGetSkins(DObjGetModel)), 1001f4d0/71 (per-surface body of R_SkinXModelCmd), 1001f6e0/8 (cullState = 4), 1001ffb0/8 (cullState = 2, both byte-match), SSE splats 100203d0/e0/f0 (byte-match). .text +0x120 B (288), no r_model function changed size.
- Splat probe 1: inline splat helpers defined before R_SkinPositionSse land at their definition, not at the tail; defining them after R_OptimizeAllModels (prototypes before use) puts them at retail 100203d0. R_SkinPositionSse/VectorSse stay byte-identical.
- Still missing: 1001d800/4 (`mov eax,[eax+8]; ret`, no callers, no name) and 1001e640/31 (64 B movaps copy [eax] -> [ecx], no callers, no name).
- Remaining size residues (ours/retail slot), all register or layout: R_SkinXSurfaceBlended 336/352, BlendedDx7Sse 400/416, BlendedDx7 320/336, Rigid 128/144 (retail aligns the loop top after a jmp, bone offset re-read from the stack), R_PreSkinXSurface 336/352 (retail keeps one 4 B local and puts the rigid return block last), R_PreSkinStaticSurface 464/480, R_ConvertSurfaceBones 80/96 (retail reloads cmd each iteration; our callee keeps eax), R_SkinXModel 912/896, R_SkinSceneDObj 848/768, R_SkinSceneEnt 48/32 (frame and R_ProcessFrontendCmdInternal convention, see w-model2 probes). Not probed this pass.

# r_material_load_obj missing helpers - 2026-11-11 (gfx/w-matload)
Drift sequence -976 ... -1504 (9 steps) -> -976 -1008 -960 -912 -928 -1088 -1056 -1024 (7 steps); .text +0x1f0 (496 B). Each kept helper is the out-of-line copy of code retail inlines into a real caller.
- Kept: Material_UsingTechnique 10018340 (KisakCOD; Bool return, `!= 0` costs a setne), BufferOffset 100193f0 (KisakCOD; used by FindShaderConstant), Material_DefaultSamplerSource 10019780 (KisakCOD; auto-binds), Material_RegisterShader 1001a7b0 (name unconfirmed; find/create/set from LoadPassShader; binds, reloc diffs only), Material_LoadPassStageDx7 1001b300 (unconfirmed; StagesDx7 loop body; bytes equal retail with a bool return), Material_RegisterWaterImage 1001bcc0 (KisakCOD), Material_TechniqueSetPathFormat 1001bff0 (unconfirmed), Material_CacheShaderTextList 1001c8a0 (unconfirmed; PreloadShaderText calls it twice).
- IncludeClass is a real `class IncludeClass : public ID3DXInclude` (Mac vtable _ZTV12IncludeClass; retail vtable 101948ec = {Open 100182c0, Close 10018310}). The compiler then emits IncludeClass::IncludeClass and the empty novtable ID3DXInclude::ID3DXInclude right after CreateShader, exactly retail 1001a790/1001a7a0. The opencod2 header's struct IncludeClass is renamed away with a #define around the includes.
- Material_RegisterImage (1001bd30) + Material_FinishLoadingTexdef (1001bd70) helpers: object drift better, but the two extra Image_Register call sites changed LTCG codegen in other objects (Image_Register 96 -> 112, R_RegisterBuiltinImages 288 -> 192, Image_LoadBuiltin 528 -> 592, R_LoadSurfaces, R_LoadWorldInternal, R_LoadFont each -16); same-offset 277170 -> 269731. Reverted to the inline form. Retail Image_Register takes semantic as a byte ([esp+0xc] read with mov bl), ours declares int in r_image.cpp: fix that first.
- Material_CodeSamplerSource_r probe: while (Com_MatchToken) -> for (;;) { if (!Com_MatchToken) return 0; }: still 352 B (retail 304). Reverted. Ours duplicates the MatchToken test at the loop bottom; retail jumps back to the top.
- Material_ParseCodeConstantSource_r probe: tail recursion -> explicit for (;;) loop: 592 -> 736 B (retail 544). Reverted. Same bottom-test duplication as CodeSamplerSource_r.
- Probe 2 for both: drop __declspec(noinline), and write CodeSamplerSource_r as tail recursion like ParseCodeConstantSource_r: .text byte-identical to before (352/592). Reverted. noinline is not the cause.
- Material_LoadPassOptionsDx7 probe 3 (kept): Init loop as Material_SetPassOptionDx7(&s_passOptionsDx7[index], 0, pass) with int index != 5. The loop is no longer folded (Init 22 B vs retail 21 B, pointer induction where retail uses an index), LoadPassOptionsDx7 75 -> 90 B (retail 97). Remaining diff: retail tests `error` at the loop top, ours rotates it to the bottom. Probe limit reached.
- Still open, no name evidence: 10018320 (ret) and 10018330 (add eax,ecx) between IncludeClass::Close and UsingTechnique (32 B step at the object head); 1001b340 (19 B forwarder to LoadPassSamplerDx7, args passed through registers, behaviour unclear).
- Register-allocation residues, sizes off: LoadPassSamplersDx7 816/784 (samplerIndex spilled, retail keeps it in bp), LoadPassStagesDx7 352/336 (extra setne/test), LoadTechniqueSet 576/560 + LoadCachedTechniqueSet 96/80 (retail passes name in eax, ours on the stack), LoadBinary 192/176 (retail combines stack cleanup).

# r_utils offset pass (2026-11-12, gfx/w-utils)
r_utils order is HashAssetName, HashString, 1002c010, Cull, Convert, PickMaterial, ValidXModelName (1002c330/62), Fresnel, then 1002c440/450/460 before r_water. All extra bodies are uncalled retail copies (no call or abs ref). Added R_PointInLeaf (Name unconfirmed, CoDUO shape; 1002c010/70: rgp.world node walk, y,z,x dot `<=` dist picks child 1, no null check) and the LargeLocal ctor/dtor/GetBuf (Mac r_dpvs.c externs; ri imports 18/19/20) in r_utils.cpp. Both bodies instruction-identical to retail on the first build. universal/com_memory.h cannot be included next to gfx.h (q_shared redefinitions) and gfx.h has an empty LargeLocal placeholder: r_utils.cpp renames the placeholder around the include and declares the class itself. r_utils drift -3376 -3136 -3072 -> one constant -3328 (= r_texturemem), .text +128 B. Same-offset 279707 -> 277243: all of the loss is coincidental bytes in .text 0xd0000-0xe7000 and .reloc (no bound function after r_utils sits at its retail address in either build). drift_tu's "-2080" for r_utils was the gap to the next modal object; the remaining -1760 lies in r_water/r_water_load_obj/r_xsurface* (order-scrambled), not in r_utils.
2026-11-12 w-marks3 R_MarkFragments (retail 10015ba0/1686, ours 1637). Probe 1: stateBits[1] (retail tests material+0x30, ours read +0x2c: behaviour fix), indices reloaded from tris->indices at each use (no cached pointer), `dot < 0 || dot*dot < 0.25*|n|^2` (retail NaN handling): 1670 B. Probe 2: surfaces[surfIndex] read at each use instead of a surf local (retail walks a pointer IV and rereads it for lightmapIndex): 1683 B, same 0x6a0 slot as retail. Residue 3 B: stack slots, esi/ebp swap, dot operand order in the edge-plane loop and dists[4]. Kept.
2026-11-12 w-marks3 r_marks head: retail 10015190/29 Vec2Lerp + 100151b0/45 Vec3Lerp (CoD2rev com_math.h names) are header copies whose first user is r_marks; ours had a VectorAdd copy here instead (now in r_image_load_obj after 4f78d5b3). R_LerpMarkPoints written as Vec3Lerp/Vec2Lerp/Vec3Lerp (still binds 100151e0/125), Vec2Lerp added to gfx.h (com_math.h trips the hash lock). Both copies bind; our order is Vec3Lerp, Vec2Lerp (retail Vec2Lerp first): open. r_marks now one internal drift (-304) and no net size loss of its own; the -336 drift_tu still charges to r_marks is r_material's head (see next line).
2026-11-12 w-marks3 retail 10016240..10016390 (336 B, before Material_RegisterLiteral) belongs to r_material, not r_marks: 10016240/67 four-float equality compare (Vec4Compare-like header copy, ret 1/0), 10016290 and 100162a0 empty `ret` bodies, 100162b0/11 Material_Alloc (push size; call ri.Hunk_AllocInternal; Mac r_material.cpp line 218, before RegisterLiteral line 314), 100162c0 (208 B slot) a D3D constant-upload helper (esi/edi register args, device vtbl +0x16c/+0x1a8). Not touched: r_material's region.
2026-11-12 w-hull com_shared head: retail 1005e680..1005ea5b = I_strlen/13, Com_StringContains/85, Com_Filter/571, Com_FilterPath/134, Com_HashKey/57, Com_RealTime/91 ahead of _copyDWord (names: Mac STABS com_shared.cpp, CoD2rev com_shared.cpp). Ours lacked them and kept I_strlen in a candidate gfx_d3d/common.cpp TU (retail has no module there: q_shared ends 10061c76, Com_Printf 10061c80). Added in retail order from CoD2rev, dropped common.cpp. com_shared now one drift. source_coverage.py hash for com_shared.cpp updated (asm bodies untouched), owner review pending.
2026-11-12 w-hull Com_Filter probe 1: CoD2rev form with two Com_StringContains calls (I_strcmp / I_stricmp) = 864 B, two inlined copies. Probe 2: one call with `casesensitive ? I_strcmp : I_stricmp` = 571 B, retail size exactly (retail stores the chosen pointer, inlines once).
2026-11-12 w-hull com_math order: IntersectPlanes (1005cdd0/399) sits inside retail com_math between AxisToSignedAngles and SnapPointToIntersectingPlanes; moved in from the com_plane.cpp candidate TU (dropped), same 399 B under the file's optimize("p"). RotatePointAroundVector moved to its 10059530 slot (after MatrixTransformVectorCols), VectorAngleMultiply to 1005b550 (after MatrixTransformVector43Equals), TransformVectorByAnimMat (retail 1005e2b0, jmp 10058310) between irand and AxisToQuat. No referee losses.
2026-11-12 w-hull AxisToSignedAngles probe 1: roll as (pitch < 0 ? 180.0f : -180.0f) + pitch (retail loads the constant, then fadd pitch): 332 -> 315 B, retail 319, same 320 slot. Residual: retail fchs + fmul RADINDEG where ours folds -x*c into one fmul.
2026-11-12 w-hull VectorRotate (1005df90/273, ours 255, -32 drift): retail inlines an fsincos __asm SinCos(double); the out-of-line copy at 10058260 is that asm form, ours (com_math.h) calls sin/cos. Needs __asm in com_math.h; not done (no new asm without owner approval). Not probed.
2026-11-12 w-hull com_math head copies: retail emits floorf (10058200) here and not Vec2Length / ConvertQuatToMat; ours emits Vec2Length (+32) and ConvertQuatToMat (+192) here because rb_state (retail copy 1003edf0) and r_model (retail copy 1001d660, head of r_model) do not use them in our source, and our floorf copies land in rb_shade. This is the whole remaining com_convexhull net delta (+192); the fix is in those objects. Same pattern for the +16 at hull's head: retail Dot2Product copy is 1002ca40 in r_water_load_obj (R_WatersEquivalent writes the winddir dot by hand in ours).
2026-11-12 w-logfile (rb_logfile net delta -1344, really rb_shade: rb_shade is order-scrambled so drift_tu charged its span to rb_logfile):
- rb_surface.cpp body moved to the end of rb_shade.cpp, rb_surface dropped from tus.txt (retail 1003a690..1003a99a follows RB_BeginSurface; Mac rb_shade.c declares RB_EndSurface). The 2026-11-06 move was reverted for a byte goal; for offsets it removes the -832 step. RB_DrawSingleTechnique moved after RB_SetupPassDx7 (retail 1003a000), RB_GetCodeImage after RB_ApplyMaterialImageOverride (retail 100389a0).
- Retail rb_shade head 100381f0..10038426 = 12 uncalled inline copies: Vec4Add, Vec4Lerp, a [eax+8] getter (not reproduced, 16 B, no evidence of its use), dx.smodelCacheVb getter, dx7?24:64 stride, codeConsts[c-128]=vec3,w=0, dynamic VB wrap check, refStateBits update, genTexCoords check, color/alpha stage update (RB_ChangeColor/AlphaStageState inlined), stream source compare. Added as inline helpers (names unconfirmed) used at the real sites: all 11 slots equal retail sizes, Vec4Add/Vec4Lerp byte-identical; DeriveOutdoorLookupMatrix and GetObjectiveColorDx7 still match.
- Retail 10039fc0/55 (dx7/dx9 pass dispatch, inlined in DrawSingleTechnique) added as static RB_SetupTechniquePass; 1003a9a0/36 = Mac RB_CreateDynamicBuffers (tess index hunk allocs, inlined in R_InitRenderCmds) added uncalled.
- ApplyMaterialImageOverride: explicit `case 0: case 1: break;` gives retail's 6-entry jump table (same slot).
- RB_GetMaterialImage probe 1: plain (not __forceinline): SetSamplerFromArgument 144 -> 80 (= retail) and the 96 B copy lands at retail 10038c00, but SetupPassDx7 1072 -> 848 (retail 1152 inlines it) and .text -224. Reverted. Probe 2: `inline`: identical to probe 1. Reverted to __forceinline.
- Result: rb_logfile net delta -1344 -> about -96 (rb_sky drift -6928 -> -5488 vs rb_logfile -5584); .text +0x290. Still open in rb_shade: head +48 (64 B floorf/floor(float) copies belong to rb_backend's head, retail 1002dda0; minus the missing 16 B getter), RB_GetCodeImage +32 (code arrives in eax and ebx is saved, retail passes it in ebx), RB_SetPixelShaderArguments 400/368, SetSamplerFromArgument 144/80 vs SetupPassDx7 1072/1152 (GetMaterialImage inlining split). Whole-file same-offset falls 279707 -> 276355 because later objects lose an accidental alignment; it comes back once .text pushes .rdata to retail.
2026-11-14 gfx/w-font5: r_font console tail now spans retail 1000c010-1000c790 exactly (+176 B .text): R_GetConsoleString and R_GetConsoleIcon split the three color cases (retail has one store per channel, 352/320 B now = retail), icon case pre-increments index and tests !name[0] first; added uncalled-copy helper R_DrawConsoleIcon (Name unconfirmed, PINNED 1000c450/87, eax=material ecx=color dl=horzFlip). Remaining: R_DrawConsoleText 16 B short and R_LoadFont 16 B long (cancel). r_debug (+0 constant) and r_splitscreen (-1536 constant) have no internal step; their 'net' values belong to r_dpvs and r_staticmodel (order-scrambled neighbours). r_font->r_image step is r_image's: R_DownsampleMipMapBilinear sits at r_image start in ours, retail 1000de10; plus an uncalled 32 B helper at retail 1000c7a0 after I_max.
2026-11-14 w-backend5: parked w-backend helpers (FullScreenColoredQuad/ColoredFilter/Filter, NeedsBlur/NeedsGlow/GetBlurRadius, DrawTrianglesCmd) + RB_DrawFrameColorDebug byte color[4] (286 B size) applied: .text +0x1a0, rb_fog drift -3392 -> -2976; whole-file same-offset 301447 -> 299452 (alignment, returns once .rdata moves). ~1424 B still missing in rb_backend.
2026-11-14 w-skyfilt5 r_specularityimage: retail body 10029300 (2 logf copies + Image_BuildSpecularityMap 10029320) sits after r_sky_load_obj (alphabetical slot), not after r_image_load_obj. Moved in tus.txt: r_sky step -304 and r_image_load_obj->wavelet step +304 both gone (wavelet -512, sky -1536 = splitscreen). Kept.
2026-11-14 w-skyfilt5 RB_GenerateGaussianFilter2D probe 2: per-element stores with tapEntryIdx++ inside the last subscript (KisakCOD form): 252 -> 448 B = retail size, 8 strength-reduced element pointers. Kept. rb_imagefilter net -304 -> -112 (Chain 538/543 still open); .text +0xc0.
2026-11-14 w-matwav5: R_ApplyPicmip_f moved from r_material.cpp to r_cmds.cpp head (retail 10005290 jmp slot before R_RegisterCmds): r_material tail step 336->320 gone, r_material now one drift (+240) after Vector4Compare. r_init head gained the two uncalled out-of-line copies retail keeps: 10011340/25 vertex stride 36/64 (R_DynamicVertexSize, name unconfirmed; used by R_CreateDynamicBuffers) and 10011360/34 _controlfp(_PC_24,_MCW_PC)+(_MCW_EM,_MCW_EM) (R_RestoreFpuControl, name unconfirmed; used after create/reset): both bind at retail VAs, wavelet->r_init step (-80) gone, .text +0x50. Same-offset 301447 -> 298917 (r_cmds..r_material now +16 off, r_caps still +48 upstream). Still open: r_material 10016290/100162a0 1 B ret bodies (no use site evidence).
2026-11-14 w-water5: r_water (-1600) and r_water_load_obj (-1584) are already one drift each and in retail order; the r_utils..r_xsurface "scramble" was r_xsurface/r_xsurface_optimize. Retail has no r_xsurface_optimize object: XSurfaceOptimizeRigid (1002da90), XSurfaceOptimize (1002db80), XModelOptimize (1002dc80) and XModelUnoptimize (1002dcf0) interleave with XSurfaceFreeVertexBuffer/FreeBuffers inside r_xsurface_load_obj. Folded the file in (r_local.h before gfx.h), dropped it from tus.txt: load_obj tail now one drift -1568 (was -1760/-1952). r_xsurface reordered to retail (TransformPos, RotateNormal copies first, Transfer after GetVerts): TransformPos/RotateNormal now -1584, rest -1472/-1488. .text size unchanged (pure moves), same-offset 301447 -> 301460.
2026-11-14 w-water5 open: our r_xsurface emits an out-of-line XSurfaceTransformPosWeighted copy (112 B) that retail lacks (retail goes TransformPos, RotateNormal, GetNumVerts); retail GetVerts is 0x2e0 vs ours 0x2d0. Retail Buf_Read copies (short, ushort, float; 1002d3e0..d411) sit before XModelReadBlendInfo, ours four copies (+byte) at the end of load_obj. Not probed.

2026-11-14 gfx/w-state5 (rb_state -1280 step):
- The rb_state -> jcapimin step is not in rb_state: rb_tess has no bound functions so drift_tu.py hides it, and retail links surfaceflags.obj code between rb_tess and jcapimin (10041690 Com_SurfaceTypeFromName/96, 100416f0 Com_SurfaceTypeToName/26, Mac bodies; ToName uses infoParms[i-1]). Added both bodies, moved surfaceflags.cpp after rb_tess in tus.txt.
- rb_tess reordered to retail order (head 1003ee10 OriginsMatch, 1003eea0 matrix helper, 1003ef20 TessBad, TessPoly ... TessTriangles 100415f0). 1003eea0/123 (called from TessXModelRigid 100414e4: copy boneAxis into world matrix, tail jmp RB_ChangedWorldMatrix(ent->scale)) added as RB_SetWorldMatrixFromBoneAxis (name unconfirmed). .text +0x90, jcapimin drift -4960 -> -4816; whole-file 301447 -> 300397 (expected until .rdata moves).
- RB_ProjectParticleCloudAxis uses com_math Vec2Length(axis) instead of sqrt (Mac rb_tess 2D length): emits the header copy at retail 1003edf0/22 (cmp hit), jcapimin drift -4816 -> -4784. OriginsMatch (59 vs 68) and TessXModelRigid still no cmp hit, same as before.
- AddQuadStamp straight-line in retail store order (indices reload tess.indexCount with base cached, then xyz, w, normal/binormal/tangent per corner, uv, color): 425 -> 744 vs retail 752. Probe 1 without cached base re-read vertexCount per index (773). 2 probes used.
- AddLine same treatment (positions, w, per-corner vec copies, uv s0t0/s1t0/s0t1/s1t1, color, then indices): 771 -> 1000 vs 916. memcpy copies (probe 1) and element copies (probe 2) both inline RB_TessOverflow (EndSurface/BeginSurface body) where retail calls 1002df40; retail also takes start in eax. 2 probes used.
- Mac _impl + wrapper split is a Mac-only shape: retail BuildSprite (1003f6c0/488) calls AddQuadStamp 1003f120 and QuadDx7 1003f410 directly, no wrapper bodies.
- Net: jcapimin drift -4784 -> -4208, .text vsize 0x108950 -> 0x108b90, whole-file 300556 -> 303224.
- Still open in rb_tess: head copies [eax+0x14] getter (1003ee60), *eax getter (1003ee70), index-overflow check vs 0x100000 calling RB_TessOverflow (1003ee80/24); size gaps AddQuadStamp 432/752, BuildSprite 448/624, QuadDx7 384/528, AddLine 784/928, OrientedQuad 432/528, WorldRadiusToScreen 240/304, TessPoly 448/496; ours bigger: TessCylinder 1120/1008, CylinderDx7 1072/992.
2026-11-14 r_outdoor (gfx/w-outdoor5): added retail orphans R_OutdoorWorldToTexel 100208b0/77, R_OutdoorEncodeHeight 10020900/78 (inline, used by GenerateOutdoorLookup) and R_IsZFeatherActive 10020b20/24, names unconfirmed. Probe 1: copy of the rb_light I_ffloor asm helper (fsub 0.5-2^-30 form) gave the retail fsub-double form but source_coverage rejects new asm in r_outdoor.cpp (and plain static left a 32 B standalone copy); reverted to I_fround(x - 0.5f): helpers 96 B vs retail 80. .text +240 B, r_outdoor drift const -560, net delta -688 -> -448. Open: 10020b00/14 (zero 4 dwords at eax), 10020b10/14 (101d489c != 0), 10020b40 (empty ret), all unnamed.
2026-11-14 gfx/w-image5 r_image: added 1000c7a0/17 Image_MipDimension (name unconfirmed, I_max(1, size >> mip)), 1000ccf0/20 Image_FreeZ (name unconfirmed, Image_Release + ri.Z_FreeInternal), Hunk_AllocateTempMemoryInternal/Hunk_FreeTempMemory wrappers at 1000ddf0/1000de00 (Mac externs), moved R_LoadWaterSetup + R_DownsampleMipMapBilinear after R_ImageList_f (retail dd70/de10). Drift +80/+176/+208 -> -144/-208, .text +96. Same-offset 303624 -> 303316 (later objects shift). Open: 1000ccb0/53 reads absolute [0x20]+6 for a Hunk_Alloc size and copies "$temp" into an unset image->name (category 7): no name or sane source shape, deferred; it is the only remaining r_image step (64 B).
2026-11-12 w-best2 rb_sky: objlist was stale (pre w-sky). Fresh build 279685. Real step is -32 B (retail sizes: Dx7 billboard 496 ours 512, Billboard 592/608, Query 512/480, DrawSunSpriteDx7 576/560, DrawSunSprite 592/576). TessSunBillboardDx7 probe 2: per-vertex explicit z -= 0.001f inline after each x/y pair (retail order): size 512 unchanged, same-offset 279683. Reverted. Retail keeps clip x,y,z in ecx/edx/esi across the 12 vertex stores; ours reloads from stack (register allocation).

## RB_QuerySunVisibility probes (kqs)
- Retail 1003b550/512 B vs ours 473. Causes: retail builds color from bytes (array[2],[1],[0]=0,[3]=0xff, stack local), reads dx.sunSpriteSamples once into a local after the GetData loop, assigns visibility in if/else. Applying all three: 508 B, same-offset 277205 (below bar 279684, because later slots shift until the 4 B close). Local read after loop: 505 B, 277204. Source reverted, not committed. Still missing 4 B: retail caches rgp.additiveMaterial in edi (mov edi,eax after the cmp) and spills samples limit to [esp+1c].

## 2026-11-12 dxguid.lib (r_texturemem)
- Our .rdata held an 8,320 B table of 520 GUIDs from dxguid.lib (sum2004 ships it as one object);
  retail has 4 of them. Defining only IID_IDirectDraw7 in r_texturemem.cpp: .rdata vsize 0x91174 vs
  retail 0x914a1, raw 0x92000 == retail. Section-relative .rdata equal 218,560 (combo6 build: 207,867).
  Whole-file same-offset 260,953 (< 279,684): .data now starts at 0x19b000 vs retail 0x19e000, so it
  waits until .text grows ~0x26f0 B. Parked on gfx/w-guid; land together with the .text growth.
2026-11-14 r_rendercmds (gfx/w-rcmds6): retail 10021980/79, 100219d0/129, 10021a60/116 are uncalled writers for commands 6/7/8 (StencilRef 8 B; StencilPlanes nearDist+count+dists; ClipPlanes guarded by dx.maxClipPlanes, 8+16n). Added as R_AddCmdSetStencilRefValue/StencilPlanes/SetClipPlanes (names unconfirmed, Mac payload structs). All land at retail slots (DrawSun..Id9 const -528). .text +352 B; rendertarget -960 -> -608. Open: head steps -576 (InitRenderCmds..), -560 GetCommandBuffer/Grow, -480 EndOfList onwards; retail 10020cf0 (ret), 10020d00 (zero 3 dwords at frontEndData+249d0c), 10020d20 (VirtualDecommit tempSkin) not yet checked against ours.

# r_model missing bodies - 2026-11-14 (gfx/w-model6)
- Added 1001d800/4 (`mov eax,[eax+8]; ret`) after R_ConvertAnimMatToSkelMat and 1001e640/31 (64 B movaps copy) after R_AllocSkinnedCachedVerts, both Name unconfirmed. .text +0x30, r_model drift 6 steps (-496..-336) -> 4 (-448..-336). Probe 1 of the copy had in/out swapped (eax/ecx reversed); LTCG puts param 1 in ecx, so out comes first.
2026-11-14 w-backend6: retail rb_backend head 1002dda0..1002df37 = 12 uncalled copies: floor(float), x&~(x>>31) clamp, FastSinCos, Vec2Scale, RGBA->BGRA byte swap, 4-byte pack, rdtsc, tess flush, codeConsts[c-128]=vec4, &codeConsts[c-128], material/technique change, declType change. Added inline RB_ClampNonNegative/RB_EndTessSurface/RB_SetTessTechnique/RB_SetTessDeclType (names unconfirmed) used at the 30+ hand-inlined sites, RB_SetMaterialTime uses floor(float): all land at the head. .text +0xa0, rb_fog drift -2384 -> -2160, whole-file 293459 -> 294906. Ours also emits a 32 B _floorf copy retail lacks. Open: FastSinCos/RB_Rdtsc copies sit mid-object, not at head; Vec2Scale, byte swap, pack, codeConst vec4 set/get have no use site in ours.
2026-11-14 gfx/w-tess6 rb_tess:
- AddQuadStampDx7 straight-line in retail store order (indices reload tess.indexCount, xyz per corner, normal per corner, uv, color): 384 -> 528 == retail 1003f410/528.
- AddLineDx7 same rewrite (positions per corner, normals, uv, color, then indices from tess.vertexCount): 816 vs retail 736; overshoot is the inlined RB_TessOverflow body (EndSurface/BeginSurface) where retail calls 1002df40.
- Probe: __declspec(noinline) on the RB_TessOverflow declaration in rb_tess.cpp: ignored under LTCG (sizes unchanged). Reverted. Needs noinline on the rb_backend.cpp definition (rb_backend hash lock pending, not touched).
- BuildSprite and TessOrientedQuad use the existing com_math FastSinCos (retail fsincos at 1003f762/1003fc4d): BuildSprite 448 -> 480 (retail 488), OrientedQuad 448 -> 480 (retail 528). Same-offset 290421 -> 298245.
- Probe: BuildSprite left/up as scale-then-multiply-add (retail order: cos*r0*axis1, then += -sin*r0*axis2): 496 vs 488, same-offset 290822. Reverted.
2026-11-14 gfx/w-rbmid6: rb_light RB_GetValidGridPoint moved after RB_FindGridPoint (retail 10036040) and RB_SetupEntityLighting after RB_GetLightingAtPoint (retail 100366b0); retail_order skipped both because their binds carry a 'why'. r_staticmodelcache: added R_InitStaticModelCache (1002bac0/10) and R_ShutdownStaticModelCache (1002bb60/40), Mac STABS names; r_init now calls them (LTCG inlines, as retail), tail Init..Stats now at retail sizes.
- probe: RB_LightErrorIntensity as a macro drops its 32 B stray copy but RB_FitDirectionalLight shrinks 2848 -> 2800 (retail 2944). Reverted.
- probe: R_UploadCachedVertices defined before its first user (no forward decl): stray 192 B copy still emitted. Reverted. A macro is the known fix (KNOWLEDGE: Image_TransformLightGridVector), not tried.
- open: r_staticmodelcache Skin +48, SkinDx7 +48, LightCachedVertex -16, SkinStaticModelCachedCmd 256 vs retail 352 (retail calls each skin twice), 4 uncalled 16 B list helpers at 1002bc00..1002bc50 (unlink x2, insert-after x2); rb_light I_ffloor 48 B at head (retail none), GetNearestGridColors +16, FitDirectionalLight -96.
2026-11-14 gfx/w-smcache7 (on w-stack9 + w-rbmid6): r_staticmodelcache R_UploadCachedVertices as a macro drops the stray 192 B copy (as Image_TransformLightGridVector). Retail 1002b630/82 is an uncalled renderer-dispatch copy also inlined into R_SkinStaticModelCachedCmd (Cmd itself is 256 = ours); added as R_SkinCachedVerticesForRenderer (name unconfirmed, same size, LTCG regs differ). Four 16 B list helpers 1002bc00..1002bc50 added as SMC_UnlinkNode/UnlinkTree/InsertNode/InsertTree (names unconfirmed), used at every list op, byte-identical, no size change elsewhere. r_staticmodelcache net delta -96 -> 0.
- r_staticmodel_load_obj R_FilterStaticModelIntoCells_r: plane local after the localMaxs copy (reuses plane for the store and compare): 274 -> 271 B = retail slot 272 (esi/edi swapped). Kept.
- open: R_SkinCachedVertices / Dx7 each +48 in the loop body (frame 0x44 vs retail 0x38), R_LightCachedVertex -16; these cancel to the -656 -> -576 step inside the object.
2026-11-14 gfx/w-tess7 rb_tess:
- Head copies 1003ee60/70/80 added as inline XSurfaceGetIndexBuffer, RB_GetModelSurfaceXSurface, RB_CheckOptimizedIndexOverflow (names unconfirmed), used by Skinned/Rigid/StaticModelCached/Triangles: all three land at the head right after OriginsMatch.
- RB_ParticleCloudOriginsMatch: probe 1 delta = *b++ - *a++ (still 59); probe 2 delta = b[index] - a[index]: retail form (esi = b - a, ecx stepping), 68 == retail.
- TessOrientedQuad probe 1: rotated branch as scale-then-multiply-add (left = right*c; left += vertical*-s*r0; same for up): 480 -> 496ish slot 512 vs 528. Probe 2: MakeNormalVectors called per branch, unrotated branch scales left/up in place (retail calls 100597d0 twice): size slot unchanged 512, same-offset +8, kept.
- Net: .text 0x1093b0 -> 0x109430 (+0x80), whole-file 305817 -> 296811 (later objects shift until .rdata moves).
2026-11-14 r_outdoor/r_rendercmds (gfx/w-outdoor7): added 10020b10/14 (dx.renderTargets[6].colorSurface != 0, same test as R_SceneLitTechnique), r_rendercmds out-of-line copies 10020d00/26 (reset command counters) and 10020d20/36 (free temp skin buffer, used by Issue/Abort), R_SyncRenderThread moved to the retail empty body 10020cf0; names unconfirmed. .text +0x60, rendercmds drift steps 5 -> 4 (-416..-336). I_ffloor bias rounding: no pure C form exists (MSVC 7.1 casts call _ftol, retail is fld/fsub qword/fistp), so the 2x16 B needs the owner to approve moving rb_light I_ffloor into com_math.h (asm hash refresh); not attempted. 10020b00 (zero 4 dwords at eax) and 10020b40 (empty ret) still unidentified, no callers. Still open: R_SkinGfxEntityCmd is 67 B vs retail 12 (LTCG inlines R_SkinGfxEntity).
2026-11-14 w-scene7 R_DownsamplePixelData: the residual test runs on a second variable (`for (next = residual + newSize - oldSize; next <= 0; next += newSize)`, residual += newSize inside, residual += newSize - oldSize after), frac adds 0,1,2: 368 B in the 368 slot (retail 363), r_screenshot drift const -624 through the cubemap shot fns. Cubemap Lighting/ForDir (-80) untouched.
2026-11-14 w-scene7 r_shadowcookie: PINNED retail R_GenerateSceneCommands passes viewParms (not cullView) to R_PopulateCandidates and inlines std::sort; no standalone R_SortShadowCandidates. Added R_GenerateShadowCookies (name unconfirmed, 100280e0/59) and moved R_ResetShadowCookies after it (10028120). Compare/Emit now on the screenshot drift; .text +32 (r_sky -544 -> -512). Side effect: R_GenerateSceneCommands shrank 400 -> 384 slot (retail 386), new -16 step at r_scene tail. Remaining shadowcookie +144 between Emit and ClearShadowReceiverTarget = own R_FrustumClipPlanes copy (dpvs deferral) and Create 560/544.
2026-11-14 gfx/w-dpvs7 R_ProjectPortal: screenSpaceWinding[index] indexed directly (no screen pointer) gives retail esp+ebx*8 addressing and ebx index; frame 0x428 -> 0x424 (retail 0x420), size still 592 (retail 595). .text +0x20 (0x1093b0 -> 0x1093d0), r_dpvs drift -144..-16 -> -112..+16 (same step count); same-offset 305817 -> 301376 (coincidental bytes). Open: w-term fld order (retail m03*x first), mins/maxs in esi/edi.
2026-11-14 w-xsurf7: r_xsurface_load_obj Buf_Read: generic template -> explicit specializations short/ushort/float defined before XModelReadBlendInfo, byte read written inline (`*(*pos)++`): copies now sit at retail order (ours 1002d1f0.., retail 1002d3e0..), byte copy gone, load_obj drift -576/-560 -> -624/-608 (one step left, inside XModelReadSurface or later).
2026-11-14 w-xsurf7: r_xsurface probe 1 __forceinline on XSurfaceTransformPosWeighted: out-of-line copy still emitted (NOREF keeps it), no change. Probe 2 helper removed, weighted add written inline in XSurfaceGetVerts: 112 B copy gone, r_xsurface -592/-496/-480 -> -608/-592. GetVerts 0x2d0 vs retail 0x2e0 is padding: body differs in x87 operand order (fld a/fmul b swapped in TransformPos/RotateNormal inlines) and loop shape (ours extra jmp, retail dec..test); not probed further.
2026-11-14 w-xsurf7: r_image 1000ccb0 "$temp" and r_material 10016290/100162a0 ret bodies left deferred (no name/use evidence, as w-image5/w-matwav5).
2026-11-14 w-backend7: __declspec(noinline) on RB_TessOverflow definition: .text 0x1093b0 -> 0x1090b0 (-0x300), whole-file 291904; inlining it is what retail-sized code needs, reverted.
2026-11-14 gfx/w-model7 r_model:
- Retail R_SkinSceneDObj 1001fa70/766 builds partBits inside the SkinXModelCmd on the stack (S+0x68, no 16 B copy); R_ProcessFrontendCmdInternal 10020be0 takes (type,data,0). Probe: pass command.surfacePartBits straight to R_GetSurfaceData, drop the memcpy: .text -0x20 (0x1093b0 -> 0x109390), same-offset 305817 -> 295484. Reverted; our function is already short, so the missing 80 B are elsewhere in it.

# r_material_load_obj RegisterWaterImage step - 2026-11-14 (gfx/w-matload7)
Base gfx/w-stack9: drift -96 (head) -128 -80 -32 -48 -32 -208 -176 -144; biggest step is -176 B between RegisterWaterImage (1001bcc0) and LoadCachedTechnique (1001bde0): retail has the uncalled helpers 1001bd30 (RegisterImage: semantic in al, &image in edi; renderer 2 + semantic 3/4 -> null, else Image_Register) and 1001bd70 (FinishLoadingTexdef: name fixup, water path calling 1001bcc0, else inlined copy of bd30). Head step -32 = uncalled stubs 10018320 (ret) and 10018330 (add eax,ecx; ret), no name evidence.
- Probe 1: both helpers added, FixupBinary loop calls FinishLoadingTexdef. Object drift -192..-80 (head steps unchanged), but LTCG ripples as on 11-11: Image_Register 96->112, Image_LoadBuiltin 528->592, R_RegisterBuiltinImages 288->192, R_LoadFont/R_LoadSurfaces/R_LoadWorldInternal -16, FixupBinary 624->528 (retail 603). same-offset 305817 -> 294677. Reverted.
- Probe 2: probe 1 + Image_Register semantic as unsigned char in every declaration (retail reads [esp+0xc] with mov bl). Same ripples, FixupBinary stops inlining (336), .text shrinks to 0x109320. same-offset 293195. Reverted. The Image_Register ripple is not the semantic type; next suspect is the extra call sites changing Image_Register's LTCG convention (retail: name in esi, imageTrack in eax, semantic pushed).
2026-11-14 gfx/w-light7 rb_light: RB_GetNearestGridColors 121 B = retail 10036320 (re-index grid->points[index] after the call, if/else constant stores instead of a cached point and ?:). RB_FitDirectionalLight body already identical to retail (2834 B); retail's "2944" slot holds two more functions after it: 100373c0/17 (techniques[15] ambientLighting test) and 100373e0/49 (directional ambient-only light setup). Added as RB_MaterialUsesAmbientLighting / RB_SetAmbientLight (names unconfirmed), used by DeriveEntityLights / DeriveAmbientEntityLights. Same-offset 294336 -> 310177, .text +0x60.
- open rb_light: I_ffloor's out-of-line copy belongs at retail 10020530 (head of r_outdoor), ours is at rb_light head (+48); moving it needs asm in r_outdoor.cpp (source_coverage lock, owner). Stray RB_LightErrorIntensity copy 32 B (retail none; macro probe already rejected).
- rb_imagefilter: Chain 538 vs 543 fits the same 0x220 slot, no drift. Its -96 to rb_light was rb_imagetouch: retail 10035810/63 is the TouchAllImages loop body split out (mapType==3 -> feedback stretch pic + EndSurface); added as RB_TouchImage (name unconfirmed).
- rb_imagetouch RB_TouchImage: placed at retail-relative slot, .text +0x40; same-offset 310177 -> 296575 (whole tail shifts by 64, b2's figure was a coincidental tail alignment; judged by .text/drift per brief). rb_imagefilter tail still -32 (GlowFilterImage area) vs rb_imagetouch.
2026-11-14 w-backend8: retail 10033190 (64 B) / 10033970, 10033980 (16 B) / 10033990 (32 B) are uncalled copies of the 2D fill pass and the static/skinned/dynamic vertex-rate passes that RB_TestFill/RB_TestTransform inline; added as non-static copies (names unconfirmed), sizes now exact. RB_Benchmark3D under #pragma optimize("p", on): retail does not fold the constant origin/axis vertex math, 848 -> 1024 B = retail. 10033c20 = uncalled r_outdoorFeather codeConsts[50] copy, added, binds. Inline RB_NextCmdHeader/RB_AdvanceCmd (retail 1002e000/10) used in RB_DrawQuadPicCmd: copies emit but land mid-object (after the rb_commands.h include), not at the head. .text 0x109510 -> 0x109690 (+0x180), rb_fog drift -1376 -> -1296 (after first step), whole-file 304392 -> 325196.
2026-11-14 gfx/w-matload8 r_material_load_obj: 1001bd30/1001bd70 added as uncalled non-static helpers (names unconfirmed), FixupBinary unchanged. No Image_Register ripple. Object drift -96 -64 -48 -16 +0 +32 (was -96..-144, 9 steps), .text 0x109510 -> 0x1095c0 (+0xb0), same-offset 304393 -> 310944. Tail now +32 too big: next = the 2x48 B oversize fns and head stubs 10018320/10018330.
2026-11-14 gfx/w-crt9 common.obj tail: retail 10061d20..1006221a holds 76 uncalled 16-byte forwards to ri slots (FS_*, Z_*, Hunk_*, CM_*, XModel*, DObj*, Dvar_Register*, FX_*, CG_*, plus DB_EnumXAssets with material/image cases), LTCG register-arg clones, zero callers. Added in retail order to qcommon/common.cpp, merged win_threads.cpp (Sys_GetValue is in the block), Image_Iterate made extern. .text 0x109740 -> 0x109c30 (+0x4f0), common.obj one drift -1120, CRT tail -2384 -> -1120. DB_EnumXAssets if-chain gave 0x60 (cmp/jne form); switch gives the retail sub/dec form at 0x50. Hunk_AllocateTempMemoryInternal/Hunk_FreeTempMemory already exist in r_image (1000ddf0), so the common copies are RI_* "name unconfirmed". The CRT itself has no size gap: sscanf..log_pentium4 net ~0. Whole-file drops 311937 -> 293268 because intrncvt/mbctype/matherr (2575 B, extracted vendor objs) still link right after common.obj, pushing D3DX/CRT to +1454; retail has them inside the LIBCMT block (~101060bc).
2026-11-14 gfx/w-crt9 CRT link recipe: dropped the explicit vendor intrncvt/mbctype/matherr/days objects from profile.mk and let LIBCMT pull them. Gates pass (the _cvtdate/__isindst_lk bindings that needed the 404-byte data block now hold with the common.obj forwards present). D3DX/CRT drift +1454 -> -1120 (one constant drift game..log_pentium4), intrncvt/strgtold +596 and mbctype -4457 remain as CRT pull-order differences. Whole-file 293268 -> 302020, .text secrel-eq 45451 -> 60467, .rdata 218358 -> 237511, .data 37107 -> 53635.
2026-11-14 w-backend9: retail head 1002ddf0/de10/de40/de90/dec0/dfd0/dfe0 added as uncalled non-static copies (RB_Vec2Scale, RB_SwapColorBytes, RB_PackColorBytes, RB_SetCodeConstantVec4, RB_GetCodeConstant, RB_SetFeedbackImage, RB_SetIndices; names unconfirmed): every slot size exact, .text 0x109740 -> 0x109820 (+0xe0), rb_fog start -1120 -> -896. Same-offset 311937 -> 305042 (tail shift, .rdata not moved yet). Open: FastSinCos/RB_Rdtsc/NextCmdHeader copies still mid-object, extra 32 B _floorf at head, tail 10033d20..10034100.
2026-11-14 w-backend9: retail tail after RB_ExecuteRenderCommands (10033d20/608 = ours) is RB_InitBackendGlobalStructs 10033f80/64 (bound; moved its definition to the end of rb_backend.cpp), RB_RegisterBackendAssets 10033fc0/21 (KisakBlack name; R_Init keeps its inlined copy) and 10033fe0/39 codeConsts[c-128] 4-float setter (RB_SetCodeConstantFromArgs, name unconfirmed). Tail sizes now exact, rb_debug starts at its retail-relative slot. .text 0x109820 -> 0x109870 (+0x50), rb_fog -896 -> -816, same-offset 304439. Mid-object FastSinCos/RB_Rdtsc/NextCmdHeader copies not moved: needs rb_commands.h types above the head, not a pure order change.
2026-11-14 w-backend9: rb_backend internal drift steps are mostly order (ours defines Set3D, ClearScreen, gpu sync etc. far from retail), not missing code; mnemonic pairing (/tmp/gfx_b9_pair.py) located two uncalled retail copies: 10031770/12 line material stateBits[1] depth bits setter, 100323c0/49 glyph quad via RB_DrawStretchPic; added as RB_SetLineMaterialDepthBits / RB_DrawGlyphStretchPic (names unconfirmed), both land at retail-relative slots. .text 0x109870 -> 0x1098c0 (+0x50), rb_fog -816 -> -736, same-offset 303419. Remaining real size gaps (paired, same function): DrawLines2D 688 vs 768, DrawLines3D 1264 vs ~1344, DrawPoints2D 608 vs 656, DrawPoints3D 880 vs 944, StencilPlanesCmd 560 vs 624, RenderDrawSurfList 1184 vs 1232, LookupColor 96 vs 80, SetVertex3D/4D/Lit4D each +16.
2026-11-14 w-backend9: StencilPlanesCmd/DrawPoints2D/DrawPoints3D/DrawLines2D/DrawLines3D quad index stores: retail rereads tess.indexCount and tess.vertexCount for every store (`tess.indices[tess.indexCount + k] = tess.vertexCount + n`), ours cached first/base. Rewritten: StencilPlanes 560 -> 624, Points2D 608 -> 656, Points3D 880 -> 944 (all = retail), Lines2D 688 -> 752 (retail 768), Lines3D 1264 -> 1328 (retail ~1344). .text 0x1098c0 -> 0x1099f0 (+0x130), same-offset 303419 -> 311793.
- w-backend9 probe 1 RB_RenderDrawSurfList (1184 vs retail 1232): same-sort path dispatches and continues (retail duplicates the rb_tessTable call there) + per-value `extended ? sort >> a : sort >> b` ternaries (retail branches, ours sbb/shift-by-cl): slot unchanged 1184, .text unchanged. Reverted.
2026-11-14 w-shot8 R_CubemapLighting/ForDir: yCoord computed once per y row (outside the x loop, as retail does) gives ForDir 784 -> 800 (retail 816), .text +16, same-offset 304392 -> 306361; kept. Probe: both functions static, no change (still eax register arg, faceIndex still turned into stepped pointers); reverted. Lighting 336 (384) unchanged; r_screenshot drift -560 -496. Open: retail keeps faceIndex as int and stack-only args.
2026-11-14 w-shot8 R_AddClearCommandsForFrameBuffer probe 2: C-style declarations at the top (clearColor assigned before the call), output unchanged (96, retail 97, no mov edx,eax copy). Reverted.
2026-11-14 gfx/w-small8 rb_imagefilter: the -32 near RB_GlowFilterImage is really RB_ApplyFilterPasses (retail 10035490/196, slot 0xd0) and RB_GaussianFilterImage (10035560/177, slot 0xc0), each 16 B short; ApplyGlowFilter/GlowFilterImage already equal retail slots. ApplyFilterPasses written out with pingPong = index & 1 used in both selects and if (!index) source first: aligned loop head as retail, 0xc0 -> 0xd0, .text +0x10, same-offset 304392 -> 306201. Kept.
- GaussianFilterImage probe 1: filter field stores in retail order (finalTarget, pingPong[0..1], sourceImage): no change (0xad). Probe 2: sourceImage loaded into a local first (retail keeps it in esi): no change. Kept probe 1 order (harmless), reverted probe 2. Open: retail push esi frame 0x99c vs ours 0x9a0.
2026-11-14 w-state10: rb_state uncalled retail copies added: RB_SetShadowLookupMatrix (Mac name, 1003e270; a loop zeroing valid[] merged into one dword store, 4 explicit byte stores reproduce retail's 48 B slot), RB_GetViewportBehavior (1003ea20), RB_ClearPixelShader/RB_ClearVertexShader/RB_ClearFVF (1003ec20/30/40, names unconfirmed). rb_state drift -544..-416 -> -432 -416 (left: RB_UpdateViewportConstants 352 vs 368). .text 0x109f00 -> 0x109f70; whole-file same-offset 318963 -> 302974 (downstream objects shift off coincidental alignment).
2026-11-14 gfx/w-scan12 whole-.text missing scan (/tmp/gfx_missing12.txt): restored uncalled Outdoor_TempHunkAllocatePic 10020560/20, Outdoor_TempHunkFreePic 10020580/14 (r_outdoor head), RB_CloseLogFile 100377f0/29 (rb_logfile head); names KisakCOD, bodies same shape as retail. .text 0x109f70 -> 0x109fc0. Open: r_shadowcookie 10028a00 (ret 0x15), r_caps 100052a0/b0 table-referenced R_ScreenShotCmd wrappers, rb_backend 10032f80 fence wrapper (asm lock).
2026-11-14 gfx/w-scan12: R_HW_FinishGpu 10032f80/15 restored (uncalled, KisakCOD name), .text 0x109fc0 -> 0x109fd0; build.sh rc=1 after edit to rb_backend.cpp (expected asm-hash lock). Not done: 1002f410 and r_dpvs 1000a7d0 are uncalled register-arg helpers (eax/ecx, esi/edi), not producible per the rule above; r_caps 100052a0/b0 = R_ScreenShot_f/R_ScreenShotJpeg_f, which we emit in r_screenshot.cpp (misplaced, not missing; moving them to r_cmds gives 0 net).
2026-11-14 gfx/w-scan12: R_GetSundvarsSize 10028a00/6 restored (Mac name, returns 21 = s_sundvars count), .text -> 0x109fe0. Skipped: rb_sky 1003c0d0/e0/f0 viewport setters take the out pointer in eax and q_parse 10060230 ColorIndex takes al: uncalled register-arg helpers, not producible.
2026-11-14 w-last13: TessOrientedQuad probe 3: radius[] copied to locals, rotated branch builds up in place in the second basis vector (MakeNormalVectors(axis, right, up), retail 3 arrays 0x28/0x34/0x40) and reuses radius[] for -s*r0 / s*r1: 512 -> 528 = retail slot, rb_tess drift constant. Kept.
- GaussianFilterImage probe 3: sourceImage read into a local before the chain call, stored to filter after it: esi kept across the call, 0xb0 -> 0xc0 = retail slot. Kept. .text 0x109fe0 -> 0x10a010, .rdata back at retail raw 0x10c000, whole-file same-offset 21.62%.
2026-11-15 gfx/w-img16: r_light R_InitLightDefs (Mac name) restored as uncalled copy at retail 10014d60/18, R_ShutdownLightDefs moved after it (Mac order); r_material 10016290/100162a0 empty uncalled bodies added (names unconfirmed, same pattern as 169b0). .text +0x30, r_marks -208 -> -192, r_material -240 -> -192 (step gone), same-offset 400234 -> 460734. Left: r_light R_SelectPointLights 128 vs retail 144 (retail keeps a separate lo>hi test after the second scan, ours threads it; arg registers also swapped, not probed) and R_LoadLightDef 192 vs 176; r_image 1000ccb0 "$temp" still deferred (reads absolute [0x20], no reloc: null-pointer field, no source shape).
2026-11-15 gfx/w-img16 r_image_load_obj: retail 1000f160/20 four-byte store (eax dst, cl/dl/2 stack bytes) restored as inline Byte4Set (name unconfirmed) used by Image_GenerateSolidColor; copy emits with retail body but after the Byte4PackRgba copy (retail: before it; com_math.h order, not edited). load_common -> load_obj step (-32) gone, .text +0x20, d3dx9 drift -80 -> -48. Same-offset 460734 -> 407638 (later chance matches shift).
2026-11-15 gfx/w-dpvs16 r_dpvs: PINNED retail 100096d0/38 is an uncalled copy of AddVisibleSurfacesInCell + (drawWorld ? AddCellCullGroups); added R_AddCellSurfacesAndCullGroups (name unconfirmed). .text 0x10a010 -> 0x10a040 (+48), same-offset 400234 -> 461164. Remaining r_dpvs steps: PopMin +32 (still -32 before, -16 after), VisitPortals/SetupDpvsForPoint -32, retail 1000a7d0/32 register-arg helper (unproducible).
- 2026-11-15 w-rdata17: RB_DrawDebugPlumes color line as (float)elapsed*2.0f (retail fild/fadd st0 form) shrinks fn 0x133->0x130, .text -0x10; kept int (elapsed*2) form. Float shift/origin math + initguid in r_texturemem kept (+277k whole-file).
- 2026-11-15 gfx/w-bm1 R_SetSurfaceBoundsAndLmapCoords probe 1: bounds init as two VectorSet calls (mins then maxs) -> MATCHED 244 B (store schedule now retail).
- 2026-11-15 gfx/w-bm1 R_LoadEntities probe 1: swap count/modelCount declarations: no change (19 diffs, stack slots). Probe 2: hoist the spawn-vars `slot` out of the macro, declared first (slot, count, modelCount) -> MATCHED 1214 B.
- 2026-11-15 gfx/w-bm1 R_IsAabbOutsideView probe 1: occluder test as `if (!NearCornerBehind) occluded = false; else stamp` -> retail block layout (7 -> 6 diffs; only near-corner x87 load order left). Probe 2: NearCornerInFront -> same 6 diffs plus the uncalled NearCornerBehind copy (10006210) drops, -0x40 drift; reverted to probe 1.
2026-11-15 gfx/w-bm2 probe 1 (no match, size kept): R_SortKeyMaterial/R_SortKeyEntIndex negative-first ternary turns the branch order right but gives jge, retail jns. R_CullPointAndRadius origin[1]*plane[1] term swap: no change. R_ValidXModelName nested if: worse (22 rows differ). Probe 2 (sortKey & 0x80000000, origin-first dot, single && chain) was building at handback, result not seen.
2026-11-15 gfx/w-bm2 probe 2: R_SortKeyMaterial/R_SortKeyEntIndex test (sortKey & 0x80000000): both MATCH (jns). R_CullPointAndRadius origin-first dot: no match (2 probes used). R_ValidXModelName single && chain: no match (2 probes used).
- gfx/w-bm2 probe 2: R_SortKeyMaterial (48 B) and R_SortKeyEntIndex (32 B) MATCH with `(sortKey & 0x80000000) ? high : low` (retail jns). R_CullPointAndRadius origin-first dot: still 2 rows (fld [ecx]/fmul [edi+4] vs retail fld [edi+4]/fmul [ecx]); reverted. R_ValidXModelName single && chain: 22 rows, worse; reverted.
2026-11-15 gfx/w-bm3 same-size pass: RB_IsGridPointVisible 271 MATCH (int mask 1<<corner, trace-clear path first); RB_DrawSunSpriteForView 87 MATCH (declare forward before sun; operand swap alone did nothing).
- MatrixRotationX 103/103: m[1][2]=-s moved first: unchanged (retail fchs before xor ecx). 1 probe.
- RB_SetFilterConstants 110/110: unrolled 4 component stores: unchanged (retail tap base +0x20, ours +0x1c). 1 probe.
- Skipped (scheduling class / 3 probes logged): RB_ChangedWorldMatrix, RB_GetGlowRadii, RB_SetVertexData, RB_TestTransform, RB_GlowFilterImage.
2026-11-15 gfx/w-bm2b: R_SetSceneRenderOptions (46 B) MATCH: fullScreen computed into an int local, then stored (retail mov ecx,1 / xor ecx,ecx).
- R_CacheStaticModelSurface probe 1: loop as `vertCount > (1 << sizeBits)` (fixes cmp/jg) + `if (cached) {...}` : still 54 rows, retail has short jumps to an inline fail block and lea loop padding. Probe 2 (whole body nested under `!deviceLost && vertCount <= 512`) building at handback.
- 2026-11-15 gfx/w-bm1b R_IsAabbOutsideView probe 3: NearCornerBehind result in a bool local first: no change (near-corner x87 load order 2,1,0 vs retail 1,0,2). 3 probes used.
- 2026-11-15 gfx/w-bm1b R_LoadNodesAndLeafs probe 1: total node count in a local before the store and alloc: no change (33 diffs; retail stores nodeCount before the size lea and scales child*3 inside each ternary arm). Probe 2: child fixed up with if (child < 0) then one index: worse (75 diffs), reverted.
- 2026-11-15 w-rdata19: retail 101825c8 {0.299,0.587,0.114}+pad has no code refs (RB_LightErrorIntensity uses pool reals 1019be8c..94); Mac STABS names it vec3_colorintensity (rodata.c, r_bsp.c extern). Added `extern const vec3_t vec3_colorintensity` in r_bsp.cpp: it lands at 101825c8 and LTCG no longer emits the r_bsp_load_obj/r_buffers/r_caps string group early (r_caps table now at retail 101825d4, strings move to the second group, +0x48 vs retail). Whole-file 1,237,222 -> 1,239,853, .text 0x10a090. Hypotheses (a) compile-batch and (c) link order not needed. Open: +0x48 residue before q_shared colors (retail colors start 101913b8, ours 10191400).
- w-rdata20: iEdgePairs function-local in R_AddDebugBox: +541 (r_dpvs frustum aligns). s_lightGridLookupMatrix function-local in RB_GetCodeMatrix: -710, reverted.
- w-rdata20: wavelet tables defined Blue, RedGreen, Alpha (retail order): 1,244,864 (+3,933).
- w-rdata21: imageLightGridBasis (r_image_load_obj) made a non-static local: retail has no copy of this 3x3 (code uses pool reals), ours emitted it unreferenced at 10182988 (+0x28 shift over ~49 KB). 1,244,864 -> 1,270,997.
- w-rdata21: rb_shade s_fvfForVertDeclType defined after overrideEnableRenormalize (retail order lightGrid, debugShaderConsts, override, fvf): order matches, neutral (-1) until upstream aligns.
- w-rdata21: r_material s_builtInMaterials/s_fillTestMaterials defined before s_streamSourceInfo/s_streamDestInfo/g_useTechnique (retail 1018e988 order): +243.
- w-rdata21: R_AddShadowReceivers sides as file-scope static (KisakCOD shadowFrustumSidePlanes, retail 101904a8): fn shrinks 0x60 toward retail (0x1b0 -> 0x150, retail 0x140); function-local static lands in the string pool instead (10197048). Paired with w-dpvs17 + w-mid16 (+0x60): 1,273,706.
- w-rdata21: refEntIsInWorldSpace function-local in RB_RenderDrawSurfList (retail 1019806c among rb_backend strings): -74 at main, -2,549 on 551665ea. Reverted twice; needs the rb_backend string order first.
- w-rdata21: identityMatrix44/colour "16 vs 8 alignment" is not real: ours also 8-aligns (vec4_origin end +4); the colour block only follows the upstream shift.
- w-rdata21: rb_state tables defined in retail order (defaultSamplerStateTable first, s_filterTable after s_cullTable) and s_textureArgTable[7] (retail 10190860, next table pinned at 1019087c; index 7 reads the next table's 0 as retail does): 1,273,706 -> 1,280,004 together with refEntIsInWorldSpace function-local (which loses alone).
- w-rdata21 LEAD (parked): r_dpvs R_VisitPortals portal colour {0,1,1,0.25} is static in retail (push 10192528 at 1000a30c). static const lands exactly at 10192528, but .text shrinks 0x20 (VisitPortals 0x38a vs retail 0x39a; retail keeps the hull-pool head in edi and a different loop tail). Needs a +0x20 retail-true growth in game code first.
- 11-20 r_image: moved R_RegisterBuiltinImages definition above R_SetPicmip (retail code order) to put its strings after SetPicmip's: 1,282,618 -> 1,279,409 (-3,209), reverted. String order there is not definition order.
2026-11-20 R_WaterNormalMap 1002c620 (396/397, untried before): 3 builds. (1) first loop bound water->M*water->N: worse, reverted.
(2) dzSq = (float)count * (float)count (CSE'd fild, square from st0) fixes the head (fld st0; fmul st1; no loop jmp): kept.
(3) height = H[index].real local shared by dx/dy gives retail's fld st0: kept. Left (22 diff lines): M load order
(retail ebx = M, then N), dz vs previousX slot swap (retail dz at +0x30, previousX at +0x14). Next: slot packer / scope of dz.
2026-11-20 R_DrawCellEntities 100083a0 (287/288): ours has an and esp,-8 frame retail lacks. Cause: our R_SkinSceneEnt (1001fd90)
aligns for R_SkinXModel; retail R_SkinXModel 1001f6f0 aligns itself (frame 0xeb4 + align, ours 0xeb0, 906 vs 886 B) and
R_SkinSceneEnt 1001fd70 does not. Probe: R_SkinXModel non-static = no change (LTCG still local). Lead: R_SkinXModel needs an
aligned 8-byte local of its own (retail +4 frame); fixing it fixes both callers.
2026-11-20 RB_StretchPicRotateCmd 1002ec00: vertex without the (unsigned short) cast = no change (retail frame 0x2c vs 0x24, index stores re-read tess.indices). 1 build.
2026-11-20 R_LoadWorld/R_ResetShadowCookies: plain memset intrinsic folds to two zero dword stores (retail: dead xor ecx/mov eax,8/mov edi,&glob, no stores). Reverted; Com_Memset call stays as the stand-in.
2026-11-20 R_VisitPortals 1000a020 + static portal colour (.rdata lead 1): 3 builds. Static alone: 930 B, 54 diff lines.
+ pool head published after the init loop (nextFreeHullPoints = pool) and an explicit
  `if (!portalQueueCount) { ri.HiSetOffset(mark); return; }` before the drain loop: both are retail shapes
  (head and duplicated free/ret tail now line up), 44 diff lines, but the function grows to 954 B: .text 0x10a0a0, whole file
  722,191 (d3dx slides). Left: retail keeps mark in edi across the init, drain loop has an entry test (cmp/je) in retail.
  Next: find the 0x20 the duplicated tail adds (retail slot 0x3a0) before landing; reverted.
2026-11-20 R_IsOccluderOutsideView 10007a20 (inlined R_OccluderBehindPlane): only element 0 of the dot product swaps
(retail fld plane[0]; fmul vert[0]). 3 builds: vertex pointer local = no change; plane->coeffs local (in loop) = elements
1/2 also flip (6 diffs); coeffs hoisted + vertex local = same 6. Reverted. Same class in R_Furthest/NearestPointOnWinding (element 1).
2026-11-20 R_SkinSceneEnt __forceinline (to test retail's cross-TU inlining at all 8 R_SkinXModel sites): link fails, no exported body for r_dpvs/r_shadowcookie. Reverted. Retail inlines it everywhere AND keeps the 1001fd70 body; R_SkinXModel then self-aligns.
2026-11-20 R_AddBevelPlanes 10007000 (1061/1065): retail computes y*m[1][k] before x*m[0][k] in the unrolled unproject.
3 builds: projected[1] assigned before [0] = load order flips, products don't (146 lines); + macro terms reordered =
byte-identical to that (spelling is inert); macro reads projectedY then projectedX locals = component 0 now in retail order,
components 1-3 still x-first, 190 lines. Lead: per-component naming (first reference) decides it. Reverted.
2026-11-20 RB_ApplyGlowFilter 10035620 (285/281): retail frame 0x9a0, no ebx, loads source image then target width/height
into ecx/eax/edx right after the radius math, swaps source/target regs (retail esi=source). 3 builds: no width/height locals
= frame right (60 lines) but the early loads move; locals after filter.sourceImage = worse (74); locals only in the if
block + direct reads in the chain call = same as no locals (60). Reverted.
2026-11-20 R_SkinXModel lead CONFIRMED (branch gfx/w-skin22): R_SkinSceneEnt as an inline definition visible in r_dpvs,
r_shadowcookie and r_model (R_SkinXModel non-static) -> LTCG inlines it at the call sites as retail does, R_SkinXModel aligns
itself with retail's frame (and esp,-8; sub esp,0xeb4) and R_DrawCellEntities becomes byte-identical. But R_SkinXModel is
923 B (retail 886) and .text grows 0x30 (whole file 714,017). Left in R_SkinXModel: surface cursor in esi (ours a stack slot),
loop top aligned with a jmp in ours, retail duplicates the cullState=4/return tails. Fix its size, then land with the pair.
2026-11-20 gfx/w-skin22 R_SkinXModel: oracle (tools/ra_gfx.sh) shows cursor priority 72 < index 118 (cursor spilled). Removing
`int size` and spelling each use as cursor - surfBuffer puts the cursor in a register and removes the loop-top jmp/align
(276 -> 234 diff lines), size still 923. Retail: index edi, cursor esi reused for size (sub esi,ecx), sceneEnt reloaded in the
loop. Committed on the branch.
2026-11-20 gfx/w-skin22 95a5aa3e R_SkinXModel: matOffset zeroing as a for loop (retail has the loop->memset guard
test/jle) = 132 diff lines, 904 B (real extent; retail 886 = 0x1001f6f0..fa66). Correction: the cursor-spelling step did NOT
move the cursor into a register; ours still spills it ([esp+0x24]) and keeps the loop-top jmp + lea esp pad (~9 B). Left
18 B: the loop shape (retail: index edi, cursor esi, no jmp) and the merged tails. Build limit reached; next session starts here.
2026-11-20 R_CullSceneEntities (10009250, ours 90/88): no build. Its residue is the callee R_CullModelEntity's frame:
ours aligns (and esp,-8; via R_SkinSceneEnt -> R_SkinXModel) and gets an LTCG register arg (entIndex in esi, 2 pushes);
retail does not align, takes all 3 args on the stack and computes sceneEnt/ent (imul 0x34/0x74) at entry. Same root as the
gfx/w-skin22 inline lead: retest both there once R_SkinXModel fits.
2026-11-20 R_AabbNeedsChildClipping (100065c0/157), 3 builds: (1) `plane = planes; for (i = 0; i < planeCount; ++i, ++plane)`
with the NotBehind arm first = retail control flow, jle entry test and frame; 32 diff lines left = pointer bias (ours +8,
retail +0x11) and dot-product term order (ours y,x,z; retail x,y,z). Kept (gate neutral). (2) `plane = &planes[i]` unrolls 4x,
92 lines, reverted. Next lever: the shared inline R_DpvsPlaneFarCornerDist term spelling affects every caller: test in one build.
2026-11-20 R_CreateOccluderEdgePlane (10005d70/362, ours 366): first branch as Vec3Cross(delta1, delta0, plane->coeffs)
(LTCG inlines the com_math copy) = retail's cross-product schedule, 42 -> 34 diff lines; but same-offset -11 (the fn is 16 B
off retail, coincidental bytes), reverted. Left: coeffs[3] dot terms (retail c1*v0[1], v0[0]*c0, c2*v0[2] computed before the
side setle; ours schedules c2 first) and one fmul operand swap. Reapply with the dot fix once offsets ahead of it are aligned.
2026-11-20 R_CombineLightmapsForDx7 (same size, 14 diff lines: retail pushes esi / zeroes sunRow after the jle): sunRow declared in the for header = no change. Same-size residue, parked.
2026-11-20 R_CreateWorldVertexBuffer (10001050/472, ours 477; 4x-unrolled DX7 copy, ours biased one element further + loop-align jmp): (1) dst++/src++ pointer walk = 230 lines (callee convention flips, vertices to stack), (2) &((Dx7*)dataPtr)[i] = no change. Parked.
2026-11-20 R_DrawFurtherCells (10009cf0/167, ours 174; retail keeps cells[i] in esi across the call, ours reloads): named furtherCell local = 66 lines (frame grows 8, planes param no longer cached in ebp), reverted.
2026-11-20 RB_AddQuadStamp/Dx7: VectorAdd/VectorSubtract/VectorNegate helpers kept (+1). Dx7 left = 16 lines of int store scheduling (texCoord/color stores move before the fstp block); RB_AddQuadStamp 160 lines (744 vs 752).
2026-11-20 Image_GenerateWaterColor (10010850/70, 10 lines: retail stores color[1],color[0], push, color[2]): stores in that order = 14 lines (the arg registers swap). Reverted.
2026-11-20 Material_LoadPassTextureStateDx7 (1001b270, 18 lines: retail places the ParseTextureFunctionDx7-failed return inline, ours shares the tail): split "=" test, and if(Parse) return MatchToken; return 0; = both 18, reverted. (r_material_load_obj.cpp is CRLF: edit with newline='' or sed.)
2026-11-20 Image_TrackFullscreenTexture: width switch with default: arm (load in default) = 46 lines, loses push edi, worse. Reverted.
2026-11-20 R_GetShadowLightAxis (100271b0): '< 0.1f' with the 1,0 arm first = retail branch (kept, neutral). Left: inlined Vec3Cross x87 operand order (retail fld a2[1], fmul a0[2]; ours swapped) in both crosses.
2026-11-20 RB_GetEntityAtlasCoords (1003f620, 34 lines): material local + separate uv stores = 36 (ent arg moves esi; retail keeps material in esi, ent in edi, re-reads columns after the test). Reverted.
2026-11-20 R_PortalQueuePopMin MATCHED on gfx/w-popmin: while (index <= portalQueueCount) on the global (no count local, no count>0 guard), ++index for the child, hole = index then index = 2*index+1. 156 B = retail, +156 game B, but .text shrinks 0x20 -> same-offset 712,543; land only paired with +0x20 growth (e.g. with gfx/w-skin22 +0x30 needs another -0x10).
2026-11-20 R_GetConsoleIcon (1000c250, at retail address): value/switch read straight from string[index] (retail xor/mov cx entry form) + case order 13,14,15,16,19,17,18 + ++index before the icon-name call = retail body except frame (retail spills value into a free incoming-arg slot: no push ecx, no loop-top align) = 55 lines; same-offset -20, reverted (patch /tmp/consoleicon.patch). Frame is the LTCG arg-slot reuse.
2026-11-20 gfx/w-skin22 + gfx/w-popmin merged: .text exactly 0x10a090 but same-offset 1,281,544 (-1,222): the 0x20 between popmin (r_dpvs 100098xx) and R_SkinXModel (r_model) shifts off retail (e.g. r_font sits at retail addresses now). popmin's 30 B excess currently cancels the r_dpvs shortfall before it (R_FrustumClipPlanes -60, R_ProjectPortal -17, R_AddCullGroup -28): land popmin together with those.
2026-11-20 R_FinishStaticModelLightingCache (1002a860, 25 lines: retail keeps smodelLoadGlob.pixels in edi, loaded just before Image_Setup's args, pushes literal 0s, zeroes all five glob fields from one edx): pixels local before Image_Alloc = 31, after the image store = 29. Reverted.
2026-11-20 RB_GenerateGaussianFilterChain (15 lines: retail exit after the loop's jl, ours jge + loop-top reload): breaks as return passCount = 17, reverted.
2026-11-20 R_AddDrawSurf NEW LEAD (2 builds): no drawSurf pointer, sort = *surface then += expr, stores via data->drawSurfs[data->drawSurfCount] = retail shape (surface on stack reloaded, entIndex/material in ebx/edi, ebp temp for fx_sort) but our incoming regs are swapped (material ecx, entIndex eax; retail material eax, entIndex ecx) and the type==2 add folds to +2. 51 diff lines, same-offset -1,867 (callers change), reverted. Next: find what makes c2 give material eax (param order is fixed by the mangled name).
2026-11-20 R_PointLightRanksBefore (78 lines; retail frame 0x1c = one delta vec reused, radius from eax first): shared delta with a-first + [0][1][2] sums = 74 (frame stays 0x20, sum order flips to [2] first); shared delta keeping b-first and [2][1][0] = 78. c2 keeps two delta slots either way. Reverted.
2026-11-20 R_WaterMipmaps (13 lines: retail I_max temp + pixels/ebp arg order): shift split from I_max probe ran but printed no count (unmeasured), reverted; retry it measured.
2026-11-21 RB_TessPoly (1003ef30/489): VectorCopy/Vector2Copy without `out` local in DX7 loop + `int triCount = poly->vertCount - 2` reaches exact 489 B / 143 insns; 5 SIB base/index order bytes remain (`[esi+ecx+disp]` vs `[ecx+esi+disp]`).
2026-11-21 RB_BuildSprite (1003f6c0/488): 3 probes (VectorScale/VectorMA + inline `backEnd.viewParms` per branch + function-top `sine, cosine` + `float scale = cosine * radius[0]`) reach exact 488 B / 161 insns and retail `(eax=ent, edx=radius)` ABI (unlocking RB_TessSprite and RB_TessWorldSprite); 1-instruction `mov eax, [backEnd.viewParms]` scheduling swap remains.
2026-11-21 RB_TransformPointClipXY (1003f8e0/66): 3 probes (`2,1,0`, `0,1,2`, parenthesized `matrix * point`) all emit 66 B == retail 66 B; c2 canonicalizes x87 multiplication order (`1,2,0` vs retail `2,1,0`). Calling it matches and binds RB_WorldRadiusToScreen (1003f9b0/250).
2026-11-21 RB_TessCylinder (1003fdb0/995) & RB_TessCylinderDx7 (100401a0/991): 3 probes each (center midpoint + VectorSubtract, `vertCount = segments * 2`, VectorMA, uncached `tess.indices[tess.indexCount]`, VectorCopy4/VectorCopy seam copy, `nextY` before `nextX`) match loop body, rotation, indices, and seam copy (1017 B / 1060 B, holding .text at 0x10a090 and +742 B .reloc same-offset); `inverseSegments` `fstp/fld` vs `fst` (+3 B) and 9 B loop-alignment `jmp+lea` remain.
2026-11-21 RB_TessRailCore (10040c00/153): 3 probes (`origin`/`endpos` pointer locals + inline `(float)(sqrt(lengthSquared) * 0.00390625f)` in both branches) reach exact 153 B / 59 insns and retail `ecx=ent` ABI (unlocking RB_TessEntity); `fsqrt` scheduled after `fstp` pops remains.
2026-11-21 RB_ProjectParticleCloudAxis (10040d40/161): 3 probes (`-1.0f * viewUp[0]`, Vector2Set, `1.0f * viewUp[1]`) emit 159 B vs 161 B (`mov` vs `fld/fxch/fstp` for `viewUp[1]`). Reverted.
2026-11-21 RB_SetParticleCloudConstants (10040df0/320): 3 probes (VectorSubtract/VectorScale, RB_SetCodeConstantVec4(177, axis) + `color[4]` + RB_SetCodeConstantVec4(176, color)) reach exact 320 B slot and 100% matched `color[4]` block; `if/else` branch inversion and RB_ParticleCloudOriginsMatch `eax/ecx` swap remain.
2026-11-21 R_LoadMiscModel (100031b0/626): 1 probe declaring `instance` before `origin` = no change (626 B, stack slot order `[esp+0x14]` vs `[esp+0x18]` between `instance` and merged `origin/ground` is an LTCG stack-coloring artifact; remaining `r_bsp_load_obj.cpp` queue rows were already tried in TRIED.md L7-16, L4279-4333, L4687). Reverted.
2026-11-21 R_AddShadowReceivers (10027590/304, ours 321 -> 309) & R_BuildShadowCookieList (10027f40/408, ours 434 -> 419): fixing `viewMatrix` (+0x48), `i != sourceCount`, and sort-key ternaries in R_AddShadowReceivers (-16 B slot: 336 -> 320) plus `for (int i = 0; ; ++i) { if (i == 24) { change = -1; break; } ... }`, `!(candidates[i].weight > 0.0f)`, and `if (change < 0)` in R_BuildShadowCookieList (-16 B slot: 448 -> 432) pair -32 B against +32 B from matching R_AddClearCommandsForFrameBuffer and R_RenderSceneFullbright in `r_scene.cpp`, holding `.text` at 0x10a090 and raising same-offset to 1,283,859. Remaining in R_AddShadowReceivers: loop register allocation (`ebx/ebp` vs `ecx`). Remaining in R_BuildShadowCookieList: `/Op` `fild` stack-round and `candidates[i]` pointer IV vs `[ebp+esi*8]`.
2026-11-21 R_WaterHkt (1002c470/252, ours 264): 1 probe moving `index = 0` into `for (n = -water->N / 2, index = 0; n < water->N / 2; ++n)` = no change (264 B; c2 still CSEs `water->N` into `ebp` in BB1, +1 B -> +11 B inner loop align pad). Reverted.
2026-11-21 RB_TessCylinderDx7 (100401a0/991, ours 1060 -> 1051): `int vertCount = segments * 2; int first; for (first = 0; first < vertCount; first += 2)` shrinks slot 1072 -> 1056 (-16 B) to pair with +16 B from matching all 9 functions in `rb_debug.cpp`, holding `.text` at 0x10a090, bringing `.reloc` to 95,700 B (aligning the last 16.4 KB of `.reloc`), and raising whole-file same-offset to 1,297,761 (70.0965%).
2026-11-21 rb_backend definition order: reordered rb_backend.cpp to retail function order (bound addrs + Ghidra slot sizes); declarations/types hoisted, optimize pragmas kept on Set2D/Benchmark3D, prototypes before the command table. Order inversions 40+ -> 0, same-offset 1,297,761 -> 1,299,237, no losses. Asm lines identical, hash refreshed. Open: RB_WritePointVertex (144 B, uncalled, no retail copy found by byte search) and RB_Rdtsc placement; residues SetLightPropertiesCmd 336/272, SetClipPlanesCmd 256/384, debug block -80.
- Follow-up: retail 1002fd60 is RB_SetClipPlanesCmd and 10031f60 RB_SetLightPropertiesCmd (bodies checked); swapped: same-offset 1,301,995.
2026-11-21 parse_inline.h: non-static __forceinline Com_ParseInternal/Com_UngetTokenInternal keeps one COMDAT copy at the r_material_load_obj head and drops the q_parse copies: same-offset 1,301,995 -> 338,195. Reverted.
2026-11-21 Image_AllocTemp (name unconfirmed) 1000ccb0/53: 100% in place (null-image size read + "$temp" copy), but .text grows 0x40 and LIBCMT/.text tail shift: same-offset 1,301,995 -> 748,941. Parked on gfx/w-alloctemp; land it together with a -0x40 fix after r_image (candidates: duplicate Com_ParseInternal/Com_UngetTokenInternal copies at the r_material_load_obj head +176 and in q_parse). Removing uncalled RB_WritePointVertex as the pair (-144) also loses (807,204).
2026-11-21 pair landed: Image_AllocTemp (+0x40) + RB_IsDecalHidden/RB_HasTechnique (+0x40, both 100%) + removed uncalled RB_WritePointVertex (-0x90, no retail copy, name was unconfirmed): .text stays 0x10a090, same-offset 1,301,995 -> 1,320,758, game 132,903 -> 133,005. R_EndRegistration inline (-0x50) still parked on gfx/w-pairs.
2026-11-21 RB_DrawText 10032850/64 (uncalled wrapper of RB_DrawTextWithCursor: 0x7fffffff chars, unit scale, style 0, cursorPos -1): ours 51 B, 17 instr diffs, and unpaired +0x40. Not landed.
2026-11-21 gfx/a2 Material_LoadBinary (183 vs 171): ours has an extra unused 4-byte frame slot (sub esp,0x48 vs 0x44) and pops after every ri call; retail defers to one add esp. Probe 1: ternary return -> if(!Fixup) return 0; return material: byte-identical. Probe 2: C-style decls at top (path, file, length, material): byte-identical. Reverted.
2026-11-21 gfx/a2 Material_ParseShaderArgument (140 vs 164): code bytes equal retail (relocs only); the size gap is the jump table counted in ours, not code. Not a source issue.
2026-11-21 gfx/a2 Material_CodeSamplerSource_r: while loop -> label + if + backward goto (label "next" collides with a type, use another name): byte-identical 347 B, loop still rotated. Reverted.
2026-11-21 gfx/a3 R_SkinSceneDObj (1001fa70/766, ours 835): retested the w-model7 probe (GetSurfaceData writes straight into skinCmd.surfacePartBits, no partBits copy; matches retail cmd at S+0x5c, partBits +0xc, matOffset +0x1e): 835 -> 813, frame 0xfc4 -> 0xfb4 (retail 0xfac), but .text 0x10a090 -> 0x10a070 and same-offset 1,320,757 -> 766,192. Reverted; keep it only paired with +0x20 elsewhere in r_model (the too-small Skin* bodies). Rest of the gap: retail calls R_ProcessFrontendCmdInternal (10020be0) with stack args (push 0,&cmd,type) from one shared call site for both branches; ours inlines the type-2 dispatch to R_SkinRigidXModelCmd and passes regs to the 6/7 call. That callee is static in r_rendercmds.cpp, so the fix is its LTCG convention, not r_model.
2026-11-21 gfx/a1 r_dpvs: R_CreateOccluderEdgePlane now 362 B = retail (73896247): first branch Vec3Cross(delta1, delta0, coeffs) plus coeffs[3] terms written v0[2]*c2 + v0[0]*c0 + c1*v0[1]; emitted dot order still z,x,y (retail y,x,z), 28 diff lines left. Same-offset 1320757 -> 1320746: coincidental, the whole TU sits +0x10 because r_debug starts at 10005980 (retail 10005970; drift comes from r_bsp_load_obj, R_LoadWorldInternal +36).
2026-11-21 R_AddCullGroup (100093a0/217, ours 189): startSurfIndex hoisted after the viewCount store -> 241 B (worse, loop counter spilled). Blocker is the callee: retail R_AddDrawSurf takes material in eax, sortGroup in ecx; ours keeps material in ebx (same open item as TRIED R_CopyRefEntityToScene / R_AddDrawSurf body). Fix R_AddDrawSurf in r_scene first. Reverted.
2026-11-21 R_PortalClipPlanes (ours 1513 vs 1439): normal loop via `const float *normal = normals[index]` -> identical size, reverted. Retail loop keeps a pointer to normals[i][2], stores the side bytes before frontal=255 and does the dot x,y,z; ours hoists frontal and keeps two extra pointer spills (frame 0x644 vs 0x630).
2026-11-21 scorer note: 15 'wrong-size' unmatched fns (R_CreateDeviceResources, Material_ParseRuleSet, R_ApplyPicmip, Image_LoadFromData, RB_SetRenderTarget, RB_TouchAllImages, R_ConsoleTextWidth, R_LoadAabbTrees, Material_RegisterBuiltins, RB_CalcSunSpriteSamples, R_LoadEntities, RB_ApplyFilterPasses, R_BeginCubemapShot, R_Shutdown, R_UpdateFrameDvars) have 0 masked instruction diffs: the size gap is jump tables / pairing in unmatched.py, not code. They wait on callee binding only. r_dpvs R_CreateOccluderEdgePlane at retail size is on gfx/a1 73896247 (same-offset -11 from upstream r_bsp_load_obj drift); land with that drift fix.
2026-11-21 R_AddDrawSurf: sort=*surface; sort += expr; stores through data->drawSurfs[count] (no drawSurf local): 122 B, 40 diffs, regs still material ecx / entIndex eax; same-offset -1,227. Reverted.
2026-11-21 R_AddDrawSurf RA log (ra_gfx.sh + cpick): ours pops lmapIndex/entIndex/material at equal n3=14 with n17 8/7/6 (param order), so entIndex->edi (enters in eax), material->ebx (enters in ecx); retail needs material->edi, entIndex->ebx. The entry register follows the body pick. Dead (all identical code, so=1319531 with the no-drawSurf form): operand order material+(ent<<10) (canonicalised), material copied to a local (copy removed before RA). Lever must change n3 (ref weights) of material vs entIndex, not order/locals. DEFER.
2026-11-21 R_CreateShadowCookie (100276d0/499, ours 550): scalar size locals, CSE'd expression form, `lookup[i][1] *= -1.0f` (retail fmul [-1.0]): size stays 548-564, our frame keeps `and esp,-8` and spills the size temps; retail keeps them on the x87 stack and does not unroll the i<2 loop. Cause of the aligned frame not found. Reverted.
2026-11-21 R_BuildShadowCookieList (10027f40/408, ours 419): retail hoists 1/(cap*fadeRange) above the loop, tests weight==0 (fucompp/0x44) not weight>0, and skips the seconds update when lastTime == -1 (init value). Those forms give 429-435 B (weight local adds an int copy; our seconds keeps fild/fstp/fld rounding even without the (float) cast). Reverted; retail shape notes kept here.
2026-11-21 R_SkinCachedVertices/Dx7: MatrixTransformVector43(in->offset, axis, xyz) replacing AxisTransformVector + VectorAdd = retail sizes 777 / 623 (offset read from memory, axis[3] fused). Kept.
2026-11-21 R_DrawShadowCookies: for (i < count) with an early `continue` (instead of if + do/while) makes LTCG inline the post-loop R_AddCmdSetRenderTarget and group-section emits as retail: 706 -> 840 (retail 839). Kept.
2026-11-21 R_FinishStaticModelLightingCache: memset(&smodelLoadGlob, 0, sizeof) for the five field clears (retail zeroes all five from one edx) = 219 (retail 214, same 224 slot). Kept.
2026-11-21 R_CubemapLighting (384 slot, ours 336): retail uses fidiv [height], width float hoisted, int faceIndex, loop-head alignment lea pads and stack-only args; not attempted beyond the read.
2026-11-21 parse copies (parked gfx/w-parse 1 commit): retail binds Com_UngetToken == UngetTokenInternal (1005f3f0, 82 B) and Com_Parse == ParseInternal (1005fa50, 68 B): one function each, inlined per site by LTCG. Our static __forceinline header core emits unreferenced private copies in r_material_load (0xb0 at 10018250 = the whole +176 drift at the head of r_material_load), q_parse and r_bsp_load. Single plain functions (no noinline, all sites renamed) remove every copy: .text -0x160, material drift +144..+304 -> -32..+80, only loss Material_LoadPassVertexDecl 587 -> 586 (its Com_UngetToken site). Needs +0x160 of real missing code elsewhere before it can land (old copies were hiding it); r_bsp_load head copies (FloatIdentity/LittleShort/LittleLong/FloatFromBits per KNOWLEDGE) are part of it.
2026-11-22 gfx/w-parse2 Material_LoadPassVertexDecl (586 vs retail 587 with the parse copies removed): retail calls the destination Com_Parse out of line (mov ecx, ebp; call) and inlines Com_UngetToken at the end branch; ours inlines that Com_Parse and calls Com_UngetToken. Probe A: end branch moved after the loop via break: identical code, reverted.
Probe B: __forceinline on the Com_UngetToken definition drops the out-of-line body retail keeps (link fails, unresolved). Rejected.
Probe C: || chain split into separate ifs with token locals: identical code, reverted. Probe B shows r_material_load_obj is the only object still calling Com_UngetToken out of line; the choice is LTCG-side and survived three source shapes.
2026-11-22 Material_CodeSamplerSource_r as tail recursion with a break-search and explicit not-found test: 353 B (retail 303), worse than the loop (347). Reverted.
2026-11-22 r_rendercmds R_ProcessFrontendCmdInternal (ours 144 B with eax/ecx/edx args and tail jmps; retail 10020be0 is cdecl with push ecx frame and no tail calls, 0xc0 + table): static removed, identical output (linkage was not the cause). Reverted.
2026-11-22 RB_TessCylinderDx7 (ours 0x41b, retail 0x3da): the 0x40 excess is RB_TessOverflow inlined at its overflow check, retail calls 1002df40 (retail has 20 out-of-line calls, ours 19; End/BeginSurface pairs elsewhere equal). Probe 1: __declspec(noinline) RB_TessOverflow: .text -0x210 (retail inlines it in other objects). Probe 2: RB_CheckOverflow(vertCount + 2, segments * 6) at the site: identical output. Both reverted.
2026-11-22 r_image R_InitImages (208 B, retail 124): inlines Image_GetAvailableHashLocation through R_InitRawImage where retail calls 1000cb40; removing static: identical. Our Image_Register takes imageTrack in edi (retail eax), so RegisterBuiltinImages is 4 B short.
2026-11-22 Material_CodeSamplerSource_r: retail loop = eliminated tail call (writes subtable into the sources arg slot [esp+0x20], jmp to the MatchToken top). Real tail recursion in KisakCOD shape (not-found test inside the search loop): byte-identical to the loop form (347, rotated). #pragma optimize("s", on) around it: 233 B (too small, other layout). Reverted pragma; recursion form kept as source shape.
2026-11-22 __forceinline on R_BeginDrawGroupLoop / RB_PushMatrixStack (retail: 0 direct calls, ours 1 each): drops the out-of-line body, cross-TU sites unresolved at link. Reverted.
2026-11-22 rotated loops (CodeSamplerSource_r / ParseCodeConstantSource_r): Material_MatchToken(text, ".") at the top, and dropping __declspec(noinline) from both: identical output each. Reverted.
- 11-22: RB_GetMaterialImage split: plain function + body written into RB_SetupPassDx7. SetSamplerFromArgument 80 (= retail), SetPixelShaderArguments 352 (retail slot 336), .text 0x10a0e0 -> 0x10a070. SetupPassDx7 stays 1072 vs retail 1124: its inlined code-image switch is a jump table from 0 (`cmp eax,5`) where ours biases (`add eax,-2; cmp eax,3`), and retail keeps an extra 0x8 of frame. Kept (sizes first); same-offset 751868 -> 736531 from alignment only.
- 11-22: R_GetConsoleIcon: case 19 before 17 (retail block order): no size change (0x13c vs 0x135; retail keeps the low byte in the dead width-arg slot, ours adds push ecx). Reverted. R_PortalClipPlanes: float nearest: no change, reverted; residue is the normal-plane remainder loop spilling 3 vars.
- 11-22: R_AddCullGroup hoisted startSurfIndex (with or without surfIndex local): retail induction vars appear, but size 0xf1 vs retail 0xd9 because R_AddDrawSurf's LTCG convention differs (ours material in ebx, sortGroup in eax; retail material in eax, sortGroup in ecx), so i spills. Fix R_AddDrawSurf (r_scene 10024380, ours 108 vs 117) first, then retry. Reverted.
- 11-22: Image_GetAvailableHashLocation declared __declspec(noinline): R_InitImages 208 -> 128 (= retail slot) but R_LoadLightmaps 1552 -> 1408 and R_ShutdownImages 336 -> 256 (retail inlines it there), .text 0x109f70. Reverted. Needs a per-site lever.
- 11-22: Material_LoadPassSamplersDx7 rewritten to call Material_LoadPassSamplerDx7 + TexCoord: LTCG calls it out of line (816 -> 544, retail 764 inlines it with Com_MatchToken expanded). Reverted; the hand-expanded form stays. Residue: retail keeps samplerIndex in bp, ours spills it.
- 11-22: R_SkinSceneDObj branch order swapped (skinned first): identical output. Reverted.
- 11-22: RB_ApplyMaterialImageOverride `default: return;` gives retail's unbiased 0..5 jump table, but RB_SetupPassDx7 then calls it out of line (1072 -> 912). Kept the standalone fix and wrote the switch into SetupPassDx7 (sizes back, same-offset 733607 -> 738882). In the inlined copy, `default: goto` past the if makes its table unbiased too, but same-offset fell to 732878 with no size change; not kept. `case 0: case 1: return;` alone: same out-of-line flip.
- 11-22: RB_DrawSurfTechnique: single exit via else-if: 176 (too small, range check folded away); tail-mergeable returns: no change; goto addFog shared tail: 192 = retail slot, kept. Residue: retail loads reType into esi (push/pop esi).
- 11-22: RB_DrawFrameColorDebug: partial 4th color (c1,c2) 320 -> 304; retail per-color store order (255s first): same size, store order now equal; 4th as color | 0x00ffff00 gives retail's or ebx: 0x121 vs 0x11e, slot 304 vs 288. Left: retail zero in ecx (shared with the 0.0f pushes) and 0xff in al, ours reuses eax.
- 11-22: RB_GetCodeImage(unsigned int code): identical bytes (still eax entry + ebx copy). Reverted. RB_ChangeGenTexCoords byte param: kept (+16 SetupPassDx7).
- 11-22: RB_GetCodeImage case 17/18: def local (single load) 640 -> 624 but retail loads def twice; light pointer local: identical to base. Retail never writes ebx (lea eax,[ebx-0x11] for the light index) and enters in ebx; ours enters in eax and folds -17 into imul ebx. Reverted both.
- 11-22: Material_CodeSamplerSource_r: recursive call wrapped as 'if (!f()) return 0; return 1;' or 'return f() != 0;': tail call is no longer removed (a real recursive call, 320 B, same-offset 822102), not retail's shape (retail removes it with a jmp and no rotated copy). Reverted.
- 11-22: Material_LoadPassVertexDecl: retail = loop-top and destination Com_Parse inlined (Com_ParseExt calls), source Com_Parse out of line (0x131), Com_UngetToken inlined. No per-site lever found yet (inline_depth applies per function).
- 11-22: R_LoadLightmaps (retail 0x613 = slot 1568, ours 0x606 = 1552): retail recomputes (high0<<20)*wide0 three times for images[1..3] and keeps 512/4 init in eax/ecx; loop form and inline-shift form give identical output. Reverted.
- 11-22: R_SkinSceneEnt uncalled copy: retail has it in r_model (1001fd70), ours in r_dpvs (first COMDAT, 10005d80; -16 drift at r_dpvs head). static inline / static __forceinline in r_dpvs+r_shadowcookie: extra static copies emitted (NOREF). Decl-only there + plain def in r_model: copy moves to r_model but alignment returns to pre-skin22 (DrawModel 112 = retail, CreateShadowCookie/SkinSceneDObj/SkinXModel +16 each). Strong def + inline defs: LNK2005. All reverted.
- 11-22: floor(float) copies: retail has one in rb_backend (1002dda0) and an uncalled one in com_math (10058200). floorf(time) in rb_backend+rb_shade RB_SetMaterialTime moves ours to rb_backend 1002dd90 + com_math 100581c0 (retail placement), .text unchanged, but RB_GetObjectiveColorDx7 (100399d0) flips one fmul/mov schedule (tie-like) -> checkpoint loss. rb_backend-only: copy goes to rb_shade instead. Reverted; retry once ObjectiveColorDx7 neighbourhood settles.
2026-11-23 Material_LoadPassVertexDecl 100191a0: hand-inlined Com_UngetToken body at the end branch now inlines like retail, but the source Com_Parse is still inlined (retail calls 1005fa50 at +0x131): size 0x27f vs 0x24b, .text +0x30. Adding hand-inlined loop-top and destination Com_Parse bodies (only one Com_Parse call left) changes nothing: LTCG still inlines the lone source call, so it is not a per-function inline budget. inline_depth(0) is blocked: Com_GetParseThreadInfo would stay a call and g_parse is file-static. Reverted.
2026-11-23 Com_Parse out-of-line pattern: retail ParseSamplerSource calls Com_MatchToken then Com_Parse out of line at 196bf (right after a "." match); ours inlines Com_ParseOnLine/Ext there and calls different callees (1005f630, 1005fa90). The out-of-line sites are not simply "first" or "last" in their functions. Pattern still open.
2026-11-23 VertexDecl inline-count probe: hand-inlined only the destination Com_Parse. LTCG still inlines loop-top + source Com_Parse and still calls Com_UngetToken (size 0x24a), so no "N inlines per caller" budget explains it. Com_UngetToken bodies are identical (82 B). Retail calls UngetToken out of line at 5 sites and Com_Parse at 6; ours 6 and 5: the swap is only in VertexDecl. Reverted. The earlier 196bf comparison is valid: retail ParseSamplerSource is 10019620, so 196bf = its second Com_Parse, same as ours.
2026-11-23 VertexDecl while (!strcmp(Com_Parse(text), "vertex")) loop with unget/alloc after it: 0x245, same inline choices (source Com_Parse inlined, UngetToken called). Reverted.
2026-11-23 R_PortalClipPlanes: normal copy as three component stores (not memcpy) + DotProduct: 1504 -> 1440 = retail slot, kept. Same plus spelled-out dot: 1312 (overshoot), reverted. .text 0x10a030 -> 0x109ff0.
2026-11-23 r_shadowcookie 100278d0/19 uncalled clear helper (color in eax, ClearScreen(7, color, 1.0f, 0)): added as R_ClearShadowCookieTarget (name unconfirmed) and called from R_DrawShadowCookies; bytes identical to retail. Kept, .text 0x10a010.
2026-11-23 R_CreateShadowCookie: the TU-wide #pragma optimize("p", on) spilled the size vector; bracketing this one definition with optimize("p", off/on) keeps it on x87 like retail (544 -> 528, retail 512 slot). Sum written x,y,z gives retail's z,y,x fld order (kept). lookup[i][1] *= -1.0f on top: 528 -> 544, reverted. Left: R_SetShadowViewParms arg convention (retail mins/maxs both pushed, ours mins in eax) and viewParmCount++ (ours inc mem).
2026-11-23 R_SelectPointLights: while(++lo<hi..)/while(--hi>=lo..)/if (lo > hi) break: identical size (128 vs retail 144). Reverted.
2026-11-23 RB_DrawFloatZDebug/RB_DrawShadowDebug: VectorCopy4 for the saved codeConsts[27] (instead of memcpy) keeps it on the stack: both 256 -> 272 = retail size, but 10 baseline matches lost (10012e70, 1003d4c0, 1003df90, 1003e0b0, 1003e2a0, 1003e4b0, 1003e9b0, 10033a90, 10032120, 10033f80; 965 -> 923 fns). Reverted; needs a form that does not reference VectorCopy4.
2026-11-23 RB_DrawFloatZDebug/RB_DrawShadowDebug: saved codeConsts[27] copied element by element (retail keeps it on the stack) and the [1..3] = 0 chain split into three stores in order: both 256 -> 272 = retail, bytes match except the RB_DrawStretchPic callee binding. The chained a = b = c = 0 stored 3,2,1 and its binds broke backEnd for 10 other functions. Kept.
2026-11-23 RB_SetClipPlanesCmd: cmd count compared first and no & 31 on the shift: 256 -> 272 = retail size (only ebx push placement left). Kept.
2026-11-23 RB_SetLightPropertiesCmd: backEnd.light[cmd->lightIndex] written out at each copy (no light pointer local): 336 -> 384 = retail slot (0x17e vs 0x173); retail copies each vec4 as four dword moves re-reading lightIndex, ours differs in copy form. Kept, .text 0x10a060.
2026-11-23 RB_DrawLines2D non-static (retail caller pushes count and verts; ours passes verts in eax): identical output, reverted.
2026-11-23 R_GenerateOutdoorLookup: loops written != 512 (retail jne with 512 in esi): 224 -> 208 = retail slot. Kept. Rest is the fsub-bias floor (rb_light I_ffloor asm form), not copied: new asm needs owner approval.
2026-11-23 RB_ProjectParticleCloudAxis: split axis[1]/axis[2] = 0 stores and viewUp[0] * -1.0f: 0x9b -> 0x9f (retail 0xa1; retail copies radius[1]/viewUp[1] through x87). Kept. optimize("p") on it: 0xdf, reverted.
2026-11-23 rb_light I_ffloor __forceinline: identical output (copy stays at rb_light head). Reverted. Still needs owner OK to move the asm helper so r_outdoor owns the copy (fixes rb_light -48 and R_OutdoorEncodeHeight bias).
2026-11-23 R_LoadWorldInternal: retail calls Image_Register (1000d200) from the inlined R_RegisterOutdoorImage; ours inlined it. #pragma inline_depth(0) around R_RegisterOutdoorImage: 1296 -> 1264 = retail. Kept.
2026-11-23 R_ProjectPortal under optimize("p"): 592 -> 656 (retail 608) and R_PortalClipPlanes 1440 -> 1456. Reverted.
2026-11-23 R_CubemapLighting (336, retail 384): yCoord inside the x loop and faceIndex != 6 loops: identical output. Reverted.
2026-11-14 gfx/w-ffloor14 (owner-approved): rb_light I_ffloor asm body moved unchanged into universal/com_math.h (TU_STATIC, next to I_fround); r_outdoor WorldToTexel/EncodeHeight use I_ffloor(x) without the -0.5f: both 96 -> 80 B = retail, out-of-line ?I_ffloor@@YAHM@Z now at r_outdoor head (ours 10020490), rb_light head copy gone, RB_GetLightingAtPoint still inlines the fsub-qword form. R_GenerateOutdoorLookup 211 -> 208 (retail 201). .text 0x109fe0 -> 0x109fb0 (sizes now retail, net shrink). source_coverage asm locks need the coordinator refresh.
2026-11-23 I_ffloor moved to com_math.h (owner OK: asm as the original source has it), used by R_OutdoorWorldToTexel/R_OutdoorEncodeHeight: both 96 -> 80 = retail, the out-of-line copy now sits at the r_outdoor head (retail 10020530), rb_light head copy gone. Kept, .text 0x10a010.
2026-11-23 SinCos as the fsincos asm form (retail copy 10058260, owner OK): VectorRotate 256 -> 288 = retail. Kept, .text 0x10a030.
2026-11-23 R_SkinXSurfaceRigid indexed for loop (in[i]/out[i], no stepped pointers): 128 -> 160 = retail slot; R_SkinXSurfaceSkinned 208 -> 192. same-offset 725620 -> 765880, .text 0x10a040. Kept.
2026-11-23 R_SkinXSurfaceRigidDx7 same indexed loop: 112 -> 128 (retail 112 slot), same-offset 765880 -> 737685. Reverted.
2026-11-23 R_PreSkinXSurface rigid block last (if (!surfRigid.vb) {...} rigid return at the end): 336 -> 352 = retail slot. same-offset 765880 -> 737712 (alignment swing, .text 0x10a050). Kept: size toward retail.
2026-11-23 R_PreSkinStaticSurface same rigid-block-last reorder: no size change (464, retail 480). Reverted.
2026-11-23 R_PreSkinStaticSurface: cachedLods[lod] re-read at each use plus rigid block last: 0x1d6 -> 0x1db (retail 0x1df), head and tail now byte-equal; kept. Left: retail stores lockAddr+used to a 4 B stack local before the jne; a named local (byte *cachedVerts) gives no change.
2026-11-23 R_SkinSceneDObj (800 slot, retail 768): one shared R_AddFrontendCmd(cmdType, cmdData) call: 752 (overshoots), .text 0x10a020. Retail keeps two calls that cross-jump into one call of 10020be0 with stack args (push 0/&cmd/type then jmp); ours passes eax/ecx because R_ProcessFrontendCmdInternal gets a custom LTCG convention. Fix belongs to that callee's convention. Reverted.
2026-11-23 VertexDecl: vertex path first, unget/alloc in the else: same inline choices (ext ext ext UNGET). Reverted.
2026-11-23 RB_TessXModelSkinnedUncached: renderer if/else with two Com_Memcpy calls (36/64 strides as constants) instead of a stride ternary, as retail branches: 288 -> 304, .text 0x10a060, same-offset 737711 -> 740663. Kept.
2026-11-23 RB_TessCylinder center[1]/[2] written endpos + origin: identical output (commutative order is normalized). Reverted.
2026-11-23 rb_sky/rb_state seam (retail 1003c0b0..1003c100): retail emits an uncalled Vec2MA-shape copy (0x18) and three uncalled 0xe stateBits setters (eax = unsigned[2]: {0x18128812, 0xe00e0007}, {[1]=0xe00e0007, [0]=0x19128912}, {0x18128812, 0xe00e0007}). Ours emits uncalled RB_InvalidateCodeMatrix / RB_ValidatePrimaryCodeMatrix / RB_UsingDx7Renderer copies there (0x20 each); retail has no out-of-line copy of those three anywhere (byte search). Mac rb_state.c has the matrix helpers as static functions and the state-bit values only inline in RB_SetInitialState; no name for the setters. Not changed: needs the rule for which statics get stray copies.
2026-11-23 R_CubemapLighting under #pragma optimize("p", on): 336 -> 384 = retail slot (per-row width conversion to the stack, fidiv height). On the w-parse2 content .text becomes exact 0x10a090, same-offset 1345618; only loss 0x100191a0.
2026-11-23 VertexDecl hybrid on the single-function parse tree: local static __forceinline Com_ParseInternal/Com_UngetTokenInternal used only at loop top, destination and pushback (pre-parse shape): .text 0x10a090 -> 0x10a170 (stray private copies return), loss stays. Reverted.
2026-11-23 RB_GetLightingAtPoint: int corner (retail sar) and nearest-cell coords as locals before RB_GetNearestGridColors (retail left-to-right eval): 82 -> 4 diff lines, stack frame now equal. Left: inlined RB_DefaultGridColors schedules mov eax,1.0f before the first zero store (same in the standalone copy 100362d0); row-0 store reorder gives no change.
2026-11-23 RB_Set2D: projection.valid[1..3] = 0 as a loop -> byte-identical (xor cx word+byte after matrix copy). Binding still waits on RB_EndSurface->RB_DrawOptimizedTessSurface.
2026-11-23 RB_DefaultGridColors as six Vector4Set calls -> it and RB_GetLightingAtPoint byte-identical. Chain now waits on RB_DrawGridCellBox.
2026-11-23 RB_DrawGridCellBox: vec3 origin cell, VectorCopy to mins, maxs = origin + 32/64 -> byte-identical (float-only locals gave right size, frame 12 B short).
2026-11-23 RB_InsertGridVisLog: (4) plain *(ushort*)&s_vc_log[6*index(+2/+4)] stores, no volatile: retail [esi+eax] operand order but no s_vc_log reloads (99 B, like original 99); (5) same spelling via volatile ref: reloads back, order [eax+esi] again. s_vc_log address never taken in the TU, so the reload cause is still open.
2026-11-23 Image_TrackFullscreenTexture: width switch with explicit case 0 (load) / case 1 (640): 172 B, spills width to stack, far worse. Reverted.
2026-11-23 Image_GenerateWaterColor: all 6 store orders of color[0..2] now tried: 210 (base) 2 lines, 012 4, 102 14, 120 4, 201 6, 021 6. Store order is not the lever; next: union/GfxColor form.
2026-11-23 RB_TessRailCore: float length = (float)sqrt(sum) hoisted before the color pack, used as length*0.00390625f in both calls -> byte-identical. Binding waits on RB_AddLineDx7 -> ...
2026-11-23 RB_InsertGridVisLog: Mac Steam MP has a single static __ZL8s_vc_log and no count symbol (retail log 10764578, count 1076457c, no address taken anywhere in .text). Probe (6): static struct {byte *entries; int count;} s_vc_log, plain stores: [esi+eax] order but still no reloads (99 B) and loses 0x100376c0. Reverted. Reload cause still open (not escape, not struct).
2026-11-23 RB_SetVertex2D: VectorSet/Vector4Set/Vector2Set helpers on the indexed vertex (no pointer local) -> byte-identical; scheduling followed the helper calls, as with RB_DefaultGridColors. A vertex pointer local adds a lea base (149 B).
2026-11-23 RB_SetVertex3D: same Set-helper form -> byte-identical.
2026-11-23 RB_UpdateViewportConstants: per-function #pragma optimize("p") -> 396 B, 129 lines, worse. Reverted.
2026-11-23 balanced set (-32/+32, .text stays 0x10a090, same-offset 1,345,626 -> 1,364,197):
- RB_SetVertex4D / RB_SetLitVertex4D: Set helpers + float invW = 1.0f / w local (reassigning w kept 1/w live, fstp st(0)) -> both byte-identical, -16 slot each.
- RB_DrawSunSprite / RB_DrawSunSpriteDx7: seed via if/else VectorSet (the -direction[0] arg goes through a temp), sum = VectorAdd(up, right), difference = VectorSubtract(right, up), vertex rows VectorAdd/VectorSubtract with direction -> both byte-identical, +16 slot each.
2026-11-23 MatrixRotationX: three VectorSet rows -> 114 B (push esi, worse). Reverted.
2026-11-23 VectorRotate: / 180.0 (retail fdiv qword) instead of 180.0f -> constant matches. Left: c/s stack slots swapped (decl order and second-term order have no effect, compiler normalises). Kept 180.0.
2026-11-23 RB_TessSunBillboard: z bias fused into each vertex x/y/z group (retail order) -> still 594 B, frame 0x50 vs retail 0x64 (retail keeps an offset vec3 [y, zBias, x] + clip + identity). Reverted.
2026-11-23 R_CullPointAndRadius: DotProduct(origin, plane->coeffs) + coeffs[3] (com_math helper, origin first) -> byte-identical; R_CullSceneLights (inlines it) also matches.
2026-11-23 R_IsOccluderOutsideView (via R_OccluderBehindPlane): DotProduct(vertex, plane) and R_DpvsPlaneDistToPoint(plane, vertex) both leave the same single product operand swap. Reverted.
2026-11-23 Material_CacheShaderText: &buffer[nameLength + 1] and buffer + nameLength + 1 (no parens): both keep [eax+esi+1] (retail [esi+eax+1]). Reverted; 4 address spellings now tried.
2026-11-23 RotatePointAroundVector: exact client-1.0 matched body (rad local, expanded final dot): gfx keeps the +0ce fstp scheduling diff (10 lines). The client match does not carry over; LTCG context differs. Reverted.
2026-11-23 RB_ScreenRadiusToWorld: DotProduct(up, axis[2]) and VectorScale(m[1], height, up): unchanged (118 B, one fxch short). Reverted.
2026-11-23 R_CubemapShotAlpha: dropped the halfSize local, dx.cubemapShotRes * 0.5f written at each use inside VectorScale/VectorMA -> byte-identical 266 (slot 272 unchanged). Lever: a hoisted local for a repeated expression changes x87 stack/temps.
2026-11-23 IntersectPlanes: last-block v[1] as plane[1][3] * (...) (normal operand order): identical output, pop esi still one fld late. Reverted.
2026-11-23 RB_ParticleCloudOriginsMatch: *(b + index) - *(a + index): unchanged (esi+ecx operand order). Reverted.
2026-11-23 RB_DrawLines2D: non-static (hoping for stack args): still eax regpass, 748 B. Reverted.
2026-11-23 RB_StretchPicRotateCmd: no-cast vertex + halfSize[2]/center[2] arrays: frame still 0x24 (retail 0x2c), 625 B. Reverted.
2026-11-23 RB_StretchPicRotateCmd/DrawQuadPicCmd/DrawSpriteCmd: cmd->material passed directly to RB_SetTessTechnique: no code change (so flat). Reverted.
2026-11-23 RB_DrawQuadPicCmd: (1) no (unsigned short) cast on vertex: movzx gone, but ours still stores indexCount before vertexCount, retail stores vertexCount first and keeps index in ecx; (2) swapping the vertex/index decls: no change; (3) tess.vertexCount = vertex + 4 / tess.indexCount = index + 6: worse (360 B). Reverted.
2026-11-23 R_DownsamplePixelData: colorScale/nextSample locals dropped, expressions written at each use: 361, stride still in edx, worse head. Reverted.
2026-11-23 R_SkinXModelCmd: g_skinBuffers[context].matArrayBuf at both uses instead of the bones local: 152 -> 169. Reverted.
2026-11-23 Material_ParseRuleSetCondition "default" arm (retail test/setne al, then xor/test/setne cl, dec, and 2): `?:` form = neg/sbb/and/add; `bool matched = ... != 0` gives setne al + dec/and (one conversion short, fn 346 -> 330, .text -16). Retail needs a second bool->int conversion; next try a Bool/bool round trip. Reverted.
2026-11-23 R_IsOccluderOutsideView: explicit mixed spelling (v0*p0 + p1*v1 + p2*v2) is inert, same element-0 swap. Not probing further (spelling does not reach it).
2026-11-23 R_AddCellCullGroups (10009690/55): count-first early return (59 B, worse), indexed for loop (61 B, worse); base pointer walk keeps only the arg reg (eax vs retail ecx) + push esi order diff. 3 probes total, reverted.
2026-11-23 R_IsShadowReceiverOutside (10027540/69): plane pointer walk (++plane), planes[i] indexed without local, i < 5 instead of != 5: all keep the +8 base (retail add ecx,4). 3 probes, reverted.
2026-11-23 R_IsBoundsOutsideView/R_IsAabbOutsideView: first plane loop via R_DpvsPlaneNearCornerDist(plane, bounds) <= 0: no change; the diff is in the occluder loop (NearCornerInFront, load order 2,1,0 vs retail 1,0,2). Reverted.
2026-11-23 R_AddModelRefEntity (10023cc0/128): sceneEnt local before the entity copy, after the copy, and after-copy + memcpy instead of struct assign: none fix the refEnt arg load order (ours loads [esp+8] before the entities base) and the after-copy forms grow .text +0x10. 3 probes, reverted.
2026-11-23 R_AddStaticModelToCell (1002a200/69, ours 66): GfxCell *cell local (cell, smodelIndex, tree order) gets retail's esi=world but swaps the arg regs (cellIndex ecx, retail eax) and grows to 74 B; smodelIndex-first order and (cellIndex, smodelInst, world) param order: identical 74 B. Reverted.
2026-11-23 FresnelTerm (1002c370/201, ours 203): no sumAngle/diffAngle locals (205 B, retail spills sum to [esp], keeps diff in st); diffAngle inline only (203, same cleanup diff); else-if clamp (same). Reverted.
2026-11-23 R_CacheStaticModelSurface (1002b7f0/193, ours 195): loop as xsurf->vertCount > (1 << sizeBits) fixes cmp/jg (so +1, keep for a later set); then if (cached) {...} and whole body nested under !deviceLost && vertCount <= 512: both inert (fail block still out of line after the epilogue, no lea loop pad, mov eax,esi before pop edi). Reverted.
2026-11-23 R_Init: calling RB_RegisterBackendAssets() (retail inlines it) moves "fonts/smalldevfont" into rb_backend at retail 1019791c (PINNED string placement) and shrinks R_LoadFont 246 -> 230 (retail 228), but .text -0x10. Parked as a balanced-set member: ~/gfx_tools/measure/font_set.patch. Needs a retail-true +16 (slot candidates: R_ConvertSurfaceBones 67/84, R_DrawConsoleText 477/483, RB_UpdateViewportConstants 346/366).
2026-11-23 r_texturemem: dead "NULL device" description store in R_DDEnumCallback puts the unreferenced retail literal at 10197600 (+271, .text unchanged). Store shape HYPOTHESIS; literal + placement PINNED.
2026-11-23 rb_state RB_SetViewport: "if (!viewport) RB_LogPrint(\"Viewport is NULL\\n\"); else ..." in the log branch places the unreferenced retail literal exactly at 1019913c, but the null test survives (.text +0x30, baseline loss). Retail source shape for this dead literal still open.
2026-11-23 R_InitSystems calling R_InitLightDefs() (retail inlines it): "light_dynamic" moves to r_light at retail 10194220, R_InitSystems/R_InitLightDefs both retail size (.text +0x10). With the R_Init font change (-0x10): .text exact, no loss, but so 1358402 (-8 KB) because R_DrawConsoleText is one slot short (477 vs retail 483; old R_LoadFont 246 hid it). Set saved: ~/gfx_tools/measure/init_set.patch. Lands when R_DrawConsoleText matches.
2026-11-23 R_DrawConsoleText with the Mac demo STABS locals (iconWidth, iconHeight, xOfs, iconY, iconWasFound, iconHorzFlip, convertedString, stringRemaining, curColor): identical bytes. Residue = LTCG register choice (ours caches style in ebp and font in esi; retail font in ebp, string in esi, style reloaded).
2026-11-23 R_GetConsoleIcon Mac names (i, tokenValue) + case order 16,19,17,18: worse (so -19); retail still spills tokenValue into a dead stack-param slot (no push ecx), ours allocates a frame slot.

2026-11-23 a1 RB_DrawSpriteCmd Mac shape (execState/cmd/ent declared at top, cmd->header.byteCount advance, material inlined): so -2, worse. Retail reloads execState after RB_SetTessTechnique and reads cmd+0x14 first; ours keeps execState in eax and reads +0x10 first. Reverted.
2026-11-23 gfx/a2 Mac-shape probes (macshape.txt): R_AddBModelSurfaces Mac locals bmodel/count/surfIndex as `for (count = surfaceCount; count; --count)` -> 95 B (retail 99, ours 107), wrong: retail keeps an up-counter and reloads bmodel->surfaceCount each pass, so the count-down form is out; open gap is the inlined R_AddDrawSurf register order. R_AddWorldSurfaceWithCull Mac `tris` local before the cull: no size change (0x88 vs 0x82); retail passes only stackLevel on the stack to R_IsBoundsOutsideView and has no ebx save. R_LoadWorld Mac reg local sunParse: no change; the 5 B gap is Image_Register("$sunhalfangle") which retail calls through an LTCG register-arg helper (ecx=0, eax=8, edi=name).
- 2026-11-23 a3 Mac-shape probes: Image_Register (1000d200/94) as Mac shape (param imageName, inlined FindExisting, then call Image_Load): 89 B, text 0x10a080, so 1366398 -> 850850. Reverted.
- 2026-11-23 a3: the 5 open-coded "MatchToken: %s != %s" warnings in r_material_load_obj.cpp (ParseRuleSetValue, ParseVector, LoadPassSamplersDx7 texture/[/=) replaced with Material_MatchToken: text 0x10a090 -> 0x109ec0 (-464), so 324552. Big drop, reverted; patch in gfx_tools/measure/a3_matchtoken_probe.patch.
2026-11-23 R_DrawConsoleText do { } while (string) with an early return: identical bytes (compiler rotates the while loop the same way). Register tie unchanged.
2026-11-24 R_DrawConsoleText on init_set: font->pixelHeight read at each of 3 uses (no fontHeight local): identical bytes (CSE). Diff vs retail: retail font ebp, string esi, style reloaded from [esp+0x460], plus a 2 B loop-top pad (lea ebx,[ebx]); ours style ebp, font esi, string edi. Reverted.
2026-11-24 RB_DrawTextInSpace (10032a50/442, ours 429): start built in two passes (org - 0.5x, then -= 0.5y) and glyph rows as VectorMA(start,x0)/VectorMA(pos,y0)/VectorScale x2/VectorMA(start,dx): 442 = retail size, .text +0x10. Left: int->float temp in a frame slot, retail reuses an incoming param slot [esp+0x5c]. Kept (needs a -16 partner).
2026-11-24 RB_LookupColor (10032370/76, ours 83): byte index, switch on '8'/'9' (both case orders), default stores 0,1,2 then 3, ColorIndex() call, ColorIndex returning unsigned char, Kisak ColorIndex body: all 82 B, same shape (ours folds index=7 straight into the table path, retail merges and does cmp eax,8). Reverted.
2026-11-24 Com_MatchToken without __declspec(noinline) + the 5 open-coded r_material MatchToken warnings as Com_MatchToken(text, x, 1): LTCG inlines it at every site, .text 0x10a090 -> 0x10a410, matched loss. Reverted. Retail inlines only at the open-coded sites, so the selection rule is still open.
2026-11-24 RB_TessSunBillboardDx7 rule check: ours 512 slot vs 496; retail stores all four clip terms to the stack and divides from memory (fdiv [esp+0x18]), ours keeps w on x87; Mac STABS: sunPosition/identity/transform/vert + an inner {scale} block (inline helper). Not probed yet.
2026-11-24 RB_LightErrorIntensity as static __forceinline: stray 32 B copy still emitted. Reverted.
2026-11-24 RB_TessCylinder (1003fdb0/1005, ours 1017, slot 1024 vs 1008): 6.2831855f * inverseSegments operand swap, inverseSegments computed before the colour pack: both identical. Cause seen: retail shares the rgba slot [esp+0x18] with the I_fround temp (frame 4 B smaller), keeps inverseSegments via fst; ours fstp/fld (+3) and the loop top then needs a 9 B jmp+lea pad. Fixing it alone would align the 92 KB jpeg block (10040f30..100579f0, drift +16 in base). Reverted.
2026-11-24 Com_ConvexHull slot 64 vs 32: not the function (0x1b both); retail's uncalled floorf copy at 10058200 (see 11-12/11-22 floorf notes).
2026-11-24 R_VisitPortals: static portal colour + walk-limit drain moved into the limit branch with its own HiSetOffset/return -> 922 = retail size (.text -0x10 total); .rdata 10192528 fixed. so 848518 alone (r_dpvs region was compensating earlier short fns). Parked: ~/gfx_tools/measure/visitportals_set.patch.
2026-11-24 R_GetFurtherCellList_r append via R_AppendCellToList: ours then emits the Append copy (10009b90) but drops the R_IsCellInList copy; retail keeps both (10009b90/22 + 10009bb0/5). so unchanged. Reverted.
2026-11-24 R_AddDrawSurf fx test as a flag set inside if (type == 2) with a dvar pointer local: (a) bool flag (!= 0): 119 B, material enters eax -> but kept on stack/ebp, setne added, so +17; (b) Bool flag = enabled: 108 B, folds back to a direct test. Retail's push/pop ebp around the fx_sort test is only register pressure (data eax, count edx, entIndex ebx, material edi, lmap esi). Reverted both.
2026-11-24 R_PortalQueuePush (10009770/161, ours 158): heap sift copy as struct assignment portalQueue[index] = portalQueue[parent] -> 161 = retail size, so 737047 -> 737344, .text +0x10. Kept. Remaining diff: retail takes portal on the stack (ebp), ours in edi.
2026-11-24 R_SetupOccludersForCell (10007aa0/695, ours 688 slot): edge loop indexes occluder->edges[edgeIndex] directly (no edge pointer local) -> 695 = retail size, 2 diff lines left (R_DpvsPlaneViewDist operand order, shared inline, left alone). so 737344 -> 852312, .text +0x10 (0x10a080); r_dpvs drift 0 from 100079d0 to 10009250. Kept. Left: AddCullGroup -32 (blocked on R_AddDrawSurf regs, see 11-21/22), AabbTree 443/457 same blocker (DrawModel slot absorbs it), ProjectPortal 592/595 balanced by the r_dpvs-head SkinSceneEnt copy (+16); fixing it alone shifts 100079d0+ to +16.
2026-11-24 w-tail1: R_WatersEquivalent dot via Dot2Product (retail copy 1002ca40) + dropped uncalled R_ShutdownLoadWater (CoD4 Kisak only; retail has no such body, only R_InitLoadWater 10012f30): hull copy gone, 10040f30..100581e0 drift 0, tail -32, .text 0x10a070, no loss. Kept.
2026-11-24 w-tail2 floorf: rb_backend RB_SetMaterialTime floorf(time) + rb_shade ObjectiveColorDx7 (float)floor((double)time): floor(float) copy moves to com_math 100581e0 (retail slot), floorf stays rb_backend 1002dd80 (= retail 1002dda0 copy; the -32 before it is r_xsurface GetVerts/ReadSurface). ObjectiveColorDx7 still flips (fsubr scheduled before the dvar loads), same as the 11-22 floorf probe. With it, target needs RB_RenderDrawSurfList +32 (retail 0x4cd, ours 0x4a1).
2026-11-24 RDSL probes (on w-tail2): (a) same-sort early dispatch+continue with unsigned mask `sort & 0x80000000`: 0x4a9, ternaries still sbb. (b) + if/else per field and if(!order) step: 0x4a5, MSVC merges the material/lightmap branches (retail re-tests the mask per field). (c) + restores as RB_SetDepthHackNearClip(-proj._43) (retail fld/fchs/fchs): 0x49d, inlined at the post-loop site only; the in-loop site stays a call. Retail also inlines RB_PushMatrixStack (rep movsd at 1002f730) where ours calls it. Parked: ~/gfx_tools/measure/tail_floorf_rdsl.patch. Reverted.
2026-11-24 floor copy placement rule (PINNED by map): the floor(float) inline copy lands in the first TU in link order that uses floor(float); with rb_backend on floorf and rb_shade off floor(float) it lands in com_math at 100581e0 (retail slot, via Q_round). RB_GetObjectiveColorDx7 spellings without floor(float): (float)floor((double)t) flips fsubr early (loss); same with fraction computed after the min/max block (+3 B, worse); time - floor((double)t) (double subtract, fst/fsubr qword, loss). Only the floor(float) overload keeps retail's schedule. Reverted.
2026-11-24 RB_RenderDrawSurfList: push written in place at the entity-space site (retail has 0 direct calls to RB_PushMatrixStack; ours inlined it everywhere except here): 0x4a1 -> 0x4c1 (retail 0x4cd, slot fits), .text 0x10a070 -> 0x10a090, tail 10058220 at drift 0. With the floor move (rb_backend floorf, rb_shade (float)floor((double))): so 1,427,698 (base 1,366,398) but RB_GetObjectiveColorDx7 lost (fsubr scheduled before the dvar loads). rb_backend-only floorf: no flip (copy then lands in rb_shade), so the flip follows rb_shade's own floor(float) reference. Waiting on owner tie decision.
2026-11-24 link order (PINNED by thunk order): retail import thunks are grouped ddraw, kernel32, user32/gdi32/advapi32 at 100f5c2e (56) before LIBCMT; ours had kernel32/ddraw last (defaultlib/pragma). Explicit `ddraw.lib kernel32.lib` before user32.lib in closed.mk + release.mk, and r_model_load_obj calls strlwr (oldnames alias, as retail's late-linked _strlwr at 1010a794 shows) instead of _strlwr: so 1,427,699 -> 1,440,571, .text exact, no loss. Kept.
2026-11-24 CRT pull order: game _strnicmp -> strnicmp (oldnames): strnicmp.obj moves next to retail 1010864b, so 1,440,571 -> 1,447,533, .text 0x10a080 (needs +16). All _stricmp -> stricmp: so 1,438,770, .text -0x20 (retail stricmp.obj at ~100f78cf, mid-CRT). _stricmp -> I_stricmp: .text +0x340, so 688141. Reverted those two.
2026-11-24 every game _stricmp -> stricmp (oldnames, incl r_light + r_material_load_obj): stricmp.obj at 100f78c8 (retail 100f78cf, PINNED position by call target); so 1,445,024, .text 0x10a080 (needs +16). Kept as structure.
2026-11-24 rb_fog RB_UpdateFogColor: hand-expanded fprintf/fflush -> plain RB_LogPrint(...) call (LTCG inlines it, same bytes). With an outer RB_IsLogging() check it stays a call and loses 2 fns. CRT refs now come from rb_logfile after rb_light, so memmove.obj precedes fflush.obj as in retail: so 1,525,291, .text exact, no loss.
2026-11-24 gfx-be RB_DrawBlur (10030710/202, ours 201): alpha written as byte 3 of the color ((byte *)&color)[3] (retail stores mov byte [esp+0xf]): 202 = retail size; only diff left is the target register into RB_GaussianFilterImage (callee conv). so 1427698 -> 1427703. Kept.
2026-11-24 gfx-be RB_TessSunBillboard: offset[3] array (y, z bias, x) and per-vertex x/y/z adds (retail order): 0x252 -> 0x254 (retail 0x244), frame still 0x50 (offsets stay on x87), same slot; so 1427703 -> 1427726 from store order. Kept for so.
2026-11-24 gfx-be RB_ExecuteRenderCommands tail: gpu fence as switch (case 2 falls into 3): so 1427726 -> 1453039 but sub/dec chain; as if (gpuSync == 3) Insert; else if (== 2) { Finish; Insert; }: tail = retail bytes (cmp 3 je / cmp 2 jne, tail-merged Insert call), so 1453036. Kept the if form. Left: front deviceLost (retail mov al,1 / store al / merge al -> bl; ours imm store + reload) and 3 loop-align nops.
2026-11-24 gfx-be RB_DrawTextQuad (10032890/440, ours 434): flipped org/width/height operand order on the y/z sums to retail's load order: identical code (sum operand order is canonical). Reverted.
2026-11-24 gfx-be RB_ProjectParticleCloudAxis: Vector4Set for both axis fills: 0xab (adds an 8 B frame; retail 0xa1, ours 0x9f), .text +0x10. Reverted.
2026-11-24 gfx-be RB_DrawResolvedChannelDebug (1002ff80/525, ours 520): saved[4] copied element by element both ways instead of memcpy (same as RB_DrawFloatZDebug): exact retail bytes. Kept.
2026-11-24 gfx-be RB_SetPixelShaderArguments: literal case through the data/rowCount locals: 0x15c (retail 0x164, was 0x158) but retail's literal case pushes 1 directly; the [esp+0x14] = 1 store is elsewhere. Reverted.
2026-11-24 gfx-be RB_StretchPicRotateCmd (1002ec00/628, ours 626): int vertex = tess.vertexCount uncast for the index stores, then vertex = (unsigned short)vertex before the vertex setters (RB_DrawTextQuad shape): 628 = retail size; frame still 0x24 vs 0x2c and register choice differ. so 1453036 -> 1453064 (with DrawResolvedChannelDebug). Kept.
2026-11-24 gfx-be RB_TessCylinderDx7 (100401a0/986 in list, ours 982): RB_TessCylinder shape (center midpoint then VectorSubtract, VectorSubtract direction) and no inverseSegments local (1.0f / segments at both uses, lever from RB_TessCylinder): 0x3da = retail size, fst of the inverse now like retail; left: center[1]/[2] add operand order, frame slots +4. so 1453064 -> 1453005 (size kept).
2026-11-24 gfx-be RB_TessCylinderDx7: center[1]/[2] written endpos + origin: identical (so 1453005). Reverted.
2026-11-24 gfx/hd R_SkinSceneEnt routing written in place at the 3 r_dpvs sites + r_shadowcookie, inline defs removed there: the uncalled copy vanishes (.text 0x10a070, so 734147). + r_model def made non-inline: copy lands in r_model 1001fd90 (retail 1001fd70), .text 0x10a090, no loss, but so 1427699 -> 1421711: the r_dpvs copy was masking the head deficit (ProjectPortal -16, AddCullGroup -32 slots). Keep for a balanced set with those growth fixes; not landed alone.
2026-11-24 gfx/hd lane notes (no build): R_AddWorldSurfaceWithCull/R_AddSkySurfaces/R_AddCullGroup residue all = R_AddDrawSurf LTCG convention (retail material eax, sortGroup ecx; stackLevel enters WithCull in ebx). R_SelectPointLights 124/131 = R_PointLightRanksBefore param regs swapped (retail a eax, b ecx; frame 0x20 vs ours 0x1c). R_ShutdownFonts: retail has no copy at 1000bc50; its only body is the uncalled 1000bf30 (ours R_ResetRegisteredFonts, invented name) = move the def there, drop the alias (-16 at r_font head, so-negative alone). Vec2Lerp/Vec3Lerp copies are in reverse order vs retail (10015190/100151b0).
2026-11-24 gfx/hd Vec2Lerp moved from gfx.h into com_math.h just before Vec3Lerp: r_marks emits the copies in retail order (Vec2 then Vec3). so 1427699 -> 1427728, .text 0x10a090, no loss. Kept.
2026-11-24 gfx/mat Material_LoadPassStagesDx7: Stage call hand-inlined (two LoadPassTextureStateDx7 calls in the loop): setne gone but loop rotates, pointers recomputed, 0x151 (retail 0x143, was 0x153), so 1427698 -> 1427689. Reverted.
2026-11-24 gfx/mat Material_InitPassOptionsDx7 loop 'index != 5' -> 'index < 5': LTCG folds it back to five constant stores (Init 18 B, LoadPassOptionsDx7 75 B), so 759166, .text -0x10. Reverted; keep '!='.
2026-11-24 gfx/mat Material_InitPassOptionsDx7 'unsigned int index != 5': identical bytes (pointer induction stays). Reverted.
2026-11-24 gfx/mat Material_LoadTechniqueSet: back to two Com_MatchToken calls (":" in the label branch, ";" in the technique branch; retail tail-merges them into one call site): 565 -> 557 (retail 556), name now register-passed so Material_LoadCachedTechniqueSet matches (81 -> 79 B). .text -0x20, drift +64/+80 tail -> +32/+48. Kept. Left: ours keeps the merged call in the technique branch, retail in the label branch, plus a nop.
2026-11-24 gfx/mat Material_LoadTechniqueSet: technique branch without the else wrapper: identical bytes. Reverted.
2026-11-24 gfx/mat Material_LoadTechniqueSet: label branch as 'if (MatchToken) continue; goto parse_error;': identical. Reverted.
2026-11-24 gfx/mat Material_LoadPassSamplersDx7: loop as do { ... } while (another) (retail's bottom test jumps to the loop top): identical bytes, 801. The entry jmp is only the align-pad skip after the samplerIndex spill (mov [esp+0x14],0 is 8 B). Reverted.
2026-11-24 gfx/mat Material_MatchToken non-static: identical (.text and drift unchanged). Reverted.
2026-11-24 gfx/mat Material_LoadPassStageDx7 returning Bool with '!= 0' on the second call: standalone still 63 B exact, but the inlined copy in LoadPassStagesDx7 keeps its setne/test (0x153). Reverted. LoadBinary's extra 4-byte frame slot fits the LTCG alignment-padding class (client-recon msvc71-c2.md 'Unused 4-byte slot'): ours is in an aligned subtree, retail is not; caller-graph lever, not source shape (HYPOTHESIS, not probed).
2026-11-24 gfx/skin R_SkinXSurfaceBlended/BlendedDx7 inner blend loop as for (weightIndex = 0; weightIndex < weights; ++weightIndex): loop unrolled, Blended 0x144 -> ~0x3b0, .text 0x10a090 -> 0x10a550, so 1366398 -> 683491. Reverted. Retail's extra 9 B in both = loop-top alignment pad (jmp + 7 B lea) before the blend loop plus a test ecx after dec.
2026-11-24 gfx/skin same two inner loops as for (; weights; --weights): byte-identical (so 1366398, .text 0x10a090). Reverted.
2026-11-24 gfx/skin shared cause found: retail passes `out` to the blended skinners in ecx (Skinned: mov ecx,edi), ours pushed it because the loops stepped the out param. Mac shape (vertIndex/vertCount, memcpy(&out[vertIndex])) in R_SkinXSurfaceBlended + BlendedDx7: out now arrives in ecx and is spilled like retail. Blended 324 -> 329 (retail 344), BlendedDx7 316 -> 328 (330), Skinned 190 -> 198 (195); .text 0x10a090 -> 0x10a0b0, so 1366398 -> 754430, loss none. Kept.
2026-11-24 gfx/skin same indexed loop in R_SkinXSurfaceBlendedDx7Sse: 399 -> 410 (retail 408), Skinned 198 -> 194 (195); .text 0x10a0c0, so 738928, loss none. Kept. Left in Blended/Dx7: loop-top align pad before the blend loop (jmp + lea) and test ecx after dec.
2026-11-24 gfx/skin R_ConvertSurfaceBones Mac shape (boneCount, indexed boneIndex, &cmd->mat[i]/&out[i]): 67 -> 69 (retail 84), cmd still in ebp and out in eax across the call; retail keeps in/out pointers (edi/ebp), cmd in eax reloaded from the stack after the call, push ebp after the jle, 7 B loop pad. Reverted.
2026-11-24 gfx/skin blend loops as do { ...; --weights; ...; } while (weights): BlendedDx7 328 -> 330 = retail size (test ecx after dec and the 5 B loop pad now match; left: out spill slot order, one fmul operand order). Blended 329 -> 331 with --weights either before or after the R_BlendSkinPosition call (retail 344; still no loop pad, aligned-frame arg pushes differ). .text 0x10a0c0, so 738928 unchanged, loss none. Kept.
2026-11-24 gfx/skin same --weights/while (weights) form in R_SkinXSurfaceBlendedDx7Sse: 410 -> 412 (retail 408), so 738934. Reverted. Retail passes surface in eax and out in ecx here; ours surface ecx, out edx.
2026-11-24 gfx/h4 rb_state head (side note, UNBALANCED .text -0x10): matrix helpers Invalidate/ValidatePrimary/UsingDx7 as macros (retail has no copy of them), two stateBits setters RB_SetDefaultRefStateBits/ActiveStateBits (names unconfirmed) used by RB_SetInitialState -> copies land at retail 1003c0d0/1003c0e0 byte-exact, and VectorMA2 in RB_UpdateViewportConstants (center += 0.5 * inv) -> copy at retail 1003c0b0. UVC with viewportOffset[] then center = half + offset: 346 -> 354 B, slot 368 = retail. Only missing piece: the third setter copy at 1003c0f0 (16 B). An unused static, or a static used only by an unreferenced static, gets NO copy. With it, 1003c100..1003ed20 (11.3 KB) runs at 0 and the end drift is unchanged. Base so 1,560,794; this commit alone 0x10a080 (shifts everything after by -16).
2026-11-24 gfx/dat bss end group: s_vc_log/s_vc_logCount/r_logFileGlob/dxState/alwaysfails `= 0` moved them to the end group (so 1559490 -> 1559574); then sunFlareState `= { 0 }` defined in rb_sky.cpp and infoValue `= { 0 }` with alwaysfails after it: retail order exact (1559528, upstream shift now constant +428..+552). Kept.
2026-11-24 gfx/dat r_mode/r_displayRefresh defined in r_dvars.cpp (retail slots 101ce688/101ce7fc inside the r_dvars block): 1559528 -> 1559568. Kept.
2026-11-24 gfx/dat .bss +96 at d3dxtok_vs: d3dx9 cpreprocessor.obj .bss is align 8 in Summer 2004 d3dx9.lib (libsec.py), so not its own alignment. 101ab180 is 128-aligned (see align(128) probe).
2026-11-24 gfx/dat +24 before s_world: retail CRT w_loc/a_loc/a_cmp statics at 101ae260/4/8 equal ours +96; retail has 28 more unreferenced CRT bss bytes before s_world. Open (missing CRT object).
2026-11-24 gfx/dat r_dvars: retail block has 2 unreferenced dvar slots ours lacks (101ce660, 101ce6f4: no reloc in retail); Mac 1.3 bss names give no candidate. Open.
2026-11-24 gfx/dat __declspec(align(128)) on dpvsScene, rgp, rg, s_debugFrameGlob, scene, tess, backEnd, dxState (definition + every extern; retail VAs all 128-aligned, Kisak has align(128) on r_global_permanent_t): 1559568 -> 1560916. Kept.
2026-11-24 gfx/dat GetRefAPI `re` as a function-local static (retail 1076a880, end group; it was the 432 B after rgp in ours): structure right, but so 1560916 -> 1560579 because rgp..scene now sit +256 (rgp is 256 late in retail from the open upstream gaps). Patch kept in .rbo/re_static.patch; bundle with the upstream gap fixes.
2026-11-24 gfx/dat + registeredFontCount = 0, lastScreenShotNumber = 0 (retail 1076a82c/834): both land at the FRONT of our end group (link order), retail has them after infoValue and the q_shared swap pointers: so 1560579 (no change vs re alone). Reverted (.rbo/endgroup_statics.patch). The retail end group has a second ordering rule not yet known (statics vs externs, or function statics last).
2026-11-24 gfx/h4 third stateBits copy (1003c0f0): RB_SetDefaultRefStateBits is a wrapper around a static R_SetDefaultStateBits (names unconfirmed) -> three copies at retail 1003c0d0/e0/f0, .text 0x10a090, 1003b4b0..1003ed20 drift 0, rest of the file unchanged vs h0 (773,089 at 0x10a080) -> 1,536,974. Only RB_SetInitialState writes the immediates in retail. Kept.
2026-11-24 gfx-rdt 101938c4 table: file-scope extern const lands in the early group (10182988), so 1559490 -> 1532022. Function-local unused static const vec3_t[4] in R_GetLightmapWeightsForDir (4 lightmap basis dirs, weight 0 = angle to (0,0,1)): lands at retail 101938c4, rdata 0 shift up to 10194f98, so 1559490 -> 1567527, .text 0x10a090, no loss. Kept.
2026-11-24 gfx-rdt Material_ParseTextureFunctionDx7: validity check + return inside the search loop, not-found block after it: literal order = retail (10194f98 island gone), so 1567527 -> 1567630. Kept. Rule: within a function the literal pool is reverse code order.
2026-11-24 gfx-rdt literal order (reverse code order rule): Material_ParseCodeConstantSource_r found-path inside if (sources[index].name), unknown-source warning last; Material_ParseRuleSetCondition '&&' branch before the expected-':' warning: both islands gone, so 1567630 -> 1567654, no loss. Kept. Material_ParseShaderArgumentArray row-index check first: fixes its island but loses 10019f10, reverted.
2026-11-24 gfx-rdt 'MatchToken: %s != %s' literal (retail 1019b8f4, q_parse area; ours 1019581c in r_material_load_obj): the 5 hand-expanded material sites as Com_MatchToken calls: .text 0x10a090 -> 0x109ec0 (LTCG does not inline them), so 319178. Reverted; the expanded form stays, literal owner still open.
2026-11-24 gfx-rdt s_passOptionsDx7 defined after s_textureFuncsDx7 (retail tables 10190100 < 10190250): strings in retail order, so 1567654 -> 1567911. Kept.
2026-11-24 gfx-rdt stencil func tables defined after their three op tables (retail table order 1018fb10..fbe8, fd08): so 1567911 -> 1567968. Kept.
2026-11-24 gfx-rdt s_defaultCodeSamplers defined right after s_codeSamplers (retail 1018eda0, before the constant hierarchy): so 1567968 -> 1568829. Kept.
2026-11-24 gfx-rdt rb_light light grid log filename error carries the \x15 prefix (retail 101983a3): island at 101983a8 gone, so 1568829 -> 1568827 (alignment only). Kept as structure.
2026-11-24 gfx-rdt note (no build): retail 1019913c "Viewport is NULL\n" has no code reference; RB_SetViewport (1003e8a0, matched) has no null test, so the dead branch sits where LTCG proved the pointer non-null. Open.
2026-11-24 gfx-rdt RB_SetViewport null branch logging "Viewport is NULL\n": .text +0x30 (0x10a0c0), so 768912. Reverted; the dead branch is not in RB_SetViewport's body.
2026-11-24 gfx/h4 on gfx/one ebc59d30: rb_state FloatAsInt helper dropped (plain *(DWORD *)& casts; retail has no copy at 1003edf0) and RB_ProjectParticleCloudAxis via two Vector4Set calls (retail x87 loads, 159 -> 161 = retail) -> 1003b4b0..10040f30 drift 0, .text 0x10a090, so 1,571,676 -> 1,587,795. Kept.
2026-11-25 gfx/m2 rb_state: RB_ValidatePrimaryCodeMatrix and RB_ProjectionMatrixChanged store valid[0]=1 before valid[1]=0 (was [1] first): RB_ProjectionMatrixChanged (227) and RB_SetMatricesForView (371) now match, so 1587796 -> 1587813, .text 0x10a090. Kept.
2026-11-25 gfx/m2 Material_LoadPassSamplerDx7 positive form `if (A && B && C) return Match; return 0;`: identical bytes (fail tail still shared at the end). Reverted.
2026-11-25 gfx/m2 `return A && B && C && D;` for Material_LoadPassSamplerDx7, Material_LoadPassDx9 and the tail of Material_LoadPassTextureStateDx7: each grows 1 B (setne kept, tail still shared), so 1587813 -> 1587800. Reverted.
2026-11-25 gfx/m2 R_SkinXModelSurface params (entity, bone, cursor): identical bytes (entity still eax, bone ebx; retail entity ecx, bone eax). Reverted.
2026-11-25 gfx/m2 not tried, noted: R_GetShadowLightAxis residue is the inlined Vec3Cross fmul operand order (shared com_math body); R_BlendSkinPosition out-of-line copy wants [1]*in[1] first while the inlined Blended copies want [2]*in[2] first (same source).
2026-11-25 m0: RB_SetColorStageState/RB_SetAlphaStageState: `ref != bits` operand order -> both match (76 B each). Kept.
2026-11-25 m0: RB_IsTechniqueDrawable -> RB_IsTechniqueBlocked (retail copy 1003a880 returns 1 for null/blocked): matches (66 B), RB_EndSurface stays matched. Kept.
2026-11-25 m0: Com_SurfaceTypeFromName: `(int)(flags & 0x1f00000) >> 20` gives retail sar -> matches (85 B). Kept.
2026-11-25 m0: R_Furthest/NearestPointOnWinding: DotProduct(points[index], plane) in the loops is inert (same [edx]/[ecx+4] fmul swap at the y term). Reverted.
2026-11-25 m0: RB_TessPoly DX7 loop with `const GfxWorldVertex *in = &poly->verts[index]` local: 489 -> 473 B, verts load hoisted, so -800k. Reverted.
2026-11-25 m0: RB_BuildSprite: `const GfxViewParms *viewParms` local after `scale` in the rotation branch: inert (viewParms load still one slot early). Reverted.
2026-11-25 m0: R_SetupOccludersForCell: R_DpvsPlaneViewDist result in a `float dist` local: inert (still 3,2,1,0 vs retail 1,2,3,0 term order). Reverted.
2026-11-25 m0 note: ours emits the r_dpvs head inline copies (NearCornerDist, FarCornerDist, ViewDist) in descending coeff order 2,1,0 / 3,2,1,0 whatever the source order; retail follows source order there. Source spelling does not reach it.
2026-11-25 m0: Material_Register found-first early return, material path last (if (material) AddToTable+return, then DuplicateDefault): same bytes as the current form (push esi still at entry). Reverted.
2026-11-25 m0 SIDE NOTE: R_GetDirForCubemapPixel with `int shotIndex = faceIndex + 1` local -> retail lea [i*9+9]; shl 2 form; GetDir (120) and R_LightingFromCubemapShots (139) both MATCH, but R_CubemapLightingForDir 800 -> 832 (retail 816) and R_CubemapLighting 384 -> 400, .text +0x30. Not kept; needs a ForDir fix that gives back 16 B. ForDir diff left: ours converts height to a float temp and fdivs, retail fidiv [height] for y and a per-row float width for x.
2026-11-25 m0: same plus #pragma optimize("p") moved from R_CubemapLighting to ForDir: ForDir 944 B, much worse. Reverted.
2026-11-25 m0: R_ValidXModelName: length check as its own return, then one `return !strnicmp(...) && (c == '/' || c == '\\')` -> MATCH (62 B), so unchanged, .text exact. Kept.
2026-11-25 m0: XSurfaceOptimizeRigid: every vb access through the `vb` local (*vb Lock/Release/Finish/clear): inert (182 B, retail 186 loads surfVerts into ebp before the vb check). Reverted.
2026-11-25 m0: r_dpvs: the four inline AddVisibleSurfacesInCell + drawWorld AddCellCullGroups sites replaced by R_AddCellSurfacesAndCullGroups calls: code byte-identical to before (DrawFurtherCells still reloads cells[i]). Reverted.
2026-11-25 m0: RB_SetupPass/RB_SetupPassDx7 override block as one `s = s & clear | set` statement per element: so 1587812 -> 1587818, .text exact, no loss; SetupPass 679 -> 683 (retail 680), regs still differ. Kept (so rise).
2026-11-25 m0: RB_SunSpriteScreenFraction: clipX/clipY as `float clip[2]` + early-return bounds check (right <= left || bottom <= top): so 1587818 -> 1587908, .text exact, no loss; clip[0] now evaluated first like retail. Left: frame 0x24 vs retail 0x2c, x87 term order. Kept.
2026-11-25 m0: RB_SunSpriteScreenFraction: first two terms of clipW/clip[0]/clip[1] swapped in source: code byte-identical (x87 order normalized). Reverted.
2026-11-25 m0: RB_SunSpriteScreenFraction: homogeneous `float clip[4]` (w in clip[3]): frame 0x2c = retail, so 1587908 -> 1587918. Left: x87 term order in clipW (m24 before m34), clip[0], clip[1]. Kept.
2026-11-25 gfx/m2 Material_ValidateTechnique: PINNED retail validates pixel args (count +0x1a, args +0x20) before vertex args; swapped the two checks -> matches (149 B). Kept.
2026-11-25 gfx/m2 Material_SetPassOptionDx7 params (option, pass, enabled): retail regs (enabled in dl, pass on stack) -> matches (11 B); InitPassOptionsDx7 / LoadPassOptionsDx7 sizes unchanged. so 1587813 flat, .text 0x10a090. Kept.
2026-11-25 gfx/m2 r_model params: R_DebugModelSurfaces (obj, sceneEnt, ent) + R_SkinXSurfaceSkinned (bones, modelSurface) together: .text 0x10a080 (-0x10, CmdSurface grows to 0x4b), so 1587813 -> 776622, DebugModelSurfaces same 8 lines. Reverted.
2026-11-25 gfx/m2 RB_UploadWaterTexture/R_WaterFFT residue traced to FFT (fft.obj, unmatched): ours LTCG passes data in esi, retail keeps data on the stack and passes water in esi to R_WaterFFT. Not probed.
2026-11-25 gfx/m2 CanKeepStringPointer returns int (retail xor eax,eax / mov eax,1; uncalled copy): matches (54 B). Material_ParseEmptyFunctionCall as `if (!( ) || !( )) return 0; return MatchToken(";") != 0;`: 69 -> 68 = retail size, only the first fail tail placement differs. so 1587813 -> 1587820. Kept.
2026-11-25 gfx/m2 Material_LoadPassSamplerDx7 as three separate `if (!x) return 0;` then return MatchToken: matches (87 B); the fail tail lands at the last early-return statement. so 1587820 -> 1587847.
2026-11-25 gfx/m2 LoadPassDx9 / ParseEmptyFunctionCall fail-tail placement (retail: after the FIRST test): three separate ifs = tail after the last if; `if (!A) return 0; if (B && C) return D != 0; return 0;` = tail at end; `return A && B && C && D` = +4 B each. ParseEmptyFunctionCall returning bool + && form made its caller Material_ParsePassOptionDx7 match (caller test shape), but the callee itself grows to 0x48 (bool + `if(!A) return false; if(B) return C != 0; return false;` = 0x45).
2026-11-25 gfx/m2 Image_GenerateCube: `for (face = 0; face < 6; ++face, facePixels += faceBytes)` with the volatile faceBytes: matches (86 B). Kept.
2026-11-25 gfx/m2 Material_LoadPassTextureStateDx7 as four separate `if (!x) return 0;` + the existing ParseTextureFunctionDx7 test: matches (137 B). ParseEmptyFunctionCall bool + `if (!A) return false; return B && C;` makes Material_ParsePassOptionDx7 match; the callee itself is 0x4b (retail 0x44). so 1587847 -> 1587880. Kept.
2026-11-25 gfx/m2 ParseEmptyFunctionCall bool + three separate ifs + `return C != 0`: 0x45, neg/sbb tail, loses the ParsePassOptionDx7 match, so -1. Reverted. Material_LoadPassDx7 (1001b7a0) has the same first-test fail-tail shape as LoadPassDx9: open.
2026-11-25 gfx/m2 LoadPassDx9 / LoadPassDx7 as `if (!A) return 0; return B && C && D;`: +1 B each, tail still at end, so 1587880 -> 1587871. Reverted.
2026-11-25 gfx/m1 R_ScenePointLightsEnabled (10024c60/29): bool return of the raw int (no != 0) drops the xor eax: matches, so/text unchanged. Kept.
2026-11-25 gfx/m1 RB_NeedsGlow: renderer==2 and hasSeparateAlphaBlend as early return-0 ifs: identical output (still mov al,1 vs retail mov eax,1). Reverted.
2026-11-25 gfx/m1 RB_TestTransformDynamic: benchmark result in a local before / 60.0f: identical (retail push ecx frame missing). Reverted.
2026-11-25 gfx/m1 R_CanRecoverLostDevice (100137d0/20) and RB_MaterialUsesAmbientLighting (100373c0/17): return type Bool instead of bool (retail returns the raw setne/al byte, no bool normalize): both match, so/text unchanged. Kept.
2026-11-25 gfx/m1 RB_DrawSurfTechnique (1002f330/187): depth-prepass skip split into entityIndex==2047 return, then a local GfxEntity * for reType/renderFxFlags: retail esi reType load, matches; so/text unchanged. Kept.
2026-11-25 gfx/m1 RB_PackGridKey: first two params swapped (y, x): identical output, LTCG register choice is not by parameter order. Reverted.
2026-11-25 gfx/m1 RB_SwapColorBytes: loads declared in[3]..in[0]: load order now retail, only the b spill slot differs (esp+7 vs retail esp+4). Assignments after a r,g,b,a declaration: same. Reverted to original.
2026-11-25 gfx/m1 Image_GetPicmip (1000ee10/21): test !noPicmip first (semantic call on the fall-through, zero on the else): matches, and the inlined copy in Image_UpdatePicmip (1000d3f0/82) now matches too; R_ApplyPicmip kept. Kept.
2026-11-25 gfx/m1 RB_SwapColorBytes: b declared first, assigned after a: same esp+7 slot. Reverted.
2026-11-25 gfx/m1 RB_DrawRawSurface loop via RB_SwapColorBytes(data, destination) (retail's uncalled 1002de10 copy is the inlined helper): both bodies then differ only in the spill byte slot (ours slot+3, retail slot+0) and load order. Reverted (no match); the shared helper is still the likely source shape.
2026-11-25 gfx/m1 R_EnumerateDisplayModes: resolutionCount/refreshCount declarations swapped: identical (the swapped +0x14/+0x18 pair is a count and a compiler strength-reduced pointer). Reverted.
2026-11-25 gfx/m1 RB_BindFilterPassTarget written like RB_ApplyFilterPasses (pingPong local, if (!index) source first): MATCHES 10035430/73, .text same, but so 1587795 -> 1587792 (4 coincidental same-offset bytes lost inside the moved helper span, ours sits 0x10 early). Not kept per the so rule; patch saved ~/gfx_tools/measure/m1_bindfilter.patch, take it with any +3 so change.
2026-11-25 gfx/m1 RB_SetFilterConstants: memcpy of each vec4 tap: 110 -> 137 B, .text +0x10, far worse. Reverted.
2026-11-25 gfx/m1 RB_GetGlowRadii: int swapped result variable: 212 -> 198 B (zero kept in edx), worse. Reverted.
2026-11-25 gfx/m1 R_CombineLightmapsForDx7: sun row as y * width * 4 in the loop (no running sunRow): retail zeroes it after the jle, prologue now retail; with RB_BindFilterPassTarget so 1587795 -> 1587807. Kept. Residue: two movzx SIB operand orders ([edx+esi] retail).
2026-11-25 gfx/m1 R_InitTrackedRenderTargetImage (10022b00/46): int width/height (raw pushes into R_InitRenderTargetImage) and (unsigned short) casts at the Image_TrackTexture call (retail movzx there only): matches, so unchanged. renderTarget->width/height reads instead: 44 B, no. Kept the cast form.
2026-11-25 gfx/m1 note (no build): retail RB_FullScreenColoredFilter and RB_TestTransformDynamic push ecx/pop ecx is a 4-byte frame, not an argument (callees RB_DrawStretchPic take color in ebx, RB_Benchmark2D 3 stack args); both are uncalled copies. Cause open.
2026-11-25 gfx/m1 R_RenderSceneNormal (10025040/694): R_DrawPointLightSurfs(partitions, lightCount) parameter order (register-arg load order follows right-to-left evaluation; callee keeps the same registers and still matches): matches, so unchanged. Kept.
2026-11-25 gfx/m1 RB_TestTransform calling RB_TestTransformDynamic(rgp.whiteMaterial) (inlined): the uncalled copy 10033990/26 then MATCHES (its push ecx frame appears once it is also inlined), but so 1587807 -> 1587805 and RB_TestTransform keeps its fmul-before-add esp residue (also with static/skinned helper calls for the zero rows: same). Not kept per the so rule; patch ~/gfx_tools/measure/m1_testtransform.patch.
2026-11-25 gfx/m1 RB_FullScreenFilter as RB_FullScreenColoredFilter(material, 0xffffffff) (to inline the uncalled copy like the transform test): no change to either. Reverted.
2026-11-25 gfx/m2 R_IsZFeatherActive returns Bool (retail `mov al,[enabled]; ret`, no normalize): matches (29 B), so flat. Kept.
2026-11-25 gfx/m2 Material_FinishLoadingTexdef: Bool return = 0x65, Bool + semantic local = 0x71 (.text +0x10); retail 0x6b, ours 0x69 as bool. Reverted. R_IsShadowReceiverOutside planes[i] indexing instead of a plane pointer: identical (base still coeffs[2], retail coeffs[1]). Reverted.
2026-11-25 gfx/m2 LoadPassDx9/Dx7 `if (!A) return 0; if (!B || !C) return 0; return D != 0;`: identical (tail at end). `if (!A) return 0; return B && C && D != 0;` (+ EmptyFunctionCall `return B && C != 0`): +1 B each, so -9. Reverted. Lane 2 scan for caller arg-load order swaps (lane 1 rule): no pure swapped mov/push pair in any lane-2 diff; remaining register diffs are callee assignments.
2026-11-25 gfx/m2 R_WaterHkt `n = -(water->N / 2)`: identical (264 B). Retail's double read of water->N is a rematerialized CSE (M is CSE'd into ebp in both builds; for N retail had no free register before `push ebp`), so it is a register-allocation tie, not a missing source read.
2026-11-25 gfx/m2 FFT: Mac STABS confirms the signature (data, log2_count, stride, bitSwap, trigTable) and very few locals (i, count, bitshave, m, mmax, iStep); param order cannot change. Retail keeps data on the stack and stride in edx; ours promotes data to esi and leaves stride on the stack. Also retail computes count*stride inside the mmax loop (after the m guard), ours hoists it out. Untried lead: rewrite with only the Mac locals (no pa/pb/pc/pd/temp/saved*), which changes which values LTCG keeps in registers.
2026-11-25 gfx/m2 FFT rewritten with only the Mac STABS function locals (i, count, bitshave, m, mmax, iStep; butterfly temps block-scoped, k/b in the inner loop, shift and totalStride inline): 0x215 (retail 0x214), so 1587996 -> 1588069. data still promoted to esi. Kept.
2026-11-25 gfx/m2 FFT radix-4 block with pa[2 * stride]/pb[2 * stride] instead of pc/pd pointers (retail addresses pc/pd as pa/pb + eax*2): 0x213, so 1588069 -> 1588010, ours still derives pb from pa and keeps data in esi. Reverted to the Mac-locals form.
2026-11-25 gfx/m1 r2 RB_NeedsGlow as four separate return-0 ifs + return 1: 51 B, sete tail, worse. Reverted.
2026-11-25 gfx/m1 r2 AxisToAngles: a = -angles[YAW]; a *= RADINDEG (two statements): fchs comes back (fold is front-end, per expression) but a is stored/reloaded around it, 0x14f, .text +0x10. Reverted.
2026-11-25 gfx/m1 r2 AxisToAngles: c * -x (constant first): still folded. Named temp float yaw = -angles[YAW] then a = yaw * c: fchs kept but the temp is rounded through memory (fstp/fld), 0x14f. Retail negation is unnamed and unfolded; cause open. Reverted.
2026-11-25 gfx/m1 r2 R_GenerateSceneCommands: shadow test written inline (renderer != 2 && sc_enable) instead of R_SceneDynamicShadowsEnabled(): drops the int setne, 386 -> 370 B, so -3; retail has a jne / xor edi / jmp arm here. Reverted.
2026-11-25 gfx/m1 r2 RB_SetShadowCookieCmd: constants 44/45 via RB_SetCodeConstant(44, size, size, 1/size, 1/size) and (45, 0,0,0, fade): fade now float-copied like retail, so 1587995 -> 1588001. Kept. Left: retail keeps zero in ebx (byte valid[] stores from bl), size spilled and 1/size divided twice.
2026-11-25 gfx/m1 r2 RB_SetLightPropertiesCmd: every 16-byte memcpy as four element stores: 371 -> 667 B (lightIndex reloaded per element), far worse. Reverted.
2026-11-25 gfx/m1 r2 RB_SetMaterialColorCmd (10031f10/78): four element copies of cmd->color instead of memcpy: matches. so 1588001 -> 1588000, but the lost byte is file offset 0x10c204 (changes every build, see KNOWLEDGE); code bytes even. Kept.
2026-11-25 gfx/m1 r2 RB_SetLightPropertiesCmd (10031f60/371): each 16-byte memcpy as a scoped float *out (and const float *in for the light -> code constant copies) with four element stores: matches (retail addresses the command fields by offset, no lea source pointer). so even (timestamp byte excluded). Kept.
2026-11-25 gfx/m2 FFT probes: last loop through `a = &data[k]` pointer: 0x21b, so 1414089 (layout break), reverted. pb = pa; pb += stride: identical. Bit-reversal swap through a/b pointers: so +1. Explicit `int shift = 8 - log2_count` before the first loop (retail computes it before the count guard, [ebp-4]): so 1588070 -> 1588075, still 0x215 with data in esi. Kept the swap pointers + shift.
2026-11-25 gfx/m1 r3 R_RenderScene (100257a0/371): options written inline (blurRadius, fullScreen as one bool expression; retail stores 1 then 0) and r_debugEntCounts read straight from the global (no dvar local): matches. so 1588073 -> 1588072 with the timestamp byte excluded (3 coincidental bytes inside the shifted r_scene span + 1 at 0x1ae696). Kept as its own commit; drop it if the so rule is strict.
2026-11-25 gfx/m2 R_CacheStaticModelSurface: `if (dx.deviceLost) return 0; if (vertCount > 512) return 0;` as two statements + loop `vertCount > (1 << sizeBits)`: matches (193 B), so flat. Kept.
2026-11-25 gfx/m2 Image_GenerateWaterColor union { packed; array[4] } instead of byte[4] + *(int *): identical (color[2] store still before the callback push; retail after). Reverted.
2026-11-25 m0 cube set (branch gfx/m0-cube 0a7ec020, NOT on gfx/m0): GetDir `int shotIndex = faceIndex + 1`; yCoord moved inside the x loop in ForDir and R_CubemapLighting (retail computes it after the width guard with fidiv [height], i.e. hoisted from the x loop); R_CubemapLighting without #pragma optimize("p"); RB_TessSunBillboardDx7 under #pragma optimize("p") (retail stores every clip term and reloads scale from [esp+8]). Result: R_GetDirForCubemapPixel (120), R_CubemapLighting (384), R_LightingFromCubemapShots (139) MATCH; ForDir 816 and Dx7 494 = retail sizes; .text exact 0x10a090, no loss. But so 1587995 -> 1552893: .text same-offset +12k, .reloc grows 0x175dc -> 0x175f8 (retail 0x175d8) and every later reloc byte shifts (-47k). Parked for the coordinator.
2026-11-25 m0: ForDir facing sum: source order 2,1,0 emits 0,1,2; source 0,1,2 emits 0,2,1 (retail 2,1,0). Element 0 always goes first in ours. Not source-reachable so far.
2026-11-25 m0: Dx7 billboard without pragma p, scale block after the projection copy + VectorScale: still 512 (no change).
2026-11-25 m0: R_AddCellCullGroups: `int count = cell->cullGroupCount;` declared before the groups pointer, loop on count -> MATCH (55 B; cell now in ecx like retail), so unchanged, .text exact. Kept. AddCellSurfacesAndCullGroups now differs only by retail's push ecx/pop ecx.
2026-11-25 m0: R_DrawFurtherCells calls R_AddCellSurfacesAndCullGroups (after the AddCellCullGroups fix): R_DrawFurtherCells (174) and R_AddCellSurfacesAndCullGroups (36) MATCH; .text exact, no loss; so 1587995 -> 1587993 (-2: the -0.125f literal moves in the .rdata pool). Kept: 210 B matched for a 2-byte pool reorder.
2026-11-25 m0: R_VisitPortalsForCell second test as `!(R_DpvsPlaneViewDist(...) > -0.125f)`: retail jne (unordered goes to the chop path) now equal; only the ViewDist x87 term order is left. so unchanged. Kept (retail NaN behaviour).
2026-11-25 m0: r_dpvs plane helpers (NearCornerDist, FarCornerDist, ViewDist) written as `float dist = t0; dist += t1; dist += t2; ...; return dist;` -> retail x87 term order; 10 MATCH: the 3 helpers, NearCornerBehind, FarCornerNotBehind, NearCornerInFront, R_IsBoundsOutsideView, R_AabbNeedsChildClipping, R_SetupOccludersForCell, R_VisitPortalsForCell (1927 B). so 1587993 -> 1587995, .text exact, no loss. Kept.
2026-11-25 m0: R_OccluderBehindPlane as a running sum (v2p2, v1p1, p0v0, +p3) to fix the inlined copy in R_IsOccluderOutsideView: loses R_OccluderBehindPlane, IsOccluderOutsideView unchanged. Reverted.
2026-11-25 m0: R_DpvsPlaneSetDist as a running sum point[2]c2, point[1]c1, point[0]c0: SetDistAndSides still differs at element 0 (coeffs loaded first), loses R_SetupDpvsForPoint. Reverted. RB_SunSpriteScreenFraction clip sums as running sums: term order fixed, only clip[0] element-0 operand order and one push/faddp schedule left; `_11 * sunPos[0]` spelling inert.
2026-11-25 m0: (measured alone) RB_SunSpriteScreenFraction running sums: so 1587995 -> 1587994, no match. Reverted.
2026-11-25 m0: RB_ScreenRadiusToWorld radius dot as a running sum (up1*a21, up2*a22, up0*a20): MATCH (118 B), so 1587995 -> 1588021. Kept.
2026-11-25 m0: R_CreateOccluderEdgePlane coeffs[3] as a running sum: .text +0x20, so collapses to 816387. Reverted.
2026-11-25 m0: R_WatersEquivalent mag1Sq before mag0Sq (tested together with the edge-plane probe, which alone breaks .text): result unknown on its own; retest alone.
2026-11-25 gfx/m2 Material_LoadTechniqueDx9/Dx7 (sizes already = retail 600/589): split `!LoadPass || !MatchToken("}")` into two ifs: identical. Dx9 locals reordered (error, int count, flags): 0x25e, so -16. Reverted.
2026-11-25 gfx/m2 R_TransformRigidVertexDx7 as running `d = ...; d += ...;` statements in retail term order (lane 0 lever): term order now matches retail on every row, so 1588075 -> 1588084 (kept). Left: 12 fmul operand swaps; writing each product with the operands flipped gives identical bytes (the compiler picks the load operand itself), so operand order inside a product is not source-steerable this way.
2026-11-25 gfx/m1 r4 RB_GaussianFilterImage: source image and target width/height read into locals before the filter fields (retail loads them first): target now enters in ecx, so RB_DrawBlur (10030710/202) MATCHES; Gaussian same size, 16 lines left (sourceImage store before the chain call, radius fmul later). so 1588073 -> 1588079. Kept.
2026-11-25 gfx/m1 r4 RB_GaussianFilterImage: filter.sourceImage stored before the chain call: 177 -> 172 B, so -800k, worse. Reverted.
2026-11-25 gfx/m1 r4 R_CopyRefEntityToScene: sceneEnt then ent pointers computed before the entity copy: stack ABI comes back (retail 3 stack args), so R_AddRefEntityToScene (10023db0/209) MATCHES; CopyRef 128 = retail size, only the R_AddDrawSurf register pair differs (known class). (ent first: 129 B, .text +0x10.) so 1588079 -> 1588076 (timestamp excluded; 5 coincidental bytes in r_scene). Own commit; drop if strict.
2026-11-25 gfx/m1 r4 MatrixMultiply43 as running sums (float sum; sum += ...): com_math rounds every named float through memory (fstp/fadd [esp]), 302 -> 562 B. The running-sum lever does not carry into com_math. Reverted.
2026-11-25 gfx/m1 r4 note: retail MatrixMultiply43 term order is not uniform per element (row0 (a00b00+a01b10)+b20a02, row1 (a11b10+a10b00)+a12b20, col1 (a01b11+b21a02)+b01a00); no single spelling probed.
2026-11-25 gfx/m1 r4 R_PointLightRanksBefore: a read first (radiusA, deltaA) keeping [2][1][0] sums: 74 diff lines (from 78), frame still 0x1c vs retail 0x20. Reverted.
2026-11-25 m0: R_IsAabbOutsideView occluder test as `dist > 0` or via R_DpvsPlaneNearCornerInFront (retail jne): .text shrinks to 0x10a050, so 749198. Reverted.
2026-11-25 m0: R_FrustumClipPlanes plane coeff as running sum (s1m1, m3s3, m0s0, s2m2): j=0 term order now retail, j=1..3 retail starts m3s3/m1s1/m2s2/m0s0 instead, and esi bias +8 vs +0xc; so 1588105 -> 1588107. Kept.
2026-11-25 m0: R_WatersEquivalent mag1Sq before mag0Sq alone: so -4, worse. Reverted.
2026-11-25 m0: R_WatersEquivalent dot as running sum w0[1]w1[1] + w1[0]w0[0]: layout shift, so 1482746. Reverted.
2026-11-25 m0: R_DpvsPlaneSetDist running sum with last term coeffs[0]*point[0]: SetDistAndSides element-0 still differs (load/mov schedule), loses R_SetupDpvsForPoint (389 B) for so +133. Reverted (net matched bytes down).
2026-11-25 gfx/m2 R_SetShadowViewParms (10027290/673, ours 694): PINNED retail keeps the per-corner i loop rolled (edx index *4, ecx walks &axis[i][1], dot order point[2],point[0],point[1]); ours unrolls it. Retail matrix loop computes the ortho scale for every i, then for column 2 copies axis[i][row], stores (min+max)*-0.5 and multiplies the four entries by 1/sc_length in place; other columns store axis*scale and (min+max)*scale*const. Probes: dot as running sum in retail order = 0x2da (.text +0x20); matrix loop restructured to the retail column-2 branch = 0x308 (.text +0x60). Both reverted.
- R_SetShadowViewParms: corner inner loop over a walking `dir` row pointer (j1): still 0x2b6 vs 0x2a1, so flat; reverted.
- R_SetShadowViewParms: same with `i != 3` (j2): text 0x10a010, so 744,432, layout broken; reverted.
- R_SetShadowViewParms: `!=` loop bounds + column-2 copy-then-scale + reversed max compare (j3): text 0x10a070, so 766,688; reverted.
- R_MarkFragments: triangle facing dot and length in 2,1,0 term order (k1): so +1 (1,588,085); kept.
- R_MarkFragments: dists[4] in 1,2,0 term order (k2): so 1,588,094; kept. Frame still 12 B smaller than retail (Mac has scaledNormal/scaledDot/pingPong locals).
- XSurfaceGetVerts: helper term orders set to retail blend-path order (x1): function bytes identical to before (term order has no effect here); reverted. Gap 0x2d6 vs 0x34a is structural.
2026-11-25 gfx/m1 R_AddDrawSurf set (from gfx/h1-vs 69a22055): params (entIndex, material, lmapIndex, surface) + `unsigned int sort = *surface; if (*surface == 2 && fx_sort->current.enabled) sort += fx; else sort += normal; drawSurf->sort = sort;` -> R_AddDrawSurf 117 MATCH (comparing the reread `*surface`, not `sort`, stops the +2 fold; comparing `sort` folds, 0x73). Per-branch stores (vS) and the ternary form lose it. Also matched: R_CopyRefEntityToScene, R_AddBModelSurfaces, R_AddDrawSurfForSurface, R_AddSkySurfaces, R_AddVisibleSurfacesInCell (tree surface loop as `surfIndex = start; ++i, ++surfIndex`). so 1588118 = base, text exact. R_AddCullGroup hoist (retail slot 224) + same hoist in AabbTree WithCull loop (464 = retail size, 53 diff lines) both work but push .text +0x40 (the rest of the file is +64 net over retail, compensated by these two being short); left out.
2026-11-25 gfx/m1 balance round (goal: -64 B to land the R_AddCullGroup + AabbTree hoists). Found real fixes: RB_LookupColor 10032370/76 MATCH with `byte digit = c - '0'; unsigned int index = (byte)(digit < 10 ? digit : 7);`, switch on c for '8'/'9', default `color[3] = color[0] = color[1] = color[2] = 255` (96 -> 80 slot; a static inline ColorIndex helper matches too but NOREF keeps a 16 B copy). R_DrawModel 10008330/112 MATCH by declaring sceneEnt before ent (128 -> 112). R_SkinSceneEnt stray copy: routing written in place at the r_dpvs/r_shadowcookie sites, plain def in r_model -> copy moves to r_model (retail place), R_DrawCellEntities only stays matched if its site calls the extern R_SkinSceneEnt (LTCG inlines it; in-place routing loses retail's push ecx frame). All are size-correct but so-negative in any combination tried: c1 (all + CullGroup hoist) text exact so 1556041, c3 (LookupColor + DrawModel + CullGroup hoist) text exact so 1551447, base 1588121; the deficits sit far apart, so each fix shifts a long run. Dead: R_GetMaterialHashTable 16 B stray (retail none) cannot go, r_material.cpp cannot see r_globals_t; RB_DrawFrameColorDebug chained byte stores: identical. Patches: ~/gfx_tools/measure/m1_lookupcolor.patch, m1_skinmove_drawmodel_cullgroup.patch.
- XSurfaceGetVerts: real size is 0x2d0 vs retail 0x2d6 (the 0x34a figure came from a bad neighbour). Reordering blend-loop terms (x2) gives identical bytes; reverted.
- XSurfaceGetVerts: `--numWeights` at the top of the blend body (x3): text 0x10a0a0; reverted. A `for (; numWeights; --numWeights)` loop (x4): so -2; reverted.
- XSurfaceGetVerts: block-local `mat`/`s` in the blend loop, as in the Mac scopes (x5): so 1,588,103 (+9); kept.
- R_MarkFragments: Mac names scaledNormal/scaledDot plus a block-local delta (m1): so flat (1,588,103); kept for the names. The 12 B frame gap stays open.
2026-11-25 m0 (gfx/m0-cube2): RB_Benchmark3D first vertex as center + (axis1 + axis2): MATCH (1009 B), 5 fewer relocs (retail count); .reloc 0x135d8 (-4, page parity). pragma p is required (without it .text +0x200).
2026-11-25 m0 (gfx/m0-cube2): R_CullModelEntity with sceneEnt/ent taken first and the large-bounds test as nested && / || (5 compares, retail shape): MATCH (283 B), +2 relocs on page 0x8000 -> .reloc 0x135dc == retail, .text exact, no loss, so 1601794.
2026-11-25 m0: R_ProcessFrontendCmdInternal reloc count already equals retail (12); its diff is case block order only (retail 0,1,2,6/7,5,4,3). Not touched.
2026-11-25 m0: R_InitFrameBackendData stores through frontEndDataOut after the call (retail reloads it): retail size 0x8f, R_AddRefEntityToScene and RB_DrawBlur also MATCH, but 10 fewer relocs -> .reloc -0x14, so 1542629. Not kept alone.
2026-11-25 m0: R_FinishStaticModelLightingCache with `byte *pixels = smodelLoadGlob.pixels;` before Image_Setup: MATCH (214 B), 1 reloc fewer -> on base it flips page 0x2a000 parity, .reloc -4, so 1553220. Not kept alone.
2026-11-25 m0: cube set + both fixes above (branch gfx/m0-cube2 a5c61f25): .text exact, 6 new matches, .reloc 0x135e0 vs retail 0x135dc (+4, 38361 entries vs 38356), so 1568214. Needs one more parity flip: one reloc removed on an odd page or added on an even one. Candidate extra-reloc fns (other lanes): RB_Benchmark3D (+5), R_ProcessFrontendCmdInternal (switch, size 0xb9 vs 0xbd).
2026-11-25 m0: R_FrustumClipPlanes was already in; R_IsAabbOutsideView, R_WatersEquivalent probes see above.
- R_MarkFragments: retail keeps R_AddMarkFragment as a separate bound function (0x10015830), so the Mac pingPong local only reflects Mac inlining. The frame total is the same as retail (arg at esp+0x4324 both); the "12 B gap" is local slot order only.
- R_MarkFragments: walking vert pointer in the texcoord loop (m2): so flat, diff worse; reverted.
- XSurfaceGetVerts: pre-decrement in the common loop (x6): bytes identical; reverted. Skinned outer loop as if+do-while (x7): so -1; reverted. Left: surf/verts register swap (eax/ecx) at entry and a jmp-over-padding before the skinned loop.
- 2026-11-25 gfx/m2 sweep after merging gfx/one (base so 1,601,426):
  - Image_GenerateWaterColor stores in index order (0,1,2,3) together with InitPassOptionsDx7 `index < 5` (s1): .text 0x10a080. With `< 5` the loop unrolls into constant-offset byte stores, but retail keeps a byte-offset table loop. Reverted.
  - ParseEmptyFunctionCall three ifs + `!= 0` (s2): repeat of an earlier probe, so -59; reverted.
  - R_SkinXSurfaceSkinned (bones, modelSurface) param order alone (s3): .text 0x10a080; reverted.
  - R_BuildShadowCookieList (shadows, viewParms, candidates) param order (s4): bytes identical, candidates still goes in ecx (retail passes it on the stack); reverted.
  - R_InitFrameBackendData: retail computes the s_cmdList lea right before its store, ours hoists it. Source order already matches retail, so this is a scheduling tie; not probed.
2026-11-25 m0: R_ProcessFrontendCmdInternal cases written 0,1,2,6/7,5,4,3 (retail block order): MATCH (189 B). Alone so -2 (1601424); with InitFrameBackendData surfPos store moved before drawSurfCount so stays 1601426, .reloc exact. Kept both.
2026-11-25 m0: R_InitFrameBackendData: retail places `lea commands` right before the s_cmdList store; ours schedules it after the skinnedCacheVb store. Store-order changes (surfPos first) move it but don't fix it. Open.
2026-11-25 m0: RB_TessPoly Dx7 loop through `const GfxWorldVertex *vert = poly->verts + index`: function shrinks 0x10, .text 0x10a080. Reverted. Retail differs from ours only in [base+index] operand order.
2026-11-25 m0: Material_InitRawMaterial: ours adds an unused push/pop esi around identical body (Material_RegisterRawMaterial is byte-identical); FresnelTerm: one fxch/fstp tail form; RB_TessXModelSkinnedCached, R_ResampleImage: register choice only. Not probed further.
2026-11-25 m0: R_LoadWorld: retail keeps only dead register setup (edi=&shadowCookieGlob, eax=8, ecx=0) of an inlined-and-removed memset in R_ResetShadowCookies; ours calls Com_Memset with pushed args. Same known shortcut as the source comment; no fix found.
2026-11-25 m0: oversize scan (consecutive matched fns, ours gap > retail gap): r_dpvs 0x10005d40 step -32 is an extra out-of-line R_SkinSceneEnt copy (0x20 B at ours 0x10005d60, no callers); retail's only copy is at 0x1001fd70 in r_model. Probes: static inline in r_dpvs (+r_shadowcookie): two copies, .text +0x30. Plain definition in r_model + declarations elsewhere: one copy in r_model (right place) but LTCG reshapes R_SkinXModel/R_SkinSceneDObj/R_ProcessFrontendCmdInternal, .text +0x10, 4 matches lost. Reverted. Other -16..-48 steps: Material_CodeSamplerSource_r/ParseSamplerSource (-48), Material_ParseCodeConstantSource_r/ParseConstantSource (-48), r_shadowcookie 0x10027190 (-32), r_water 0x1002c440 (-32), RB_LightErrorIntensity (-32), rb_shade 0x100388f0 RB_GetCodeImage area (-32).
2026-11-25 m0: material -48 steps located (fdiff, no build yet). Both steps are the recursive helpers only: Material_CodeSamplerSource_r ours 0x15b vs retail 0x12f (+0x2c); Material_ParseCodeConstantSource_r ours 0x24d vs retail 0x21f (+0x2e). Their callers (ParseSamplerSource 0xd3, ParseConstantSource 0x166) and Material_ParseArrayOffset (0x67) are already retail size. In CodeSamplerSource_r ours turns the tail recursion into a loop with a second Com_MatchToken call site at the bottom and jmp-entered, padded (aligned) loop heads; retail has one MatchToken site and no padded loop entries.
2026-11-25 m0: misplaced-identical scan (cmp.py with anchor threshold 2 and no short-body ambiguity filter, retail search everywhere): 389 extra fns / 3350 B become byte-identical, all tiny (thunks, imports, 3-23 B leaves) that cmp.py excludes on purpose. Game fns >=12 B with a single hit: 22, and 21 already sit at their expected (neighbour-drift) address; the only one off is R_SkinStaticModel (12 B, 0x10 off, local drift). Matched fns out of retail order: only R_SkinSceneEnt's extra r_dpvs copy (logged earlier). No placement fixes available.
2026-11-25 gfx/m1 r_model balance set (on gfx/one 1601426): so 1608521, text exact, loss empty, +RB_LookupColor 76 +R_DrawModel 112, no lost fns. Pieces: R_SkinSceneEnt plain def in r_model (copy at retail 1001fd70), inline defs in r_dpvs/r_shadowcookie removed; R_DrawModel and the shadowcookie site route in place, R_DrawCellEntities and R_CullModelEntity call the extern R_SkinSceneEnt (LTCG inlines it there; in-place routing breaks both, extern at every site breaks 5 fns and .text +0x30). R_SkinSceneDObj: loop `if (!bytes) goto skinned;` with the label on the MAX_SCENE_SURFS_SIZE exit's R_SetSceneEntSkinned = retail's merged tail, 0x318 -> 0x2fc (retail 0x2fe, slot 0x300; stack slots/regs still differ). R_AddCullGroup + AabbTree cull-loop hoists now land (both retail size, 6 / 53 diff lines). R_SkinXModel (+16) same goto + size local: no change; retail reloads sceneEnt from [ebp+8] in the PreSkin loop and keeps cursor in esi, ours spills cursor; passing sceneEnt->u.model in the loop: -1 B only. Open.
2026-11-25 gfx/m1 finish round (gfx/one 1608522): R_AddCullGroup residue = sortGroup(+6) vs data(+8) load order before the R_AddDrawSurf call; `rgp.world->surfaces[i].sortGroup` inline, a sortGroup local, and the loop body as R_AddWorldSurfaceDirect(surfIndex) all give identical bytes (kept the helper call, same so). R_SkinSceneDObj: all locals declared at the top in Mac STABS order/names (skinCmd, skinRigidCmd, warnCount, surfaceCount, boneCount, i, lods, surfaces, obj, boneMatrix, surfaceIndex, surfBuf, surfPos, size): same spill slots ([esp+0x14] for state vs retail +8), 98 diff lines vs 94; reverted. Adjacency scan pairs: r_model +16 R_ConvertSurfaceBones (67, retail 84: retail reloads cmd from its stack arg each pass and keeps out in ebp) against -16 R_SkinXModel; rb_backend -16 RB_DrawFrameColorDebug against +16 in 10031470 RB_DrawLines2D (retail gets verts on the stack and walks a verts+0xc pointer). Not solved this round.
2026-11-25 gfx/m1 rb_shade/r_shadowcookie/r_water scan (no build changes): retail vs ours slots. r_water: R_WaterHkt 264 B vs 252 (+16 slot): ours caches water->N in ebp and pushes ebp early, retail re-reads [esi+0x10] and pushes late; the 3 extra bytes force a jmp+pad before the inner loop. R_WaterFFT 179 vs 165 and RB_UploadWaterTexture 241 vs 234 (+16 each): both from FFT's LTCG convention, ours passes data in esi (WaterFFT then needs water in edi, Upload gains `mov edi, esi`), retail passes data/stride/bitSwap/trig on the stack and only log2 in edx. FFT (1005ee60, 533) unmatched: fixing its body convention would fix all three (-48 in r_water, beside the stray LargeLocal ctor 16 B). r_shadowcookie: R_SetShadowViewParms 704 vs 688 (307 diff lines), R_CreateShadowCookie 528 vs 512 (123 lines): both real oversize, large. rb_shade: our RB_GetCodeImage 640 vs 704, SetPixelShaderArguments 352 vs 368, SetupPassDx7 1088 vs 1216 are SHORT; the -32 step comes from RB_ApplyImageOverride (48 B, retail has no separate copy before 10038920). Not landed.
2026-11-25 gfx/m1 rb_shade: pair.txt sizes there are mislabeled. Real retail layout (from bytes): RB_GetCodeImage 100389a0..10038c00 (0x260 incl. jump table), RB_GetMaterialImage 10038c00/0x5a (ours same body). The rb_shade -32 is RB_GetCodeImage alone: ours enters with code in eax and spends `push ebx; mov ebx, eax` + a `pop ebx` before each of ~25 returns; retail callers load code straight into ebx (mov ebx,[ebp+4] / [ecx+4] / [ebx]) and the callee never saves ebx; image/samplerState also swap (retail image esi, samplerState edi). Non-static RB_GetCodeImage: identical. RB_SetPixelShaderArguments (caller, 0x158 vs 0x164) differs by argCount entering in eax (retail, spilled to [esp+0x24]) vs ours on the stack; its case-0 inline temp form was a wrong guess (+12 B). RB_ApplyImageOverride is not a stray (PINNED 100388f0/39). FFT: no fresh build probe; note retail passes only log2 in a register (edx) while ours passes data in esi as well, so the lever is data's use weight in the body, not the call sites.
2026-11-25 gfx/m1 RB_Set{Vertex,Pixel}ShaderArguments convention: parameter swap (args, argCount) at def + caller: identical bytes for both (so unchanged). Loop as `for (; argCount > 0; --argCount, ++args)` instead of `if (argCount <= 0) return; do { ... ++args; } while (--argCount);`: retail convention appears in both (argCount in eax spilled to a local, args in ecx, push ecx frame); Vertex 0xe5 = retail size, 20 diff lines (ebx/ebp swap only); Pixel 59 lines (inlined RB_GetShaderCodeConstant data/rowCount slot order), so 1608521 -> 1608523, text exact. RB_GetCodeImage still enters code in eax (no side effect).
2026-11-25 gfx/m1 RB_GetCodeImage ebx entry round: retail RB_SetSamplerFromArgument loads argument->u ([ecx+4]) into ebx once before the type test and both lookups take it in ebx; ours loads it per branch (eax for GetCodeImage). GetCodeImage params reordered (image, samplerState, code) at def + 3 callers: identical bytes. RB_SetupPassDx7 sampler loop as a `sampler` pointer walk (retail walks &samplers[i].u in ebx, spills it, reuses ebx for code): kept, so 1608523 -> 1608531, same 0x43a size, GetCodeImage still eax. RB_SetPixelShaderArguments: data/rowCount declared after image/samplerState: identical. RB_GetShaderCodeConstant with *rowCount stored first: Pixel reaches retail size 0x164 but 73 lines, Vertex 0xe7, and GetShaderCodeConstant (matched) is lost, so -12; reverted.
2026-11-25 gfx/m1 union-local round: RB_SetSamplerFromArgument with `MaterialArgumentDef u = argument->u;` before the type test: [ecx+4] is now read once into ebx like retail (kept, so unchanged 1608531), but RB_GetCodeImage still enters in eax (`mov eax, ebx` at the call) and SetSamplerFromArgument now gets argument in eax (retail ecx) with an 8 B frame (retail 0xc). Same union local in RB_SetupPassDx7's sampler loop: 0x448, 295 lines, text +0x10; reverted. R_ConvertSurfaceBones with `if (!bit) continue;`: identical. GetCodeImage's eax entry is not caller-driven by any form tried; next guess is that retail's callers must all leave ebx dead after the call (SetupPassDx7 spills its sampler pointer for that), i.e. a whole-chain regalloc tie.
2026-11-25 m0 (gfx/m0 873424a8 + follow-up): R_CreateShadowCookie (retail body 0x1e3 from 100276e0): column-1 flip as `m[i][1] *= -1.0f` (retail fmul, not fchs), lookup written through cookie->shadowLookupMatrix.m (no pointer), the 0.5 loop's first three rows as an inner `for (j < 3)` (keeps the i loop rolled like retail), view parms via R_AllocViewParms(): matrix block and alloc now byte-equal; left: R_SetShadowViewParms convention (args) and stack frame offsets. 528 -> 492 B; .text -0x20.
2026-11-25 m0: R_SetShadowViewParms: inner corner loop `i != 3` + retail compare direction (`coordinate > max`) + matrix loop computing the ortho scale for every i and the column-2 copy-then-scale branch: corner loop rolled and args now pushed (both on stack, as retail); 694 -> 632 B (retail 673). Left: dot term order inside the rolled loop (single expression reorders, running sum under pragma p stores/reloads), max/min stack slots swapped (decl order inert), matrix-loop details. Together with CreateShadowCookie: .text 0x10a050 (-0x40), .reloc see report. Running-sum variant: 566 B; single-expression variant without matrix change: 550 B.
2026-11-25 m0 (gfx/m0-shadow): R_SetShadowViewParms now retail size 0x2a1 (673) and byte-equal except the projected max/min stack slots (ours max at esp+0x1c, retail +0x28; separate decls in either order and a `vec3_t projected[2]` array are all inert). Steps that paid: dot `p0a0 + p1a1 + p2a2` in source (compiler emits retail p2,p0,p1), explicit per-axis if/else point selection (`if (corner & 1) point[0] = maxs[0]; else ...`, keeps both args on the stack and the retail reloads), `corner != 8` / `i != 3` bounds, ortho scale as three statements (`s = max - min; s = 2 / s; s *= 0.9375`), `column != 2` branch first, viewMatrix/projection written in retail store order, depthHackNearClip read back through `view->projectionMatrix` after pointer writes (retail fld/fchs), viewport fields one by one. R_CreateShadowCookie 492 B (retail 483, same 0x1f0 slot). TU now at retail slots: .text 0x10a060 (-0x30 vs gfx/one), .reloc 0x135cc (-0x10). Not on gfx/m0: needs the 0x30 that other TUs are short.
2026-11-25 gfx/m0-shadow undersized round: RB_DrawLines2D as `for (lineIndex < count)` with verts[2*i]/[2*i+1] (or a `v` walk pointer): verts now on the stack like retail, 761 B in retail's 0x2f8 slot, .text +0x10 to 0x10a070, .reloc 0x135dc exact, so 762197 -> 768551 (kept, d980eda4). Residue: ours walks verts+0x18, retail verts+0xc. R_ConvertSurfaceBones non-static: identical 67 and SkinXModelCmd caller changes (reverted); `&out[index]` with in walk: identical; fully indexed &cmd->mat[i]/&out[i] with cmd->boneCount in the test: 68, so -8536 (reverted). RB_SetPixelShaderArguments as `arg = &args[argIndex]` indexed loop: 344, so -1 (reverted).
2026-11-25 gfx/m0-shadow: R_ConvertSurfaceBones with `cmd->boneCount` re-read in the loop test (in/out walk): 64 B, .text -0x10, so -17628; reverted. RB_SetPixelShaderArguments fdiff vs retail 100394a0: the 12 B sit in the inlined GetShaderCodeConstant case (retail stores data/rowCount to [esp+0x18]/[esp+0x14] in both branches and reloads them for one shared call; ours merges into one store and pushes rowCount early) plus GetCodeImage taking code in eax not ebx (the known chain tie). Not solved.
2026-11-25 gfx/m0-shadow: RB_GetShaderCodeConstant with `*rowCount = code->rowCount;` in each branch: RB_SetPixelShaderArguments reaches retail size 356 (0x164), GetShaderCodeConstant and SetVertexShaderArguments stay matched, .text 0x10a080, so 768551 -> 771035, but .reloc 0x135d0 (-0xc, page counts shift by one entry across 0x39000..0x64000 with the remaining -0x10 upstream at R_ConvertSurfaceBones). Parked as ~/gfx_tools/measure/pixelargs_set.patch; apply together with a retail-size ConvertSurfaceBones.
2026-11-25 R_ConvertSurfaceBones 84 vs 67, instruction audit (retail 1001f5b0): no missing statement. Retail-only bytes: cmd read from [esp+4] into eax (vs ours into ebp), `push ebp` + `mov ebp,[esp+0x18]` (out) after the jle, 7 B `lea esp,[esp]` loop-alignment pad, `mov eax, ebp` before the call, `mov eax,[esp+0x14]` cmd reload after it. Same field reads (boneCount +0x1d, mat +8, bits +0xc), same bit test, same call. The 17 B is register shape (cmd kept in a caller-saved reg, so it reloads) plus the loop pad, not code.
- 2026-11-25 gfx/m2 .rdata: Material_ParseShaderArgumentArray range check first (row index early return), so the literals come out in retail order: so 1,608,532 -> 1,608,659, .text same. Kept.
- 2026-11-25 gfx/m2 .rdata: rb_state SetRenderState depth bias args written as FloatAsInt( &x ) (retail stringized text); a static inline helper emits an uncalled copy (.text +0x10), so it is a local macro: so 1,609,923 (+1264). Kept.
- 2026-11-25 gfx/m2 correction: the R_DX_CALL stringizer expands macros, so the FloatAsInt macro logged "(*(const DWORD *)(&bias))", not retail's text (its +1264 was layout luck). Real form: rb_fog's FloatAsInt(const float *) made extern and declared in rb_state, so there is one copy and the text matches retail. Also, the ParseShaderArgumentArray reorder (r1) changes that function's code once other TUs change (checkpoint loss 0x10019f10 in r6/r7), so it is reverted; literal order there does not follow reverse source order. Net: so 1,608,532 -> 1,608,621, .text exact, loss empty.
- 2026-11-25 gfx/m2 .rdata map (r8): the game .rdata tail is two upstream shifts. -24 from 0x195840 to 0x199150 = the "MatchToken: %s != %s\n" literal owned by r_material_load_obj in ours (retail owns it in q_parse at 1019b8f4). +20 at 0x199150 = retail's unreferenced "Viewport is NULL\n". After that it is alignment padding plus the float constant pool (per-constant order). jerror/rb_logfile/rb_backend/rb_shade/rb_state spans are all just these shifts.
- 2026-11-25 gfx/m2 "Viewport is NULL": `if (viewport) log "at" else log "is NULL"` inside the r_logFile test (r9): the branch stays, .text +0x30; reverted.
- 2026-11-25 gfx/m2 ParseShaderArgumentArray row check first written as `!(a < b)` (q1): same checkpoint loss 0x10019f10 as r7; reverted. Block placement for this reorder is a tie that re-rolls when another TU changes (it held in r1/r4 alongside the FloatAsInt macro).
- 2026-11-25 gfx/m2 .rdata note (no build): retail 101903a4 holds an unreferenced float 1.0f between r_outdoor outdoorMapSize and r_screenshot cubemapShotAxis (owner is r_rendercmds, r_rendertarget, r_scene or r_screenshot); ours has padding there. No name evidence in KisakCOD/opencod2, so not added.
- 2026-11-25 gfx/m2 MatchToken literal ownership test (t1): the 5 open-coded r_material warnings use an extern const char[] defined in q_parse.cpp, and Com_MatchToken keeps its literal. Result: q_parse's literal lands at 1019b8fc (retail 1019b8f4, -8 is just upstream drift), which confirms that the owner is the TU whose source contains the text. The array itself lands in the early table group (101913a8), so .text stays exact but so drops to 1,594,826; reverted. A single extern array cannot reproduce retail (wrong section group, extra copy).
  - So the retail material sites were Com_MatchToken calls that LTCG inlined at exactly those 3 sites (all inside parse loops: rule-set "," loop, literal-vector "," loop, sampler texture/[/= loop). The other ~52 calls stay out of line. Earlier probes: removing noinline inlines every site (.text +0x380); calls with noinline don't inline (.text -0x1d0). Open: what limits retail's inliner to those sites (loop sites vs caller size or budget). Next test: noinline off plus calls only at the loop sites, then see which other sites get inlined (loss list).
- 2026-11-25 gfx/m2 Com_MatchToken without noinline, sites unchanged (t2): .text 0x10a410, matched loss only 0x10018710. The extra inlined call sites are exactly Material_ParseRuleSetValue (1), Material_LoadPassVertexDecl (4), Material_LoadTechniqueDx9 (1), Material_LoadTechniqueDx7 (1); everything else stays out of line. The literal is still owned by r_material because the 5 sites still contain the text. So retail = noinline off, the 5 open-coded sites written as Com_MatchToken calls (inlined), and those 7 sites out of line. VertexDecl/TechniqueDx9/TechniqueDx7 are unmatched near-misses already, so their inline decision may follow their (different) retail shape. Reverted.
- 2026-11-25 gfx/m2 t3: noinline off + the 5 open-coded material warnings as Com_MatchToken(text, x, 1) calls. The literal moves to q_parse (1019b8e4 vs retail 1019b8f4) and the 5 inlined sites have exactly the open-coded size; .text 0x10a410 = t2, i.e. only the 7 extra inlined sites (+0x380) remain. CONFIRMS the coordinator hypothesis: retail material sites were inlined Com_MatchToken calls.
- 2026-11-25 gfx/m2 t4: t3 + those 7 sites routed through Material_MatchToken (the bound 17 B wrapper): identical result (so 718,291, .text 0x10a410); LTCG inlines through the wrapper. Reverted. Open: a real source shape that keeps Com_MatchToken out of line in ParseRuleSetValue (one ";"), LoadPassVertexDecl (4), LoadTechniqueDx9/Dx7 ("}") while inlining in the three loop functions.
- 2026-11-25 gfx/m2 retail call targets at the 7 non-inlined MatchToken sites (disassembly of the anchor): ParseRuleSetValue 10018710 calls Com_MatchToken twice; LoadPassVertexDecl 100191a0 calls Com_MatchToken 5 times; LoadTechniqueDx9 1001b820 and LoadTechniqueDx7 1001ba80 call Com_MatchToken once each. All direct, none go through the Material_MatchToken wrapper (10018350), so the wrapper route is out.
- 2026-11-25 gfx/m2 retail MatchToken site comparison (anchor disassembly, no build): the 3rd argument is push 1 at every retail call and at the inlined sites, so not the trigger. The 9 call sites sit in || chains or return expressions in ParseRuleSetValue/VertexDecl/TechniqueDx9/Dx7, but ours with t3 inlines exactly those same expressions too, so source form is not the difference either. Remaining candidate: caller size or inline budget (TechniqueDx9 ours +0x15, Dx7 +0x19, VertexDecl -1 vs retail). Not testable as a single source change.
- 2026-11-25 gfx/m2 caller sizes from cmp.json (v0): LoadPassVertexDecl 586 (retail 587), LoadTechniqueDx9 600 (retail 579), LoadTechniqueDx7 589 (retail 564). Dx9/Dx7 are NOT retail size.
- 2026-11-25 gfx/m2 LoadPassVertexDecl diff: an inlining swap. Retail calls Com_Parse out of line for the stream-source token (mov ecx, text; call) and inlines Com_UngetToken on the exit path (flag test + "UngetToken called twice" error + set flag). Ours inlines that third Com_Parse and calls Com_UngetToken. Exit path moved after the loop (`break` on non-"vertex`): byte-identical (v1); reverted.
- 2026-11-25 gfx/m2 VertexDecl: the stream-source Com_Parse written as an assignment inside the call (v2) is byte-identical; reverted. Callee lists: retail = ParseExt, MatchToken, ParseExt, ParseStreamDestination, MatchToken x3, Com_Parse (call), ParseStreamSource, MatchToken, ScriptErrorDrop (inlined UngetToken), AllocVertexDecl, BuildVertexDecls, ScriptWarning. Ours is the same except ParseExt (inlined Com_Parse) and a Com_UngetToken call. The inliner picks one of the two small callees per caller; no source form found that flips it.
- 2026-11-25 gfx/m2 correction: Material_LoadTechniqueDx9 retail start is 1001b810 (not b820), size 0x253 (595) vs ours 0x258 (600). Difference: ours keeps the name param in ebp for the whole function, retail reloads it from the stack and keeps count in bp (register-allocation tie). No probe.
- 2026-11-25 gfx/m2 ParseEmptyFunctionCall (68 vs 75): only the tail differs (retail `test eax,eax; setne al; ret`, ours a branch to mov eax,1 / xor eax,eax). This is the known first-test fail-tail shape; not re-probed.
- 2026-11-25 gfx/m2 LoadPassOptionsDx7 (97 vs 91): retail = inlined InitPassOptionsDx7 as an index loop over the table offsets (`[eax + table+4]`, eax += 8 up to 0x28, not folded), then `while (!error) { Parse(&finished, &error); if (finished) break; }` testing error from memory at the top, and an int return (`xor eax,eax; test; sete al`). w1, int return: the tail now has xor + sete but so -4 (1,608,617); reverted. w2, Init loop as `unsigned index < countof`: the compiler folds the const table and unrolls to 5 byte stores (.text 0x10a080, loss 0x1001ab70); reverted. Our `!= 5` form strength-reduces to a pointer walk instead of retail's byte-offset index; the form that keeps the index unfolded is still open.
- 2026-11-25 gfx/m2 s_passOptionsDx7 is const in retail: it sits at 10190250 in .rdata (.data starts at 1019e000). A non-const table would move to .data, so the non-const route to an unfolded Init loop is out. Not built.
- 2026-11-25 gfx/m2 retail InitPassOptions loop body, read instruction by instruction (inlined at 1001acc0, standalone at 1001ab50): mov edx,[eax+10190254]; add eax,8; cmp eax,0x28; mov byte [base+edx], 0 (cl inlined, imm standalone); jne. No conditional and no extra store, so nothing is missing from the source; the difference is only that our compiler folds or unrolls the const table. Not built.
- 2026-11-25 gfx/m2 w3: s_passOptionsDx7 forward-declared extern with the initialized definition moved after the Init/LoadPassOptions functions, plus '< 5' and int return. Still folded into 5 byte stores (.text 0x10a080, loss 0x1001ab70, so 766,716). LTCG folds at link time whatever the source order. Reverted.
- 2026-11-25 gfx/m2 Material_LoadPassStageDx7 returning Bool instead of bool (x8): drops the setne normalize, and LoadPassStagesDx7 becomes 0x143 = retail with an empty fdiff (MATCH shape). But .text shrinks 0x10a090 -> 0x10a080 (its padded slot goes 0x160 -> 0x150), so so collapses to 774,077; reverted. Balanced-set partner: LoadPassOptionsDx7 retail 0x61 vs ours 0x5b; its unfolded Init loop would grow it past 0x60 (+0x10 padded) and land both. Adding the int return (x9) alone does not cross the boundary.
2026-11-25 InitPassOptionsDx7 as explicit byte-offset loop (offset != sizeof table, step sizeof entry): Init still matches (21 B), LoadPassOptionsDx7 stays 91 B, so 1572781 (-35.8k). Reverted.
2026-11-25 R_AddPolyToScene (same size 245; retail pushes the surf arg after the sort-key calc, ours before): sort key in a local before the call: identical. Reverted.
2026-11-25 outdoorGlob non-static (retail 101da980 before mtlLoadGlob; ours lands 101e49d8 by r_rendercmds): same address, identical so. Reverted.
2026-11-25 b3: RB_InsertGridVisLog (7) stores as *(ushort*)&(*(byte *volatile *)&s_vc_log)[index*6(+2/+4)] (volatile cast inline, no ref local): reloads kept, order still [eax+esi]. Reverted. Note: this fn roots the RB_EndSurface/RB_TessOverflow bind chain (~20 same-size fns wait on it).
2026-11-25 b3: R_XModelDebugAxes: only diff is end.x term order (retail (p2*m20+p1*m10)+p0*m00, ours (p1+p0)+p2). Explicit end transform with x row spelled p2,p1,p0: still 959 B but now start rows and end y/z also reorder (worse). Reverted.
2026-11-25 b3: R_LoadPortals (10004170/389, same size): retail copies plane, stores -plane[3], then reloads coeffs from memory for the sides (stores side[1] before side[0]); ours forwards from registers. Probe R_SetDpvsPlaneSides(&portals[index].plane) instead of outPlane: same diff (so +1, noise). Reverted.
2026-11-25 b3 note: most large same-size *J entries (RB_Set2D, RB_DrawPoints2D/3D, RB_AddLine*, RB_DrawSunSprite*, RB_Benchmark3D, RB_TestFill, RB_AddQuadStamp*) are byte-identical and only wait on the bind chain RB_EndSurface -> RB_DrawOptimizedTessSurface -> RB_DrawTechnique -> RB_SetupLighting -> RB_SetupEntityLighting -> RB_GetLightingAtPoint -> RB_GetValidGridPoint -> RB_GridVisLogIndex -> RB_InsertGridVisLog (3 SIB bytes). R_SetSunFromDvars is identical, waits on Material_Register.
2026-11-25 b3: RB_InsertGridVisLog MATCHED: non-volatile references byte *&log = s_vc_log and int &count = s_vc_logCount, stores *(ushort*)&log[index*6(+2/+4)], ++count. Binding a reference marks the global address-taken, so the ushort stores may alias it: log reloads after every store, count load after the last store, [esi+eax] order. RB_GridVisLogIndex binds too (+8 bound fns, so 1,608,624, .text/.reloc exact, loss empty). Failed on the way: #pragma optimize("g", off) (147 B, loss); optimize("w", on) = no reloads (99 B); log ref only = count load hoisted before the last store. Chain now stops at RB_DrawSingleTechnique -> RB_SetupPassDx7.
2026-11-25 gfx/b4 VectorRotate: `double s; double c;` decl swap + second row as va[i1]*c + va[i0]*s: identical output (c slot stays +0x18, row-2 load order unchanged). Reverted.
2026-11-25 gfx/b4 MatrixRotationX: four zero stores first, then m[0][0], c, -s: worse (zero reg eax, s load hoisted). Reverted.
2026-11-25 gfx/b4 RB_GetGlowRadii: `int swapped = 0; ... swapped = 1; return swapped;`: zero shared in edx, 212 -> 198 B (.text -0x10). Reverted.
2026-11-25 gfx/b4 RB_GetGlowRadii: `if (r1 == 0 || (r0 != 0 && !(r0 > r1))) return 0; swap; return 1;`: identical (return-0 tail stays last). Reverted.
2026-11-25 gfx/b4 RB_DrawFrameColorDebug: 4th color `color | 0xffffffff` (retail or ebx,-1) = 286 B MATCH; paired with RB_DrawLines2D indexed loop (d980eda4): .text exact, .reloc 0x135dc, so 1608621 -> 1613319. Kept.
2026-11-25 gfx/b5 scope scan (r_dpvs/rb_shade/rb_sky, delta-0 unmatched, base so 1608621): 27 of 44 are normalized-identical already (fdiff 0 lines; unmatched only by binding/offset: r_dpvs sits -0x20 from 10007a80, rb_shade +0x10..+0x40). Code residue left: R_IsAabbOutsideView jne vs jnp (needs !(dist > 0) but NearCornerBehind must stay referenced for the 10006210 copy, see 5017), R_Furthest/NearestPointOnWinding y-term swap in unrolled copies 2 and 4 only (unroll artefact, see 4931), IsOccluderOutsideView/ObjectiveColorDx7 (logged). No source probe made.
2026-11-25 gfx/b5 R_ProjectPortal: w/x/y as running sums in retail term order: x87 order now retail (so 1608621 -> 1608622, kept). Writing the sums straight into screenSpaceWinding[index][i] breaks the order again. Left: our extra 4 B temp (fst [esp+8]) caching x*invW for the compares, retail rereads the array; size still 0x242 vs 0x253.
2026-11-25 gfx/b5 R_ProjectPortal: result in a DpvsClipChildren local stored once at the end -> retail duplicated tails (xor eax/mov eax,1 then mov [ecx],eax), 0x253 slot reached, .text +0x10 (0x10a0a0), so 789887. Needs a -16 partner downstream (r_shadowcookie -32 / r_water -32 steps); R_CombineLightmapsForDx7 (+8 to fill its 0x180 slot, retail has a separate inner-loop exit path) also adds +16. Parked: ~/gfx_tools/measure/b5_projectportal_tail.patch. Left in ProjectPortal: extra 4 B x*invW temp.
2026-11-25 gfx/lc RB_GetCodeImage named index (`int lightIndex = code - 17;` in case 17/18): RB_GetCodeImage 640 -> 608 (code arrives in ebx, no push/pop ebx, body = retail except the image/samplerState esi/edi swap) and RB_SetupPassDx7 1088 -> 1152 (= retail size). But .text 0x10a090 -> 0x10a0b0 and same-offset 1613320 -> 799828 (everything after rb_shade +0x20): the base was exact only by compensation. Not kept. Re-apply together with RB_SetSamplerFromArgument 144 -> retail 80 (the other half of the GetMaterialImage inlining split), which should bring .text back to 0x10a070 + the 0x20 then cancels.
2026-11-25 gfx/ld FloatAsInt: com_math.h inline takes const float * (callers pass &x), rb_fog extern copy dropped: .text -0x10 (0x10a080), loss empty, so 791346 (shift after 100348e0 until RB_DrawLines3D grows +16). Kept as WIP on gfx/ld, not balanced yet.
2026-11-25 gfx/ld RB_DrawLines3D (retail 0x534, ours 0x527, slot needs +16): (a) non-volatile `*bits &= ~0xe; *bits |= 2`: merged to one store, 0x51d. (b) non-volatile read + volatile stores: = base. (c) `set = cleared | 2` before the volatile stores: same order as base (retail computes both into edx/ecx then stores). (d) two inlined RB_SetLineMaterialDepthBits calls (0 then 2): merged, one store. (e) loop as `for (lineIndex...) verts = &lineVerts[2 * lineIndex]`: retail biased loop pointer (ebp = verts+4 loaded before the loop, prologue load gone), 0x529. Kept (e)+(c) as WIP. Left: the two-register store pair (+4), loop-align nop, retail frame 8 B bigger (from/to at esp+0x20/0x30).
2026-11-25 gfx/ld .rdata 101952f0 string swap ("row index '%i' is not in the range [0, %i]" must follow "expected ','"): early-return range test in Material_ParseShaderArgumentArray fixes the .rdata step (so +127) but loses the 10019f10 match. Reverted.
2026-11-25 gfx/ld r_outdoor orphans 10020b00/10020b40: Mac demo and Steam MP STABS list only R_RegisterOutdoorImage/R_GenerateOutdoorImage in r_outdoor.cpp; no name source. Not added.
- 11-25 gfx/la R_LoadLightmaps: groupInfo[0].highCount/wideCount read directly at each use (no wide0/high0 locals, alloc/memset/images[1..3]): still 0x606, so 1613322, products still CSE'd (lea), param still ebx. Retail keeps ebx=0 after the products (cmp/stores of zero via ebx); ours uses eax. Reverted.
- 11-25 gfx/la scan: r_model -16 at 1001f6e0 is R_ConvertSurfaceBones (retail 96 slot, ours 80); the two R_SkinXModel*Surface fns are both 80 slots in retail too (stepfns misses one retail start). No new probe there (see 11-25 m0 ConvertSurfaceBones entries).
- 11-25 gfx/la R_LoadLightmaps: groupIndex/placed declared and zeroed before the lmapDataSize test (shared zero): identical 0x606, so 1613321. Reverted.
- 11-25 gfx/la Material_RegisterTextureImage as (image slot, base, byte semantic, imageTrack) with name = base + *image (retail 1001bd30 shape): helper body now retail order except regs (slot in ebx, retail edi); Image_Register still takes imageTrack in edi; so 1613320, .text/.reloc exact. Kept (shape).
- 11-25 r_material: retail 100182c0..10018350 holds IncludeClass::Open (72), Close (10018310), then two 16 B stubs (10018320 `ret`, 10018330 `add eax,ecx; ret`) before 10018340 Material_UsingTechnique; ours lacks both stubs (-32 step). Stub owners not identified.
2026-11-25 gfx/lc RB_GetCodeImage named index (`int lightIndex = code - 17;` in case 17/18): RB_GetCodeImage 640 -> 608 (code arrives in ebx, no push/pop ebx, body = retail except the image/samplerState esi/edi swap) and RB_SetupPassDx7 1088 -> 1152 (= retail size). But .text 0x10a090 -> 0x10a0b0 and same-offset 1613320 -> 799828 (everything after rb_shade +0x20): the base was exact only by compensation. Not kept. Re-apply together with RB_SetSamplerFromArgument 144 -> retail 80 (the other half of the GetMaterialImage inlining split), which should bring .text back to 0x10a070 + the 0x20 then cancels.
- 11-25 gfx/la lane C set check: RB_GetCodeImage `lightIndex` alone, full build: .text 0x10a0b0, so 799828 (as lane C). RB_SetSamplerFromArgument is already 0x49 in the 80 slot in the base and stays 80 in that build (tuprobe too), so it cannot cancel. Bound-fn drift map in that build: 0 to 10036040, +32 from RB_FitDirectionalLight (stray RB_LightErrorIntensity 32 B at rb_light), +48 from RB_OpenLogFile, +32 from RB_GetSModelCacheVertexSize, +32 through rb_shade (GetCodeImage now retail size), +16 after RB_SetPixelShaderArguments (352 vs 368). The base was exact only because GetCodeImage's extra 32 B cancelled the rb_light stray copy. The set needs the RB_LightErrorIntensity copy gone (see 4555/4856) or another -32 between 10036040 and 100388f0. Reverted.
- 11-25 gfx/la r_outdoor +16: R_CreateOutdoorImage is byte-equal in layout (both 0x88 in a 144 slot). The step is a retail-only 16 B stub at 10020b00 (`xor ecx,ecx; mov [eax..eax+0xc], ecx; ret`, zeroes four dwords at eax, no callers) between R_CreateOutdoorImage and R_IsZFeatherActive (ours has R_HasFloatZTarget 16 B there instead; retail's copy is elsewhere). Stub owner not identified (no header inline found); DEFER.
- 11-25 gfx/la r_xsurface +16: XSurfaceGetTris and the two following accessors are byte-identical with retail at a constant +0x20 offset; the step sits later in 1002cee0..1002d1c0, not in GetTris. Not probed.
2026-11-25 gfx/lc (tuprobe BASE mode, gfx-one c4f5cd2e objs) Material_LoadPassOptionsDx7 (retail 97 B: zero in ecx shared by the inlined option stores and error/finished, index loop `[eax+table+4]`, eax 0..0x28). (1) error/finished = 0 before the Init call: zero now shared in cl, but the loop is still a pointer IV and the fn shrinks (map slot 96 -> 80). (2) plus Init writing `*((byte *)pass + s_passOptionsDx7[index].valueOffset) = 0` directly: same. (3) `unsigned index < 5`: loop unrolled into 5 constant stores. (4) `const PassOptionDx7 *option` local: same pointer IV. (5) table non-const: same pointer IV. Open: retail's inlined copy keeps `enabled` as a register temp (not folded to imm 0); the standalone Init stores imm 0 in both builds.
2026-11-25 gfx/lc R_LoadLightmaps images[1..3] as `for (k = 1; k < 4; ++k) images[k] = images[k - 1] + (high0 << 20) * wide0`: identical to base (459 lines, one imul, CSE kept). Retail has wide0 in ebx and three imul eax/edx/ecx,ebx; ours reads wideCount from the stack copy ([esp+0xb4]) and imuls once. Lead: get wide0 into a register first (retail param in ebp), the CSE then probably follows.
- 11-25 gfx/la R_LoadLightmaps via tuprobe BASE: (a) wide0 read before the widths/heights init: identical; (b) images[k+1] = images[k] + widths[k]*wide0*heights[k]*high0*bytesPerPixel[k]: products still CSE'd (one shl, lea/add chain), param still ebx, 0x200 still in ebp. Retail stack order (from the stores): bpp[4] at the lowest slot, then two 4-int arrays with [3]=0x400; retail store order B0,A0,B1,A1,B2,A2 (0x200 in eax), bpp 4,4,4 (ecx), bpp[3]=1, B3, A3. Reverted.
- 11-25 gfx/la rb_light stray RB_LightErrorIntensity copy: PINNED cause = the helper function itself (every used static/inline helper keeps an uncalled copy, KNOWLEDGE 244). Linkage variants via tuprobe BASE (static, extern, inline, static __inline, __forceinline): copy kept in all. Fix: drop the function and write at both sites `const float *color = error[i]; float intensity = color[2] * 0.114f + color[0] * 0.299f + color[1] * 0.587f;` -> RB_FitDirectionalLight byte-identical to retail 100368a0 (0xb12) and no copy. (Three separate statements give fst/no-reload, 2800 B.)
- 11-25 gfx/la set = that + RB_GetCodeImage lightIndex: .text 0x10a090 exact, .reloc 0x135d8 (-4), so 1588146 (rb_shade tail -16 from RB_SetPixelShaderArguments 352/368 until rb_sky). + pixelargs_set.patch: rb_shade at 0, .reloc 0x135dc, but .text 0x10a0a0, so 820953: the rb_sky RB_TessSunBillboard +16 (0x254 vs 0x244, frame 0x50 vs 0x64) is the last piece. Parked as ~/gfx_tools/measure/light_codeimage_set.patch (includes rb_light hash refresh, C-only file).
2026-11-25 gfx/lb root ranker (~/gfx_tools/scripts/roots.py, follows bind.json 'call' reasons transitively): RB_SetupPassDx7 68, __fpclear 20 (CRT), RB_UpdateViewportConstants 11, Material_Register 9, R_SetPicmip 8, Image_LoadWavelet 7, RB_DrawLines3D 6.
2026-11-25 gfx/lb R_SetPicmip (store from eax): (1) whole function on imageGlobals fields, no locals: capping store becomes `mov eax,edi; mov [picmip],eax` (retail) but the branch tables store per branch, 0x226, so 782028; (2) locals in the branches, globals in the capping block and setDvars (no picmip reload): capping block retail, manual branch loads picmip into edx (retail eax), 0x1fd, so 1613311; (3) (2) with the manual branch kept `picmip = imageGlobals.picmip = ...` and the reload kept: back to the edi store; (4) (2) + local picmip through setDvars with an unconditional `picmip = imageGlobals.picmip` after the capping block: edi store. Lead: the eax store needs the value flowing to setDvars to be the global; only the manual branch register is left.
2026-11-25 gfx/lb Material_Register (BASE tuprobe): `if (found) return R_GetMaterialHashTable()[hashIndex];` first gives retail block order (je to the load path, found return falls through); the only diff left is `push esi` in the prologue (retail pushes it at the load block, 53 vs 52 insns). Same with the load path as a __forceinline helper. Material_LoadBinary (unbound, 1001c740) in the full build: name already in ebx, Com_sprintf regs as retail; left: frame 0x48 vs 0x44 and the FS_FCloseFile arg pop not merged (add esp,4 + add esp,8 vs one add esp,0xc).
2026-11-25 gfx/ld RB_DrawLines3D round 2 (tuprobe BASE): KisakCOD shape (v[2], xyz[2][4], delta, offset[2][2], float *transform) gives retail frame 0x8c and halves the diff; source term/operand order of the x87 sums has no effect (compiler picks its own order). Store pair: `old = stateBits[1]; volatile *bits; *bits = old & ~0xe; *bits = (old & ~0xe) | 2` gives retail's two-register pair (0x537, retail 0x534, same 0x540 slot). With FloatAsInt drop: so 1613320 -> 1623122, .text 0x10a090, .reloc 0x135dc, loss empty. Kept. Left in-body: lea/load vs load/add order, x87 order, loop-align nop.
2026-11-25 gfx/ld .rdata float pool 1019bce0..1019cb88: the only set difference is ours' -DEG2RAD (bc8efa35, 4 refs in AxisToAngles/AxisToSignedAngles, front-end folds -x * c); retail keeps fchs and uses +DEG2RAD. The rest of the pool is the same set in another order. AxisToAngles probes: double literal 0.017453292 (CoD2rev text): fchs back, but fmul qword (new 8 B constant), so 1625758 -> 1627180, .text exact. Not kept (retail uses the dword constant). (float)0.017453292: folded again, = base. Reverted.
- 11-25 gfx/la rb_light stray RB_LightErrorIntensity copy: PINNED cause = the helper function itself (every used static/inline helper keeps an uncalled copy, KNOWLEDGE 244). Linkage variants via tuprobe BASE (static, extern, inline, static __inline, __forceinline): copy kept in all. Fix: drop the function and write at both sites `const float *color = error[i]; float intensity = color[2] * 0.114f + color[0] * 0.299f + color[1] * 0.587f;` -> RB_FitDirectionalLight byte-identical to retail 100368a0 (0xb12) and no copy. (Three separate statements give fst/no-reload, 2800 B.)
- 11-25 gfx/la set = that + RB_GetCodeImage lightIndex: .text 0x10a090 exact, .reloc 0x135d8 (-4), so 1588146 (rb_shade tail -16 from RB_SetPixelShaderArguments 352/368 until rb_sky). + pixelargs_set.patch: rb_shade at 0, .reloc 0x135dc, but .text 0x10a0a0, so 820953: the rb_sky RB_TessSunBillboard +16 (0x254 vs 0x244, frame 0x50 vs 0x64) is the last piece. Parked as ~/gfx_tools/measure/light_codeimage_set.patch (includes rb_light hash refresh, C-only file).
2026-11-25 gfx/lc Com_MatchToken inline profile probes (tuprobe BASE, noinline removed, call counts M per caller): ParseRuleSetValue ";" rewritten as early return in the do-loop, or as for(;;)+break with the match after the loop: still M1 (one inlined). ParseRuleSetValue moved before ParseRuleSetCondition: same. Com_MatchToken body with inverted strcmp test: same. TechniqueDx9 pass loop as label+goto: still inlined. TechniqueDx9 token via Com_ParseExt: same. Reverted all.
2026-11-25 gfx/lc LoadPassOptionsDx7 with uint index plus int return: tail becomes xor edx/sete dl/mov eax,edx (retail tests cl from memory then sete al); loop still rotated. Not kept.
2026-11-25 gfx/lb round 2 (all BASE tuprobe vs a gfx/one c4f5cd2e base build):
- Material_LoadBinary 0x48 vs 0x44 frame + unmerged pops (add esp after each call, xor eax before pops): the 4 B slot at frame+0 is never touched. Both disappear (0x44, retail head) only when the Material_FixupBinary call is removed; removing Image_Register, LoadCachedTechniqueSet, RegisterWaterImage, ValidateTechniqueSet from FixupBinary (one at a time or all four) changes nothing. FixupBinary itself is 0x4c vs retail 0x48 (same shape). Stack-alignment-for-double callee theory checked: the qword-stack functions reachable from FixupBinary are the same set (retail reaches more CRT), so it is not that. `if (!Fixup) return 0; return material;` and `file` declared before Com_sprintf: identical.
- RB_UpdateViewportConstants (untried here before): retail frame 0x34 vs ours 0x28; retail slots: inv0 0, inv1 4, rt1 8, half0/center0 0xc, center1 0x10, norm1/offset1 temp 0x18, half1 0x20, viewport 0x24..0x30; 0x14 and 0x1c never touched. #pragma optimize("p") over the function: 0x38, rt0 stored too, worse. Viewport declared first: identical. Lead: two dead 4 B slots look like inlined 2-float helpers (Vec2 scale/add) leaving array temps.
- R_SetPicmip globals form (capping block + setDvars on imageGlobals): not one register; eax/ecx swap through every branch table (and manual branch eax/edx). Dropped.
2026-11-25 gfx/lc gc3 (gfx/one c8acb16c + `unsigned int index` in Material_InitPassOptionsDx7): both the standalone Init (1001ab60) and the copy inlined in LoadPassOptionsDx7 (1001acc0) drop to 1 reloc each, so page 0x1a000 is 102 = retail and the code is the retail index loop. But total relocs go 38356 -> 38354 (retail 38356), .reloc 4 B smaller, so 1623122 -> 1587289, .text 0x10a090. The base total matched retail only by cancelling errors in other pages (rp.py: 0x12000 +6, 0x13000 -5, 0x21000 +5, ...). Reverted. Re-apply together with a fix that adds 2 relocs in a page where ours is short of retail.
2026-11-25 gfx/ld .rdata float pool 1019bce0..1019cb88: the only set difference is ours' -DEG2RAD (bc8efa35, 4 refs in AxisToAngles/AxisToSignedAngles, front-end folds -x * c); retail keeps fchs and uses +DEG2RAD. The rest of the pool is the same set in another order. AxisToAngles probes: double literal 0.017453292 (CoD2rev text): fchs back, but fmul qword (new 8 B constant), so 1625758 -> 1627180, .text exact. Not kept (retail uses the dword constant). (float)0.017453292: folded again, = base. Reverted.
2026-11-25 gfx/lb round 3 (BASE tuprobe on gfx/one c8acb16c, base so 1623122):
- Material_FixupBinary +4: ours uses index [esp+0x10] and water_t (68 B) at 0x14..0x58 exactly like retail; the extra 4 B at the frame top (0x58..0x5c) is never read or written. Both use the material param home ([esp+0x5c] retail / [esp+0x60] ours) for the spilled semantic and the technique-set slot. Removing one callee at a time: Image_Register 0x4c, ValidateTechniqueSet 0x4c, LoadCachedTechniqueSet 0x54, RegisterWaterImage 0xc (semantic then gets its own slot). Dropping `bool loaded` for direct returns: 0x54, entry convention changes (worse; retail keeps loaded: setne al). Open: what reserves the dead slot.
- Image_LoadWavelet now (BASE): 176 vs 175 insns but register allocation differs through the whole body (ours width/height in edx/edi, retail eax/ecx; mip counter edi vs ecx), not only the 2 B loop pad.
- RB_UpdateViewportConstants helpers: no probe that fits retail's slot map found in the time box (half0 and center0 share 0xc, so they are likely one variable written in place).
- 11-25 gfx/la RB_TessSunBillboard: extending rb_sky's `#pragma optimize("p", on)` region over it (it already covered the Dx7 twin) gives 0x244 = retail size (frame 0x5c vs 0x64, offsets now stored). With light_codeimage_set (rb_light inline, GetCodeImage lightIndex, pixelargs): .text 0x10a090 exact, every bound fn 0x10038280.. at retail offset, but .reloc 0x135d8 (38355 entries vs retail 38356) -> so 1603571 vs base 1623122 (.text bytes +17k, the shifted .reloc table -27k). The missing entry: RB_SetupPassDx7 has 53 relocs vs retail 55 (body 0x47d vs 0x4b7 in the same 1152 slot; retail spills/reloads stateBits and has an extra global block near the image-override path). Parked as ~/gfx_tools/measure/light_codeimage_sky_set.patch (applies on gfx/one f44c83ab).
- 11-25 gfx/la LANDED 36ee9221 (on gfx/one f44c83ab): rb_light inline intensity + GetCodeImage lightIndex + pixelargs rows + rb_sky pragma "p" over RB_TessSunBillboard + RB_SetupPassDx7 sampler switch `default: goto setSampler;` (label before RB_SetSampler): the default target now differs from case 0/1's break so the table is unbiased 0..5 like retail (+2 relocs, the missing entry). so 1623122 -> 1638555, .text 0x10a090, .reloc 0x135dc, loss empty.
2026-11-25 gfx/ld 101952f0 string swap (tuprobe BASE, string order read from the probe dll): retail literal order needs source order row index -> expected -> end row (opencod2 shape: range test first). Early-return range test (>=, !(<), (int) casts, with/without else): string order = retail, but the warning block stays inline after jb (0x119, retail 0x11d keeps it at the end behind jae). No source form found that puts the text first and the block last. Reverted.
2026-11-25 gfx/lc gc5 (base gb1 8ea8561f so 1625758): uint index in Material_InitPassOptionsDx7 (page 0x1a000 -2 relocs) + RB_RenderDrawSurfList with the rb_tessTable dispatch at the unchanged-sort `continue` and at the end of the changed path, as retail (page 0x2f000 +1, pads to +4 B). .reloc stays 0x135dc, .text 0x10a090, loss empty, so 1625192 (-566). Located (per 4 KB file chunk vs gb1): +441 in .text page 0x2f000 (RenderDrawSurfList), -1007 in file 0x1ad000..0x1af000 = the .reloc blocks of pages 0x1a000..0x2f000, which all move 4 B earlier. A size-balanced pair only keeps same-offset if both changes sit in the same .reloc block (same 4 KB page). Rejected; reverted. RenderDrawSurfList dispatch rewrite alone is worth +441 in its slot: pair it with a -1 reloc change in page 0x2f000..0x30000, or land it once .reloc before it matches.
- 11-25 gfx/la rb_logfile +16 (0x37790..0x38280): two causes. (1) RB_SaveLightVisHistory tail: retail `xor ecx,ecx` + two register stores to s_vc_log/s_vc_logCount, ours two immediate stores (+6 B, crosses the slot: ours 0x70+CloseLogFile 0x20 vs retail 0x80 incl. CloseLogFile). tuprobe BASE: store order swapped, `s_vc_logCount = (int)s_vc_log`, `#pragma optimize("s"/"p")` around it: all still immediates. (2) retail-only 16 B stub at 10038260 `mov eax,[eax+8]; ret` between the rb_shade head inline copies Vec4Lerp and RB_GetSModelCacheVb (a used rb_shade helper taking a pointer in eax, returning field +8); owner not found.
- 11-25 gfx/la stub owners via Mac SP demo STABS (N_FUN per SO for rb_shade, r_outdoor, r_rendercmds, r_material_load_obj): no header-inline FUN entries (Mac inlines them fully; only std:: templates appear). 10018320/10018330/10020b00/10038260 stay unnamed; DEFER.
- 11-25 gfx/la r_xsurface +16: the step is XSurfaceGetVerts (retail 1002cee0, 736 slot; ours 720). Residue = known surf/verts eax/ecx swap and x87 operand order at the first dot (TRIED 5032-5044). Not probed again.
- 11-25 gfx/la RDSL partner (fresh relocfndiff on the rb-set build; docs/reloc_pages.txt was pre-rb-set): page 0x1002f000 is -1 (RDSL rewrite makes it exact) but the whole file is already +1 (38357 vs 38356, same .reloc size by padding), from r_water page 0x1002c000 (+1: FresnelTerm 9/7, RB_UploadWaterTexture 10/9, known FFT-convention oversize) and page 0x10040000 (+1: RB_SetParticleCloudConstants 13 vs 12 at the same address/size). RDSL alone: .text exact, .reloc 0x135e0, so 1609892 (source_coverage excluded-asm assert also trips). Needs one of those two +1s removed first.
- 11-25 gfx/la RB_SetParticleCloudConstants extra reloc = `fld [0.0f]`: at the join ours keeps axis[0] and axis[1] on x87 (zero branch loads the 0.0f constant), retail keeps only axis[0] and stores ints 0 to axis[1]/axis[2]. tuprobe BASE: inverted condition (else-branch first), `axis[1] = axis[2] = 0.0f`, store order 1,2,3,0, integer `0` literals, noinline on RB_ProjectParticleCloudAxis (already out of line): all unchanged. Next: the inlined RB_SetCodeConstantVec4 copy order (retail reads axis[2], axis[3], axis[1] by mov after fstp axis[0]).
- 2026-11-25 (gfx/one m4/m5): lane D's AxisToAngles negation form (04a80d7f, +537 on its own base) on top of lane A's rb_light set = so 1,640,236 vs 1,640,863 (-627), .text/.reloc exact. Per-chunk: +544 at 0x5c000 (the two functions), -1,333 in .rdata 0x19b000..0x19dfff (float pool shifts 4 B once -DEG2RAD is gone). Reverted; lands only with a .rdata partner that restores the pool size.
- 11-25 gfx/la RB_SetParticleCloudConstants round 2 (tuprobe BASE, rb_tess + rb_backend recompiled): zero branch as Vector4Set(axis, r0, 0, 0, r1), stores 0,3,1,2 and 3,0,1,2; RB_SetCodeConstantVec4 body as Vector4Copy and as direct codeConsts[constant-128][i] stores: all keep the `fld [0.0f]` (both axis[0] and axis[1] carried on x87 into the join). Not solved; RDSL stays parked.
- 11-25 gfx/la FFT entry (retail 1005ee60 vs ours): retail data [ebp+8] -> ebx, stride [ebp+0xc] -> edx, bitSwap [ebp+0x10], bit-reversal walker in esi (starts = data); ours data arrives in esi, stride [ebp+8] -> ebx, walker in edx, extra 4 B frame. Retail's walker owns esi, so data can't be an esi param there; ours puts the walker in edx. No probe this round (see 4982-4992 for tried spellings).
- 11-25 gfx/la FFT bit-reversal loop with an explicit walker `complex_s *a = data; ...; a += stride` (j only for b), tuprobe BASE fft+r_water+rb_backend: identical (data still in esi, walker edx, frame 0x24 vs retail 0x20; retail count at [ebp-8], shift [ebp-4]). Reverted. Frame has one extra 4 B slot vs retail: find which local, likely the cause of the esi choice.
- 2026-11-25 (gfx/one m6/m7): AxisToAngles negation form re-landed. Dev link so 1,640,990 -> 1,640,363 only because our PDB path is 3 chars shorter than retail's (RSDS record at 1019c890 shifts .rdata after it); release.sh link (retail PDB path) 1,638,567 -> 1,642,879 (+4,312), .text/.reloc exact. Judge .rdata-size changes on the release link.
2026-11-25 gfx/lb RB_SetupPassDx7 (on gfx/one 44c776b0, BASE tuprobe): KEPT so 1640863 -> 1641433, .text 0x10a090, .reloc 0x135dc, loss empty, bound 2962 -> 2964. Steps: sampler loop indexed (`sampler = &pass->samplers[i]` inside the loop) gives retail's walk of &samplers[i].u; RB_GetCodeImage(code, samplerState, image) puts samplerState in edi and image in esi like retail (callee unchanged); override as a 2-pass loop of `&=` / `|=` gives retail's early stateBits[0] load into edi and stateBits[1] kept in memory (the unrolled single-statement and 4-statement forms do not); RB_SetGenTexCoords as `dxState.genTexCoords[i] != genTexCoords` gives retail cmp cl, al. Left (2 lines): at the GetCodeImage call retail emits `lea edi` (samplerState) before `lea esi` (image) in all three callers; ours emits esi first under every parameter order tried (6 permutations, a pointer temp, swapped local declarations).
2026-11-25 gfx/lb RB_GetCodeImage lea order round (BASE tuprobe on d1302826, base so 1640933): ours emits the register args in register-number order (mov ebx, lea esi, lea edi) under all 6 parameter orders (re-checked (ss,code,image) and (image,code,ss)); the colouring is positional (first pointer param -> edi, second -> esi) and the callee body does not move it: default-case store order, case 0 store order, the case 8 RB_ApplyImageOverride tail removed entirely, RB_ApplyImageOverride param swap (both GetCodeImage orders), RB_ApplyMaterialImageOverride param swap, unsigned code, unsigned char *samplerState, `* const` params, non-static + noinline, pointer temp for &image in SetSamplerFromArgument: all identical (esi first). Retail's edi-first is not reachable from parameter order or callee shape; the GetMaterialImage call sites already equal retail (eax then edx). Not landed.

2026-11-25 gfx/ld float pool 1019bcb4 (InfinitePerspectiveMatrix+RotationToYaw group early in ours): moved the InfinitePerspectiveMatrix prototype in r_scene.cpp from the top to just before R_SetViewParmsProjection (p1), then also in rb_backend.cpp to just before RB_Benchmark3D (p2). Pool bytes identical to base both times (so 1640933, .text exact). Declaration order of this callee does not drive the pool order. Reverted.
2026-11-25 gfx/ld "MatchToken: %s != %s\n" .rdata step (ours 1019581c in r_material_load_obj, retail 1019b8f4 in q_parse): replaced the 5 hand-expanded MatchToken sites in r_material_load_obj (state rule separator, ParseVector ",", LoadPassSamplersDx7 texture/[/=) with Com_MatchToken(text, x, 1). (a) plus dropping __declspec(noinline) from Com_MatchToken: the 1019581c step is gone (rwalk: only a -24 island 1018fae8..1018fd48 left before the pool), but LTCG inlines everywhere: .text 0x10a410, lost 0x10018710, so 728495. (b) keeping noinline: .text 0x109ec0 (retail inlines these sites), so 313321. Reverted both. Needs a way to get retail's per-site inlining of Com_MatchToken with no literal in r_material_load_obj source.
2026-11-25 gfx/lb round 2 (BASE tuprobe, capstone diff vs retail):
- RB_SetSamplerFromArgument (10039980, uncalled in retail too; its inlined twin is SetupPassDx7's sampler loop): retail takes argument in ecx, frame 0xc with 3 pushes at entry (ebx/esi/edi); ours eax, frame 8, esi pushed only around the GetCodeImage branch. Identical bytes for: image/samplerState declaration swap, `unsigned int code = argument->u.codeSampler` local, `int type` local, inverted test (GetMaterialImage first: only block order flips).
- RB_UpdateViewportConstants (1003e690): retail keeps center[2]@0xc, offset/normalized@0x14, half[2]@0x1c in memory (half0 fst into center[0]'s slot, then center0 written in place); ours scalarizes them (frame 0x28). No frame change from: center = half then `+=` offset, Vec2Scale + Vector2Add, normalized array reused for the offset, Vector2Add(center, offset, center) after a copy, all scalars (worse, 85 diff lines), inv0 = 1/(float)width without an rt0 variable (with and without pragma "p"; "p" gives 0x38, 151 lines).
- Material_Register (10017100): found-first form leaves only `push esi` at entry (retail pushes at the load block). Identical: material declared at top, inverted `if (material)`, DuplicateDefault body written inline, load path in a nested block with if/else; found/else with one return: worse (+3 lines).
- 11-25 gfx/la R_GenerateSceneCommands (tuprobe BASE, base so 1640933, retail 0x182, ours 0x179): retail = `cmp ==2; jne; xor edi; jmp` arm inline, sc_enable-false arm out of line at the end (`mov [esp+0xc],0; jmp reload`), dynamicShadowType spilled at [esp+0xc] around the inlined R_GenerateShadowCookies. Probes, all with R_SceneDynamicShadowsEnabled() written inline: (v1) if ==2 0 / else if sc {1} / else 0: 1 now stored to [esp+0xc] like retail, but ebx is a zero register from the top (cmp ecx,ebx in the dpvs test, retail test ecx,ecx), so both zero arms merge into one store. (v3) nested else with a 0 then if sc: same. (v4) else if (!sc) 0 else {1}: store inline behind jne. (v5) if != 2 { if sc 1 else 0 } else 0: 0x16f. Point-light test written inline (`renderer != 2 && r_dlightLimit`) gives retail's exact second block (no setne), but alone shrinks to 0x174. Reverted all. Open: the early ebx zero register (retail keeps cullView in edi for R_AddWorldSurfacesDpvs, `mov edi,esi`).
- 11-25 gfx/la whole-file reloc +1 sources on base 1640933: per-page cumulative is 0 up to 0x2c000; only r_water 0x2c000 (+1, RB_UploadWaterTexture reloads `mov edi, H` because R_WaterFFT takes water in edi; FFT convention, skip-listed) and 0x40000 (ParticleCloud, skip-listed) remain, 0x2f000 -1 is RDSL. FresnelTerm has 7 = retail (relocfndiff misplaced it by drift). No other single-reloc candidate exists for RDSL.
- 11-25 gfx/la balanced set s1 (base 1640933): Material_LoadPassStageDx7 Bool (StagesDx7 0x143 = retail, -16) + parked b5 ProjectPortal tail (+16): .text exact, pages 0xa000/0xb000 become retail, but 0x10000..0x17000 shift and flip parity, .reloc 0x135d8, so 1603687. Reverted.
- 11-25 gfx/la Material_LoadPassOptionsDx7 EXACT (tuprobe BASE, empty fdiff, 0x61): uint index in InitPassOptionsDx7, `finished = 0; error = 0;` then `do { if (error) break; Parse(text, pass, &finished, &error); } while (!finished); return !error;` with int return type (mangle YAH). Full builds: s2 = + StageDx7 Bool: .reloc 0x135d8 (page 0x1a000 104 -> 102 = retail, but total 38355 vs 38356), so 1603692. s3 = same with int index (page stays 104, LoadPassOptions same size, body differs in the Init loop): .reloc 0x135dc, .text exact, so 1639577 (-1356: file chunks 0x1a000 -712, 0x1b000 -640). Reverted. Lands once one more reloc appears on an even page before 0x1b000 (with uint), or with a partner that keeps 1001ab70..1001b300 on offset.
2026-11-25 gfx/ld round 2, MatchToken literal (Com_MatchToken noinline off, the 5 hand-expanded sites written as calls; tuprobe BASE r_material_load_obj + q_parse; count with workspace/work/tools/mtprofile.py):
- ParseVector ")" moved out of the loop (break, then return Com_MatchToken(")")): profile unchanged (ParseVector group already = retail, 2 calls).
- `#pragma inline_depth(0)` around Material_LoadPassVertexDecl: no effect, still 0 calls (retail 5). LTCG ignores the pragma here.
Reverted all.
2026-11-25 gfx/lb round 3 (BASE tuprobe):
- Material_Register late `push esi`: client-recon skill has no late-push pattern (only "pushes are scheduled nodes"). Our build does sink pushes in Image_Register, Material_LoadCachedStateMap, R_RegisterFont (the late reg is used only in a sub-branch / after an early return). Material_Register keeps esi at entry even with the same early-return shape. Diagnostic: dropping Material_AddToTable removes esi entirely (frame 8 -> 0xc), so esi = material live across AddToTable. Identical: load fail path `return 0` (with AddToTable). Not landed; likely the hashed-node tie class (msvc71-c2.md 3).
- RB_UpdateViewportConstants: retail has no calls, so an escaping (non-inlined) Vec2 helper cannot match; inlined Vec2Scale/Vector2Add/VectorMA2 forms do not keep the arrays in memory (frame stays 0x28, round 2). No full build run (no probe moved).
- roots.py re-rank unchanged: SetupPassDx7 68, __fpclear 20, UVC 11, Material_Register 9, R_SetPicmip 8 (lane notes 5133/5144), Image_LoadWavelet 7.
- Image_LoadWavelet (1000f380): body differs by regalloc in the mip-count block (retail width eax, height ecx, flags dl, levels edi, dimension edx; ours edx/edi/al/ecx/eax) and the value/bit zero stores after `test` in retail. Image_CountMipmapsForFile(fileHeader) - 1: 120 vs 125 lines, different regs. unsigned levels / while loop (dimension shift first): 125. width/height before value/bit: 129. Counting straight into decode.mipLevel: zero stores move after the test like retail, but 129 lines (zero in ebp). Not landed.
2026-11-25 gfx/ld round 3, LoadPassVertexDecl helper profile (retail calls Com_Parse for the source token, inlines Com_UngetToken and its "UngetToken called twice" ErrorDrop; ours inlines both Com_Parse and calls Com_UngetToken). Probes, all with Com_MatchToken noinline (workspace/work/tools/vdprofile.sh): (1) loop exits with break, Com_UngetToken + alloc after the loop; (2) source token read in its own statement after the || chain; (3) both. Each time: Parse 0, ParseExt 3, UngetToken 1, MatchToken 5, size 592, same as base. With noinline off plus (1): VertexDecl 0 MatchToken calls (retail 5), unchanged. Reverted.
- 11-25 gfx/la round 2 FFT (tuprobe BASE fft+r_water, base 1640933): Mac-local forms `complex_s w = trigTable[m << bitshave]` (w.real/w.imag in the butterfly) plus `bitshave = 8 - log2_count` reused as the bit-reversal shift (no `shift` local): frame 0x20 = retail and the slots now equal retail (count [ebp-8], shift/bitshave [ebp-4], w and swap temp share [ebp-0x20]). Size still 0x215 (retail 0x214); data still arrives in esi (walker edx, i ebx; retail data on the stack -> ebx, walker esi, i edi). Full build f1: .text/.reloc exact, so 1640836 (-97). Not kept. Also no change: radix-4 pass as a __forceinline helper walking its own data param (same bytes); `pb = pa + stride` after the pa step (0x223). Retail radix-4 has two separate walkers (pa edi, pb esi, both `lea r,[r+eax*4]` with eax = stride*8); ours folds pb into pa + (pb-pa) and precomputes stride*32. That fold frees esi for data: the lead is a pb form our compiler cannot fold.
- 11-25 gfx/la round 2 RB_SetParticleCloudConstants (tuprobe BASE rb_tess+rb_backend): (1) zero branch with `*(int *)&axis[1] = 0` (probe only): axis[3] goes to x87 instead, still two values carried; (2) call as OriginsMatch(endpos, origin): only arg registers swap; (3) inverted test with the project branch first and `goto publish`: identical to base (codegen puts the zero branch last in both spellings); (4) RB_ProjectParticleCloudAxis as split stores in retail order (axis0, axis1, axis3, axis2) and a split zero branch: callee 0x9f (current Vector4Set form is 0xab, retail 0xa1), caller unchanged. Retail copies one radius through x87 and the other by mov in both zero branches, mirrored (callee: radius0 mov, radius1 x87; caller: radius1 mov, radius0 x87). Not solved.
- 11-25 gfx/la round 3 FFT pb forms (tuprobe BASE fft+r_water, Mac-locals base: w struct + bitshave as shift = frame/slots retail, 0x215). Every one keeps data in esi: pb declared before pa with pb stepped first (0x221); pb derived inside the loop `pb = pa + stride` (0x215, same as base); pb in the loop with `pd = pc + stride` (0x223, stride now loaded into ebx at the top but data still esi); no pb at all, pa[stride]/pa[2*stride]/pa[3*stride] (0x223); four independent walkers pa/pb/pc/pd (0x223); `for (i = 0; i < count; i += 4)` with pa = &data[i*stride] (0x274); `stride * 2`/`stride * 4` spelling (0x215, same); bit-reversal swap through data[i*stride]/data[j*stride] (0x215, same). Ours radix-4 keeps pb as pa + a spilled (pb - pa) and precomputes stride*16 and stride*32; retail keeps one stride*8 register and scaled leas. Bit-reversal register sets are the same size in both (ours i ebx, walker edx, data esi, stride edi; retail i edi, walker esi, data ebx, stride edx): a colouring tie, and source shape has not moved it. Not solved.
- 11-25 gfx/la round 4 FFT convention bisect: tuprobe WITHOUT BASE on just fft + r_water (Mac-locals FFT form) already gives data in esi, the same as the full build, so no other TU decides it; the bisect is moot and fft.obj order cannot matter. FFT alone is dropped (uncalled). So the choice comes from FFT + R_WaterFFT together. Retail R_WaterFFT holds water in esi across both FFT calls (esi is not free at the call, data goes on the stack); ours gets water in edi because FFT took esi. Probes (BASE): R_WaterFFT column loop as FFT(H + column, ...) without the walker: R_WaterFFT 0xb3 (retail 0xa5), water still edi. Radix-4 pass as a __forceinline helper that walks its own data param (pa = data, no pa local): FFT unchanged (0x215, data esi). Mac STABS FFT has no float temporaries at all (only i, an unnamed unsigned long, count, bitshave, m, mmax, iStep and one empty block; L43 has no local), so the radix-4 and butterfly temps in our source are not the original shape. Next: rewrite the radix-4 pass and butterfly without named temps (straight expressions on data[] as Mac implies), which changes FFT's register needs.
- 11-25 gfx/la round 5 FFT no-temps shape: radix-4 body moved into a __forceinline helper taking (pa, pb, pc, pd) (FFT scope keeps only Mac locals) with saved loads in retail order (imagA, realC, imagC, realA): 0x213 (retail 0x214), the first loads now match retail's order, but data still in esi and pb still folded (ecx = pb - pa spilled to [ebp-0x18], stride*16 in edx, stride*32 spilled). Inlined helpers produce the same code as block locals, so the Mac "no temps" clue does not change register needs. Retail radix-4 reloads stride from [ebp+0xc] and uses one stride*8 register with *2/*4 scaled leas; ours keeps stride in edi across the whole function. Lead: stride, not data, is the register ours holds that retail does not; find what makes retail keep stride in edx only in the bit-reversal loop.
- 11-25 gfx/la round 6 FFT stride life (tuprobe BASE fft+r_water, Mac-locals base): bit-reversal as a __forceinline helper with its own stride/shift params (data[i*stride] swap); butterfly through `complex_s *a = &data[k]`; plus `b = &data[k] + mmax * stride`: all 0x215, stride still in edi for the whole function, data still in esi. Inlined helper params are copy-propagated back into the caller's values, so a "local copy" cannot split stride's live range. Retail splits it (edx in bit-reversal, stack reloads later); no source form found that makes ours split it.
2026-11-25 gfx/lf Rich: retail kernel32/user32/gdi32/advapi32/uuid come from the VS2003 PlatformSDK libs (Implib 93/2179 x6 + 93/2067 x2 = user32, uuid 95/2179), not Vc7/lib (4035). Release link with /LIBPATH to PlatformSDK/Lib first and uuid.lib last in the lib list: Rich entries and order equal retail except /GL 121 vs 110; release so 1,643,449 -> 1,643,541. Kept (release.mk; CI image needs PlatformSDK/Lib at /psdk). uuid before kernel32 puts 95/2179 out of retail order.
2026-11-25 gfx/ld round 5: VertexDecl with Com_UngetToken inside the mismatch arm followed by break (alloc after the loop), Com_MatchToken inlinable: site counts unchanged (Unget 11111112, cost 173 vs 79). Reverted.
2026-11-25 gfx/ld round 6: VertexDecl as `while (!strcmp(Com_Parse(text), "vertex")) { ... }` with Unget + alloc after the loop (Com_MatchToken inlinable): site counts and decisions identical to for(;;) (Unget count 11111112, cost 173). Reverted.
- 11-25 gfx/la round 7 same-size (stopped early by coordinator): RB_BuildSprite cosine/sine declared in the rotation block (lea slot swap, worse) and `const float *axis = viewParms->axis[1]` (inert); RB_SetupPassDx7 image/samplerState declared inside the sampler loop, either order: lea esi/edi order unchanged. Note: most rb_backend/rb_tess "*J" entries fail bindcheck only on a callee chain whose roots are RB_SetupPassDx7 (lea order), RB_UpdateViewportConstants (frame), RB_SetVertexData (scratch regs), RB_QuerySunVisibility, RB_SunSpriteScreenFraction, RB_DrawTextWithCursor, RB_DrawLines2D/3D.
- 11-25 gfx/la size pool, region 0x10001000-0x1000e000: R_ProjectPortal +16 parked (sz/10006da0). R_DrawConsoleText (0x1dd, retail 0x1e3): `x + xOfs` order and `if (!foundIcon) continue;`: both 0x1dd. R_RegisterBuiltinImages (0x10e vs 0x114, retail re-zeroes eax per Image_Register call) is the Image_Register convention. R_LoadLightmaps: no new form (TRIED 4761/5118-5129). r_material -16 at 100138f0 is the stray R_GetMaterialHashTable copy (TRIED 5030).
2026-11-25 gfx/lf export dir: retail export timestamp 0x4345dad1 is 8 s before the file timestamp: the .exp came from a separate `link /lib /DEF` step. release.mk now writes gfx.def (LIBRARY + roots), builds the .exp with TIMEPIN-8 and links it after the objects (before them puts Rich 92 ahead of 100). Export dir now equal except GetRefAPI's RVA (code drift). so 1,643,541 -> 1,643,542. Kept.
2026-11-25 gfx/lf e_lfanew probe: 11 empty /GL TUs (empty_N.cpp, /O2 /GL /MT) in the release link -> Rich block byte-identical, e_lfanew 0x128, so 1,643,542 -> 1,643,902, .text unchanged. The Rich slack scales with the /GL object count (same as client 1.3). NOT committed: placeholder TUs need an owner decision for gfx (client 1.3 got one 11-10).
2026-11-25 gfx/lf .bss drift walk (reloc targets, /tmp bss2.py): steps at retail 101ae2b8 (-8), 101ae4a4 (-16), 101ae580 (128 align), 101ce840/101ce890 (-16 each, r_dvars), 101d0b00 (align), 101d2c08 (+432 = static `re` after rgp), then the end group from 1076a85c (re missing there). Same set as the KNOWLEDGE open list; `re` move only pays bundled with the upstream unknown gaps (.rbo/re_static.patch in gfx/dat).
2026-11-25 gfx/lf: owner-approved 11 /GL placeholder TUs (gfx_d3d/r_xsurface_optimize.cpp after r_xsurface_load_obj, unknown/empty_1..10.cpp at the end): Rich block and e_lfanew equal retail, release so 1,643,542 -> 1,643,902, gate so 1,640,934 -> 1,640,969, .text exact, no loss. Kept.
2026-11-25 gfx/lf .bss set (patch gfx-lf/.rbo/bss_set.patch): `re` as GetRefAPI-local static removes the +432 after rgp; r_bsp_load_obj placeholders char[8] + int + char[12] put s_world at retail 101ae288 and debugGlobals/dpvsScene at retail addresses (rgl itself +4: LTCG orders the TU's globals by NAME, not definition line; the int named unknown_101ae48c lands before s_world, the [8] after). Two r_dvars placeholders (unknown_101ce660/6f4) land at name-decided slots (101ce5e8/7a8), not retail's; dropped. Remaining: r_dvars +16 and r_image +16 before 101ce890, then rgp at 101d0a80 vs 101d0b00 (-128). Release so 1,643,902 -> 1,642,280 (gate 1,640,969 -> 1,639,347), .text exact, no loss. Not kept: lower so until rgp lines up.
- 11-25 late coord: R_WaterFFT call shapes (column ptr H+column, row walker pointer, log2M declared first): all R_WaterFFT 0xb3 / Upload 0xf1 / FFT 0x215 unchanged (tuprobe r_water.cpp universal/fft.cpp). Note: pass r_water.cpp, not gfx_d3d/r_water.cpp, or the TU silently comes from BASE.
- 11-25 gfx/fft FFT convention, tuprobe BASE (gfx-one workspace/build/codex_boundsoutside_1016_02) r_water.cpp universal/fft.cpp, slots FFT 544 / R_WaterFFT 192 / Upload 256 (retail 528/176/240) unchanged in every probe, data still in esi (walker edx): pb/pd as float * walkers (pb += 8*stride); no j local (bitSwap[i] >> shift inline, Mac has no j); pa = &data[0]; butterfly b = data + k + mmax*stride. Dropping #pragma optimize("y", off): FFT 560, log2 moves to eax, no ebp frame (pragma stays).
- 11-25 gfx/fft retail register map PINNED (1005ee60 disasm): data [ebp+8] -> ebx for the whole function (never written), pa reloaded from [ebp+8] into edi at the radix-4 pass, stride edx (reloaded from [ebp+0xc] after each m pass), walker esi. So retail data sits in an unwritten callee-save register yet still arrives on the stack: the "param arrives in R when R holds only it" rule does not decide FFT. Open.
- 11-25 gfx/gsc R_GenerateSceneCommands (tuprobe BASE gfx-one + r_scene + r_dpvs; AddWorldSurfacesDpvs occluders-local form already in gfx/one, top now = retail incl. mov edi,esi): base 0x17b vs retail 0x182. Shadow/light block variants, sizes: both tests inline with if/else 0x16f; helper kept + light inline 0x176; dyn = helper() 0x172; flag then separate cookie if 0x16f; ==2/else-if sc/else 0x171 (also !sc order); dyn = sc_enable 0x16c; helper rewritten `==2 return 0; if (sc) return 1; return 0;` (standalone 100245e0 still equals retail 0x1e) + `dyn = helper(); if (dyn) cookies` + inline light test: 0x178, closest shape: sc-false arm moves cold to the end with a store to [esp+0xc] and dyn is reloaded from [esp+0xc] after the cookies like retail. Left: ebx is a zero register from the top (cmp ecx,ebx in the world test, store ebx in the cold arm) and holds dyn, so retail's ==2 arm `jne; xor edi,edi; jmp` merges away; retail has dyn in edi, drawSurfCount in ebx. Not fixed by: dyn==1 test, ?1:0, bool-style else, decl swap of drawSurfs/count, world test as early return, all locals declared at the top, helper as `!=2 && sc` (0x21 standalone, wrong), `sc ? 1 : 0` helper. Reverted, no patch.
- 2026-11-25 gfx/incl-1125: retail 10018320 (ret) and 10018330 (add eax,ecx; ret) have no reference anywhere in the 1.0 dll (no call, no vtable/data pointer; vtable 101948ec holds only Open/Close). Two uncalled non-static fns after IncludeClass::Close, `void f() {}` and `int f(int a, int b) { return a + b; }` (names unconfirmed, Material_Stub10018320/10018330), give both bytes exactly (tuprobe BASE r_material_load_obj): UsingTechnique 10018310 -> 10018330 (= retail 10018340 minus the -16 head drift), CodeSamplerSource_r 100194c0 -> 100194e0, .text end +32 only. Real owners and arg types still unknown (any int-sized a+b fits).
2026-11-25 gfx/outd-1125 r_outdoor orphans: no call/jmp xrefs and no 4-byte pointer to 10020b00 or 10020b40 anywhere in the retail 1.0 DLL (raw file scan), so no owner from xrefs; names stay unconfirmed. Added `void R_OutdoorClear16(unsigned int *out)` (4 zero stores) after R_CreateOutdoorImage and an empty `R_OutdoorNop()` after R_IsZFeatherActive. tuprobe BASE r_outdoor: Clear16 = retail bytes (xor ecx; 4 stores at eax; ret, LTCG gives the eax arg), Nop = ret; order clear/HasFloatZTarget/IsZFeather/nop = retail; r_outdoor end +0x20. Full build not run.
- 11-25 gfx/scene2 R_GenerateSceneCommands slot (tuprobe BASE gfx-one + r_scene + r_dpvs): helper `if (!=2) return sc ? 1 : 0; return 0;` + `int dyn = helper(); if (dyn) cookies` (point-light helper kept): 0x184, slot 400 = retail, R_ClearScene back at 10025510; standalone 100245e0 still equals retail (0x1e), 13 abs relocs in the fn as retail. Body still differs: retail dyn in edi / count in ebx follows R_BuildShadowCookieList's convention (retail shadows in edi, candidates on the stack; ours shadows ebx, candidates ecx, pointer IV). Sizes of other forms: base 0x17b; same block with helper `==2 return 0; return sc?1:0` 0x17f, `(!=2 && sc)?1:0` 0x17f, `enabled` local 0x174; `dyn == 1` test 0x17f; inline light test 0x17a; `lightCount = enabled ? partitions : 0` 0x177; dyn=0 + if(helper){dyn=1} with ?: helper 0x174. Kept.
2026-11-26 Material_ParseCodeConstantSource_r (tuprobe BASE s21, diff vs retail insns): index search `sources[index]` gives retail's ebp index + `lea [ebp+ebp*4]` entry rebuild (217 insns vs retail 199). Left: our LTCG rotates both the tail-recursion loop (duplicates the "." MatchToken at the bottom = the 8th reloc) and the name-search loop (bottom test + `if (name)` recheck); retail keeps both top-tested with a plain back jmp. Same output for while/&&, for+break, recursion vs goto. for(;;)+goto unknown: token spilled, 254. volatile "." : extra frame slot, 224. #pragma optimize("s"): ebp frame, 155. Reverted.
2026-11-26 pccs: kisak form (sources[index] everywhere, unknown via goto at end) = retail inner loop exactly; only the tail-recursion loop rotation is left (dup "." MatchToken). == 0 / false / Bool cast on the top test: no change.
2026-11-26: ColorIndex 10060230 MATCH with 'if (index < 10) return index; return 7;' (the ternary and the r=7 form schedule movzx late). RB_GetModelSurfaceXSurface 1003ee70 MATCH taking XSurface *const * (retail reads [eax]). Release so 1772598 -> 1772613. HEAD already fails gate on 1001afc0/1000d940 (literal '  %s\n' bind), pre-existing. Material_CacheShaderText lea operand order: 7 spellings, no change.
2026-11-26 R_DumpSceneEntities: sceneEnt assigned before ent = retail ent/sceneEnt registers (diff 105 -> 30 insns); left: retail reuses edi for sceneEnt->u.* loads. so 1772615 -> 1772861.
2026-11-26: Com_SurfaceTypeToName MATCH with '<= 0 || >= 23'; Material_RegisterTextureImage MATCH with a 'name' local before Image_Register. so 1772861 -> 1772922.
2026-11-26 Material_LoadPassDx9: 5 if/&&/|| layouts all leave the fail block at the end (retail right after the first test). Skipped.
2026-11-26 R_RecoverLostDevice: retail aligns the join before RB_CalcSunSpriteSamples (jmp + lea pad). do{}while(0)/for(;;)break/if-form FinishLoadingModels: no change. R_IsShadowReceiverOutside walker bias +4 vs +8: planes[i] direct, coeffs local, coeffs[3] first, running sum: no.
2026-11-26 LIBCMT tail: retail order ftol2, sqrt, tan, atan2, sin, log; ours ftol2, tan, atan2, sin, sqrt (0x250 B off). Callers of __CIsqrt/__CItan identical. #pragma comment(linker,"/include:__CIsqrt") in r_image_load_obj pulls sqrt.obj far too early (100f5f20, so 1669874). Reverted. Lead: tan/atan2/sin are probably pulled in the first library pass by d3dx9 refs; retail must have an IL-level sqrt ref that ours lacks.
2026-11-26 mtok on HEAD 687600a2: VertexDecl 0x240 (-16), stub 1001b340 +32, Samplers 0x330 -> 0x310 (= retail 784) inside the mtok patch: net .text -16, every pool +16 already landed, so 860857. VertexDecl under mtok: retail is the same loop with the back edge 'xor ebx,ebx; jmp top' at the bottom and an aligned header; ours jumps over the xor at entry (2 pads short). unsigned count (retail jae), for(count<16), do/while (inlines Com_Parse + '.' MatchToken, 194 insns): no.
2026-11-26 .bss walk (opcls.py/bssmap.py in ~/gfx_tools/s26): wrong .text address operands ~12.5 KB, mostly .bss drift. Steps front to back (retail - ours): s_world +8 (retail 101ae288), rgl +12 (s_world 0x210 vs 0x204), debugGlobals +4, dpvsScene +104, r_dvars two unreferenced 4 B slots before r_singleCell (retail 101ce660) and before r_ignoreHwGamma (hash-ordered bss, name unknown), g_imageProgs +24, rgp +96 (retail 96 B more after imageGlobals). re-local patch (lead_bss_101d1af0) alone: so 1773125 -> 1770118, rejected until the steps before rgp are fixed.
2026-11-26 mtok + VertexDecl HEAD loop (bottom '++count >= sizeof' = retail jae shape): LTCG inlines the first '.' Com_MatchToken (with Com_Parse inside), 194 insns; retail keeps all 5 as calls and inlines Com_ParseExt twice. Same blocker as POOL r4.
2026-11-26 RB_TessPoly [esi+eax] vs retail [eax+esi]: in-pointer local, &verts[index][0], index+vertexCount: no change (tie).
2026-11-26 R_AddPolyToScene push edx late (retail after mov eax,[esp+0x14]): key local, surf local, poly->lmapIndex, cast poly: no change/worse.
2026-11-26 R_LoadSurfaces (ours 1001+ B, retail 1000; one byte over the 16 B boundary is the whole +16 block): retail defers call pops (no add esp after Com_Memcpy, the Hunk allocs and SetSurfaceBounds; merged add esp,8) and folds (idx+1)*5 into one lea; ours pops after each call. Tried merge-index local/pointer-add/no-cast, split alloc decls, surfaceCount before indexBase, memcpy vs Com_Memcpy, tris->indices dest: none moved (317 vs 313 insns). Next: find what turns pop deferral off in our TU (compare per-TU flags/pragmas against a TU where retail and ours both defer).
2026-11-26 R_LoadSurfaces size (probe last insn +1018 vs retail +1002): retail's surface loop accumulates call pops into one add esp,0x18 (memcpy 12 + bounds 4 + Material_Register 4 + sortgroup 4); ours pops after each call (3 extra add esp = 9 B). skySurfCount*4 alloc: retail mov eax,[A]; shl eax,2 (8 B) vs ours mov ecx + lea [ecx*4] (13 B). Tried: helpers non-static, indexLen&1, skyMaterial decl forms, memcpy (worse 1034). Pop deferral is local to this fn (TU add-esp counts equal elsewhere). Probe size tool: ~/gfx_tools/s26/probe.sh now prints bytes~.
2026-11-26 R_LoadSurfaces under #pragma optimize("s",on): 933 B (pops fully deferred, 7 add esp vs retail 13), too small for the 1008 slot; t/p/a pragmas no change. Retail /O2 partial deferral rule still unknown.
2026-11-26 R_LoadSurfaces: material via surfaces[index].material store then const local: 223 vs 240 difflines, same 1018 B, not built. indexBase operand forms: no change.
2026-11-26 MatchToken text: our r_material_load_obj hand-inlined MatchToken copies own the 'MatchToken: %s != %s' literal (first in link order), so .rdata from 0x1019581c is 24 late (retail keeps it only in q_parse at 1019b8f4). Shared extern char array defined in q_parse: array lands at q_parse rdata head 101913a8, so 1762751 (worse). Reverted. Needs LTCG to inline the real Com_MatchToken (mtok).
2026-11-26 R_SkinXSurfaceBlendedDx7Sse/Dx7 pair (Sse 16 short, Dx7 16 long; Dx7 tail-duplicates its epilogue): Sse 'volatile int remaining' 409 -> 429 fits 432; Dx7 needs 305..318: base 329, y-off 301, y-off + volatile vertCount 322, s 278, p 371. Not landed.
2026-11-26 Material_FixupBinary 16 short / Material_LoadBinary 16 long (1001c4e0/1001c740): LoadBinary ours frame 0x48 vs retail 0x44 (one extra slot below file) and no pop deferral (retail merges into add esp,0x1c) - same pop-deferral class as R_LoadSurfaces. Decl order, if/return form: no change.
2026-11-26 Material_LoadBinary frame 0x48 (retail 0x44): LTCG cross-TU effect. Removing the 4 I_fround calls in Image_LoadLightmapWeights (or Image_LoadBuiltin call in Image_Register) gives exact 65-ins match; I_fround as C cast or static bias: no change. Lead open: the inlined-fround chain via Image_Register -> LoadBuiltin -> LoadLightmapWeights sets LoadBinary's frame.
2026-11-26 I_fround bias as file-scope static const double ref: LoadLightmapWeights unchanged, LoadBinary unchanged. Not landed.
2026-11-26 MatchToken text via a q_parse helper Com_MatchTokenWarning called from the 5 material sites: __forceinline = unresolved at link (no body emitted); plain = LTCG keeps it out of line (+16 .text, so 1146709). Reverted.
2026-11-26 MatchToken text: warning-only Com_MatchTokenWarn twin in q_parse used at the 5 material sites: LTCG keeps it out of line (1005f920), .text 0x109f60, so 391940. Reverted. Note: of 24388 wrong .rdata bytes only 761 are not this +0x18 literal shift.
2026-11-26 mtok patch on HEAD (skin + LoadBinary slot fixes): .text 0x10a080 (-16), so 878677. Needs one +16 slot fix near VertexDecl/Samplers to test the literal gain.
2026-11-26 gfx/w2 R_BlendSkinPosition (1001e440, 12 lines): swapping the [1]/[2] terms in the expression: no change anywhere (MSVC canonicalizes). Statement temporaries (d = axis[1]*in[1]; d += axis[2]*in[2]; d += in[0]*axis[0]; out += (d+origin)*weight): out-of-line copy MATCH (0 lines) but inlined R_SkinXSurfaceBlended 38 -> 50, BlendedDx7 89 unchanged. Not landed; needs a form that keeps the inlined copies. Probe note: tuprobe TU args must be bare names (r_model.cpp), gfx_d3d/ paths are silently skipped.
2026-11-26 gfx/w2 R_PreSkinXSurface + R_PreSkinStaticSurface: retail stores lockAddr+used to a 4 B stack local (push ecx frame) and branches on the add flags; `volatile uintptr_t addr = ...; if (addr) goto done;` reproduces it in both: diff lines 38 -> 23 and 27 -> 22, so 1817263 -> 1817626, text exact, no loss. Kept. Left in PreSkinXSurface: needed = factor*vertCount register tie (retail vertCount in eax, factor in ecx, tempSkinPos loaded after imul); vertCount*factor, needed+tempSkinPos, a vertSize local, != 2 ? 64 : 36 all give identical bytes.
2026-11-26 gfx/w2 R_XModelDebugAxes end.x term order: separate point2 temp for the end transform (either decl order): identical bytes.
2026-11-26 lastScreenShotNumber: retail at 1076a834 = first of the function-local static tail (before Info_ValueForKey's at a838). As a function-local static in R_ScreenShotCmd it lands at a868 (end of that tail), so 1817626 -> 1817501; renaming (lastNumber) no change. Reverted.
2026-11-26 R_OccluderBehindPlane 'const float *normal = plane->coeffs' local: R_IsOccluderOutsideView exact in probe, full build -2 (1820714 -> 1820712). Reverted.
2026-11-26 screenshot counter in an inlinable helper R_NextScreenshotFilename: not inlined (.text +16), so 921846. Reverted. Stand-ins: InfinitePerspectiveMatrix+RotationToYaw 'if (0) Q_acos' moved their pool group into the later chunk (+352, landed) but at 1019be68 not retail bdcc; Vec3UnpackUnitVec as the dead callee: worse (1820843).
2026-11-26 pool stand-in with cross-module dead callee R_FurthestPointOnWinding (R_AabbNeedsChildClipping's callee): 1820845, worse than Q_acos (1821066). Reverted.
2026-11-26 F-order oracle (~/gfx_tools/s26/dfs_gfx.sh -> workspace/build/dfs/ord.txt; poolf.py, fobj.py, peel.py): the float pool is exactly first-user F order. com_math emits in reverse source-line order per pass. Stand-ins moved by pass: SinSquaredDeg (if (0) Q_log2: pass 2, DEG2RAD now first used by SinCosDegrees after FFT_Init), RotationToYaw (YawVectors) + InfinitePerspectiveMatrix (AngleVectors): pass 3 slot right after the 0.25 user, before Q_acos; R_PickMaterial (R_ConvertColorToBytes): pass 2 at the r_utils slot, 262144 after R_WaterHkt. Release so 1821066 -> 1821552, .text exact, no loss. Kept.
2026-11-26 F-order round 2/3: stand-ins R_ChopPortalWinding (R_FurthestPointOnWinding), FresnelTerm (R_IsBoundsOutsideView), R_ImageList_f (R_GetImageMemory), R_ParseSunLight (R_LoadLightGridColors), RB_TessSunBillboardDx7 (RB_UpdateColor; RB_TessSunBillboard as callee is a cycle, the DFS cuts it, no move), R_SetLodOrigin (R_InitFrameBuffer; round 1 pulled it one pass early through IPM). Pool now equal from 0x1019bdac to the end except 127.5 (R_WaterNormalMap needs an EARLIER slot), the R_ImageList_f 10/0.000977 pair and the -0.125/0/2/0.0167 tail. Release so 1821552 -> 1821643. Kept.
- Left: 0.125 first user RB_AverageLightColors (rb_light pass 2 walks before rb_backend; retail needs it after RB_SetMaterialTime 6.283 and before XSurfaceGetVerts): no single pass move fits, open.
2026-11-26 function-static tail: order is symbol-list order (reverse link: q_shared, com_math, r_scene, r_model, r_scene, r_init), NOT F order (BoxOnPlaneSide F121 sits after Info_ValueForKey F1525). Retail's screenshot counter at a834 comes before q_shared's, so its owner is walked first = an object linked after q_shared (only qcommon/common.cpp and the empty placeholders are). Not tried yet; few operand bytes ride on it.
2026-11-26 RB_ParticleCloudOriginsMatch fld [esi+ecx] vs retail [ecx+esi]: *(a+index), &b[index] local, index[a], b read first into a local (frame grows), -(b-a), split -=, int index outside, pointer walkers (shape changes). No fix.
2026-11-26 R_CopyCubemapShot store [ecx+eax+0x12] vs retail [eax+ecx+0x12] (its disp-0 load already matches [eax+esi]): targa[offset+18], (targa+18)[offset], (targa+offset)[18], +0 forms, dst/src pointer locals (single store or all four: all four flips the loads wrong), literal 18..21 offsets. No fix.
2026-11-26 R_WatersEquivalent: retail preloads w0[1],w0[0],w1[1],w1[0] and computes mag1 before mag0. Dot2Product(w1,w0), mag1 first, mag1*mag0, inline Vec2Multiply product: best 16 difflines (base 20). Not landed.
2026-11-26 RB_SetSamplerFromArgument (retail arg in ecx, frame 0xc with one extra slot, esi pushed at entry): no u local, per-branch SetSampler+return, per-branch scoped image/samplerState, index local: frame stays 8, arg eax. Not landed.
2026-11-26 R_AddStaticModelToCell (retail: cell ptr in edi, aabbTree loaded after the divide, world in esi): smodelIndex first, GfxCell * local (&cells[i] or cells+i). Worse (29 vs 26 insns) or same. Not landed.
2026-11-26 MATCH R_GetShadowLightAxis (VectorSet(axis[2], ...) per arm), Material_ParseEmptyFunctionCall (three separate 'if (!MatchToken) return false;' + return true). Release so 1821643 -> 1821669.
2026-11-26 R_CopyLightmap colouring rotation (retail dst ebx, rowBytes esi, stride edi): 4 offset spellings (all canonical), rowBytes local, swapped loop updates, offset IV, srcImage indexed by y. Not landed.
2026-11-26 MATCH RB_SetFilterConstants (float *dst / const float *src locals, four explicit copies: retail's +8 biased IV). Release so 1821669 -> 1821732. RB_DrawRawSurface swizzle decl order alpha, blue, green, red: 12 -> 2 insns but full release 1821732 -> 1821654 (reverted) (left: spill byte slot [esp+0x13] vs retail [esp+0x10]; int green moves the frame).
2026-11-26 R_AddWorldSurfaceWithCull (retail hoists surf->tris load above the enabled test; inlined Direct reads sortGroup before data): bounds local (from surf or direct index): 24 difflines vs base 21. Not landed.
2026-11-26 Material_PreloadShaderText (retail reuses the stored cachedCount register for the alloc size): count local, swapped sum, recomputed sum: no change. RB_GaussianFilterImage (retail schedules the pingPong stores and the radius fmul late): VirtualToSceneRadius moved after the filter setup, pingPong before finalTarget: same or worse.
2026-11-26 R_FilterEntityIntoCells_r scratch order (retail loads mins[0] first, ecx/edx swapped from the rgp.world load on): explicit element copies 38 -> 31 difflines but size -3; plane local, copies before the type stores: worse. Not landed.
2026-11-26 MATCH R_GetConsoleString: currentColor = type before the '^' stores, decls currentColor/pos/markedEnd/next then *foundIcon = 0, index assigned in the for. Release so 1821721 -> 1821859.
2026-11-26 Material_ParseRuleSetCondition 'default' arm as bool matched: fn -16 (.text 0x10a080), so 876412. Reverted. (tuprobe cannot isolate this fn: 5-insn output.)
2026-11-26 R_DpvsPlaneSetDist via 'float *coeffs = plane->coeffs' local: SetDistAndSides 12 -> 6 difflines, out-of-line SetDist unchanged (point still the loaded object). Release so 1821859 -> 1821863. Kept. R_AddXModelSurfaces ent/surface colour swap (retail ent ebx, surface ebp): decl orders no change.
2026-11-26 Image_GenerateWaterColor (red store after the push in retail): 4 store orders, no fix. RB_FullScreenColoredFilter (retail push ecx/pop ecx frame slot): width/height float locals, GfxColor cast: no change.
2026-11-26 MatrixRotationX fchs scheduled after xor (retail before): m[1][2] = -s moved to 3 positions: no change.
2026-11-26 R_InitFrameBackendData lea hoisted above the zero stores (retail right before the s_cmdList store): drawSurfCount/surfPos swap no change.
2026-11-26 XSurfaceFreeVertexBuffer null store before the alwaysfails load (retail after): vb local swap, *(void**) store, while (alwaysfails), pointer-to-field local: no change. RB_PackGridKey operand order: low first, y-term first spellings: no change.
2026-11-26 R_SetPicmip (retail stores picmip from eax after mov eax,edi; ours stores edi, 1 byte longer): chained assign, swapped assigns, store minPicmip: no change.
2026-11-26 MATCH R_LoadFont: 'length < sizeof(FontFileHeader)' (unsigned jae) and font->name assigned before materialName. Release so 1821863 -> 1821866.
2026-11-26 R_CombineLightmapsForDx7 [esi+edx] vs retail [edx+esi] for images[3][sunPixel] and images[2][pixel]: pointer add, sun local, casts, int temp, unsigned pixel/sunPixel: no change.
2026-11-26 Image_TrackFullscreenTexture (retail mov eax,esi; dec eax before the vidConfig load): helper calls, switch default arm, ternary, if, both loads before switch, fallthrough case, case 0 arm: no fix.
2026-11-26 R_DebugModelSurfaces (1001e220): obj/ent registers swapped (edi/ebx) — set by caller R_SkinXModel's allocation (caller differs at the site), not fixable in the helper.
2026-11-26 RB_DrawSurfsCmd / RB_RenderDrawSurfList convention: retail passes drawSurfs eax, count ecx, technique+order on stack (technique copied to a local at entry); ours technique in ecx, count edx. previousTechnique init split/moved first: no change. R_AddWorldSurfacesAndSky: retail push ecx frame + separate add esp after first call (unexplained, same signature as RB_FullScreenColoredFilter).
2026-11-26 MATCH RB_StencilPlanesCmd: distance read before depth (depth still reads planeDists[plane]). Release so 1821866 -> 1821913.
2026-11-26 R_SkinCachedVerticesDx7 frame 0x364 vs retail 0x36c (retail upload 'data' gets its own slot, ours shares the loop counter's): normal temps in y,z,x order 82 -> 72 difflines (not kept alone); x,z,y / z,y,x / z,x,y temps, function-scope vertexIndex, function-scope normal: no frame change.
2026-11-26 R_LoadXModelSkins (retail: model in ebp, skins[lod] IV + lodCount on stack, frame +4; ours IV in ebp, model reloaded): skins[lod]=next before end, next += count (with/without outer index), explicit skin pointer IV: all worse (85 -> 97/99).
2026-11-26 Material_InitRawMaterial extra push esi/pop esi (no esi use; callee 10017190 identical): material local, early return, IsDefault as && chain: no change.
2026-11-26 MATCH RB_TransformPointClipXY: running sums (x = m20*p2; x += m10*p1; then + m00*p0 + m30). Release so 1821913 -> 1821925.
2026-11-26 MATCH R_BlendSkinPosition copy (1001e440): running sums axis[1]*in[1] then += axis[2]*in[2]. Release so 1821925 -> 1821937.
2026-11-26 R_XModelDebugAxes/Boxes: inlined MatrixTransformVector out[2] scheduled p2*m22 first in retail (ours last). Shared com_math body (copy matches), not changed.
2026-11-26 R_IsShadowReceiverOutside bias: running sum (worse, 33 ins), coeffs[3] first, coeffs/side pointer locals: bias stays +8.
2026-11-26 VectorRotate s/c slots: c2/s2 inner copies, block-scope sn/cs: no change (inlined SinCos asm fixes the order).
2026-11-26 R_SetShadowViewParms max/min slots: sum operands swapped, separate decls mins first, dead VectorClear(mins): inert.
2026-11-26 MATCH RB_GlowFilterImage: (float)sqrt(...) instead of sqrtf. Release so 1821937 -> 1821950.
2026-11-26 RB_GenerateGaussianFilterChain (retail duplicates the return after the loop test): first break as return, both breaks as returns, in-loop >=16 return, ++passCount in the while test, top-tested while (8 difflines but +4 ins entry test): none matches.
2026-11-26 RB_GaussianFilterImage: pingPong stores before finalTarget: no change; finalTarget/pingPong after the chain call: worse.
2026-11-26 RB_ProjectParticleCloudAxis Vector2Set pairs (both branches): probe 44 -> 5 difflines but 158 B (retail 161) drops the slot, .text 0x10a080, so -800k. Reverted. Left: retail moves viewUp[1] into axis[0] through x87.
2026-11-26 R_StaticModelBounds dot products as running sums in retail term order: 43 -> 53 difflines, worse.
2026-11-26 RB_SunSpriteScreenFraction clip[3] running sum only (probe 24 -> 8 difflines): release 1821950 -> 1821949. Reverted (same as 11-25).
2026-11-26 MATCH FloatFromBits copy (100018f0): copy the param to a local before the float view (int bits = l), retail passes it in eax and spills. Release so 1821950 -> 1821959.
2026-11-26 RB_FullScreenColoredFilter push ecx: GfxColorArg param passed as *(uint*)& or .packed: worse (5 lines).
2026-11-26 R_SkinCachedVerticesForRenderer (retail baseVert in ecx, dvar in ebx; ours swapped): renderer int local, dvar pointer local, baseVert local, swapped arms: no fix.
2026-11-26 Material_Register found-first early return (retail tests found first and returns the table entry): .text 0x10a0a0 (+0x10), so -950k. Reverted. tuprobe/probe resolve Material_Register to the wrong function.
2026-11-26 RB_SetShadowCookieCmd fade store scheduled after the first zero store (retail right after fld): explicit [3]-first stores, fade local, header read first, reverse stores: no fix.
2026-11-26 Material_LoadPassDx7: '(Bool)Material_LoadPassOptionsDx7(...)' at the call gives retail's test al (Bool return type instead breaks the LoadPassOptionsDx7 match). Left: retail lays the first 'return 0' right after the first test; separate first if, positive && chain, single && return: no fix. Not landed (1 byte).
2026-11-26 Material_ParseCodeConstantSource_r: retail is plain cdecl (5 stack args, tail call = jmp back after the prologue); ours gets LTCG register params. A dead address use (if (0) { void *volatile p = (void *)fn; }) gives the stack convention: Material_ParseConstantSource then MATCHES (probe 0 lines), but _r grows 528 -> 556 (> 0x220 slot), .text 0x10a0a0, so -940k. Reverted. Goto form with it: 625. Needs _r to shrink first (rotated tail loop).
2026-11-26 _r kisak index form + stack-convention stand-in: 588 B (retail 544), loop still rotated (text reload duplicated at the loop entry). Reverted.
2026-11-26 RB_ApplyGlowFilter setup pass: tapHalfCount = 0 first, srcWidth/srcHeight as two stores (frees ecx for the material, drops ebx and 4 B of frame). Probe 57 -> 6 difflines; release so 1821959 -> 1822177.
2026-11-26 RB_DrawTextQuad: vertColor after the vertex cast (79, worse), split decl/assign (same 29 in probe). Probe differs from full build here (full build has an extra mov ecx,esi before movzx).
2026-11-26 R_WaterMipmaps shift then I_max as separate statements: probe 13 -> 10 difflines, release unchanged (1822177). Reverted. Decl orders, comma-arg form: no change.
2026-11-26 Image_Register 'image = Image_Alloc(...); if (!Image_LoadFromFile(image)) image = 0;': .text 0x10a0a0, so -966k. Reverted. NOTE: s26/fd.py default DLL is a stale 11-25 copy; pass workspace/build/codex_boundsoutside_1016_02/release/gfx_d3d_mp_x86_s.dll as arg 3.
2026-11-27 R_Nearest/FurthestPointOnWinding (diff only in the unrolled remainder loop: retail fld plane[1], fmul point[1]): explicit term orders (2 spellings), partial running sum, point pointer local, DotProduct(points[index], plane): no fix (8 -> 8/48/54 difflines).
2026-11-27 Material_ParseCodeConstantSource_r / Material_CodeSamplerSource_r index form with the found body inside the search loop ('if (Com_MatchToken) { for (index...; sources[index].name; ...) { if (strcmp) continue; ...found... } warn unknown; } return 0;', sources[index] everywhere, no != 0 on the tail call): probe 26 / 23 difflines, already plain stack convention, no stand-in needed. Only diff left in both: our tail-recursion loop duplicates the head (MatchToken call + fail return) at the back edge; retail jumps back to the head. Too big to land (+45 B / +42 B). Head spellings (Bool local, true, token decl outside, early return), subtable local, goto-top (854 B): no fix. Next: find what stops the head duplication, then both match together.
2026-11-27 CodeSamplerSource_r head duplication (on the 23-line found-in-loop form): while/break index loops (103), pointer after index loop (103), early-return pointer form without != 0 (99), Material_MatchToken wrapper at the head, subtable local, if (0) return before the warning, return false: all 23 or worse; goto-retry loop 79. Duplication unchanged.
2026-11-27 Material_LoadPassDx7 '(Bool)Material_LoadPassOptionsDx7(...)' landed: release so 1822177 -> 1822178, .text exact, loss empty.
2026-11-27 Material_SetPassShaderArguments (retail uses ecx for the Release vtable loads, edx/eax for the ParseShaderArguments pushes; ours edx and ecx/edx): block-scoped tail, table->Constants count, sizeof-first multiply, constants copy before Release: 14 -> 14/16; split success returns: 30. No fix.
2026-11-27 R_HashAssetName with a char local ('(c = name[i]) != 0', hash += c * mult): R_ShutdownImages probe 18 -> 0 difflines, but release so 1822178 -> 1822053 (other inlined copies flip). Reverted. Other spellings (i + 119, mult++, mult first, decl orders, mult as index): 18 or worse.
2026-11-27 RB_TessPoly verts index spellings (index[poly->verts], (verts + index)->, (*(verts + index)).): 10 difflines each, no change.
2026-11-27 R_FinishLoadingAabbTrees_r child [ecx+edi] vs retail [edi+eax] after the recursive call: children + childIndex, &childIndex[children], child local before the call (69), recursion arg as children + index, operand-swapped compare (28): 6 or worse.
2026-11-27 R_WaterMipmaps: '>>= 1; if (< 1) = 1' (50) and ternary max (66): worse than I_max (13).
2026-11-27 MatrixMultiply43 terms transcribed from retail x87 order, then per-element search (16 spellings each): probe 62 -> 32 difflines; release so 1822178 -> 1822207, .text exact, loss empty. Kept. Left: 6 elements the compiler reorders from every spelling tried.
2026-11-27 MATCH Material_CodeSamplerSource_r + Material_ParseConstantSource: index search with the found body inside the loop, plus a labelled self-address stand-in (if (0) { void *volatile p = (void *)fn; }) inside each _r: the stand-in stops the tail-recursion loop from duplicating its head. ParseCodeConstantSource_r same form: 542 B = retail, 22 difflines (routing/text regs swapped). Release so 1822207 -> 1823197.
2026-11-27 ParseCodeConstantSource_r routing/text ebx/edi swap: typeInfo local, no byte cast, char local, enum name, parse before the Class test (30), typeInfo without cast: no fix.
2026-11-27 R_ImageList_f '10.0f > sizeKB' (pool pair 10/0.000977 order): pool unchanged, so 1823197 -> 1823011. Reverted. Note: R_LoadSurfaces ebp frame is the deliberate #pragma optimize("y", off) size stand-in.
2026-11-27 R_WaterNormalMap (float)sqrt instead of I_sqrt at both sites: drops one LTCG pass, 127.5 lands at retail 1019bdfc. Pool diff 78 -> 35, release so 1823197 -> 1823635, .text exact, loss empty. Kept.
2026-11-27 dead constant stand-in 'if (0) { volatile float k = 0.125f; }' in RB_SetLitVertex4D: pool unchanged (dead code drops before pool allocation). Reverted.
2026-11-27 pool tail stand-ins: R_VisitPortalsForCell 'if (0) RB_TessOverflow()' (after RB_Benchmark3D), RB_BlendSavedScreenCmd 'if (0) RB_TestFill()': -0.125/0/2/0.0167 tail = retail. Pool diff 35 -> 28, release so 1823635 -> 1823675. Kept.
2026-11-27 R_ImageList_f sizeKB as '/ 1024.0f': same code, pool pair 10/0.000977 unchanged. Reverted.
2026-11-27 unused-value stand-in 'float poolSlot = w * 0.125f;' in RB_SetLitVertex4D: pool unchanged (dead value drops before pool allocation). Reverted.
2026-11-27 RB_AverageLightColors 'if (0) XSurfaceTransfer(0, 0, 0)': 0.125 now right after 0.25 (one pass late, retail wants it right after 6.283) but bd54..bdac block = retail. Pool diff 28 -> 10, release so 1823675 -> 1823846. Kept. (RB_SetVertex2D as callee: unresolved link, it has another signature.)
2026-11-27 RB_ParticleCloudOriginsMatch SIB [esi+ecx] vs retail [ecx+esi]: index[a], *(a+index), *(index+a), -(b-a), split delta, bv local, index outside for, unsigned index: 2 or worse. Tie class. Material_CacheShaderText lea order: 5 text spellings, sprintf/store order, unsigned nameLength: 2 or worse.
2026-11-27 IntersectPlanes pop esi one fld late: last-block term spellings (4 commutative orders), split v[2] *=, det temp, reuse det: 2 or worse.
2026-11-27 SinSquaredDeg stand-in 'if (0) vectosignedyaw(0)' (was Q_log2): CRT pull order tan, atan2, sin = retail (lib members follow first-user compile order of their callers). Release so 1823846 -> 1824222, pool unchanged. Kept.
2026-11-27 R_ScreenshotFilename out-of-range test first (same code): string order = retail, so 1824222 -> 1824234. Kept.
2026-11-27 'NULL device' literal order: R_DrasticVideoMemoryForDevice 'if (0) R_DDEnumCallback(...)' stand-in: no change. Reverted.
2026-11-27 0.125 analysis: retail slot (F 1022..1031) holds only rb_backend/r_xsurface fns (L idx 642-687); no 0.125 user lives there (users: R_ProjectPortal, RB_AverageLightColors, RB_FitDirectionalLight, R_CreateParticleCloudBuffer). Pass 2 puts rb_light at F~1006 (too early), pass 3 at 1249+ (too late). HYPOTHESIS: retail compiled an inline helper with a 0.125 constant owned by rb_backend/r_xsurface whose copies were all inlined. RB_SetPixelShaderArguments RB_GetCodeImage arg lea order: dead extra call, block-scoped locals (both decl orders): 2 or worse.
2026-11-27 R_PointLightRanksBefore int return + Vec3DistanceSq(pos, rg.viewOrg) for both dists: probe 60 -> 52 (retail z-first sums, int return), frame still 0x1c (retail 0x20, separate deltaA slots). Release 1824234 -> 1824222. Reverted. Variants: single-expression return (57 ins), reversed compare, viewOrg-first args: worse.
2026-11-27 ParseRuleSetCondition default arm (retail keeps Bool setne then ternary setne/dec/and): 'Bool matched; ((matched != 0) - 1) & 2' and 'MatchToken ? SUCCESS : ERROR': both still neg/sbb, so unchanged. Reverted.
2026-11-27 R_DownsampleMipMapBilinear KisakCOD form (srcPos/dstPos copies, row pointers by index, reversed sum order, dstWidth += dstHeight): probe 139 -> 64 (retail insn count), release 1824234 -> 1824242. Kept.
2026-11-27 LEAD R_WaterHkt: retail inner loop is 'for (m = -water->M / 2; m < water->M / 2; ++m)' (re-reads M, cdq/sar in the test). Probe 40 -> 12 difflines, but our inner head gets a jmp + 16-byte align pad (+11 B), .text 0x10a0a0, so -870k. Reverted. Left: N cached in ebp (retail re-reads), loop head alignment. Outer spellings -(N/2), N/-2, n init outside for: same.
2026-11-27 Skin slot pair: retail R_SkinXSurfaceBlendedDx7 is 330 B in a 336 slot and R_SkinXSurfaceRigid 144 B (old note said 320). Dropped the optimize(y,off)+volatile stand-in (329 B, retail insn count) and wrote Rigid as the Dx7 pointer walk (dst/in/remaining, 140 B, 15 difflines). Release 1824242 -> 1824403. Kept.
2026-11-27 R_TransformRigidVertex param order (position, tangent, bone, normal, binormal): callee 96 difflines, register picks still off (retail eax=bone, edi=normal, esi=binormal, two stack args). Reverted. Blended inner while/for forms: 47 vs 44 difflines, no gain. Dx7Sse without volatile: 409 B, slot needs 432.
2026-11-27 RB_ExecuteRenderCommands 16 B short: 'Bool touchImages = dx.deviceLost != 0;' 592 -> 607 (slot 608), 13 difflines. Release 1824403 -> 1824863. Kept. Forwarding forms (touchImages=1 in branch, switch, true) worse.
2026-11-27 RB_RenderDrawSurfList order branch as if(order){drawSurfs=&drawSurfs[count-1];step=-1;}else step=1 (retail reuses the drawSurfs arg slot): size 1219 (retail 1229) but difflines 250 -> 254; retail frame 0x34 vs ours 0x2c (two extra zeroed ints). Not landed.
2026-11-27 XModelReadSurface (retail 1519 in 1520 slot): LEAD. vertPtr walk for blends (vertPtr += sizeof(XVertexInfo); loop { XModelReadBlendInfo(pos,(XBlendInfo*)vertPtr,..); vertPtr += 16; }) + int vertIndex + 'paddedTriCount=(triCount+1)&~1; loop bound surface->triCount*3; if (paddedTriCount != surface->triCount)': 267 -> 57 difflines, tail exact, but 1502 B so the slot drops 16 (.text 0x10a080, rejected). Missing bytes = retail's split partBits RMW (mov ecx,[ebx]; or ecx,ebp; mov [ebx],ecx) in all 4 unrolled blend copies and in the out-of-line copy 1002d420; |=, = x|, unsigned, temp pointer, mask temp all fold to 'or [ebx],ebp' (mask stored after boneOffset = 1520 B but 184 lines). Find what splits the RMW and this lands.
2026-11-27 Image_GenerateCubemapFunction LEAD (build interrupted, not gated): origin as its own float[3] declared first + 'float axes[2][3]; right=axes[0]; up=axes[1]' = 156 -> 104 difflines, 788 B same size. Left: origin sits at esp+0x48, retail esp+0x14 (lowest). Redo the build before landing.
2026-11-27 Image_GenerateCubemapFunction origin as own float[3] + axes[2][3]: 156 -> 104 difflines (left: origin/direction slots swapped; decl order and block-scoped origin inert). Release 1824863 -> 1824882, .text exact. Kept. Gate loss list (12 fns from 0x10012e70) is identical on clean HEAD: stale baseline, not this change.
2026-11-27 XModelReadSurface RMW: our out-of-line XModelReadBlendInfo already splits (= retail); in the inlined copies the split follows scheduling: retail keeps per-copy 'add eax,0x10' (vertPtr not folded into displacements, two adds in copy 2/3), and the add lands between load and or. Our walk folds the adds into +0x10.. displacements, so 2 of 4 copies fold. Tried on the walk form: volatile partBits store (stand-in) 960 B not unrolled; count-down for, do/while, vert->numWeights bound: not unrolled (960-987 B); comma-increment for: same 57; blend local then vertPtr += then call: 1533 B/267; pre-increment then vertPtr-1: 1547/322. Not landed.
2026-11-27 R_MarkFragments survey (329 difflines, 1682 vs retail 1696 B in 1696 slot): retail frame +12 (lea [esp+0x48] vs ours 0x3c), dists[4] keeps &points[0][1] in ecx (add ecx,4) and reuses it for dists[5]; first-loop pointer walks on normals[i][0] (ours [i][1]). No probe landed yet.
2026-11-27 R_MarkFragments dists[4] as DotProduct(normals[4], points[0]) - radius: 329 -> 291 difflines; release 1824882 -> 1825165, .text exact, loss list = stale baseline only. Kept. Other orders (1,2,0 grouped / 2,1,0): 316/307.
2026-11-27 R_MarkFragments scaledDot DotProduct (291, same), length DotProduct (317), dists[5] 1,2,0 order (319): no gain. Left: stack slot swaps (frame +12, loop temps 0x10/0x14).
2026-11-27 R_CreateWorldVertexBuffer Dx7 loop: vertices[vertIndex] fields directly (no src local) + Vector2Copy for texCoord: 100 -> 66 difflines, 471 B (slot 480). Release 1825165 -> 1825436, .text exact. Kept. Ptr-walk/order variants: dst index form 100, lmap first 108, color first 126, src local + Vector2Copy 37 lines but 445 B (slot -32, rejected). Left: unroll anchor (ours iteration 2 field, retail iteration 1 +0x1c/+0x28).
2026-11-27 MATCH R_CreateWorldVertexBuffer: dst as the buffer base indexed per field (dst[vertIndex].x), source vertices[vertIndex].x, Vector2Copy for texCoord. Release 1825436 -> 1825512. (src local with dst[] index: 445 B, rejected.)
2026-11-27 R_DownsamplePixelData (148 difflines, retail frame +8 = a spilled double at esp+0x28, colorScale in a param slot): color statement order, operand order, colorScale decl order: all inert (148).
2026-11-27 Image_LoadWavelet (125 difflines, ours 176 ins vs 175): value/bit store order (3 orders), totalSize before faceCount, totalSize operand orders: 125-129, no gain. Retail keeps bpp in a register for totalSize and mipLevel in edi in the level loop.
2026-11-27 R_CopyCubemapShot more: 18+offset+k on each store, offset spellings (4*(..), column+row*, res*row), (offset+18)[targa], *(offset+targa+18), offset[source], *(source+offset+0): all 2 lines.
2026-11-27 0.125 pool: RB_AverageLightColors stand-in to RB_SetMaterialTime (static, unresolved link) and to R_PickWaterFrequencies (F 1614, ALC moves to F 1729): pool unchanged. Target window is F 1038..1049 (RB_SetMaterialTime .. XSurfaceGetVerts: rb_backend tail + r_xsurface_load); no known 0.125 user lives in those TUs, so the HYPOTHESIS (an inlined rb_backend/r_xsurface helper with 0.125) stands. Reverted.
2026-11-27 R_LoadPortals plane via out->plane (no outPlane local): probe 83 -> 69, but release 1825512 -> 1825467. Reverted. portals[index] everywhere: 69 too. Explicit coeff copies / portals[index].plane local: 83.
2026-11-27 RB_DrawLines3D running sums in retail x87 term order (array elements: 233 lines 1430 B; scalar temps: 153 lines 1430 B): every partial sum is stored to memory in this function (float-consistency stores), so the lever grows it. Reverted.
2026-11-27 XSurfaceFreeVertexBuffer 'again = alwaysfails; vb = NULL; while (again)' (pre-687600a2 form): XSurfaceFreeBuffers + FreeVertexBuffer exact again (2 baseline-loss entries back) but XModelUnoptimize 2 -> 35 lines (retail fuses cmp [alwaysfails],ebx), release 1825512 -> 1825493. Reverted. Variants: volatile direct (U 2/FB 2), volatile again (35/0), Bool again + break (2 lines 166 B / 6), early-break if (68 ins). The other 10 baseline-loss fns (R_InitGlobalStructs, RB_SetViewMatrix, ...) are byte-identical in place: referee/binding loss, not bytes.
2026-11-27 R_LoadNodesAndLeafs (62 lines): nodeCount+leafCount order, sizeof-first alloc, if(child<0) form (82), indexed leaf loop (68), inNode[] directly in the ternaries: no gain.
2026-11-27 Material_PreloadShaderText (24 lines; retail stores cachedCount then reuses eax for the alloc size, ours keeps the sum in eax and sizes in ecx; same class as R_LoadNodesAndLeafs top): sizeof-first, (a+b)*size, int cast, count local, swapped sum, += form: all 24.
2026-11-27 XModelReadSurface vertPtr walk (11-27 lead) + labelled size stand-in: volatile store on the vertex-level partBits RMW (+4 B, keeps the 1520 slot): 1516 B, probe 63 difflines. Release 1825512 -> 1825575, .text exact. Kept. (volatile on the surface-level RMW instead: 1534 B, too big.)
2026-11-27 RB_ProjectParticleCloudAxis Vector2Set pairs (11-26 lead, 158 B) + labelled size stand-in: volatile read of ent->radius[0] in the scale product (+3 B = retail 161): probe 10 difflines. Release 1825575 -> 1825644. Kept. Other stand-in sites: in the compare 162 B/9, in inverseLength 158.
2026-11-27 R_LoadXModelSkins (85 lines, retail frame +4): no end local (next += count), &skins[lodCount], next[index] stores (257 B, slot shrinks), split lod decl: 85 or worse. RB_GenerateGaussianFilterChain: retail loop top is a reload (mov ebx,[esp+0x38]) entered by jmp, exit duplicates the epilogue; top-tested while/for = 8 lines but 558 B (> 544 slot). R_AddWorldSurfacesAndSky: retail has push ecx/pop ecx frame + unmerged add esp (no source cause found).
2026-11-27 R_LoadWorldInternal path skip: p = s_world.name; skip = p; for (; *p; p++): 82 -> 64 lines, release 1825644 -> 1825665. Kept. (++p, p[0]/&p[1]: 82.)
2026-11-27 R_LoadWorldInternal inlined LoadLightGridColors fileBase reg (ours esi, retail edi loaded before the store): &fileBase[ofs], ofs+base, colors local: 64 same.
2026-11-27 R_LoadOccluders outer loop as indexed for (occluders[i]/in[i]): 598 B, 217 lines (worse than do/while 127).
2026-11-27 R_BuildShadowCookieList candidate loop as top-tested for (i = 0; i != 24; ++i) (retail enters by jmp): 78 -> 38 lines, release 1825665 -> 1825670. Kept. (i < 24: 40; while form: 38.)
2026-11-27 R_BuildShadowCookieList after the for form (38): 'else if (change < 0)' = 28 lines but 398 B (slot 400 < 416); missing bytes are retail's loop-head align pad + jmp. goto overCap layout: compiles identical. Size stand-ins on the else-if form: volatile fade 402 B/37, other volatile reads inert. Not landed.
2026-11-27 R_SkinXSurfaceBlended inner do/while as top-tested while (weights): 53 lines (base 50). R_DumpSceneEntities (10 lines: retail reuses edi = sceneEnt for the case loads): not probed further.
2026-11-27 R_DrawShadowCookies (121 lines, frame 0x5c vs retail 0x1c): retail passes &cookie->shadowLookupMatrix directly (no 64 B RcWords16 copy). Direct pointer + fade memcpy: 99 lines but 825 B (slot 832 < 848); + 'i != cookieCount': 95/825; clearColor element stores: same. Missing bytes: ours keeps ebx = 0 as a zero register (short stores), retail stores immediates and uses ebx for casterCount. Not landed.
2026-11-27 R_RecoverLostDevice (retail aligns the join after the inlined R_FinishLoadingModels call with jmp + pad): positive if form of R_FinishLoadingModels: same 2 lines.
2026-11-27 R_AddStaticModelToCell (16 lines; retail computes &cells[i] into edi, loads tree late, reuses edi): smodelIndex first (29 ins), cell local both orders: 21-22, worse.
2026-11-27 R_PUBLISH_STATIC_MODEL (AddStaticModelDirect/WithCull: retail copies entIndex edi->edx for the entities index): entities + entIndex, ent local before sceneEnt: inert (13 / 18).
2026-11-27 R_AddCullGroup (6 lines: retail loads sortGroup before data in the inlined R_AddWorldSurfaceDirect): sortGroup temp (int+2048 / unsigned): inert.
2026-11-27 'NULL device' order (retail before static/dummy): R_DDEnumCallback moved above R_VideoMemoryForDevice; dead literal moved into R_VideoMemoryForDevice (desc = lpGUID ? "" : "NULL device"): literal still lands after dummy every time. A dead literal is emitted after the TU's live strings regardless of function; retail's must be live (or dropped late) in a function compiled before R_DrasticVideoMemoryForDevice.
2026-11-27 'NULL device': live extern helper returning the literal (placed first in TU): still after dummy, and the helper is kept (.text +0x10). String order here is not first-compile order of the user function. Reverted.
2026-11-27 'NULL device' landed: if (0) R_DDEnumCallback(0, "NULL device", ...) stand-in in R_VideoMemory after the first R_VideoMemoryForDevice call. Release 1825670 -> 1825700, .text exact.
2026-11-27 0.125 pool via the NULL-device lever: if (0) PointInCircleFromUniformDeviates(0.125f, ...) in XSurfaceGetVerts reshuffles the pool (new call edge, 0.125 still last); if (0) RB_SetMaterialTime(0.125f) and if (0) FastSinCos(0.125f, ...) in RB_SetMaterialTime: pool unchanged. String literals survive if (0) (emitted by the front end); float constants do not (pooled at code generation).
2026-11-27 10/0.000977 pool pair: retail users are the same 3 functions as ours (ImageList_f both, TessCylinder/Dx7 0.000977, LoadPassShader 10) and ImageList_f code is identical. dfs F: ImageList_f 1662, LoadPassShader 1763, RB_TessCylinder 2001. Our ImageList_f allocates 10 before 0.000977, so retail must compile a TessCylinder copy (0.000977) before ImageList_f. Needs TessCylinder ~340 F slots earlier; not attempted.
2026-11-27 10/0.000977 pair: if (0) RB_TessEntity(0) stand-in in R_ImageList_f (RB_TessCylinder is static): .text +0x10, pool shifts, so 1029665. Reverted.
2026-11-27 10/0.000977 pair: if (0) RB_DrawSun(0) stand-ins in R_ImageList_f and Material_LoadPassShader (push both after RB_TessCylinder): .text +0x40, so 875989. Reverted.
2026-11-27 RB_SetPixelShaderArguments (lea esi/edi order for the RB_GetCodeImage call): samplerState/image declaration swap, state pointer temp: inert.
2026-11-27 RB_SetShadowCookieCmd (2 lines: retail stores fade [3] before the zero [0]): explicit [3]-first stores = int copy (4 lines); +0.0f, reread [3], Vector4Set: inert; fade local hoisted: 29; arithmetic: 7.
2026-11-27 R_DpvsPlaneSetDistAndSides (10005c50, 6 lines: element-0 operand swap + store slot): running-sum dot in retail term order fixes the store slot (4 lines, probe), but the inline is used elsewhere: full build .text -0x20. Operand spelling / coeffs local: same 4; split d+d0: 12. Reverted.
2026-11-28 R_AddBevelPlanes R_UnprojectPoint as running sums in retail term order (y*m[1][k]; += x*m[0][k]; += m[3][k]): unrolled unproject now identical to retail for 83 lines, but the 4th iteration's stack slots are 8 off (retail pushes R_GetSidePlaneNormals args early) and VectorScale differs; 85 lines, release 1825700 -> 1825556. Reverted.
2026-11-28 R_AddBevelPlanes on top of the running sums: VectorCopy -> memcpy (retail keeps bevelVerts[0][0] with fst, copies late; ours 1072 B, 104 lines); copy inside the loop at index 0: 87. Retail pushes the R_GetSidePlaneNormals args (bevelNormals, 4) during the 4th iteration; not reproduced. Reverted.
2026-11-28 R_NearestPointOnWinding (8 lines, element-1 operand swap in both loops): running-sum distance in retail order (p2*q2; += p0*q0; += q1*p1; += q3): 78 lines, worse. Reverted.
2026-11-28 R_CopyCubemapShot disp-0 store: offset[targa + 18], size_t sum cast, offset[source], (targa+18)[offset] = *(source+offset): all 2 lines.
2026-11-28 PINNED: RB_SetFilterConstants writes the filter taps to code constants 35+index (retail immediates 0x1072dc10.., backEnd+0x210 with the +0x20 src bias); row 33 is the bloom constant. Was 33. RB_SetFilterConstants exact, release 1825700 -> 1825708.
2026-11-28 RB_TessSunBillboard (78 lines at 1003b0c0; retail loads m[0][c] before m[2][c], and m[2][3] before m[1][3]; frame 0x64 vs 0x5c): swapped spelling inert; running sums in the loop or unrolled: 86-110, bigger. Dead pad locals drop. Not landed.
2026-11-28 screenshot counter: retail R_ScreenShotCmd uses 1076a834 (function-static slot after q_shared; Mac R_ScreenshotCommand::lastNumber) and leaves 10696bcc after cubeShotGlob unreferenced. Function-local static lands at 1076a868 (F order, after r_model statics): worse. Counter mapped to the q_shared stand-in + 'r_screenshotUnknown' 4-byte stand-in at 10696bcc: release 1825708 -> 1825720.
2026-11-28 PINNED: retail 1003de10/13 is RB_GetActiveWorldMatrix (Mac name, rb_state, before RB_ChangedWorldMatrix), returning &codeMatrixStack[level].world; was an invented RB_GetActiveCodeMatrices copy. Now exact; the struct accessor is a macro. Release 1825720 -> 1825721.
2026-11-28 R_IsShadowReceiverOutside (16 lines: retail biases the plane pointer +4, ours +8): operand order, planes + i, planes[i] everywhere, pointer walk, coeffs local: all 16; running first term: 25.
2026-11-28 RB_GaussianFilterImage (16 lines, inlined RB_VirtualToSceneRadius scheduling + pingPong/finalTarget store slots): pingPong store order swap inert.
2026-11-28 R_PointLightRanksBefore (43 lines): retail returns in eax (mov eax,1) and tests ah,0x41/jp with the operands loaded in the other order; frame 0x20 vs 0x1c (retail keeps both deltas + both radii in 8 slots). int return: probe 56 lines (from 60) but release 1825721 -> 1825709 (callers change). Reversed comparison, single delta, delta decl order, Vec3DistanceSq: no help. Reverted.
2026-11-28 R_WaterHkt (46 lines): retail's inner loop is m = -M/2 .. M/2 (signed /2 cdq/sar on +0xc), not 0..M. With that bound: 12 lines, but ours caches N in ebp and pads the inner loop head (jmp + 9 B align), 263 B > 256 slot. Decl orders, -(N/2), do/while inner: same. Not landed; the bound is PINNED for a later set.
2026-11-28 R_LoadOccluders (127 lines; retail biases 'in' by +0xc and keeps in/remaining in stack slots): indexed for loop with in = &base[occluderIndex]: 189 lines, 602 B. Reverted.
2026-11-28 R_WaterHkt with the -M/2 bound: N / -2, -(int)(N/2), time local: same 12 lines / 263 B.
2026-11-28 R_AddModelRefEntity (6 lines: retail computes the sceneEnt index during the scale test): sceneEnt before the scale test: 10; ent->scale test: 6 (same).
2026-11-28 Material_LoadPassDx9 / Material_LoadPassDx7 exact: each step as its own 'if (!step) return 0;' then 'return 1;' (retail puts the shared fail block right after the first test). Release 1825721 -> 1826065.
2026-11-28 Material_LoadPassStageDx7 exact with the tail as 'if (!f) return false; return true;' (+6, 1826071). The '!= 0' tail is also exact in probe but grows .text +0x10 in the full build.
2026-11-28 Material_LoadPassSamplerDx7 tail as 'if (!Com_MatchToken(...)) return 0; return 1;' makes Material_LoadPassSamplersDx7 exact (+176, 1826247).
2026-11-28 Material_LoadTechniqueDx9 (141 lines, retail frame 4 B smaller, name not kept in ebp): extra name local, Com_MatchToken for '}': no change.
2026-11-28 jpeg_memory_src: bytes_in_buffer stored after term_source (retail order) -> +41, 1826288.
2026-11-28 Material_LoadTechniqueDx9 name kept in ebp (retail reloads arg): volatile name copy 124 lines but 610 B; if(0) name reassign inert.
2026-11-28 Com_Filter: equality compares as toupper(*name) ==/!= toupper(*filter) fixes the cmp operand order (+2, 1826290). Swapping the range test is worse. Left: ours reuses *filter from al and calls toupper on it first; retail calls on *name first. probe.sh needs the TU arg universal/com_shared.cpp for universal files.
2026-11-28 Com_Filter upperName temps (name's toupper first, matching retail call order): call order exact but found/upper registers swap (ebp/edi), 1826286 < 1826290. Reverted.
2026-11-28 VectorRotate (1005df90/288, 12 lines: s/c stack slots swapped): s,c / c,s / before dAngle / one line decl: all inert.
2026-11-28 Material_SetPassShaderArguments (8 lines: COM vtable in edx vs retail ecx, arg regs): args local before the *arguments store: inert.
2026-11-28 R_AddStaticModelWithCull (18 diff lines: viewCount/dvar reg swap, stackLevel push reg): scene.viewCount direct in cull store: inert.
2026-11-28 R_SkinStaticModelCachedCmd (28 probe lines: retail loads cached/baseVert after the renderer test): skinCmd->cached re-read 73; cached->xsurf re-read 49. Reverted.
2026-11-28 R_AddWorldSurfacesAndSky (retail push ecx + unmerged add esp): #pragma optimize g/s/t/y off, dead float local address in if(0), self-address stand-in: none gives the frame (5/12/5/5/16 lines).
2026-11-28 R_FilterStaticModelIntoCells_r (42 probe lines: node/mins esi/edi swap, localMins copy loads [2] first in retail): explicit [2],[0],[1] copy 48; node local copy 42. Reverted.
2026-11-28 RB_SetVertexData exact: lock flags test re-reads dx.dynamicVertexBuffer->used instead of the offset local (retail keeps offset in ecx). Release 1826290 -> 1826446. unsigned offset: inert.
2026-11-28 RB_DrawTextInSpace (26 probe lines: retail puts the glyph int->float temps in dead param slots org/xPixelStep/yPixelStep, ours in frame 0x14..0x1c): pos/width/height hoisted, explicit store into dead 'org' param: inert.
2026-11-28 RB_DrawTextQuad: index as 'int index = (unsigned short)tess.indexCount' (retail movzx from si; size 0x1ba -> 0x1b8) + running sums z1/z2/z3/y2 and y1 as its own statement. Release 1826446 -> 1826743. Left: vertex1/2 y loads org before width (spelling, += order inert).
2026-11-28 RB_DrawFrameColorDebug: zero bytes stored before the 255s for colors 1-3 (zero register freed like retail): release 1826743 -> 1826867. Color 1 still wants 255s first with zero in ecx; 4 permutations tried (18/26).
2026-11-28 RB_ApplyGlowFilter (6 lines, x87 sched around the sourceImage store): finalTarget after pingPongs 6; sourceImage before RB_VirtualToSceneRadius 24. Reverted.
2026-11-28 R_AddStaticModelDirect (13 lines: retail copies entIndex to edx for the entities imul; ours imuls eax in place, 1 B short): ent pointer local before sceneEnt in R_PUBLISH_STATIC_MODEL: inert.
2026-11-28 Material_CreateShader exact: retail clears FP exceptions with an inline fnclex, not a _clearfp call (__asm fnclex; ieee87.obj stays linked via _controlfp). Release 1826867 -> 1827328.
2026-11-28 Material_ParseShaderArguments (24 probe lines: usedCount slot reload before the techFlags or, then ecx/edx rotation): argument pointer local for the sampler test: inert.
2026-11-28 R_AddWorldSurfaceDirect (sortGroup before data load): sortKey + material locals: inert.
2026-11-28 RB_SetShadowCookieCmd (2 lines: retail stores codeConsts[45][3]=fade via fld/fstp before the zeros): explicit [3]-first stores turn the fade copy into mov (4 lines); float temps same. Reverted.
2026-11-28 RB_PackGridKey (uncalled copy, retail x in edx, y in eax): params swapped to (y, x, z): identical (regs follow use, not param order).
2026-11-28 R_SkinCachedVerticesForRenderer (12 probe lines: retail loads the shared src arg before the dvar, dvar in ebx): dx9 branch first (!= 2): 38. Reverted.
2026-11-28 Material_LoadPassSamplerDx7 '!= 0' last step: fn exact in probe, but release 1827328 -> 1827152 (LoadPassSamplersDx7 loses its match). Reverted; keep the if/return 1 tail.
2026-11-28 R_DumpSceneEntities (retail reuses edi=sceneEnt for the u loads): ent/sceneEnt declared in the loop body: inert.
2026-11-28 RB_TessXModelSkinnedCached (16 lines, +1 B: retail renderer+stride share edi, eax for the backEndData load): single stride var, buffer re-read: inert.
2026-11-28 R_GetConsoleIcon int entry (vs unsigned short): inert in probe.
2026-11-28 RB_TessSunBillboard running sums m0,m2 then +m1 (retail reloc order): 0x278 vs 0x244, 124 lines. Reverted.
2026-11-28 r_outdoor: retail .rdata 101903a4 holds an unreferenced 1.0f right after outdoorMapSize; labelled extern const placeholder fills it. Release 1827328 -> 1827330 (.rdata now only the pool).
2026-11-28 R_SkinXSurfaceBlendedDx7: separate Dx7 blend helper with [2] term first: probe 20 -> 8 lines, but full build .text +0x70 (so 878739). Reverted.
2026-11-28 R_AddXModelSurfaces (48 probe lines: ent/surface ebx/ebp swap): surface decl before ent: inert; ent inlined at the debug-string use: 0x112, 84. Reverted.
2026-11-28 R_LoadMiscModel (28 probe lines, stack slots: ground/origin/model coloring): hoisting angles/scale/ground/sunVisibility/colors to the top, origin before model: all inert.
2026-11-28 R_EnumerateDisplayModes (26 probe lines, count/pointer slots 0x14/0x18 swapped): refreshCount zeroed first 34; refresh-rate call before resolution 91. Reverted.
2026-11-28 R_SkinXSurfaceSkinned (bones, modelSurface) retest: .text -0x10 (R_ProcessFrontendCmdInternal 192 -> 176, loses its ebx/ecx frame), Skinned itself 53 -> 112, CmdSurface 4 -> 26. Reverted.
2026-11-28 R_VisitPortals exact: build the hull pool free list on a local, publish nextFreeHullPoints after the loop (retail stores the global late). Release 1827330 -> 1827590.
2026-11-28 R_LoadOccluders rgl.occluders publish after the loop 150 / right after its alloc 142 (base 131). Reverted.
2026-11-28 Image_Register retest of 'image = Image_Alloc; if (!Load) image = 0': probe 29 -> 16 lines, full build .text +0x10 again. Reverted.
2026-11-28 R_AddWorldSurfaceWithCull: tris pointer local read straight from rgp.world->surfaces[i] (no surf local): probe 23 -> 18, release 1827590 -> 1827612. Left: inlined Direct sortGroup/data order.
2026-11-28 R_AddWorldSurfaceDirect args indexed rgp.world->surfaces[i] per field: Direct 6 (same), WithCull 18 -> 20. Reverted.
2026-11-28 R_AddWorldSurfaceDirect sortGroup+data read into locals before the surf pointer: Direct/CullGroup both 6 (inert).
2026-11-28 R_AddShadowReceivers (30 probe lines, ecx/edx rotations): techniqueSet local: inert.
2026-11-28 XSurfaceOptimizeRigid: byte size in an 'int size' local before CreateVertexBuffer: probe 42 -> 20, release 1827612 -> 1827624.
2026-11-28 R_SkinXModelCmdSurface Skinned arg via surface ptr: inert (probe 3).
2026-11-28 R_BuildLightmapMergability (retail frame 0xf40, ours 0xf44): drop maxCount local (chained assign, or wide then high=wide): probe 101 -> 322/332. Reverted.
2026-11-28 R_PreSkinXSurface needed = vertCount * stride (swap, vertCount local): inert (20).
2026-11-28 R_BuildShadowCookieList exits: both early exits as break + 'if (i == 24) change = -1' + else-if weightCap: 4 lines but 0x1a4 (> 0x1a0 slot; only extra is cmp esi,24/jne). In-loop '++i == 24 {change=-1; break;}': 60. overCap label after loop: 28. Not landed; lead: drop the i==24 test while keeping the break layout.
2026-11-28 R_BuildShadowCookieList EXACT: early exits as break, the -1 store in the loop condition 'i != 24 || (change = -1, false)', 'else if (change < 0)'. Release 1827624 -> 1827984. Lever: a store retail does only on the loop exit edge = comma in the for condition.
2026-11-28 R_DpvsPlaneSetDist DotProduct(coeffs, point): inert.
2026-11-28 R_RecoverLostDevice note: retail's jmp+pad join after inlined FinishLoadingModels is an aligned label (loop-head style).
2026-11-28 RB_GenerateGaussianFilterChain: radius test as while condition + bottom break (13, same), 2D call with dstRes[] (13), with curPass (17, 0x20c). Reverted.
2026-11-28 RB_DrawRawSurface swizzle decl alpha, blue, green, red retest on current base: probe 4, release 1827984 -> 1827995 (11-26 loss gone). Kept.
2026-11-28 R_HashAssetName char local retest: release 1827995 -> 1827870. Reverted.
2026-11-28 R_LoadPortals out->plane direct retest: release 1827995 -> 1827950. Reverted.
2026-11-28 Material_PreloadShaderText count assigned inside the alloc arg: inert (24); residue is a whole-function eax/ecx/edx rotation.
2026-11-28 RB_TessCylinder/Dx7 center[1..2] as endpos + origin: inert.
2026-11-28 R_SetShadowViewParms max/min slots (12): projected[2] with max = [1] (24), maxs/axis/mins and mins/axis/maxs decl orders, both before axis: inert. Slot order is not decl order here.
2026-11-28 RB_ExecuteRenderCommands touchImages as unsigned char/Bool copy (33, 0x251) and bool copy (13 = base). Retail carries al=1 from the deviceLost store into touchImages.
2026-11-28 RB_TessXModelSkinnedCached renderer local (16, same), ternary per use (85, 0x13f). Reverted.
2026-11-28 R_HashAssetName char local: fixes only R_ShutdownImages' inlined copy and breaks 9 other hash users (Image_FindExisting, Material_Find*Slot, HashName1024...). ShutdownImages likely inlines a different hash spelling; R_HashAssetName itself stays.
2026-11-28 R_LoadOccluders (retail biases in by +0xc and enters the loop by jmp): for-loop counter form 133 (base 131), indexed out/in per iteration 231 (0x257). Reverted.
2026-11-28 R_DrawShadowCookies retest direct matrix pointer: probe 107 (0x33a); + 'i != count' 103; clearColor non-const / element stores before the section call: 103. Retail pushes ebx only around the loop (pop right after) and uses immediates after it; ours keeps ebx = 0 for the inlined tail. Not landed.
2026-11-28 R_DrawShadowCookies guarded do/while + direct pointer: 140 (0x2b4, tail inlining lost).
2026-11-28 RB_SunSpriteScreenFraction clip[3] running sum retest: probe 8, release 1827995 -> 1827994. Reverted (3rd time; do not retry).
2026-11-28 RB_ParticleCloudOriginsMatch SIB order [ecx+esi] (2 lines): index[a], *(b+index), -(b-a): 2/2/5; offset pointer walk: 16. Reverted.
2026-11-28 R_WaterHkt -M/2 bound retest: 12 lines / 0x108 (slot 0x100); + wTerm local: 20. Retail reloads water->N for the second /2 (no ebp cache) and enters the inner loop without the jmp+pad.
2026-11-28 XSurfaceOptimizeRigid size spellings (vertCount local, stride local, size *= stride, UINT size): all 20.
2026-11-28 R_AddWorldSurfacesAndSky #pragma optimize("p", off): inert (5). Same unmerged-pop + extra slot shape as R_CreateShadowCookie.
2026-11-28 Material_InitRawMaterial push esi: Material_RegisterRawMaterial non-static: release unchanged (inert).
2026-11-28 R_GetConsoleIcon (0x124 vs 0x135; retail keeps case 19 as its own block, spills value to a param slot, no loop-head pad): case 19 horzFlip first 98 (0x114); entry local dropped 167 (0x257). Reverted.
2026-11-28 Material_LoadPassVertexDecl: 'for (int count = 0; count < 16; ++count)' + warning arg literal 16 + volatile token: probe 76 -> 49 (0x241, slot ok; no-volatile 30 but 0x23b), release 1827995 -> 1827990. Reverted. Without volatile the frame is retail (0x2c).
2026-11-28 R_SkinXModel (retail walks surfBuffer with a pointer, lea esi,[esp+0xc0]; esi += bytes): pointer + size 201, pointer only + size = pos - buf 214 (base 119). Reverted.
2026-11-28 RB_DrawLines3D depth-bit RMW (retail computes old&mask once, copies, ors 2): cleared local via volatile ptr 92 (0x52e), cleared from material + volatile stores 114, + set local 112. Reverted.
2026-11-28 RB_DrawLines3D non-volatile '&= ~0xe' + helper/explicit '| 2': dead store eliminated (232). Volatile needed; retail copies the cleared value to a 2nd reg.
2026-11-28 R_FrustumClipPlanes IV bias (retail sides walk +8, ours +0xc): 'const float *side = sides[i]' local: 68 -> 64, bias unchanged. Reverted.
2026-11-28 R_PortalClipPlanes forceBevels if/else swapped (retail places the FORCE arm out of line): inert (282).
2026-11-28 R_OccluderBehindPlane normal local retest: probe exact, release 1827995 -> 1827993. Reverted (2nd time).
2026-11-28 R_PointLightRanksBefore both deltas before both dists: frame 0x28 (retail 0x20, ours 0x1c), 66 lines. Reverted.
2026-11-28 R_CreateOccluderEdgePlane first branch back to Vec3Cross(delta1, delta0, coeffs): retail size 0x16a, probe 39 -> 32, release 1827995 -> 1828137.
2026-11-28 R_CreateOccluderEdgePlane coeffs[3] parenthesizations (6 forms: 30-32 lines; retail dot order y,x,z): best 'v2c2 + (v0c0 + c1v1)' release 1828137 -> 1828132. Running sum: 0x17e. Reverted.
2026-11-28 R_SkinCachedVerticesDx7: retail normal terms decoded as out0 x,z,y / out1 y,x,z / out2 y,x,z; spelled-out sums in that order with float x,y,z locals: 82 -> 92 (frame still 0x364). Reverted.
2026-11-28 R_AddAabbTreeSurfaces_r childLevel = stackLevel + 1 local in the cull branch: probe 53 -> 39, release 1828137 -> 1828124. Reverted. Indexed startSurfIndex + i: 0x1ac. 
2026-11-28 R_GetConsoleIcon entry decode (retail xor ecx/mov cx, movzx cx, shr 8): switch((byte)(entry>>8)) gives retail's xor/mov cx load but movzx ch (65, 0x13c); (byte)entry value 80; int entry & 255 64 (0x124); byte value 111; entry/256 76; byte value + byte switch 71 (0x138). push ecx frame slot + loop pad unchanged in all. Reverted.
2026-11-28 RB_DrawLines2D walker (retail IV = &verts[2i].color, passed as 'mov ecx, ebx'; ours IV v1.xyz[2] +0x18, color via lea): v = &verts[2i] local, extra color0 local: inert (101).
2026-11-28 MATCH RB_ProjectParticleCloudAxis: 'float up[2] = { viewUp[1], viewUp[0] * -1.0f }; axis[0] = up[0]; axis[1] = up[1];' gives retail's x87 copy of viewUp[1] (fld y, fld x, fmul, fxch, two fstp); volatile radius stand-in removed. Release 1828137 -> 1828237. Scalar locals (any order) or casts keep the int copy.
2026-11-28 RB_UpdateViewportConstants array-initializer lever (half/offset/center as 'float x[2] = {...}' then copied): all 61, frame 0x28. Reverted.
2026-11-28 FresnelTerm (retail pops the two dead x87 values with fxch st(2); fstp st(1); fstp st(0)): clamp forms (no else, reversed, else-if tail, reversed tail), reflectance forms (rp first, *0.5 fused, 0.5*), angle order (diff first 20, rp first 13, refracted+incident): none fix, best stays 3. Reverted.
2026-11-28 R_WaterHkt (-M/2 inner bound base, 12 lines/0x108): -(x/2) vs -x/2 on both loops, guarded do-while outer, guarded do-while inner: all identical (ours CSEs the outer N load into ebp, retail reloads it for the first test). Reverted.
2026-11-28 XSurfaceOptimizeRigid stride product (retail loads vertCount before the setne, same in R_PreSkinXSurface and RB_TessXModelSkinnedCached): stride-first product, inline R_DynamicVertexSize() helper either order: identical (20). Reverted.
2026-11-28 Image_GenerateCubemapFunction direction copy (retail: rowBase0/1 via x87 held across the rowOffset fild, rowBase2 via int to direction2, then += ): any form without the CubemapVec3 struct copy drops to 0x302/160 (init array, VectorCopy, VectorMA, explicit sums, start[2] + int copy); struct copy with non-volatile rowOffset = retail size 0x312 but 152 (faceAxis slots move). Base 104. Reverted.
2026-11-28 R_GenerateSceneCommands EXACT: R_SceneDynamicShadowsEnabled as 'if (== 2) return 0; if (sc_enable) return 1; return 0;' (retail jne/xor/jmp arm, standalone still exact) + R_ScenePointLightsEnabled returns int (drops setne/test cl; standalone copy 0x18 vs 0x1d now). Release 1828237 -> 1828509.
2026-11-28 R_ScenePointLightsEnabled back to bool + ternary lightCount in the caller: caller 44 lines (0x17e). Kept the int-return form (caller exact, standalone 0x18/0x1d).
2026-11-28 RB_RenderDrawSurfList RB_HasTechnique (ours setne+test after techniques[] load): int return 343 (0x4c9), pointer return 343, test inline in caller 326 but 0x498. Base 333 (0x4c5). Reverted.
2026-11-28 RB_ExecuteRenderCommands touchImages (retail forwards al=1 from the deviceLost store, reloads only on the not-lost path): Bool = deviceLost direct 33, bool != 0 13 (=base), byte cast 33, touch local set with the store 0x2a5, 'if (touch) touch = 1' 13-ish. Reverted.
2026-11-28 R_LoadWorldInternal 6 B short: second memset(&rgl) zero lives in ecx in retail (6 B stores), ours eax (A3 5 B stores); everything else is same-size. rgl = r_globals_load_t(), local cleared copy, Com_Memset: all 0x4ee/146 (5 zero regs). Reverted.
2026-11-28 R_DrawConsoleText fontHeight declared in the icon block (retail frame 0x42c): frame matches, 95 -> 85 probe, but 0x1dd (loses retail's loop-head pad) so .text -0x10, release 832039. Reverted.
2026-11-28 Material_ParseRuleSetCondition default arm (retail test/setne al then test al/setne cl/dec/and 2; ours neg/sbb): bool local + ternary/cast/(matched != 0)/b ? 1 : 0, direct ternary: 26-27 (base 27); (int)bool cast 0x14a. Reverted.
2026-11-28 R_PreSkinXSurface needed = vertCount * stride (swapped, both sites): identical (20).
2026-11-28 Material_InitRawMaterial/Material_Init extra push esi / push ecx: retail standalone uses no esi either, so the save comes from our LTCG clobber set of Material_Register (via RegisterRawMaterial), not this body. Not probed further.
2026-11-28 R_FinishLoadingAabbTrees_r child (retail fcomp [edi+eax], lea after): children + i, byte-offset cast: identical (6); child computed before the recursive call: 71. Reverted.
2026-11-28 RB_TessCylinderDx7 center (retail origin-first in all 3, ours only [0]): axis loop either operand order: all 3 endpos-first (80). Reverted. RB_TessCylinder (same source) gets all 3 right, so the cause is elsewhere in Dx7.
2026-11-28 RB_TessCylinder center (base 48): VectorAdd+VectorScale 0x3f9, halves summed 52, origin/endpos pointer locals 52. Reverted.
2026-11-28 R_SkinCachedVertices AxisTransformVector args (base 80, y/z/x temps): init-array copies 172, direct in->v[i] args 124. Reverted.
2026-11-28 MATCH R_ScenePointLightsEnabled + caller: bool with 'if (limit) return true; return false;' keeps R_GenerateSceneCommands exact and the 10024c60 copy exact. Release 1828509 -> 1828516.
2026-11-28 RB_HasTechnique if-form (lever from scene helpers): RDSL probe 333 -> 317 but release 1828516 -> 1828051 (other users shift). Reverted.
2026-11-28 RB_TessSunBillboard offset[3] initializer: inert (102).
2026-11-28 bool if-form lever on Material_RegisterWaterImage (Fixup 228 -> 340, copy 4 lines) and Material_FinishLoadingTexdef (inert): reverted.
2026-11-28 R_DownsamplePixelData: retail keeps 3 I_fround bias doubles (0x28/0x30/0x38), ours 2 (frame -8); color * colorScale operand order inert (148).
2026-11-28 R_TransformRigidVertexDx7 greedy per-term operand swap (all d = / d += terms): every swap inert (48); MSVC canonicalizes the fmul operand order here.
2026-11-28 R_TransformRigidVertexDx7 per-element term permutations: probe 48 -> 36 (normal x/z, position x reordered) but release 1828516 -> 1828504. Reverted.
2026-11-28 MATCH RB_PackGridKey: low byte as (byte)(4 * (4 * (4 * x | y & 3) | z & 3)) (multiply form, not shifts) -> exact 0x3a. Release 1828516 -> 1828565.
2026-11-28 R_DpvsPlaneSetDist term order ((p2c2+p1c1)+c0p0): SetDistAndSides copy 6 -> 4 but release 1828565 -> 1828232 (inlined users). Reverted.
2026-11-28 R_SkinXSurfaceSkinned params swapped (bones, surface) for retail eax=bone/edx=cursor in R_SkinXModelCmdSurface: copy 3 -> 26 lines, Skinned unchanged 112. Reverted.
2026-11-28 R_NearestPointOnWinding loop distance DotProduct(points[i], plane): inert (14); expanded mixed-order terms 0x2a8 (200). Reverted.
2026-11-28 R_DownsampleMipMapBilinear (retail eax=dst, ours eax=srcHeight; callers R_WaterMipmaps show it): dstPos/srcPos init swap 66, nested width/height early-out 64 (base 64). Reverted.
2026-11-28 R_GetIgnorePrecacheErrors bool if-form: release 1828565 -> 1828550. Reverted.
2026-11-28 R_BuildLightmapMergability used[] = {0} 121, used decl before coupling call inert (101). Reverted.
2026-11-28 Image_CountMipmapsForFile (in Image_LoadWavelet): count before flags test, dimension *= 2, dimension = count: all inert (125).
2026-11-28 R_BlendSkinPosition z term first (axis[2]*in[2] then axis[1]*in[1]) in the shared helper: BlendedDx7 18 -> 8 lines, .text exact, release unchanged 1828565. Kept (closer). x operand swap inert. Left: ecx spill slot order + lea edx sched + x fmul order.
2026-11-28 R_TransformRigidVertex: retail convention eax=bone ecx=out edi=normal esi=binormal, stack position then tangent; ours keeps bone+normal on the stack (both copy and Rigid/Blended callers). Retail term order transcribed: 130 -> 172; xyzw-first statement order 168. Callers unchanged (15). Reverted.
2026-11-28 R_TransformRigidVertex param order (binormal, bone, normal, out, position, tangent): Rigid caller back to retail size 0x8f (16 lines), release 1828565 -> 1828611. Kept. position/tangent first: 0x8f/18; original order 0x8d/15.
2026-11-28 R_TransformRigidVertex order (bone, position, normal, tangent, binormal, out) from a 50-order sample: Rigid 14, Blended 21, release 1828611 -> 1828667. Kept.
2026-11-28 R_TransformRigidVertexDx7 order (position, bone, normal, out) from a full 24-order sweep: BlendedDx7 8 -> 6, release 1828667 -> 1828674. Kept.
2026-11-28 R_SkinXModelSurface all 6 param orders: caller R_SkinRigidXModelCmd inert (4). 3-param helpers keep all params in registers.
2026-11-28 R_SkinRigidSurface 41 param orders: inert in both callers (25/3).
2026-11-28 R_GetConsoleIcon 36 param orders: original order best for R_DrawConsoleText. Reverted.
2026-11-28 R_TransformRigidVertex second 35-order sample: none beats the kept order (all ties at 35).
2026-11-28 R_CellSurfaces 31 param orders: original best (50). Reverted.
2026-11-28 R_LerpMarkPoints all 24 param orders: R_MarkFragments inert (303).
2026-11-28 RB_GaussianFilterImage RB_VirtualToSceneRadius call moved after the filter stores: 15 -> 37 (0xb5). Reverted.
2026-11-28 RB_VirtualToSceneRadius scale local / radius-first product: GaussianFilterImage 15 -> 16. Reverted.
2026-11-28 RB_ParticleCloudOriginsMatch (retail [ecx+esi] vs ours [esi+ecx]): *(a+i)/index[a] inert (2), negated difference 0x3e, pointer walk 0x3c. Reverted.
2026-11-28 RB_BuildSprite viewParms load after the cosine fmul: radius*cosine, inline scale arg, axis1 local: all inert (2).
2026-11-28 R_AddResolution all 24 param orders: R_EnumerateDisplayModes inert (26; helper inlined).
2026-11-28 R_CombineLightmapsForDx7 24 param orders: best (height, sunColor, width, images) R_LoadLightmaps 377 -> 375, release unchanged 1828674. Reverted.
2026-11-28 RB_TessXModelSkinnedCached stride forms (!= 2 ? 64 : 36 -> 22, if-assign -> 0x266, sizeof arms -> 16; base 9). Reverted.
2026-11-28 R_CopyLightmap (34 lines; retail computes bpp*srcWidth*(h*tileY*tilesWide+tileX) with dstImage added last): 4 offset spellings and loop operand order all inert (34).
2026-11-28 R_LoadNodesAndLeafs child pointer as split ternary (&nodes[a] : &nodes[b]): 64 -> 79 (0x16f). Reverted.
2026-11-28 R_LoadNodesAndLeafs front child as if (child < 0) child = ...: inert (64).
2026-11-28 R_AddDrawSurf param order (surface, entIndex, material, lmapIndex) from a full 24-order release sweep: 1828674 -> 1828906. Kept. Probe builds fail on this cross-TU signature change, so sweep with release builds.
2026-11-28 Material_ParseArrayOffset 23 param orders (release): none beats 1828906.
2026-11-28 R_SkinCachedVertices 39 sampled param orders (release): best 1828900 < 1828906. Reverted.
2026-11-28 R_SkinCachedVerticesDx7 param order (vertCount, src, smodelIndex, baseVert, axis, normalAxis, material, out) from 39 samples: 1828906 -> 1828912. Kept.
2026-11-28 R_TransformRigidVertexDx7 pointer locals (axis, normal, both): inert (44).
2026-11-28 RB_GenerateGaussianFilter2D 39 / R_PreSkinStaticSurface 39 sampled param orders (release): none beats 1828912.
2026-11-28 R_ProjectPortal 24 / R_AddBevelPlanes 39 param orders (release): none beats 1828912.
2026-11-28 R_AddDebugLine / R_AddDebugBox all param orders (release): none beats 1828912.
2026-11-28 Image_UploadData 39 param orders (release): none beats 1828912.
2026-11-28 RB_DrawLines3D 23 param orders (release): best 1828866 < 1828912.
2026-11-28 R_GetSurfaceData 39 param orders (release): none beats 1828912.
2026-11-28 R_FilterStaticModelIntoCells_r 39 / R_AddAabbTreeSurfaces_r 23 param orders (release): none beats 1828912.
2026-11-28 R_AddMarkFragment param order (5,0,3,2,1,4): 1828912 -> 1828913. Kept. R_GetMarkFragmentBounds 39 orders: none better.
2026-11-28 R_LinkEntityToCell 23 / R_TransformBoundsCorners 23 param orders (release): none beats 1828913.
2026-11-28 R_ChopPolyBehindPlane / RB_CalcSunBlindGlare / R_GetConsoleString param orders (release): none beats 1828913.
2026-11-29 param-order sweeps (release) on Material_FindShaderSlot, Material_ValidatePassArguments, RB_AddQuadStamp/Dx7, RB_AddLine/Dx7: none beats 1828913 (AddLine orders grow .text).
2026-11-29 Re-sweep: R_TransformRigidVertex order (0,1,2,4,5,3) relative to the kept one: 1828913 -> 1828914. Kept. R_AddDrawSurf re-sweep: kept order still best.
2026-11-29 Re-sweep: R_TransformRigidVertexDx7 (0,2,3,1) relative: 1828914 -> 1828928. Kept. SkinCachedVerticesDx7 re-sweep: kept order best.
2026-11-29 Second re-sweep of R_TransformRigidVertex and R_AddMarkFragment: kept orders best (1828928). Param-order lever converged.
2026-11-29 skin param sweeps: R_SkinXSurfaceRigid (bones, boneOffset, surface, out) +210 (1829138, landed f3da131c). RigidDx7 same order alone also 1829138 but nothing on top of Rigid; Blended/BlendedDx7/Skinned: no gain.
2026-11-29 R_PortalClipPlanes: Kisak bevel flags (forceBevels = !normal || bevelsOnly; useBevel = force || bevels > 0) +69 (1829207, landed). R_SetDpvsPlaneSides call for the side bytes: inert.
2026-11-29 RB_RenderDrawSurfList all 24 param orders: no gain (best = base).
2026-11-29 R_MarkFragments opencod2 shape: normals[5] = -normals[4] -> so 864646 (size shift); early 'if (surfCount <= 0) return 0' -> 864638. Both reverted.

## 1.3 (gfx/13, 2026-11-29)
- REF_API_VERSION 60 alone: 0 B (offsets still shifted by the missing critical-section init). Kept, it is PINNED.
- Sys_CreateThread int -> bool: +3 B only (R_InitThreads still off by ri base address 101d49c8 vs retail 101d49d8, a bss layout issue).
- 1.3 globals 101d49cc/d0/d1 declared in r_init between ri and dx (as 3 vars, then as one struct): LTCG put them elsewhere, ri stayed at 101d49d0; reverted.
- WARNING: a failed compile leaves the old DLL, so release.sh still prints the old score. Delete the DLL before trusting a score.
- r_glob (1.3 SMP state) defined in r_init before ri, or between ri and dx: always lands at 101d4cd0, ri stays 101d49d0 (retail 101d49d8). Open.
- CRITICAL_SECTION defined in r_init: lands between dx and ri (ri -> 101d49e8), -0.9%. Moved to r_jpeg.cpp (retail address).
- (resolved) r_glob placement: it was never a separate global; it is the tail of 1.3 DxGlobals.
2026-11-29 gfx 1.3: RB_GetLightingAtPoint plain (int) cast (retail _ftol2 at 10036850) kills rb_light inner drift (-80 -> 0); whole-file 49.139 -> 48.339 (rdata shift, kept for structure). RB_SetAnisotropy/RB_GetSamplerFilterModes caps-gated filters (1003dcb0/1003ddb0 PINNED): rb_state inner 32 -> 0, 50.091%. q_parse ScriptErrorDrop/Warning _vsnprintf (push 0x1000 PINNED): q_parse inner 32 -> 0, score flat.
2026-11-29 gfx 1.3: nine thread forwarders in common.cpp (retail 100623e0..10062490): 50.091 -> 49.658, stashed (git stash). Retail has them; recheck after common.obj callers are in place.
2026-11-29 gfx 1.3 RB_DrawSun: retail 1.3 inlines it into RB_DrawSunCmd (1002fda0) and keeps a dead out-of-line copy at 1003c450 (0 callers, eax arg). __forceinline on the rb_sky.cpp definition = LNK2001 unresolved (no body exported). Dropping `static` on RB_QuerySunVisibility/RB_DrawSunSpriteForView: no change (still called, 50.091%). Both reverted.
2026-11-29 RB_TessPoly aligned frame (and esp,-8): retail 1.0 has it too (1003ef30), retail 1.3 does not, so 1.3 changed the source of RB_TessPoly or a callee it inlines.
2026-11-29 gfx 1.3 r_rendercmds frame loops: retail counts down (mov edi,2 / dec edi) with a walking pointer. A GfxBackEndData *data local stepped with ++data in the for gives that form exactly; index form gives a pointer-vs-end compare. R_InitRenderCmds/ShutdownBackendData/ShutdownTempSkinBuffers now match retail; whole-file 50.091 -> 46.709 because they were 16 B short and hid the r_model +16 (gfx-13b lane). Pays when r_model is fixed.
2026-11-29 gfx 1.3 r_init/r_material/r_rendercmds bytes:
- R_IssueRenderCommands: 1.3 ri.Sys_IsMainThread returns bool (test al): matches. R_InitSystems ends with a store of 1 to dx byte 101d49d1 (startedRenderThread slot): matches.
- RB_IsGpuFenceFinished setne/test al: a `bool finished = hr != S_FALSE` local folds away (no change in fn); unrelated LTCG reroll 46.709 -> 46.924 in rb_backend; reverted.
- Material_Register 1.3 tests `found` first and pushes esi only on the load path. Found-first if/return: shape right, esi still pushed in the prologue, 46.723 -> 45.514; reverted.
- Material_InitRawMaterial / Material_Init extra push esi/ecx: our callee choices clobber esi; follows Material_Register.
- R_InitFrameBackendData: only a lea scheduling tie left (commands lea before vs after viewParmCount store).
- 1.3 water alignment: dropping __declspec(noinline) on the r_water helpers under GFX_VERSION 13: inert (still out of line, 36 aligners, 50.965%). Reverted.
- Retail 1.3 has no data/pointer refs to RB_UploadWaterTexture or the water helpers; UploadWaterTexture has 2 direct callers, same as ours. Indirect-call theory ruled out.
- 1.3 water alignment: a 1.3-only RB_UploadWaterTexture prototype at the top of r_water.cpp: inert (36 aligners, 50.965%). Reverted.
- Same bias constant in 1.3 (1019be08 = 2^-30 double), so I_fround form is unchanged; try 2 ruled out.
2026-11-29 gfx 1.3 thread forwarders retried on HEAD 480c43d4+: 46.724 -> 49.483, all nine map to retail 10062410..10062490. Kept; parked branch deleted. R_CreateDevice flags: 'HW + (enabled != 0) * MT' gives setne+lea, one mov eax,ecx copy short of retail (kept). R_EnumerateDisplayModes slot swap and Material_Register late esi save are the same open 1.0 ties (TRIED 4967/5424, 5290).
2026-11-29 gfx 1.3 q_parse: the earlier 'score flat' for _vsnprintf was a stale q_parse.obj (make does not track the -D change). Clean obj: both fns match retail; 49.483 -> 48.025 from downstream offset. Also pass GFX_VERSION to CLFLAGS. Always delete objs whose #if changed when no source dependency fires.
2026-11-29 gfx 1.3 after merging gfx/13b (8f486947, clean rebuild): 49.832%. Internal drift after rb_backend: rb_tess -64 (aligned-frame, gfx-13b), rb_imagefilter -16 (RB_GaussianFilterImage 192 vs retail 176), rb_sky -16 (RB_DrawSun 96 vs 80, eax-arg copy since retail inlines it into RB_DrawSunCmd).
- RB_ApplyFilterPasses: retail 1.3 saves ebx/esi after the passCount test (shrink-wrapped); retail 1.0 and our builds save them up front. Same compiler (Rich: identical tool builds 3077 for 1.0 and 1.3), so a source change.
- /G7 for the 1.3 CFLAGS: identical sha (no effect under /GL). Reverted.
2026-11-29 gfx 1.3 RB_GaussianFilterImage: setting filter.sourceImage before the RB_GenerateGaussianFilterChain call: 192 -> 176 B (= retail size), 49.832 -> 50.970. Bytes still differ (retail keeps sourceImage in esi, stores radiusY into an outgoing arg slot).
- RB_ApplyFilterPasses late ebx/esi saves: guard + do/while gives identical code; pass body as a static helper is not inlined (out-of-line call, 49.550). Both reverted.
2026-11-29 gfx 1.3 zero-drift region ranking (/tmp/rank.sh, normalized objdump vs retail 1.3; /tmp/r10.sh keeps those whose 1.0 build matches retail 1.0): 110 unmatched before rb_backend, only 5 match in 1.0: R_CreateDevice (1 mov left), RB_UploadWaterTexture + R_WaterHeightMap (r_water, gfx-13b lane), Image_RebuildCosinePowerMap, RB_IsGpuFenceFinished. The other 105 carry the same residue in 1.0.
- R_RegisterDvars: 1.3 flags r_lodScale/r_lodBias 0x2080 (was 0x2001), r_lightTweak* 0x2280 (was 0x2200): matches.
- Image_RebuildCosinePowerMap 1.3: frame 0x2000 (ours 0x2004), ebx saved after the renderer test (same late-save class as RB_ApplyFilterPasses). Open.
2026-11-29 gfx 1.3 late-save class, Image_RebuildCosinePowerMap (1000d340): retail 1.0 = ours (0x2004 frame, ebx/esi/edi saved on entry); retail 1.3 has 0x2000, saves esi/edi after the renderer test and pushes ebx right before its first def (mov ebx,0x32), early exit jumps to a pop-free add esp/ret. All callees (RB_UnbindImage, Image_Create2DTexture, Image_BuildSpecularityMap, Image_UploadData) match retail 1.3, so callee clobber sets are not the trigger.
- pixels[] declared after the early return: identical code.
- /Os for all 1.3 TUs: frame-pointer form (push ebp, 0x2008), 9.171%; not it. Reverted.
2026-11-29 gfx 1.3 global flag sweep (~/gfx_tools/g13/flagsweep.sh, clean 1.3 builds; aligner = 83 e4 f8 count, retail 1.3 18, retail 1.0 36):
  none 36 / 50.971%; /arch:SSE 36 / 12.010%; /arch:SSE2 36 / 11.969%; /G5 and /G6 36 / 50.971% (sha identical to none);
  /GS 36 / 39.059% (adds cookies, retail 1.3 has none; Image_RebuildCosinePowerMap still saves on entry);
  /Oi- 49 / 33.951%; /Ob1 39 / 11.393%; /Op 50 / 14.440%; /Op- = none. No flag lowers the aligner count or gives the late saves.
  /Zi off not run (release13.sh pins DBG=1). MSVC 7.1 has no /fp switch.
- Rich 1.0 vs 1.3: all entries equal except (15,3077) 48 -> 49 and (95,3077) 149 -> 148. (100,3077) = 121 in both, equal to our 121 /GL TUs (57 gfx_d3d + 46 jpeg + 7 universal + 1 qcommon + 10 unknown), so prodid 100 is the /GL objects; 15 and 95 are library objects (static CRT/SDK). One library object changed producer type in 1.3 (HYPOTHESIS: CRT piece such as _ftol2, which 1.3 calls from RB_GetLightingAtPoint). No change in the compiled-TU set.
2026-11-29 gfx 1.3 toolchain check: Rich linker entry (90,3077) x1 and PE optional header linker 7.10 in both 1.0 and 1.3 retail; cl front end (100,3077) x121 in both. Every c2.dll on this machine and in every local docker image (msvc71-build, vs2003, radiant, gfx-ci) is 13.10.3077 (md5 8460473c) except a 13.00.9466 (VS2002) copy; no SP1 (6030) c2/link exists locally. A SP1 c2 would come with a 6030 cl/link, which the Rich header rules out (SUPPORTED, not PINNED: the c2 build itself is not recorded).
2026-11-29 gfx 1.3 compile-order (F) check with the DFS oracle c2 (~/gfx_tools/g13/dfs13.sh 13|10, clean objs; output workspace/build/dfs13/ord{10,13}.txt):
- Cut set (C lines, 26 recursive arcs) identical in our 1.0 and 1.3 builds; no new cycle from the SMP code.
- Water chain is compiled bottom-up in both: I_fround 865, R_WaterNormalMap 1435, R_WaterHeightMap 1635, RB_UploadWaterTexture 1828, RB_EndSurface 1986, RB_TessPoly 2021, RB_ExecuteRenderCommands 2139, RB_RenderFrame 2145, RB_RenderThread 2149 (1.3; 1.0 the same order 16-17 lower).
- Call edges out of r_water (1002c8a0..1002ce40) and RB_EndSurface are the same callee sets in ours and retail 1.3.
- RB_EndSurface direct call count: ours 80, retail 1.3 77 (3 callers differ: inlined or tail-jumped in retail). Open lead.
- If the align need stops propagating because retail compiles a caller before its callee, retail needs a cut on this path; none of the new SMP edges here (R_SyncRenderThread, R_IssueRenderCommands, RB_RenderFrame/Thread) closes a cycle in ours. Not proven for retail.
- Pitfall: a flag-sweep leaves objs compiled with the last flag; an incremental relink after it scored 39.059% (/GS objs). Always delete obj after a sweep.
2026-11-29 gfx 1.3 RB_EndSurface callers (~/gfx_tools/g13/callers.py + rsym.py): ours vs retail 1.3 differ in 3 sites, all tail calls in retail:
  RB_DrawGlowImage (retail jmp, ours call), RB_EndTessSurface (retail jmp, ours push ecx/call/pop ecx), RB_DrawTriangles (one call -> jmp; ours has the aligner frame).
- The ours-only 'push ecx ... pop ecx' around the call (no local) is the caller padding esp so the callee runs 8-aligned; it blocks the tail jmp. Same thing as Image_RebuildCosinePowerMap 0x2004 vs 0x2000 (4 B pad) and its early saves.
- Those callees are byte-identical to retail 1.3. Image_GenerateSpecularity pads for Image_BuildSpecularityMap in BOTH ours and retail, while Image_RebuildCosinePowerMap pads only in ours: same callee, so the difference is caller-side (what c2 knows about the caller's own entry alignment), not callee need. SUPPORTED, not PINNED.
- Render commands are dispatched through the same table (call [ecx*4+10190518]) in ours and retail 1.3.
2026-11-29 gfx 1.3 alignment placement (~/gfx_tools/g13/padscan.py + map27est.txt, pads.txt): 106 fns differ in frame size or aligner.
- PINNED: retail 1.3 self-aligns the leaf R_WaterHkt (and esp,-8, frame 0x1c) and RB_TestTransform; ours aligns neither and instead aligns at ~20 roots: RB_ExecuteRenderCommands, the table-dispatched *Cmd handlers (DrawSprite, DrawSurfs, BeginView, Points/Lines, BlurShadowCookie, ApplyLatePostEffects, BlendSavedScreen, StencilPlanes, StretchPicRotate, DrawQuadPic, DrawSunPostEffects), RB_DrawTriangles, RB_DrawSun, RB_TessPoly/XModelSkinned/XModelRigid/Triangles, RB_DrawTextWithCursor; the functions between pad by 4 (push ecx / +4 frame), which blocks tail jmps and moves register saves (Image_RebuildCosinePowerMap, RB_EndTessSurface, RB_DrawGlowImage, Material_Init, R_RecoverLostDevice ...).
- So c2 propagates the 8-align need of the I_fround leaf up to the roots in ours, while retail 1.3 aligns at the leaf. R_WaterHkt has one caller (RB_UploadWaterTexture) and no callees in both; caller sets of the water helpers are equal.
- Address-taken check: only RB_RenderThread is address-taken (push imm at 1001304d, 10020e80) in both ours and retail; RB_ExecuteRenderCommands/RB_RenderFrame/RB_EndFrame/RB_UpdateBackendDvars have no data or immediate refs in either. RB_RenderThread is non-static (external) in ours.
2026-11-29 gfx 1.3 RB_TestTransform (second instance of leaf-vs-root alignment):
- Retail 1.3 10033d60: push ebp / and esp,-8 / sub esp,8 (self-aligns, stores the double printf args itself). Ours and retail 1.0: push ecx (4 B pad, relies on an aligned caller). RB_ExecuteRenderCommands aligns itself in ours and retail 1.0, not in retail 1.3 (same in RB_DrawSpriteCmd). So 1.0 = root alignment, 1.3 = leaf alignment, PINNED on the three binaries.
- RB_ExecuteRenderCommands has the same 5 callers in ours and retail 1.3 (R_IssueRenderCommands, R_EndDebugFrame, RB_RenderFrame, RB_RenderThread x2); RB_TestTransform one caller, compiled before it in ours (F 2131 vs 2139).
- RB_TestTransform made non-static for 1.3: identical dll (36 aligners). Reverted.
2026-11-29 gfx 1.3 RB_ExecuteRenderCommands vs retail 1.3 (100340f0): same size; all differences come from the alignment frame (ours push ebp/and esp,-8/sub 0x14 + ebp-based arg; retail sub esp,0x10, ebx pushed late after the deviceLost store, esi pushed only around the command loop) plus the known 1.0 deviceLost al/bl residue. Retail shrink-wraps ebx/esi here too: the late-save class appears wherever retail has no alignment work, so it is a consequence of the alignment placement.
- Diagnostics (not kept): Sys_CreateThread(0) so RB_RenderThread is not address-taken/dead: aligners still 36. R_WaterHkt without __declspec(noinline): identical dll, 36. Neither the thread entry nor the leaf's noinline decides root vs leaf alignment.
2026-11-29 gfx 1.3 root-vs-leaf alignment, object/import set:
- Our 1.3 Rich header now equals retail 1.3 entry for entry. The 1.0->1.3 change (MASM 15: 48->49, plain C 95: 149->148) is LIBCMT setjmp3.obj added (RB_RenderThread setjmp) and vsprintf.obj dropped (q_parse _vsnprintf); ours has both.
- Import tables (120 entries) identical in retail 1.0, retail 1.3 and ours 1.3.
- No and esp,-16 anywhere in retail 1.0, retail 1.3 or ours.
- Our 1.3 build already carries every 1.3 change and still root-aligns like 1.0, so bisecting our GFX_VERSION blocks cannot flip it; the trigger is a 1.3 change we do not have yet.
- Lead: R_SkinXSurfaceBlendedSse (1001e8e0, r_model, same offset) frame ours 0x48 vs retail 1.3 0x88; R_SkinXSurfaceBlendedDx7Sse ours 0x48 vs retail no sub. Unchecked whether that is __m128 locals; r_model is gfx-13b's lane.
2026-11-29 gfx 1.3 RB_BeginScene/RB_ExecuteRenderCommands adaptive gpu sync moved to the tail (lead from gfx-13d, retail 1003431e): 50.971 -> 51.050; aligners still 36, so this call shape is not the root/leaf trigger.
2026-11-29 gfx 1.3 new-function check (names in our 1.3 map absent from our 1.0 map, ~/gfx_tools/g13/map28.txt): 125 new names (D3DX shader template/ctor copies, std::_Rotate, the 1.3 SMP functions RB_RenderThread/RB_RenderFrame/R_InitThreads/R_InitRenderThread/R_ToggleSmpFrameCmd/R_ReleaseThreadOwnership/temp skin buffers/critical sections/RB_GetGpuSyncDelay/RB_IsGpuFenceFinishedLocal and the 13 Sys_* forwarders): every one is matched at its retail offset. The root/leaf trigger is therefore not a missing or wrong NEW function; it is in a changed 1.0 function still unmatched, or in data.
- 1.3 alignment: r_water-local I_fround copy (forceinline helper, bias in a pack(4) struct) for NormalMap/HeightMap: same instructions, NormalMap frame still sub esp,0x44, aligners still 36, meter 49.557 -> 49.196. Reverted. Retail and our NormalMap rounding sequences are byte-identical (fld qword const / fstp qword [esp+x] x3, fadd qword, fistp dword); only the frame size differs.
- Note: the (int)-cast diagnostic that dropped aligners to 17 also removed the inline __asm (casts become __ftol2 calls), so the trigger may be the __asm block, not the double.
- 1.3 alignment, temp forms for the map helpers' bias (all reverted, aligners stay 36): (a) struct {double} copied by value from a static const: frame drops to sub esp,0x40 like retail but copy becomes int moves and still 36, 46.756%; (b) plain inline helper with a by-value double bias param: 36, 50.187%. Both new helpers also leave an out-of-line copy in r_water (+32/+48 B) that retail lacks. No I_fround/Q_rint rounding helper in KisakCOD headers or the Mac 1.3 STABS tree to copy.
- 1.3 alignment: Rich header 1.0 vs 1.3: /GL C++ (100/3077) 121 = 121; only changes are (15/3077) 48 -> 49 and (95/3077) 149 -> 148, consistent with the new Sleep import / one CRT object, not a non-/GL r_water. Non-/GL r_water not tried for that reason.
- 1.3 alignment: `#define TU_STATIC static inline` before gfx.h in r_water (I_fround static per TU): still 36, 48.923%. Reverted. PARKED: alignment lever (named bias double in r_water map helpers) has no source form found yet; see KNOWLEDGE.
2026-11-29 1.3 I_fround bias as non-const double: identical (49.557%, 36 aligners). Reverted.
2026-11-29 1.3 alignment, r_water-local rounding copy for NormalMap/HeightMap (gfx/13c, all reverted, base 36 aligners / 49.557%): (a) plain static non-inline helper with const double bias: 36, 49.206%; (b) forceinline helper, volatile double bias: 36, 49.127%; (c) forceinline helper, union {double; int[2]} bias assigned via .d: 36, 49.206%. Retail note: Hkt's bias store sits inside the per-iteration branch (1002c928), NormalMap's three are hoisted before the inner loop (1002cadb), yet only Hkt self-aligns.
2026-11-29 gfx 1.3 rb_fog: fogSettings view at +0x219cf4 in 1.3 (+8 from tempSkinBuf/Pos, PINNED retail RB_FogOffset 10034db0): RB_FogOffset, RB_SetIteratorFog, RB_DrawSurfTechnique masked-identical. 1.0 release 1829207 (unchanged, expression is constant-equal).
2026-11-29 gfx 1.3 PINNED (not applied, RB_ExecuteRenderCommands owned by gfx-13): 1.3 RB_BeginScene drops the gpuSync==3 RB_AdaptiveGpuSyncFinal branch; RB_ExecuteRenderCommands tail becomes 'if (gpuSync == 3) { Final(); InsertGpuFence(); return; } gpuSyncDelay = 0; if (gpuSync == 2) { Finish; Insert; }' (retail 1003431e, store to 101d4950 before the ==2 test).
2026-11-29 3-param sweeps (a list): R_AddStaticModelToCell (2,1,0) +6, R_DebugModelSurfaces (2,1,0) +2, together 1829215 (landed); rest of the a list no gain.
2026-11-29 3-param sweeps (b list: BuildLightmapMergability, TessSunBillboard(Dx7), ApplyGlowFilter, CreateOccluderEdgePlane, IsOccluderOutsideView, DrawCellEntities, CullModelEntity, AddVisibleSurfacesInCell, AddCullGroup, AddCellCullGroups, AddWorldSurfacesByCell): no gain. 3-param sweeps now exhausted.
2026-11-29 2-param sweeps (first half): R_IsShadowReceiverOutside swapped +6 (1829221, landed); rest no gain.
2026-11-29 2-param sweeps second half: no gain. Param-order sweeps exhausted for 2/3/4+ param static helpers of unmatched fns.
2026-11-30 gfx 1.3 aligner probe: global `int (*volatile p)(float) = I_fround;` in r_water.cpp (GFX 13) -> aligners 36 -> 15, Hkt + TestTransform self-align as retail, but 3 retail aligners lost and score 49.245 -> 41.242 (extra data). Not source; reverted. Shows the lever is the I_fround level edge, not the leaf body.
2026-11-30 gfx 1.3 rb_backend+ real-source pass (gfx/13d), meter 49.245 -> 50.831%, 1.0 release 1829221 unchanged:
- PINNED RB_SetIndexData (retail 10038b10): 1.3 lock flags = offset ? NOOVERWRITE : DISCARD (no overflow/gpuSync term). Size now retail (272); RB_DrawTessSurface became masked-identical. Left: baseIndex reg + late ebx save (frame class).
- PINNED RB_DrawOptimizedTessSurface (1003ab82/1003abe2): smodel-cache branch wrapped in R_Enter/LeaveCriticalSection(0); firstVertexFromBase stored before primCount. Left: pop edi/esi placement only. All 6 retail 101d7ea0 lock sites now present.
- PINNED RB_RenderDrawSurfList (1002fc28, 1002fcc3): depth-hack restore is RB_SetDepthHackNearClip(-proj._43) (fld/fchs/fchs): +1.1% (fn 1232 -> 1216, rest of rb_backend re-aligns). Sort key decode shifts per field in a branch (ternary of two shifts on sort & 0x80000000, retail 1002f929); drawSurf/step set in if/else. Still differs: frame 0x2c+2 pushes vs retail 0x30, local slots.
- Skipped as frame class (push ecx pads, split add esp, late saves): RB_DrawPostDebug, RB_ApplyMaterialImageOverride, RB_TessEntity, RB_TouchAllImages 0x2008/0x2004, RB_TessScreenSprite, RB_DrawDebug, RB_UpdateBackendDvars, RB_DrawTextCursor, RB_EndSurface, RB_DrawSunSpriteDx7, RB_DrawSpriteCmd/QuadPic/StretchPic (ebp as data reg).
2026-11-30 gfx 1.3 follow-up (gfx/13d):
- RB_TessTriangles already uses `tess.optimizedIndexCount +=`; ours splits the RMW only because it carries the and esp,-8 frame (retail has none). Frame class, not source. RB_SetIndexData also already uses `used += bytes`; its split RMW sits in the epilogue next to the late ebx save (frame class).
- RB_RenderDrawSurfList remaining 16 B: retail frame 0x30 (ours 0x2c), ebx/ebp pushed after the init block, and one extra dword local initialised from the same register as previousTime/materialTime slots ([esp+0xc] and [esp+0x1c] both = edi). Not identified; no source form tried.
- RB_SunSpriteScreenFraction clip[0] operand order `_11 * sunPos[0]` instead of `sunPos[0] * _11`: identical code (c2 canonicalises). Reverted. Rest of the diff is late saves.
- Offset scan over every unmatched fn (non-stack displacement multisets, ~/gfx_tools/g13/gap2.py on all objs): no other hard-coded 1.0 offset in rb_*. Only other offset-level lead: R_PreSkinStaticSurface (1001f4a0) retail does `add [backEndData+0x217c80],reg` (a += on the field) where ours uses a local; r_model lane, not touched.
2026-11-30 gfx 1.3 R_PreSkinStaticSurface (1001f4a0): retail = variant = buf + old pos (edx kept from the size check), then `add [backEndData+0x217c80],needed`. Using the 1.0 order (variant first, then pos += needed) under 1.3: c2 reloads pos after the variant store (no RMW), fn 480 -> 496, meter 50.831 -> 46.587. Reverted to the existing 1.3 form. The remaining gap is likely aliasing between out and backEndData; not solved.
- 2026-11-30 PINNED RB_RenderDrawSurfList 1.3 frame: the extra dword (retail frame 0x14, zeroed at 1002f896) is nextDepth hoisted to function scope; the final restore reads it (1002fc80 mov edi,[esp+0x24]), not depthRange. Source: `int nextDepth = 0;` at top, `depthRange = nextDepth;` before the end restore (1.3 gate). Fn slot 1248 = retail, drift after it unchanged (DrawSurfsCmd -32 as before = pre-existing drift above), so13 944329 -> 946224; 1.0 stays 1829221.
- 2026-11-30 nextDepth shape ungated for 1.0 (same symptom, 0x4c5 vs 0x4cd): 1.0 release 1829221 -> 969153. Rejected, kept 1.3-only.
2026-11-30 gfx 1.3 NormalMap rounding shapes (aligners / 1.3 same-offset): 3 direct I_fround = 36 / 50.831; ascending loop pixels[axis] = 18 / 50.894 (kept, 368 B, not unrolled); loop pixels[2-axis] over {dx,dy,dz} = 18 / 50.894, still not unrolled; static helper R_WaterPackNormal with the 3 rounds = 29 / 49.293 (helper L5 -> NormalMap L4 still lifts the backend chain).
2026-11-30 NormalMap in-function asm rounding: one shared bias/value/result = 384 B, 51.013; per-block bias+result, shared value = 400 B, 51.557; per-block value too = 400 B, 51.558 (kept, 7 diff lines). value2 = scale * dz: identical output.
2026-11-30 gfx 1.3 (gfx/13d) PINNED: RB_DrawSunCmd reads cmd->viewIndex into a local before the r_drawSun test (retail 1002fda0); RB_AdaptiveGpuSyncFinal loop stores the elapsed time in waitedTime before the sign test (retail 100332d6). Both masked-identical, so13 1793632 -> 1793784 (96.675%). 1.3-only blocks, 1.0 unaffected.
- RB_SetIndexData 1.3 without the overflow bool (plain if): identical so13 1793784 (late ebx save stays). Reverted.
2026-11-30 gfx 1.3 RB_IsGpuFenceFinished (r_init 10013380): calling RB_IsGpuFinished (inlined, Bool -> setne/test) instead of the open-coded GetData test gives retail bytes: 96.666 -> 96.668%. Kept.
- R_CreateDevice flags as Kisak `behavior = HW; if (enabled) behavior |= MT;`: branchy mov ecx,0x40/0x44, fn further from retail (meter 96.673 only from shifted padding). Reverted.
- R_CreateDevice flags: `int multithreaded = enabled != 0;` passed as `HW + multithreaded * MT` straight into R_CreateDeviceInternal: retail size, only lea/mov register order differs (mov eax,ecx; lea edx,[eax*4+0x40] vs retail lea ecx; mov eax,ecx): 96.668 -> 96.676%. Kept. Same through a DWORD behavior local: back to the old one-mov-short form. Ternary `(enabled ? MT : 0) | HW`: neg/sbb/and/or, worse.
- 2026-11-30 .reloc page 0x2f000 (ours 156, retail 158): the two missing relocs are codeMatrixStackLevel (0x10984350) + codeMatrixStack[].projection._43 (0x10982058) from the in-loop depth-hack restore in RB_RenderDrawSurfList (retail 1002fc16: RB_SetDepthHackNearClip inlined, fld/fchs/fchs/fstp + call RB_ProjectionMatrixChanged); ours calls RB_SetDepthHackNearClip there (only the end site 1002fcb3 inlines). Writing the helper body out at the in-loop site (float nearClip = -proj._43; stack[level].projection._43 = -nearClip; RB_ProjectionMatrixChanged()) gives retail's exact 0x1c-byte sequence and both relocs, but the fn re-allocates registers (entityIndex ebx vs ebp, init order, order-branch layout) and grows 0x4e0 -> 0x4f0: so13 1793784 -> 957912. Reverted. Next: keep the inline but recover the register shape (decl/statement order around entityIndex/lightmap).
2026-11-30 level pass, 1.0: R_AddWorldSurfacesDpvs calls R_AddWorldSurfacesAndSky instead of the open-coded pair. Inlined as before, but the call edge puts the out-of-line copy into the aligned subtree: retail push ecx pad + unmerged add esp, now exact. 1829221 -> 1829244. Kept.
- Untested lead (paused before the build): RB_FullScreenColoredFilter (1002ea20) has the same shape, retail push ecx pad, no caller in our source. Route the three open-coded 0..1 colour calls (rb_sky glare/blind, rb_backend feedback blend and shell shock) through it so the inlined edge exists. Other pad diffs from the 1.0 frame scan: Material_Init and R_GetConsoleIcon pad only in ours; RB_SetSamplerFromArgument, R_CreateShadowCookie and R_AddWorldSurfacesAndSky's class pad only in retail.
- 1.0 level dump: bulk.cmd's 0x4f00000 range misses the gfx nodes; use bulk2.cmd (0xc00000 + 0x4a00000). build/aln/link.rsp = 1.3 rsp with _13 -> _02.
2026-11-30 gfx/13-l2 1.0: glare/blind (rb_sky), feedback blend and shell shock (rb_backend) call RB_FullScreenColoredFilter instead of the open-coded 0..1 RB_DrawStretchPic. Same "pad but no caller" rule as R_AddWorldSurfacesAndSky: 1829244 -> 1829294. 1.3 unchanged 1793978. Kept.
- Same idea for the no-pad copies: glow apply via RB_FullScreenFilter and RB_DrawFullScreenColoredQuadCmd via RB_DrawFullScreenColoredQuad: both builds byte-identical (1829294 / 1793978). Reverted. Fits the rule: only copies with a retail pad pay.
2026-11-30 gfx/13-l1 RB_RenderDrawSurfList 1.3 (lead 1, in-loop depth-hack inline):
- `if (!order) {step 1} else {count-1, -1}` (retail jne at 1002f8b6, step=1 falls through): order block now byte-equal to retail, so13 1793978 -> 1794001. Kept.
- With the in-loop restore written out (nearClip local, = -nearClip, RB_ProjectionMatrixChanged) plus the order swap: 1264 B (retail 1248), so13 958125. entityIndex still lands in ecx then `mov ebx,ecx` (retail ebp direct), lightmap in ebp (retail ebx). Declaring `int lightmap, entityIndex;` at the top of the decode block: identical output (inert). Other +16 sources seen: RB_HasTechnique setne/test (retail plain pointer test) and the ignored block placed at the loop tail (retail inline at 1002f9b7, jmp to shared `xor esi,esi` tail). Not solved; patch in /tmp/l1_inline_try.cpp only (not kept).
2026-11-30 lead 3 FFT: no separate shift local; bitshave = 8 - log2_count is the bit-reversal shift (Mac locals only). Frame slots now retail (bitshave -4, count -8). 1.0 1829244 -> 1829254, 1.3 1793978 -> 1793988. Kept.
- FFT radix-4 saved loads in retail x87 order (ImagA, RealC, ImagC, RealA): fn shrinks one slot (528), 1.0 1146931. Reverted.
2026-11-30 lead 3 RB_StretchPicRotateCmd: `vertex = (unsigned short)vertex` after FastSinCos (retail movzx sits there): fn diff 181 -> 71, 1.0 1829254 -> 1829366, 1.3 1793988 -> 1794102. Kept. Left: frame 0x24 vs 0x2c (retail slots shifted up 4, unused 0xc slot), no source form found.
- RB_DrawTextInSpace (13 B): retail keeps the int->float glyph temps in dead param home slots ([esp+0x50..0x60]); not probed.
2026-11-30 lead 3 grouping (1.0 diff, opcode-only vs full diff lines): XModelReadSurface 13/65, RB_DrawLines3D 12/100, R_MarkFragments 24/304 = register/schedule/x87 pair-order class (same opcodes); R_LoadLightmaps 105/359, R_PortalClipPlanes 138/208 (frame 0x634 vs 0x630) = structural. XModelReadSurface residue is the known split-RMW scheduling (TRIED 11-27, the volatile stand-in sits on the vertex RMW).
- RB_DrawLines3D xyz[0][0] written in retail term/operand order (t0*x0 + x1*t4 + x2*t8 + t12): byte-identical output (c2 canonicalises; pair order is object-number driven). Reverted.
- RB_DrawTextInSpace: the int glyph fields cannot go into the dead param variables without casts (params are pointers/GfxColor); no legal source form, not built. Retail slots 0x50.. = param home area.
- RB_StretchPicRotateCmd +8 frame: no candidate temp found (arrays tried 11-23); not built.
2026-11-30 gfx/13-l2 1.0: RB_SetPixelShaderArguments cases 3+4 call RB_SetSamplerFromArgument (no other caller in our source; retail pads its copy). 1829294 -> 1829010. Reverted: the inlined edge is not here, the caller is elsewhere (or a Dx9 sampler path not yet written).
- 1.0 level dump (bulk2.cmd) ran: 1014 nodes, no edge lists in the dumped ranges, and no node for RB_SetSamplerFromArgument / R_CreateShadowCookie. Material_Init L4 fl0c11 (aligned subtree), Material_InitRawMaterial L1, R_GetConsoleIcon L2. Callers need wider x ranges in the cmd file.
- PINNED 2026-11-30 1.3 .reloc fix: in-loop restore written out (helper body inlined, retail 1002fc16) + the decal check as its own `if (RB_IsDecalHidden(view)) { ignored = true; continue; }` before `if (!RB_HasTechnique(...))`: fn back to 1248 B at retail address, page 0x2f000 relocs = retail, so13 1794001 -> 1832359 (96.686 -> 98.753%). 1.0 unchanged (1829244). Open in the fn: setne/test after the technique load (retail plain test, its out-of-line HasTechnique copy keeps setne), entityIndex ebx vs retail ebp.
- Inline `actualTechnique == -1 || !techniques[t]` in the caller instead of RB_HasTechnique: fn 1248 but the out-of-line copy (retail 1002f830) disappears, everything after shifts -0x20, so13 951425. Retail keeps the copy, so the call stays.
2026-11-30 gfx-l1 R_CopyLightmap: reassigning the dstImage param (Kisak dstImagea) instead of a dst local matches both versions (1.3 1832483 -> 1832516, 1.0 1829416 -> 1829449). Kept. R_LoadPortals: retail reads the plane coeffs back from memory for the sides after fchs; ours uses the copied registers. Not probed. R_CombineLightmapsForDx7: only SIB base/index order differs (2 B), a known no-spelling class; skipped.
2026-11-30 gfx-l1 R_LoadPortals: copy through portals[index].plane, sides through &out->plane (or the reverse) gives retail's read-back after fchs, and Vec3Cross(plane, hullAxis[0], hullAxis[1]) fixes 2 of 3 hull products (111 vs 119 difflines). But sides then store side0 first (retail computes side0 into edx, stores side1, side0, side2) and `and eax,0xc` is 1 B longer than retail `and al,0xc`: release 1832516 -> 1832471. Explicit cross with retail term order: 118. Vec3Cross alone: inert. Not landed.
2026-11-30 gfx-l1 R_LoadMiscModel (retail instance slot below origin/ground): instance decl before origin, origin first: inert. R_LoadWorldInternal residue is a scratch-register rotation from the inlined R_LoadMaterials (ebx vs ecx for fileBase): lump->fileofs + fileBase, &fileBase[ofs] spellings in LoadMaterials / LoadLightGridColors inert.
2026-11-30 gfx/13-l2 1.0: wider level dump (bulk3.cmd: x /5767168x 0x4a00000; edge lists live at ~0x586xxxx) shows RB_SetSamplerFromArgument with no callers and RB_SetupPassDx7 L5 in the aligned subtree. The Dx7 sampler loop was an open-coded copy of it: calling RB_SetSamplerFromArgument(&pass->samplers[i], i) gives retail's pad; reading argument->u per branch (no hoisted MaterialArgumentDef copy) gives retail's loop shape. 1.0 1829416 -> 1829459, 1.3 1832483 -> 1832485. Kept.
- Same dump: Material_Init L4 fl0c11 under R_InitSystems (L7 root), so ours pads; retail does not, cause not found. R_GetConsoleIcon L2 but its callers are not aligned (fl0001), so its ours-only frame slot is not an alignment pad.
2026-11-30 gfx/13-l5 (r_font/r_material_load_obj/r_shadowcookie/rb_backend lane):
- .reloc 532 + .rdata 89 are not their own cause. Every .reloc page has retail's reloc count; the diffs are only reloc offsets inside .text functions that already differ. .rdata: 0x10c204/0x19d4e4 = timestamps, 0x19c92c = PDB signature, 0x19be36/0x19bf5a = two float-constant order swaps.
- Shared cause for R_GetConsoleIcon (push ecx pad, value temp in pad slot; retail keeps it in the dead `string` param home), Material_FixupBinary (frame 0x4c vs 0x48), Material_Init pad and the Material_Register/LoadBinary shapes: one c2 level chain. 1.0 levels dump (gfx-l2 build/aln/levels3.txt): Image_LoadLightmapWeights L7 -> Image_LoadBuiltin L7 -> Image_Register L6 -> Material_FixupBinary L5 -> Material_LoadBinary L4 -> Material_Register L3 -> R_GetConsoleIcon/R_LoadFont/Material_Register* L2. Retail has no pad in FixupBinary/ConsoleIcon, so in retail this chain is cut or lower. The lever is in r_image (Image_Register / Image_LoadBuiltin level), not in my objs. The #pragma optimize("s") + volatile stand-ins in Material_LoadBinary/FixupBinary likely go once the chain is fixed (retail LoadBinary is plain /O2, sub esp,0x44, no ebp frame).
- R_DrawConsoleText: fontHeight = (float)font->pixelHeight moved into the icon block (retail fild sits there, frame 0x42c): fn 496 -> 480, so13 1832483 -> 825614. Reverted.

2026-11-30 gfx/13-l3 (r_dpvs/r_image group):
- KEPT: R_CreateOccluderEdgePlane stores coeffs[3] before `u.frontal = 255` (1.3 +26, 1.0 +25). Writing the dot terms in reverse text order (with either frontal placement) or moving side[0] above frontal: identical bytes.
- Image_Register as `image = Image_Alloc(); if (!Image_LoadFromFile(image)) image = 0;` (also with a separate newImage + image = newImage): block layout becomes retail but imageTrack moves from eax to edi in the LTCG convention, fn shrinks and drops a pad, everything after drifts: 1.3 98.760 -> 46.454. Reverted.
- R_SetPicmip: store minPicmip directly, setDvars reads imageGlobals.picmip: -251. Reverted.
- R_ImageList_f: `/ 1024.0f` instead of `* 0.0009765625f`: identical (10.0/1/1024 rdata swap stays).
- Image_GenerateWaterColor: color stores 1,0,2,3 re-colour the byte args (-8); 3,2,1,0 identical to baseline. Red store after the push not reached.

2026-11-30 gfx/13-l6 (r_shadowcookie/r_staticmodelcache/small-objs lane):
- R_CreateShadowCookie: `cookie->shadowViewParms = R_AllocViewParms()` makes the alloc block byte-equal (count read once, inc, store, then the cookie field) but the fn is 5 B short (no frame pad), slot -16, 1.3 98.763 -> 50.069. Reverted. The rest of the diff is the c2 frame pad: retail `sub esp,8` + split `add esp,4` after the CG_UsedDObjCalcPose call, ours `push ecx` + merged add. gfx-l5 1.3 levels dump: ours CreateShadowCookie fl0811 (0x800, no 0x400); its only L>=1 callee is R_SkinXModel (L7, fl0e11 = own and-esp root, 0x200), so no pad. Retail SkinXModel also and-esps, so retail's pad needs another callee with L>=1 and 0x800 without 0x200 (candidate R_SkinSceneDObj: ours L0 although its R_AddFrontendCmd edge is L4, likely a DFS-order/cycle effect). Next: a level dump focused on R_SkinSceneDObj/R_AddXModelSurfaces/R_UpdateXModelBounds; keep the AllocViewParms form for when the pad comes back.
- Com_Filter Mac-shape (no `ptr` local, block-scoped `strcmpCallback`, `name = Com_StringContains(...)`): identical bytes (toupper filter-first/al reuse diff stays).
- KEPT 2026-11-30 gfx-l3: Material_FixupBinary loop calls Material_FinishLoadingTexdef (its retail out-of-line copy has no caller, so FixupBinary inlined it). Material_InitRawMaterial now matches: 1.3 1832544 -> 1832608, 1.0 1829517 -> 1829581. FixupBinary frame still 0x4c (retail 0x48).
- Same plus FinishLoadingTexdef calling Material_RegisterTextureImage for the image branch: Image_Register LTCG convention ripple (Image_Register -16, Image_LoadBuiltin +64), 1.3 44.188%. Reverted.
- gfx-l3 on top of that: dropping the `volatile` on the technique set in FixupBinary: 1.3 47.680% (still a size stand-in). Reverted.
- gfx-l3 Image_Register else-branch as `if (!Image_LoadFromFile(newImage)) newImage = 0; image = newImage;`: 1.3 43.926% (same convention ripple as the 11-30 Alloc form). Reverted.
- gfx-l3 checks: retail and ours both inline Image_Register into FixupBinary (same call list), and both call Material_RegisterBuiltins twice out of line from Material_Init, so the chain cut is not at those edges. Material_Init push ecx pad and FixupBinary 0x4c frame remain.
- R_CreateShadowCookie pad, follow-up (gfx-l5 1.3 levels dump + retail disasm): SkinSceneDObj is NOT the source. Its L0 comes from the cycle SkinSceneDObj -> R_AddFrontendCmd -> R_ProcessFrontendCmdInternal -> R_SkinGfxEntity -> SkinSceneDObj, which retail has too (same calls at 10020eb0 / 10024160). If DObj had L>=1 and 0x800 it would pad itself, since AddFrontendCmd is fl0c01, but retail DObj keeps frame 0xfac like ours. No other CreateShadowCookie callee (UpdateXModelBounds, AddXModelSurfaces, SetShadowViewParms, AddShadowReceivers, or their callees) has qword/fist/and-esp code in retail, so none can carry a 0x4000 level. Remaining explanation (HYPOTHESIS): placement order. Ours aligns R_SkinXModel top-down first (root R_AddRefEntityToScene -> R_AddModelRefEntity L5 -> R_DrawModel L6 -> SkinXModel L7 = 0x600). The R_GenerateSceneCommands aligned walk (-> GenerateShadowCookies -> BuildShadowCookieList -> CreateShadowCookie) then finds SkinXModel with 0x200 and gives no pad. In retail that walk would reach SkinXModel first (0x800 only, CreateShadowCookie pads), and the later placement still gives SkinXModel its and-esp. Root-list order is not decoded; next step is c2 0x1087f4b4 root order (which of R_AddRefEntityToScene / R_RenderScene comes first, and what sets it).
2026-11-30 gfx/13-l2 (r_dpvs lane):
- KEPT: R_CreateOccluderEdgePlane coeffs[3] = 0.0f - DotProduct(v0, plane->coeffs) (either arg order): 1.3 1832544 -> 1832576, 1.0 1829517 -> 1829550. Left: term order (ours c2,c0,c1, retail c1,c0,c2) + Vec3Cross z operand swap in the dpvsViewOrg branch. Running sum via a dist local: frame +4, spills (43%). normal/origin pointer locals, extra parens, coeffs[3] = 0 then -=, -DotProduct: same or worse. Cross: VectorSubtract order swap, delta0/delta1 role swap: worse; block-scoped delta1: inert.
- R_ProjectPortal: AddPointToBounds2D(screenSpaceWinding[index], mins, maxs) for the four bound ifs: x87 spills everywhere, frame +4 (41.9%). x * (1.0f / w) for the x store: inert.
- SetupDpvsForDir 1 B = .rdata 0.125 slot (pool swap, first user R_ProjectPortal pass 2). R_ProjectPortal is pass 2 only because of the inlined Vector2Copy (F 9101 in pass 1); writing the copies out would make it pass 1 r_dpvs, earlier than retail's slot (after 6.283, before XSurfaceGetVerts), not built.
2026-11-30 gfx/13-l5 (rb_* lane):
- KEPT 1.3: RB_ExecuteRenderCommands `touchImages = dx.deviceLost` (no `!= 0`): retail threads the loaded byte through al (10034139). 1.3 1832544 -> 1832554. Shared form drops 1.0 to 1829057, so 1.3 gate; 1.0 stays 1829517.
- RB_ExecuteRenderCommands state/hr/touchImages at function scope (Mac decl order): inert.
- RB_StretchPicRotateCmd Mac locals midX/midY/halfWidth/halfHeight at function scope, assigned in Mac order: inert (frame still 0x20 vs 0x24; retail has its own slot for heightCos at +0x30, heightSin in the radians slot).
- RB_GaussianFilterImage 1.3: filter.sourceImage read straight from dx.renderTargets (no local, Mac has none): inert (retail keeps it in esi from the top).
- RB_DrawLines2D: retail strength-reduces on &verts[2i].color (+0xc), ours on verts[2i+1].xyz[2] (+0x18). Not probed.
2026-11-30 gfx/13-e R_PortalClipPlanes: VectorCopy(normals[index], planes[planeCount].coeffs) then dot via plane (retail int-mov copy, coeffs reloaded), float nearest (drops the volatile double stand-in, frame 0x630 = retail), frontal via planes[planeCount].u.frontal (store after side2): 1.0 1829617 -> 1830629 (98.879%), 1.3 1832653 -> 1833665 (98.824%). Kept. Left: one fld/fmul operand swap in the unrolled tail copy; DotProduct arg order inert.
2026-11-30 gfx/13-e R_ProjectPortal Vector2Copy written out as 4 element stores (0.125 pool lead): 1.0 -> 98.813%, 1.3 -> 98.759%. Reverted. R_ImageList_f lives in r_image (other lane), skipped.
2026-11-30 gfx-d R_LoadPortals lead 3 retest (base 1.0 1829617 / 1.3 1832653): plane via portals[index].plane + R_SetDpvsPlaneSides(&out->plane) + Vec3Cross: 1829572 / 1832608 (-45 both), sides still stored 0,1,2 as in the out-of-line helper. Helper call replaced by inline stores in order side1,side0,side2, or side0 into a byte local then side1, side0, side2: both drop the read-back, pointer base moves to esi+0x34, fn +1 B (93 difflines). Reverted. Side order is not a source-order lever here.
2026-11-30 gfx/13-a (material/image alignment chain):
- KEPT: Image_LoadLightmapWeights rounds the four weights with inline __asm (fld/fadd bias/fistp, own const double bias per block) instead of I_fround calls, same form as 1.3 R_WaterNormalMap. Cuts the I_fround level edge (4 x L2), so the LoadBuiltin -> Image_Register -> FixupBinary chain no longer pads: FixupBinary frame 0x48 = retail. Material_LoadBinary `#pragma optimize("s")` + volatile stand-ins removed (plain /O2 is now 176 B = retail). 1.0 1829617 -> 1829894 (98.839%), 1.3 1832650 -> 1832930 (98.784%).
- Same without the FixupBinary `volatile set` stand-in: FixupBinary 592 vs 608, drift, 1.3 47.9%. Stand-in kept. Remaining FixupBinary diff: ours caches 0 in ebx (cmp reg,ebx vs test/imm 0), retail strength-reduces texture ptr (+8), Image_Register inlined block layout.
- Image_Register `image = Image_Alloc(...); if (!Image_LoadFromFile(image)) image = 0;` on top: still the LTCG convention ripple (Register -16), 1.3 46.5%. Reverted.
2026-11-30 gfx/13-c RB_DrawLines2D: color1 then color0 pointer locals declared first in the loop body (IV = last-declared color address): fn MATCH on 1.0 and 1.3; 1.0 1829617 -> 1829845 (98.836%), 1.3 1832653 -> 1832878 (98.781%). color0-then-color1 order: IV = color1 (78 B diff). lineIndex*2 and &verts[i].color casts: inert.
2026-11-30 gfx/13-c RB_RenderDrawSurfList 1.3: bool decl order (previousWorldSpace, worldSpace, ignored): byte-identical, inert. Combined `IsDecalHidden || technique == -1 || !techniques[t]` (retail has one ignored-store site, no setne): fn shrinks, everything after drifts, so13 1832878 -> 951694. Reverted. Retail shape (PINNED 1002f97c..1002f9b7): decal and both technique tests jump to one `ignored = 1` block; entityIndex lives in ebp, lightmap in ebx, zero in esi.
2026-11-30 gfx/13-c RB_RenderDrawSurfList: locals declared in retail's init-store order (previousMaterial, previousLightmap, bools, previousEntity, depthRange, previousSort, nextDepth, materialTime/previousTime, previousTechnique): init block store order now = retail; 1.3 1834167 -> 1834210, 1.0 1831134 -> 1831135. Kept.
2026-11-30 gfx/13-c RB_RenderDrawSurfList 1.3 after init-order fix: 1.0 combined form `IsDecalHidden || !RB_HasTechnique` (keeps the HasTechnique copy) grows fn 1248 -> 1264, so13 -> 959746; reverted. Remaining: ignored/worldSpace byte slots swapped (retail ignored +0x13, ours +0x12; bool decl order inert), zero reg esi/edi vs ours ebp/esi, entityIndex ebp/lightmap ebx swapped. RB_DrawLines3D 1.0 diff (295) is FP operand order in the transform sums, not the IV lever.
2026-11-30 gfx-d R_BuildLightmapMergability: declare wideCount before highCount (probe 99 -> 85 difflines): 1.0 1830629 -> 1830637, 1.3 1833665 -> 1833673. Kept. Also inert: bool used[], no remaining local, high>wide split order (101), groupInfo high/wide store order (97). R_FinishLoadingAabbTrees_r: ExpandBounds(child->mins, child->maxs, tree->mins, tree->maxs) inert. R_LoadNodesAndLeafs: Mac nodeOrLeafIndex/node-pointer indexing 62 -> 119 (fn +40 B).
2026-11-30 gfx-d R_BuildLightmapMergability after wide/high swap (85): best before first 89, groupCount after maxCount 87, placed first 131, used[] decl before coupling 85, wide*high operand order in tileCount/while 85. Not landed. Probe needs build.log (link line from make -n -B) and /DGFX_VERSION in tuprobe_sz.sh.
2026-11-30 gfx/13-e R_PortalClipPlanes 2-byte residue (term-1 dot: ours fld coeffs[1]/fmul winding, retail fld winding/fmul coeffs; same swap as R_DpvsPlaneSetDistAndSides term 0, both on the coeff also read by FloatAsInt). 1.0 probes vs 2 B: dot via planes[planeCount].coeffs 38, winding first 34, *(winding+index) / &winding[i][0] / &coeffs[0] / (planes+planeCount)->coeffs / FloatAsInt(coeffs) / FloatAsInt(coeffs+1) / *(const int*) inert, side[k] via planes[planeCount] 288/347/42, plane ptr before VectorCopy -16 B, spelled-out dot (any term order) -112 B, side lines before the dot 987/940, side1 before side0 474. All reverted.
2026-11-30 gfx/13-e XModelReadSurface: blend walk as 'blend = (XBlendInfo *)(vertPtr + 16); loop XModelReadBlendInfo(pos, blend++, ...); vertPtr = (byte *)blend': 1552 B with the volatile stand-in, 1536 B without (slot 1520); blend copies still fold 'or [ecx],ebp'. Reverted.
2026-11-30 gfx-d (r_font/fft/r_screenshot/r_staticmodel/r_model_load lane), base 1.0 98.906% / 1.3 98.854%:
- KEPT R_LoadXModelSkins: `skins[lod] = next; next += count;` (no end local) and one store `skins[lod][index] = material` after the if/else: fn byte-identical on 1.3. 1.0 98.916%, 1.3 98.864%.
- KEPT R_DownsamplePixelData: `int color[3]` instead of three scalars: frame 0x44 = retail, colorScale in the stride home as retail. 1.0 98.920%, 1.3 98.868%. Left: column counter slot and the inner `next` in the bytesPerPixel home (retail), color0/color2 register swap.
- R_DrawConsoleText with no fontHeight local (Mac has none), `(float)font->pixelHeight` written in the icon block: x87 block now retail, but fn 480 vs 496 (string/font in edi/esi vs retail esi/ebp, GetConsoleIcon call pushes one arg less): 1.3 44.55%. Reverted; same as the l5 11-30 entry. The missing 16 B look tied to the R_GetConsoleIcon convention/pad chain.
- R_StaticModelBounds dot terms in reversed text order (to undo the observed c2 reversal): byte-identical output. Reverted. Term order is not a source lever here; fcom vs fld st0/fcomp also unchanged.
- FFT 1.3: wr/wi as one `complex_s w = trigTable[...]` copy: slots move, 1.3 98.868 -> 98.866%. Reverted. Retail reads .real/.imag separately (reloads trigTable twice). The main diff is the radix-4 block: retail keeps data in ebx and stride in edx for the whole fn, pa/pb in edi/esi stepped by lea, the count in ecx, no spill to the data home. Ours spills data to [ebp+8] because of the `volatile` stand-in on pa, and mmax lands in that home instead of [ebp-0xc]. Next: drop the volatile together with the retail load order (ImagA, RealC, ImagC, RealA; alone it shrank the fn by one slot, 11-30) and look for what restores the 0x20 frame.
2026-11-30 gfx-c 1.3 R_SkinXSurfaceBlendedSse as 'for (vertIndex < vertCount)' with out[vertIndex] stores: prologue becomes retail (push ebx/edi after the loads, out in edx, edi = out+0x20, stores at edi-0x20..+0x10), fn size unchanged, but R_SkinXSurfaceSkinned shrinks 16 (retail keeps out in edi and does 'mov ecx,edi' before every skin call; ours keeps it in ecx): 1.3 98.854 -> 48.41. Skinned with out declared before surface, or out as a ternary: inert. Reverted; land together with a Skinned form that keeps out in edi.
2026-11-30 gfx-c 1.3 R_SkinXSurfaceBlendedDx7Sse without the volatile stand-in: 416 B = retail size (retail 1001ec80..1001ee20). Alone it drifts -16 (48.36). Land together with +16 in R_SkinXSurfaceBlended (below).
2026-11-30 gfx-c 1.3 R_SkinXSurfaceBlended inner blend loop as 'while (weights)' (top-tested): still no loop-head pad, only moves the test. Reverted.
- 1.3 small ones: R_SortGfxAabbTree 1 B and R_CopyCubemapShot 1 B (SIB base/index order) are no-spelling classes, skipped. R_SkinCachedVerticesDx7 params reordered to (axis, smodelIndex, baseVert, normalAxis, vertCount, src, material, out): every stack param offset now equals retail minus 8 (retail stack order baseVert, normalAxis, vertCount, src, material, out; axis ecx, smodelIndex eax), so the order is right. The fn still has frame 0x364 vs retail 0x36c (retail loop counter at +0x24, lights at +0x40: two more dword locals), and ForRenderer's push sequence still differs. 1.3 98.868 -> 98.867% alone, reverted. Re-apply it together with whatever gives the +8 frame.
2026-11-30 gfx/13-e R_AddBevelPlanes (Mac: no plane local): plane accessed as planes[planeCount] (no DpvsPlane* local), VectorCopy for the normal copy, both dots as DotProduct (DotProduct(coeffs, windingNormals[i]) in the bevel test, DotProduct(bevelVerts[i], coeffs) for coeffs[3]), unproject as running sums y*m1 + x*m0 + m3: esi now biased +4 like retail, term-1 fld/fmul swap gone, 103 -> 58 difflines, size 1072 kept. 1.0 98.906 -> 98.925%, 1.3 98.854 -> 98.872%. Kept. Left: retail hoists the R_GetSidePlaneNormals pushes and the bevelVerts[4] copy into unproject iterations 2/3; frontal store last. Inert/worse: frontal before sides/coeffs[3], planes[planeCount++].u.frontal, planeCount-1 form (-16 B), memcpy/elementwise bevelVerts[4] copy, copy inside loop at index 0, invW inlined, decl order of bevelVerts/bevelNormals, dead reads of m[1][0]/projected[1], projected[1] assigned first.
2026-11-30 gfx/13-e R_PortalClipPlanes same lever (no plane local, DotProduct either arg order): 4 -> 66 difflines; R_DpvsPlaneSetDistAndSides DotProduct arg order / plane->coeffs: 6 / 12. Not kept.
2026-11-30 gfx/13-e R_ProjectPortal: xyz pointer local dropped (Mac has none), winding[index][k] direct: identical (96 difflines). Reverted.
2026-11-30 gfx/13-b (cookie pad + 1.0 fscan lane):
- R_CreateShadowCookie root-order hypothesis DISPROVED (1.3 level dump, gfx-b). Root list 0x1087f4b4 = [next,node] pairs in definition order (r_scene: CompareDump, AddRefEntityToScene, ResetEntries, AddPoly, AddLight, ClearScene, SetLodOrigin, RenderScene), and the placement walk reaches both through _GetRefAPI's edge list, which is its assignment order (AddRefEntityToScene edge 21, RenderScene edge 37). GetRefAPI, R_DrawModel/AddModelRefEntity/SkinXModel prologues and all SkinXModel/GenerateSceneCommands/BuildShadowCookieList/CreateShadowCookie call sites are identical to retail, so the order is retail's too.
- Simulator ~/gfx_tools/g13/aln/alnsim.py reproduces all 2205 dumped node flags (0 mismatches) once an L7 node that already has 0x800 is NOT made a root (see KNOWLEDGE). By that rule retail cannot have SkinXModel and-esp AND reach it 0x800-without-0x200 from CreateShadowCookie, so the pad comes from another callee with L>=1. What-if: any one of UpdateXModelBounds, AddXModelSurfaces, SetShadowViewParms, AddShadowReceivers (or VectorSubtract) at L>=1 gives exactly retail's pad and changes nothing else; R_AllocViewParms at any level changes nothing. Those four differ from retail by RA only (AddXModelSurfaces 175 B, AddShadowReceivers 82 B, SetShadowViewParms 6 B; no fist/qword); open lead = a level source one call deeper, e.g. R_FrustumClipPlanes (117 B diff, AddShadowReceivers' callee) or UpdateXModelBounds' callees. Not built.
- 1.0 fscan regenerated (23 fns, /tmp list = TRIED l2 list). R_PointLightRanksBefore (fr 0x1c vs 0x20, separate deltaA/deltaB slots in retail): Vec3DistanceSq(pos, rg.viewOrg) for both distances = byte-identical to current, inert. Reverted. R_LoadXModelSkins / R_DownsamplePixelData / R_DrawShadowCookies diffs are RA/scheduling; not tried.
2026-11-30 gfx/13-e XSurfaceGetVerts pointer-local lever (Mac: boneIndex, commonBoneMatrix, render_count, numWeights, block mat/s; no vert/blend names): blend local block-scoped, inner mat renamed: identical (probe). Common-path DObjSkelMat local copy: rep movs, wrong (retail reads boneMatrix+boneIndex directly). Single-TU probe without BASE uses a register call convention here, so XSurfaceGetVerts needs BASE or full builds.
- R_SkinCachedVerticesDx7 1.3, retail param order plus a 12-byte `inNormal` copy of in->normal (VectorCopy, then AxisTransformVector on the copy): the frame becomes 0x36c and all param offsets equal retail. But the MatrixTransformVector43 term order flips and the copy slots land at 0x18..0x24 (retail: copy at 0x14..0x1c as int movs x, z, y; loop counter at 0x24). Fn diff 68 -> 116, 1.3 98.865%. Declaring inNormal first in the loop body: identical. Reverted. Retail clearly has a 12-byte normal copy local (no Mac STABS for this fn); its exact form is still open.
- Dx7 inNormal copy placed before MatrixTransformVector43 (with retail param order): fn diff 203, 1.3 98.860%. Reverted. A whole-struct copy was not tried: it needs a vec3 struct type that does not exist in the source (not inventing one).
- Dx7 params as (axis, normalAxis, smodelIndex, baseVert, vertCount, src, material, out), the same order as the dx9 sibling: R_SkinStaticModelCachedCmd's inlined call now pushes args in retail order (only register names differ), Dx7 differs only by the +8 frame. 1.3 1834477 -> 1834474 (-3), so reverted per the gate. With the inNormal copy added as well: 1834427. Correct order recorded here for when the frame is solved.
- R_AddStaticModelToCell 1.3: retail keeps &world->cells[cellIndex] in edi and has cellIndex in eax, smodelInst in ecx (ours swapped). A cell pointer local computed first: identical bytes. Swapping the param order (smodelInst before cellIndex): identical bytes, the registers do not follow param order. Reverted.
2026-11-30 gfx/13-b round 2:
- Cookie pad, deeper callees: transitive CreateShadowCookie callee subtree (minus SkinXModel/SkinSceneDObj, 53 fns incl. R_FrustumClipPlanes, UpdateXModelBounds' callees) has NO fist/qword/8-byte x87/and-esp in retail 1.3 (and none in ours). So no 0x4000 level source exists below it in retail; the pad is not explained by the level pass with the current graph. SkinSceneDObj at L>=1 would also pad R_SkinSceneEnt (retail has no pad), so not that. Lead closed until a new level source is found; AllocViewParms form still not landed.
- R_DrawShadowCookies 1.3: retail passes the matrix in place (lea -0x5c(ebp) = &cookie->shadowLookupMatrix, fade loaded as int from the cookie), no 64-byte stack copy. R_AddCmdId9((const RcWords16 *)&cookie->shadowLookupMatrix, *(const int *)&cookie->fade) gives retail frame 0x1c, but fn 0x340 vs retail 0x350 (-16 drift): 98.769 -> 50.183. Reverted. Left: retail saves esi/edi/ebp late (after the group-loop call) and ebx inside the loop; ours pushes ebx/esi/edi at entry and keeps 0 in ebx; retail stores clearColor as four movl immediates. Inert on top of it: loop `!=`, clearColor as four explicit stores.
- FFT 1.3, radix-4 block: dropping the `volatile` on pa plus retail load order (ImagA, RealC, ImagC, RealA): frame 0x24, fn grows, 1.3 51.075%. Adding pa[2*stride]/pb[2*stride] indexing (retail addresses pc/pd as [edi+eax*2], [esi+eax*2] with eax = stride*8): the loads are now retail, but ours still spills dr/cr to [ebp-8]/[ebp-4]. Retail keeps all four saved values plus both sums on the x87 stack (fld st1; fld st1; faddp; fxch st2; fsubrp). Still 51.075%. Reverted. Open: the x87 stack form of the butterfly arithmetic.
- R_FilterStaticModelIntoCells_r 1.3 (base 98.886%): no plane local, node->u.node.plane read each time: fn size changes, 50.761%. Reverted. The rest is load scheduling (localMins z loaded first, the plane load after the x/y stores) and the R_AddStaticModelToCell cellIndex register (retail eax).
- R_SkinCachedVertices 1.3: frame 0x3c vs retail 0x44. Same +8 as Dx7: retail has two more dword slots around the normal component copies (ebp copies at +0x1c/+0x20 vs ours +0x10/+0x14). Not built.
2026-11-30 gfx/13-b KEPT R_DrawShadowCookies: matrix passed in place (no 64 B stack copy), loop i != count, first as int (bool first kept a zero reg live and shrank the fn): size 0x350 = retail, frame 0x1c. 1.3 98.894% (1834965), 1.0 98.947% (1831888). Left: ebp/esi/edi pushed at entry with 0 in ebp (retail saves late).
2026-11-30 gfx/13-e small r_dpvs fns (1.0 BASE probe; build.log for BASE = joined link line from release.sh output with "wine .../link.exe" -> "link"):
- R_IsOccluderOutsideView (2 B, inlined OccluderBehindPlane term-0 fld/fmul swap): DotProduct arg order, spelled-out dot any order, coeffs[3] first, R_DpvsPlaneDistToPoint: inert; negated compares shrink fn.
- R_NearestPointOnWinding (8 B, loop dot term-1 swap): DotProduct arg order, point local, plane[3] first, first-dot arg order: inert.
- R_ProjectPortal: single-expression x store, x *= invW, y before x store, w reused as invW, float[132][2]: inert (fst x temp stays); bound compare operands swapped: worse.
- R_AddWorldSurfaceWithCull (stackLevel/planes arg load order + viewCount store regs): no tris local / bounds local: fn shrinks. R_AddStaticModelDirect / WithCull: residue = eax/ecx/edx pick rotation in the publish block; entities + entIndex inert, no sceneEnt local shrinks.
- XSurfaceGetVerts full build: residue = known surf/verts eax/ecx swap + first-row term order; not probed further.
2026-11-30 gfx-c 1.3 R_SkinXModel: surfBuffer walked by a byte *surfPos, size = surfPos - surfBuffer (1.3 gate): 194 -> 92 difflines, +3 (3ec7c9a8). Inert (identical bytes): skinCmd/skinRigidCmd at function scope, all locals at the top in Mac order, surfaceCount declared before state. Left: state/surfaceCount spill slots 0x10/0x14 swapped, sceneEnt ebx vs edi.
2026-11-30 gfx-c 1.3 R_TransformRigidVertex: per-component 'd = ; d += ; d +=' in the retail term order (1.3 gate) +35 (0c9e1961); FP operand order inside the products is inert. Param order (position, bone, normal, binormal, out, tangent) +6 on 1.3 / +4 on 1.0 (b22225a0); 27 other orders sampled, none better (150324 drifts).
2026-11-30 gfx-c R_SkinXSurfaceBlended inner loop 'do { ... } while (--weights)': +14 on both (11ff1d64). goto form same bytes; walking a blend pointer +8; counted for-loop drifts. No variant gives retail's loop-head pad yet.
2026-11-30 gfx-c R_SkinSceneDObj (74 difflines): only spill-slot assignment and one store schedule; not attempted.
- KEPT 12b87660: the shared +8 frame in R_SkinCachedVertices/Dx7 came from the upload macro's `void *data` lock pointer. Inside the macro block it shared the loop counter's slot; retail gives it its own slot (+0x28 in Dx7). Declaring `data` at function scope in both callers: Dx7 frame = retail 0x36c, SkinCachedVertices 173 -> 134, Dx7 68 -> 44. 1.3 98.886 -> 98.889% (1834816 -> 1834879), 1.0 1831741 -> 1831767 (98.940%).
- On top of that, Dx7 param order (axis, normalAxis, smodelIndex, baseVert, vertCount, src, material, out): 1.3 +1 B, 1.0 -3 B. Not kept (too small to gate).
- Dx7 normal through zn/yn/xn locals; SkinCachedVertices normal/binormal/tangent with plain in->x[i] args instead of the y/z/x locals: both byte-identical. Left in both: AxisTransformVector term order and the normal copy y/z register order (c2 object-order class).
- 1.3 frame scan (fscan) on 1834879, unowned files: only 4 frame mismatches left: R_BuildLightmapMergability (ours 0xf44 vs 0xf40; register allocation, many slot moves, not a block-local case), R_GetConsoleIcon and R_DrawConsoleText (known pad/fontHeight cases), R_PointLightRanksBefore (ours 0x1c vs 0x20).
- R_PointLightRanksBefore 1.3: `static int` return plus `distA * radiusB >= distB * radiusA` gives retail's whole compare tail (mov eax,1 / test ah,0x41 / jp) and leaves the caller unchanged. The frame is still 4 B short, 1.3 -3 B. Retail keeps deltaA in its own slots (+0x14..0x1c); deltaB slots are reused for distB/distA. Ours reuses deltaB's slots for deltaA. distB/distA via the inlined Vec3DistanceSq(pos, rg.viewOrg) does the same sharing (-2 B). Reverted. Next: find what keeps deltaA live apart from deltaB (keep the int return + operand order for that).
- 2026-11-30 gfx-a: Image_Register `if (!Image_LoadFromFile(image)) image = 0;` gives retail block layout but re-rolls regs/pad (+16 FixupBinary, 1.0 46.2%). Reverted. Ternary reusing `image` (no newImage local) = byte-identical no-op.
- 2026-11-30 gfx-a: FixupBinary `&material->textures[index]` reloads textures each pass, 640 B, drift. Reverted.
- KEPT 2026-11-30 gfx-a: FixupBinary loop over a local `textures` base with `&textures[index]` plus plain (non-volatile) technique set: 608 B = retail, `volatile set` stand-in gone, diff 521 -> 457. 1.0 1830906 -> 1830969 (98.897%), 1.3 1833942 -> 1834008 (98.842%).
- 2026-11-30 gfx-a: Image_Register if-form retried on top of the FixupBinary fix: 1.3 46.5%, still drifts. Dead.
2026-11-30 gfx/13-b round 4: bool-as-zero-register scan over unowned differing fns: only R_DumpSceneEntities has a Bool local (diff is edi/edx RA, no zero reg); no other candidate. R_AddModelRefEntity: sceneEnt declared before the scale test (retail computes it there): fn size changes, 1.3 98.897 -> 49.564. Reverted.
2026-11-30 gfx/13-b KEPT R_LoadSurfaces: no merge pointer local (Mac has none), lmapMergeInfo[...] indexed at both uses: 1.3 1835023 -> 1835059, 1.0 1831906 -> 1831942. R_LoadOccluders without the outPlane local: inert.
2026-11-30 gfx/13-b Mac-local drops, inert or worse (1.3 base 1835059): R_LoadSurfaces surfaces reference local -> s_world.surfaces: inert. R_LoadLightmaps merge pointer local / group pointer local: inert. R_MarkFragments fragment local -> fragments[returnedFragments]: 1834799; vert local dropped in the clip copy loop: size change 46.6%. All reverted.
2026-12-01 gfx-c R_SkinXSurfaceBlended 'if (!weights) ++in; else { ... }' gives retail's inner loop-head pad (+16 B); with the Dx7Sse volatile dropped, sizes line up: +33 on both (48077cde). Same inversion in BlendedSse +30 on both (cceb9128); in Dx7 -138, in Dx7Sse drifts. The goto + blend pointer loop: -6.
2026-12-01 gfx-c inert/dead: R_PreSkinXSurface temp-skin pointer local (identical); R_SkinSceneDObj Mac declaration order with skinRigidCmd at function scope (identical); BlendedSse index loop retried on the new base, still drifts via Skinned (Skinned with an int useSse flag, byte *out, or late boneOffset: none keeps out in edi).
- KEPT 2026-11-30 gfx-a: R_ShutdownImages writes the rehash out with a char local ((c = *name) != 0, hash += c * mult++) instead of Image_GetAvailableHashLocation; fn exact, other hash users untouched. 1.0 1830969 -> 1830979, 1.3 1834008 -> 1834018. CacheShaderText lea and LoadPassSamplerDx7 skipped (already in TRIED).
- R_PointLightRanksBefore deltaA slots (all with int return + retail compare order): both VectorSubtracts before either dot: frame 0x28, too big (-4). Decl `vec3_t deltaA, deltaB` before the radii: same as int-only (-3). VectorLengthSquared(delta) for both dots: -2. Not solved, reverted.
- FFT radix-4 with no volatile, indexed pc/pd, two reused temps t1/t2 plus cr (fewer named floats): fn size still off, 1.3 51.078%. Reverted. The size/frame problem stays whenever the volatile goes.
2026-12-01 gfx-c R_SkinXSurfaceSkinned (to unlock the BlendedSse index loop): out tested '< 0' first, typed verts local per renderer branch, boneOffset read first, renderer local, no surface local: none puts out in edi (Skinned stays 16 short, 1.3 ~48.44). R_SkinXSurfaceRigidDx7 param order: all 16 sampled orders byte-identical (not customised).
2026-12-01 gfx-c 1.3 R_SkinXModel: no state local (cast at each use) and '*state = 4' on the surf-overflow path: identical. Retail has a second epilogue: the post-Printf path stores 4 through the state slot and returns on its own. 'R_SetSceneEntSkinned(sceneEnt); return;' (or '*state = 4; return;') inside the warn block gives that shape, but the fn is 0x390 vs retail 0x380 (drift, 48.80). Lead: the duplicated epilogue form plus whatever saves 16 B elsewhere (state/surfaceCount slot swap, surfPos in esi, index in edi).
2026-11-30 gfx/13-e R_FrustumClipPlanes: plane coeff as DotProduct4(sides[i], &matrix[j * 4]) (sides ptr bias +8 = retail) and VectorScale4 written on planes[i].coeffs (side loads wait for the scale stores, as retail): 1.3 fn diff 117 -> 13 B, size kept. Full builds 1.0 98.953%, 1.3 98.903% (on 1343acdc). Left: j=0 term order (s2 pair placement). Inert/worse: spelled-out dot any order, side/row pointer locals, axisPlanes store after the dot, DotProduct4 args swapped.
2026-11-30 gfx/13-e R_CreateOccluderEdgePlane (12 difflines: cross z operand swap + coeffs[3] term order c1,c0,c2): R_DpvsPlaneSetDist(plane, v0, 0.0f), coeffs local, spelled-out retail order: same or worse; coeffs[3]/frontal after the sides: worse. R_AddAabbTreeSurfaces_r: residue = loop counter vs stackLevel+1 temp stack slots swapped (retail i at +0x14); decl order of i/surfIndex, ++surfIndex first: inert; named childLevel / ++stackLevel: fn shrinks. R_FilterEntityIntoCells_r: reg picks + copy order only, not probed.
- Note: /tmp/b10.log is shared with other lanes (overwritten mid-run); use private log paths.
2026-11-30 gfx/13-b KEPT R_LoadLightmaps: widths[0..2] then heights[0..2] grouped, high0 declared before wide0 (retail loads highCount first): 1.3 1835261 -> 1835266, 1.0 1832104 -> 1832109. Hoisting both above the arrays: same. Retail still keeps load in ebp (ours ebx), 0x200/4 in eax/ecx. R_LoadOccluders: for countdown loop = do/while (same IL); up-counter with ++in,++out in the increment 1835243; indexed out with walking in: size change 42.98%. Reverted.
- KEPT 2026-12-01 gfx-a: R_DrawConsoleText in Mac shape (locals at the top in Mac order, stringRemaining copy of maxChars passed to the helpers, no fontHeight local, iconY local): 496 B kept, diff 438 -> 257. 1.0 1832104 -> 1832287 (98.968%), 1.3 1835261 -> 1835444 (98.920%). FinishLoadingTexdef via Material_RegisterTextureImage retried on this HEAD: -3 B both, reverted.
- 2026-12-01 gfx-a: Mac-shaped R_DrawConsoleText without the stringRemaining copy (&maxChars like retail's lea of the param home): 480 B, frame 0x42c = retail but 16 B short, 1.3 44.6%. Reverted. Retail also has a loop-head pad and string/font in esi/ebp; ours edi/esi. Gap spread over regs, not one statement.
- KEPT 2026-12-01 gfx-a: Material_Register found-first early return (dead 11-26/11-30, pays now that the FixupBinary pad chain is gone): Material_Register exact. 1.0 1832287 -> 1832404 (98.974%), 1.3 1835444 -> 1835561 (98.926%). Image_LoadWavelet Mac shape is the SP algorithm (pixels/to/pTemp), not the PC hunk-buffer one: skipped.
- 2026-12-01 gfx-a Mac-locals round: R_DownsampleMipMapBilinear Mac decl order = inert; plus a dstRowPitch local = +16 B, drift. Image_TrackFullscreenTexture Mac locals (platform, memory, screenWidth, screenHeight; I_max inline in the call, no width/height/track): 49.2%, drift. Image_GenerateCubemapFunction Mac shape is the SP form (static faceAxis, s/t/facePos); PC builds faceAxis on the stack, skipped. No Mac entry: LoadPassVertexDecl, LoadTechniqueDx9/Dx7, R_GetConsoleIcon (only inlined i/tokenValue, already tried).
2026-11-30 gfx/13-b KEPT R_MarkFragments: vert as two block-scoped locals (Mac has no fn-scope vert): 1.3 1835266 -> 1835267, 1.0 1832109 -> 1832110. Inert: edge block-scoped, scaledDot block-scoped. R_LoadLightmaps: Mac order (Mac inlines it in R_LoadWorldInternal: groupInfo, reorder, subImgBytes, subImgWidth, subImgHeight) for the arrays: inert; pageSize dropped: inert; src declared at fn scope: inert; wideCopy dropped: size change 42.7%. Retail slot swap is lmapCount (0x4c) vs src (0x50).
- 2026-12-01 gfx-a retests on e4bc1556 (after the pad fix): LoadPassVertexDecl 'for count<16' + literal 16 no volatile = 576 B drift; with volatile token = -5/-4 (same as 11-28). LoadPassSamplerDx7 '!= 0' tail: fn exact, LoadPassSamplersDx7 loses (-176/-176). R_GetConsoleIcon case order 13,14,15,16,19,17,18: -10/-11. All reverted. Others in group were size changes (ParseRuleSetCondition bool -16, LoadPassStageDx7 +16, cubemap copy forms) or already retried (Image_Register).
2026-11-30 gfx/13-e R_StaticModelBounds (1.0 BASE probe, 45 difflines): all 6 term orders of each of the 3 dots (18 probes) identical; DotProduct on axis[0] as vec3, dead read of vert[2], vert block local: same/worse; else-if for the max test: fn shrinks. Residue = element 0 pair order + fld st0/fcomp vs fcom (retail 2 B shorter in the same slot) + surface load schedule.
2026-11-30 gfx/13-e R_AddStaticModelToCell (25 difflines): retail keeps &cells[idx] in edi and compares in memory; ours spills via ebx. smodelIndex before tree, GfxCell local (either order), early return form, operand swap: same or shrinks.
2026-11-30 gfx/13-e XModelReadSurface (1.0 BASE probe base 65 difflines/1520 B; 1.3 diff = displacement shift from the blend-copy add placement + the volatile stand-in split on the vertex RMW where retail has 'or [ecx],ebx'). Without the volatile: 1504 B. Typed per-blend pointer local with the increment before the read (blendInfo or blend, with/without volatile): 1536/1552 B, regalloc flips (268 lines). Blend pointer local after the call: 1536. Loop shapes (count down, !=, vert->numWeights bound): blend loop no longer unrolled (976/992 B). Mac STABS for this fn list only types (no named locals beyond surface), so no shape to copy.
2026-12-01 gfx-c 1.3 R_SkinXModel: every 'goto skinned' replaced by 'R_SetSceneEntSkinned(sceneEnt); return;' in place, with needSkinningSurf declared after surfPos: retail size 0x380, 1.3 1835261 -> 1835819 (d221d5f1), 1.0 unchanged. Without the needSkinningSurf move the fn gains a loop-head pad and 'mov [esp+0x18],0' (+16, drift). Dead: skinned label in the materials or surfs overflow block (c2 tail-merges into the end copy, long jumps, 0x390), do/while with an entry test, int needSkinningSurf, index declared first (all identical).
2026-12-01 gfx-c R_SkinSceneDObj direct return for the PreSkinXSurface failure: 74 -> 53 difflines but an extra epilogue + loop pad, drift (48.66). Reverted. Skinned with out recomputed per call (ternary at each call, byte * casts) on top of the BlendedSse index loop: 85 difflines, still drifts.
2026-12-01 gfx-c 1.3 R_SkinSceneDObj direct return for the PreSkinXSurface failure (53 difflines, retail slots) keeps an extra epilogue (ecx via [esp+0x10]) and a matOffset loop-head pad: drifts. With it, moving cursor/surfBuffer/lods/skinCmd/boneMatrix declarations: all identical. Label at the function end instead: 79, worse.
2026-12-01 gfx-c 1.3 R_PreSkinXSurface: duplicate the 'done' tail in place of goto: 102, worse. out pointer declared first, stride local, vertCount local, pos local before needed, swapped compare: all identical (42). Retail loads frontEndDataOut before r_rendererInUse; not reproduced.
2026-12-01 gfx-c Skinned decl orders (surface/out/boneOffset in 5 orders, separate decl and assignment) on top of the BlendedSse index loop: none keeps out in edi.
2026-11-30 gfx/13-e XModelReadSurface MATCH (1.0 probe 0 difflines, 1.3 fn diff 965 -> 0): volatile size stand-in on the vertex partBits RMW dropped, blend loop as 'blend = (XBlendInfo *)vertPtr; XModelReadBlendInfo(pos, blend, partBits); vertPtr = (byte *)(blend + 1);'. Full builds on 7b92d4ae: 1.3 98.984%, 1.0 99.032%. Not this: helper returning blend + 1 (loop stops unrolling, 848 B); (XBlendInfo *)vertPtr + 1 without the local, or vertPtr += 16: 1504 B.
2026-11-30 gfx/13-e retests on 7b92d4ae: R_ProjectPortal +16 tail (clip local stored once) is already in HEAD and the fn ends at the retail address; remaining diff is frame 0x424 vs 0x420 (x temp). R_DpvsPlaneSetDistAndSides running sum still changes .text size (inlined users), not rebuilt.
2026-11-30 gfx/13-b KEPT R_LoadSurfaces: #pragma optimize("y", off) frame-pointer stand-in removed; with the merge pointer local back (retail keeps &lmapMergeInfo[idx] in a stack slot and reads merge->index from it) the fn is 0x3f0 = retail slot at plain /O2. 1.3 1837085 -> 1837196 (99.014%), 1.0 1833479 -> 1833592. Vector/Byte4 helper copies in the vertex loop: much larger (39.6%).
2026-11-30 gfx/13-b r_shadowcookie /Op pragmas: removing all: 51.7%; removing only the off/on pair around R_CreateShadowCookie: size change 50.3%. Kept as is.
2026-11-30 gfx/13-e XSurfaceOptimizeRigid: device read into a local after the size (IDirect3DDevice9 *device = dx.device): retail loads the device after the imul; 1.3 1836636 -> 1836648, 1.0 1833479 -> 1833491. Kept. Left: vertCount movsx placement, retail 1 B shorter (mov eax,ds: short form). Inert: vertCount local, ternary inverted/sizeof, vertexSize local times count; if/else size: shrinks.
2026-11-30 gfx/13-e R_StaticModelBounds: volatile dropped on the base-pose mat walker (probe 45 -> 31 difflines, slot kept): 1.3 1836648 -> 1836659, 1.0 1833491 -> 1833502. Kept. Dropping the volatile on surfIndex: +7 lines, worse. Dot term orders still inert after this.
2026-11-30 gfx/13-e R_IsBoundsOutsideViewNoStack: the volatile on activeOccluders.list is not needed in the 1.0 probe (plain index and list local both 0 difflines); not changed, needs a 1.3 build check before removal.
2026-11-30 gfx/13-b noinline markers (1.3 base 1837219): R_RegisterModel in r_bsp_load_obj is only a redeclaration (definition in r_model.cpp keeps its marker); dropping it here is byte-identical, done. R_GetLumpElemCount without noinline: inlined everywhere, 41.3% (retail keeps 22 call sites, body identical). R_LoadCullGroupIndices without noinline: 44.3%. Real inliner reason not found; markers stay. R_LoadOccluders while (remaining--): same as do/while.
2026-11-30 gfx-d stand-in replacement (base 1.3 1837085 99.008%, 1.0 1833479 99.032%):
- KEPT 6c89e9df: R_AddCmdDrawStretchPicRotate `cmd->rotation = AngleNormalize360(angle)` (opencod2 shape) replaces the `volatile float quantizedAngle`. The inlined float return gives the same fild/fstp/fld round trip. Byte-identical on both builds; stand-in gone.
- R_SetSunFromDvars: plain r_sunblind_fadein read instead of the volatile reference. Ours hoists the dvar pointer load above the sun->blindMaxDarken store; retail loads it after (-15 B). Reverted. Retail likely sees `sun` as a possible alias of the dvar global; ours does not.
- RB_SetParticleCloudConstants: Vector4Set(axis, r0, 0, 0, r1) for the volatile stores: -29 B. Reverted.
- KEPT cd54e2af: R_InitFrameBackendData without the `volatile` on dx.dynamicBufferFrame: byte-identical on both builds.
- KEPT 3d845782 (1.3 only): s_cmdList set after the debugGlobals zeroing: 1.3 1837085 -> 1837087; the same order on 1.0 is -1 B, so it is gated. Placing it between stringCount and vertCount: inert.
- R_SetSunFromDvars: plain (non-volatile) `const dvar_t *blindFadeIn = r_sunblind_fadein;` declared after the darken store: same -13 B as the plain read (load still hoisted). Not solved.
- #pragma optimize("p") blocks in com_math/r_light/rb_sky/rb_tess: these look like per-TU float-consistency (/Op-style) choices, not size stand-ins. Left alone; dropping them needs evidence of the original flags.
2026-11-30 gfx/13-e on 628028fb (clean: 1.3 1837108 99.009%, 1.0 1833502 99.034%): R_IsBoundsOutsideViewNoStack volatile on activeOccluders.list removed (plus an unused vb local in XSurfaceFreeVertexBuffer): both builds byte-count identical, inert. Left in place (no gain).
- XSurfaceFreeVertexBuffer / XSurfaceFreeBuffers / XModelUnoptimize 1.3 residue is one thing: vb = NULL stored before the alwaysfails load (retail after), the known tie of TRIED 11-26/11-27. NULL vs 0, vb local: inert.
- r_staticmodel_load_obj:486 volatile height read sits in R_CacheStaticModelLighting, which already matches (no diff); not touched.
- XSurfaceOptimizeRigid 1-byte spot not reached.
- 2026-12-01 gfx-a LoadPassVertexDecl stand-ins: retail compares count UNSIGNED (cmp edi,16; jae) = 'count < sizeof(routing)/sizeof(routing[0])', no token spill, warning arg = count in edi. That form without both volatiles: frame 0x2c = retail, diff 483 -> 271, but 576 B (16 short; drift, 1.3 47.2%). Retail's extra 16 B are loop-head alignment pads (lea esp,[esp+0] before the top, lea ebx,[ebx+0] before the insertion loop) plus the warning block placed after the loop (jae out, xor ebx, jmp top). Break-at-top unsigned: same 576. Warning+return inside the loop top: 576. Check at the bottom (++count >= N, for(;;)): 688. All reverted. Next: find what makes c2 align both loop heads (pads appear only when the loop top is a jmp target, not rotated).
- Same with only the volatile count read kept in the warning: 576 B, diff 266. Reverted.
- 2026-12-01 gfx-a LoadPassVertexDecl unrotated-loop forms (unsigned count, no volatiles): goto label at top with '++count >= N goto overflow; goto top' = 688 B (same as bottom check); 'if (count >= N) goto overflow' at the top of for(;;++count) = 576; inverted 'if (count < N) {body} else {warn; return 0;}' = 576; body then 'if (count + 1 >= N) break; continue;' = 672. All reverted. c2 folds every top-test spelling into the same rotated 576-B loop.
- KEPT 2026-12-01 gfx-a: Image_GenerateCube faceBytes param without volatile: byte-identical (fn exact both, score unchanged); retail reads it from the stack by register pressure. Stand-in removed.
- KEPT 2026-12-01 gfx-a: Image_LoadLightmapWeights plain 'for (y = 0; y < 32; y++)' instead of the volatile rowCounter stand-in: byte-identical.
- KEPT 2026-12-01 gfx-a: Image_LoadLightmapWeights without its #pragma optimize("p") wrapper: byte-identical.
- KEPT 2026-12-01 gfx-a: Image_GetLightGridWeightsForVector without its #pragma optimize("p") block: byte-identical.
- 2026-12-01 gfx-a: Image_GenerateCubemapFunction plain 'float rowOffset = row + 0.5f' (no volatile store): same size, fn diff 258 -> 529, -282 both. Reverted; this stand-in forces retail's fild/fadd/fstp memory round trip.
2026-12-01 gfx-c 1.3 RB_DrawLines3D volatile stateBits stand-in: retail stores (old & ~0xe) then (that | 2) to the same word. Plain '&= ~0xe; |= 2' and two inlined RB_SetLineMaterialDepthBits calls (0 then 2/4) both lose the first store (dead-store removed, drift to 51.97). No real form found yet.
2026-12-01 gfx-c 1.3 RB_SetParticleCloudConstants volatile axis stand-ins (fn is exact with them): plain stores 14 difflines (-29 B), three statement orders 28-45, chained zero assigns 14-18, integer 0 literal 14. Retail keeps radius[0] on the FPU for a shared store after the branch and copies radius[1] as an int; not reproduced.
2026-12-01 gfx-c RB_DrawLines3D: 'unsigned int *bits = &stateBits[1]; stateBits[1] &= ~0xe; *bits |= 2/4;' keeps retail's double store without volatile: 1.3 1837085 -> 1837300, 1.0 1833479 -> 1833693 (d9bd5f1d). Inlined helper after the and, and a store/reload through two pointers: dead store removed, drift.
2026-12-01 gfx-c #pragma optimize("p") pairs in rb_sky (213/284), rb_backend (755/821, 2845/2897), rb_tess (80/92): removing any drifts (41-55%); they stay. noinline removed with identical output on both builds: RB_AddDebugLine, RB_SetSampler, RB_CopyViewParmsMatrices, RB_GetObjectiveColorDx7, RB_LogBool, RB_LogFromTable, RB_SetWorldMatrixFromBoneAxis, RB_ParticleCloudOriginsMatch, R_AddDrawSurf, Byte4UnpackBgra, R_SetViewParmsForScene, R_GetRigidTransform, R_SkinXSurfaceSkinned. Still needed: R_UpdateGfxEntityBounds, R_SkinGfxEntity, R_RegisterModel (drift without).
2026-11-30 gfx/13-e XSurfaceOptimizeRigid 1-byte spot: ours is the SHORT one (device in eax via 'mov eax,ds:' 5 B; retail loads it late into ecx, 6 B). Renderer read into a dvar/int local, ternary inverted, vertCount local, size *= form, vertexSize local, Mac 'surfRigid' (XRigidSurface *) local, D3DUSAGE_WRITEONLY/NULL args: all inert (11 lines); dx.device read inline: back to 21. Not fixed.
2026-11-30 gfx/13-e R_SkinCachedVertices (1.0 probe with GFX_VERSION, 72 lines): normal block locals in x,z,y order: 56 lines, but full builds 1.3 1837108 -> 1837107, 1.0 1833502 -> 1833500. Reverted. Binormal/tangent block orders: all worse; plain AxisTransformVector args or no 'in' local: 90; pointer arithmetic for in/vertex: inert.
- KEPT 2026-12-01 gfx-a: Material_LoadTechniqueDx9/Dx7 exact on 1.3: nameSize (strlen) before passSize, error declared first, name = (char *)&technique->passArray.dx9/dx7[count]. 1.3 99.027 -> 99.064, 1.0 99.051 -> 99.088 (incremental).
- KEPT 2026-12-01 gfx-a: Material_FixupBinary textures local assigned first, then stored (retail keeps it in edi from the prologue): 1.3 +63 (99.067), 1.0 +64 (99.092). Left: inlined Image_Register block layout (dead, convention ripple) and the semantic 3/4 'mov al,1' path.
- 2026-12-01 gfx-a Material_LoadPassVertexDecl: retail loop = no top check, bottom `if (++count >= 16) { warn(count); return 0; }` with `unsigned int count` (jae; int gives jge), no volatile: gives retail block layout, frame 0x2c and the unrotated loop exactly, BUT LTCG then inlines the first Com_MatchToken(".") (688 B, drift 46.7%). Inert on that inline: volatile token, success exit moved after the loop via break, warn via break after loop, first MatchToken split into its own if, insertion loop as for+two breaks. Top-check `if (count >= 16) { warn; return 0; }` stops the inline but rotates again (576). Open lead: what keeps the first "." MatchToken out of line in the bottom-check shape.
- 2026-12-01 gfx-a Image_LoadWavelet: not probed again (all listed forms already tried); FixupBinary Image_Register if-form not retried (dead).
2026-12-01 gfx/13-b R_LoadOccluders (1.3 base 413 diff B, 576 B): planes loop without the if guard + VectorCopy: 528 B (index form, no IV) / 560 B (occluderPlanes pointer kept); retail reuses in->firstPlane in a register for both planes and planeIndices and enters the outer loop by jmp with in biased +0xc, count-down in a stack slot. Mac shape (occluderIndex for, out/in = &arr[occluderIndex], no guard): 576 B but 514 diff (worse). occluderPlanes computed before the out->planes store, guard kept: 423 (worse). All reverted.
2026-12-01 gfx/13-b R_LoadLightmaps 1.3 read: retail pageSize = (wideCount@0xb4 << 20) copied into 3 regs and imul'd by highCount@0xb0 three times (no CSE), alloc arg (edi*ebx)<<22, B/A 512 stores interleaved before the alloc push, bpp 4,4,4,1 and the 0x400 pair after the push. No new source form found beyond TRIED 5128/5129; not probed.
- 2026-12-01 gfx-a round 2: Material_PreloadShaderText cachedCount via local (count before store): identical. Its 22 B and ParseShaderArguments 18 / SetPassShaderArguments 8 are scratch-register rotation ties only.
- 2026-12-01 gfx-a VertexDecl bottom-check shape (retail layout) + first-"." inline: inert = `const char *dot = "."` local, destination/source declared at fn top, whole || chain as 7 separate ifs, do { } while (++count < 16) (same binary as the if/return form). Only a top `if (count >= 16)` test stops the inline, and that one rotates (576; diff vs retail = entry jmp + jb fallthrough vs jae-to-end + jmp back). Reading: the inline is decided on the pre-rotation IR; retail source likely has a top test but a layout we have not reproduced.
2026-12-01 gfx/13-c RB_RenderDrawSurfList 1.3 int-for-bool (1.3 gate): all three flags int 962517, ignored only 962640, worldSpace pair only 962571 (base 1837436): fn size changes, everything after drifts. 1.0 unaffected. Reverted, dead.
- 2026-12-01 gfx-d R_GetConsoleIcon (1.3, 276): fn-scope index/value: identical; ++index before CL_GetHudMsgIconMaterialName (retail inc esi before the call): moves the inc, fn diff unchanged; `value = string[index] & 255` + switch on `(unsigned short)string[index] >> 8`: 298 (-23 B total); unsigned value / int value = whole entry with `& 255` per use: size change, drift. Retail value temp sits in string's home (string held in ebp); no source form moved our push ecx slot. Reverted.
- 2026-12-01 gfx-d FFT (1.3, 384): radix-4 temps at function scope with volatile: identical; every no-volatile form (fn-scope temps, pa/pb at fn scope, byte walker `walk = (byte *)(pa + 4 * stride)`, indexed pa[2*stride]/pb[2*stride] + retail load order, same with fn-scope temps) = R_WaterFFT 192 (data in esi), 51.189%. `pa = pc + 2*stride; pb = pd + 2*stride` step: FFT 528 (-16) with or without volatile. Indexed + retail load order + volatile: 528. Reverted.
- 2026-12-01 gfx-d R_DownsampleMipMapBilinear (1.3, 257): retail hoists dstWidth*texelPitch into [esp+0x34] early; `rowIndex * (texelPitch * (srcWidth >> 1))` and `(srcWidth >> 1) * texelPitch * rowIndex`: identical; `rowIndex * (texelPitch * dstWidth)`: +16 B drift. Reverted.
2026-12-01 gfx/13-e R_SkinXSurfaceSkinned: cachedOffset local read before the surface local (retail reads [edx+8] first): identical both builds. No boneOffset local (surface->boneOffset at each use): 1.3 -32 B, 1.0 -32 B, worse. Reverted. Retail Skinned gets modelSurface in edx (ours ecx) and keeps surface in eax; the callee conventions follow from callee bodies.
2026-12-01 gfx/13-e R_ProjectPortal x term as m[0][0] * xyz[0] (retail loads xyz first): identical (c2 canonicalizes). Retail keeps invW on the x87 stack and reloads [esp+ebx*8+8] for the x compares; ours CSEs x*invW into [esp+8].
- 2026-12-01 gfx-a VertexDecl inliner log (new ~/gfx_tools/g13/inl/gfxinl.sh TREE FN: relinks 1.3 objs with c2w.dll). Bottom-check retail shape: top Com_Parse 1.16e8, Unget/Alloc/MT1 5e8 (strcmp arm x0.5), each later `||` x0.5. MT1 needs <= 3.32e8. Tried, all still inline MT1: Material_MatchToken wrapper on all 5 (688), vertex arm first + exit in else (672, IL order follows source; MT1 still 5e8), plus Build without noinline (Build gets inlined; nested share 926/12=77 < 81 still inlines the inner Com_MatchToken, so the share-budget rule is not a gate). Top test `if (count == 16) {warn; return 0;}` = 576, same rotated shape as `>=`. All reverted.
- 2026-12-01 gfx-a VertexDecl PAID: bottom check (unsigned, `if (++count >= 16) { warn; return 0; }`) + `if (strcmp(token, "vertex") || !*token)`: extra test drops MT1 to 2.5e8 (call, as retail), Unget 7.5e8 inlined, 592 B = retail slot. 1.3 99.067 -> 99.072, 1.0 99.092 -> 99.096. Residual: the `cmp [eax],bl; je` survives and the entry is `jmp top` with `xor ebx,ebx` at the head (retail: aligned head, xor on the back edge). `!*token ||` first: also 592, 99.070. goto-overflow label after the loop: 688.
2026-12-01 gfx-c (c2 owalk) BlendedSse index loop re-measured on 99.067 base: 1.3 48.501 (drift). PINNED from the build: with the index loop, Skinned's prologue becomes retail (modelSurface arrives in edx, offset ecx, surface eax, bones esi); the only diff left is `out`, coalesced with offset in ecx (add ecx,edx) where retail keeps it in edi (lea edi,[ecx+edx]), so the SSE-test temps take edi/bl instead of ecx/dl. GAIN=1 walk: the most-referenced web (sym 2774, 7 uses, n3 0x2b) pops first and keeps ecx; boneOffset (n3 0x18) pops after it and lands in edx (retail ecx). Rigid-first branch order (`if (boneOffset != -1) Rigid; else if (sse) ...`) on top: same regs, layout differs. GAIN=2 cave fails to assemble (AssertionError 688 in mkc2ow.sh). Reverted.
2026-12-01 gfx-c Skinned GAIN=2 on the index-loop variant (prefix '?R_SkinXSurfaceS' fits the cave): out = node 9bd8 (A in both def blocks, the else one with modelSurface 99b0), final n3 0x2a; it pops second, right after node 9b90 (n3 0x2b, referenced in entry + every call block, likely surface), so out takes ecx before boneOffset (9c20, n3 0x18, edx) and the bones copy (9cb0, esi) are coloured. To get retail's out in edi, out must drop below 0x18 or boneOffset rise above 0x2a; a 0x12 gap, not a tie. Not yet tried: a source form with fewer out refs per block.
- 2026-12-01 gfx 1.3 symbol-count sweep (tie-root test): 0..63 extra defined symbols at the top of the first TU (extern const in .rdata$zzz, plain ints in .bss$zzz, empty fns in .text$zzz) move NO function's bytes beyond the added data/code itself (16718 diff bytes, same 149 fns). The remaining 1.3 residue is not ordinal/hash ties: it is per-fn source shape. Script /tmp/pad/sweep.sh (not kept).
2026-12-01 gfx/13-b R_LoadLightmaps 1.3 (base 1838266, 350 difflines): `short groupIndex` gives retail's group-loop shape (movsx word reads, no group-pointer IV, word store to merge->index): 313 difflines but fn -16 B (so 791944), not kept alone. Inert: wideCount read from groupInfo per product, commuted pageSize*wide (c2 canonicalizes), widths/heights interleaved source order, chained `heights[k] = widths[k] = 512`, array decl order. Init as a for loop: -16/-32 B. Array-product images[] (straight or loop): still CSE'd. inl log: no inline difference (only Image_Alloc inlined, as retail). Retail's extra bytes likely come from load in ebp ([ebp+0] disp8 forms); ours keeps 0x200 in ebp (shared with the push 0x200 alloc arg).
2026-12-01 gfx/13-b R_LoadLightmaps 0x200-in-ebp (on top of short groupIndex, 313 lines, -16 B): aggregate initializers `int widths[4] = {512,512,512,1024}` etc (321, 512 still in ebp), alloc size `sizeof(*s_world.lightmaps) * 32` (inert), plus the earlier inert set (interleaved/chained stores, init loop). gfxow GAIN=1 run (build/ow/ow.txt, 7130 lines) not decoded to symbols in the time box. Open: why c2 webs the 512 stores with the push 0x200 arg across the Hunk_AllocateTempMemory call.
2026-12-01 gfx/13-c RB_RenderDrawSurfList 1.3 (clean base 1838266, 99.072%): entityIndex decoded as `if (extended) entityIndex = sort >> 19; else entityIndex = sort >> 4; entityIndex &= 0xfff;` puts the whole loop on retail regs (entityIndex ebp decoded in place, lightmap ebx, actualTechnique esi, material edi; fn 1248, address unchanged), but the entry zero web moves to ebx (retail esi) and the nextDepth/materialTime zero to esi (retail edi): 1838165 (-101). Same with lightmap as if/else too (inert, 1838165). Reverted. Cause: the ternary leaves a decode temp (ecx) + copy, so entityIndex is a separate node and pops before lightmap; with the if/else form the zero web (live only to the second `extended` test) is free to share a reg with lightmap or actualTechnique and picks lightmap's (ebx), retail shares actualTechnique's (esi). Next: keep the if/else entity decode and find what ties the zero web to actualTechnique (retail rematerialises `xor esi,esi` at the loop tail 1002fc61).
- Retail `xor esi,esi` at 1002fc61 is not a source zero def: it is the same zero web rematerialised after actualTechnique (esi) dies, then used after the loop (tess count cmps, depthRange cmp, push 0, currentEntity = 0). Ours (probe A) rematerialises the same web at the loop head in ebx. GAIN=2 walk of probe A in build/ow/ow.txt (64 pops), nodes not yet mapped to variables.
- On probe A: actualTechnique as a function-scope named local: byte-identical to A (1838165), inert. Lightmap decoded before material (so lightmap is live across the second `extended` compare and cannot share the zero's reg): prologue reshuffles (push esi/edi, zero edi), 1838168, still below base 1838266. Both reverted. Node map from GAIN=0 not done.
2026-12-02 gfx-c RB_RenderDrawSurfList 1.3 on a2285b48: `bool mergeable;` + `else mergeable = true;` (1.3 only): the mov cl,1 arm moves to the fn end instead of retail's spot before the ignore block, 1838410 (H2 base 1839096). Reverted. Combined test with explicit `actualTechnique == -1 || !techniques[t]` instead of RB_HasTechnique: drift (956793).
2026-12-02 gfx-b RB_RenderDrawSurfList 1.0 with every 1.3 form (if/else drawSurf/step, if/else decode, hoisted nextDepth, helper restores) on 4ab78a0d: fn diff 1175 -> 252 but 1248 B vs retail 1.0 slot 1232, drift (52.686%). Retail 1.0 has the same branchy decode and fchs/fchs restore; one of the 1.3 forms adds 16 B in 1.0. Reverted.
- 2026-12-02 gfx-c R_LoadOccluders 1.3: VectorCopy(plane, coeffs) alone 42.909%; plus firstPlane local + planeIndices[firstPlane + planeIndex] (scratch ~/cltest/oc o4 = retail inner plane loop) 42.915%. Both drift: retail's outer loop is entered by jmp with `in` biased to +0xc (firstPortalVertex), ours falls into the top. Outer loop shape still open. Reverted.
- 2026-12-02 gfx-d R_ProjectPortal 1.3: AddPointToBounds2D(screenSpaceWinding[index], mins, maxs) for the 4 min/max ifs: 41.897%, size changes. Reverted. Retail keeps the projected x in the array and reloads [esp+ebx*8+8]; ours forwards x*invW via fst to a temp.
- 2026-12-02 gfx-d Image_LoadWavelet 1.3: levels via Image_CountMipmapsForFile(fileHeader) - 1 (same loop shape as retail): 45.475%, size changes. Reverted. Residue is colouring: retail width eax, height ecx, levels edi, dimension edx; ours edx/edi/ecx/eax.
- 2026-12-02 gfx-d Image_LoadWavelet 1.3: level loop over fileHeader->dimensions[0]/[1] instead of decode.width/height: 45.472%, drift. Reverted.
- 2026-12-02 R_LoadOccluders retail read (1.3 100044dd): the outer jmp is only a 2 B hop over the 3 B loop-top pad; the real diff is the `in` IV kept in [esp+0x10] biased +0xc (firstPortalVertex) and count in [esp+0x14]. Scratch ~/cltest/oc: o4 + index loop (oA), for with ++in/++out (oB), vertices statement first (oC): none bias `in` (all unbiased, out+4 like retail). Next: find which address expression of in+0xc makes c2 pick that base (LoadSurfaces bias came from a VectorCopy pointer arg).
2026-12-02 gfx-e R_SkinXSurfaceSkinned with the BlendedSse index loop (base 4ab78a0d): 1.3 48.527% (drift, as 12-01). GAIN=0 map:
  modelSurface 99b0, bones 9a10, surface 9b90, cachedOffset 9cb0, out 9bd8, boneOffset 9c20 (movsx), zero 9950. GAIN=2: out gains
  +3/+4 per call block (6 calls, Q points of the arg copies) to n3 0x2a; boneOffset only gets the def, two `== -1` compares (N=1)
  and the two Rigid calls (Q4) = 0x18. Pop order surface 0x2b, out 0x2a, bones 0x1b, cachedOffset 0x1a, boneOffset 0x18. Retail
  needs boneOffset (ecx) coloured before out (edi). No source edit tried this round.
- 2026-12-02 gfx-e R_LoadSurfaces VectorCopy on xyz+tangent+binormal+normal: c2 unrolls the vertex loop x4, 40.366%. Reverted (tangent-only landed).
- 2026-12-02 gfx-d R_ProjectPortal 1.3: `float *point = screenSpaceWinding[index]` for the stores + min/max ifs: 43.789%, size changes. Reverted. Scratch ~/cltest/pp does not reproduce our build (spills w too).
- 2026-12-02 gfx-d XSurfaceRotateNormal row 0 written in retail emitted order (n2,n0,n1): total identical 1839672 (inert, as the operand-order rule says). Lever left: name the normal/pos addresses differently (retail biases the vert pointer +0x34 in ecx, ours in eax).
- 2026-12-02 gfx-e XSurfaceGetVerts `const float *pos = vert->offset` in both loops on top of the normal locals: fn 200 -> 246 diff bytes, 99.149%. Reverted.
- 2026-12-02 XSurfaceGetVerts on dccd20dc (fn 200): normal at fn scope 294, vert assigned before boneOffset 236, both 293. All reverted.
- 2026-12-02 on dccd20dc: XSurfaceGetVerts vert assigned inside each branch: fn 200 -> 261. R_SkinXSurfaceBlended `*in` for in[0] in R_BlendSkinPosition row 0: inert; `const float *offset = blend->offset` passed to the blend helper: inert. Scratch ~/cltest/bl: the helper alone gives retail's row 0 (fld in[0]; fmul axis00) for every spelling, so ours flips from context in the full fn. R_PreSkinXSurface one `GfxBackEndData *data = frontEndDataOut` for both blocks (1.3 test): fn 195 -> 199. All reverted.
- 2026-12-02 R_LoadPortals 1.3 (fn 222): retail reloads coeffs from memory for the side tests, ours forwards the copied regs. Scratch ~/cltest/pt (full loop body) reproduces ours; dropping the `outPlane` local (VectorCopy into out->plane.coeffs, R_SetDpvsPlaneSides(&out->plane)) gives retail's reload in scratch and in the build, but fn 222 -> 265: copy temps colour eax/ecx/edx (retail edx/eax/ecx) and the side tests load all three before testing (retail load-test-load, one eax). Next: side-test shape of R_SetDpvsPlaneSides on top of this. Same edit in R_LoadOccluders: inert. Reverted.
- 2026-12-02 R_StaticModelBounds 1.3 (fn 202): per-vertex `const float *v = vert` alias 201 (flips the dot0 term order, now reverse of retail; retail emits dot0 in exact source term and operand order); `const vec3_t *ax = axis` inert 202; dots as `dot = t0; dot += t1; dot += t2;` 204, with v alias 206; v alias in dot0 only 203. Reverted.
- 2026-12-02 R_AddXModelSurfaces 1.3 (fn 175, sceneEnt/surface ebx/ebp swap): surfType local for both uses 224; xsurf local for the count adds: size change, drift. Reverted.
- 2026-12-02 R_AddXModelSurfaces: sceneEnt->materials[index] read twice (no material local): inert 175. Reverted.
- 2026-12-02 R_DownsamplePixelData (fn 177): inner-loop adds in 2,0,1 order 178; frac adds in 2,0,1 order: size change, drift. Reverted.
- 2026-12-02 r_model.cpp normal pointer local at each in->normal site (lines 783, 829, 866, 945: Skinned/Blended SSE and x87 rigid calls): all four inert (1839742). The normal-local lever pays only on the inlined x87 dot helpers (XSurfaceGetVerts).
- 2026-12-02 XSurfaceGetVerts bone path: one boneMat local per vertex for both calls (after/before the normal local): fn 200 -> 457/455. Retail recomputes the matrix pointer per call. Reverted.
- 2026-12-02 XSurfaceGetVerts common path: texCoord block before the normal block: fn 200 -> 228. Reverted.
- 2026-12-02 helper-form batch on dccd20dc: RB_TessSunBillboardDx7 VectorCopy(clip, xyz) 53 -> 49 KEPT; inert: R_CreateParticleCloudBuffer VectorCopy, R_SortGfxAabbTree VectorCopy x6, Image_GenerateCubemapFunction VectorClear x3, R_CreateShadowCookie VectorLengthSquared, R_FinishLoadingAabbTrees_r ClearBounds, R_SkinXSurfaceBlended VectorScale; worse: RotatePointAroundVector VectorCopy 62 -> 74, R_LoadSurfaces Vector2Copy tex/lmap 603 -> 756, R_MarkFragments VectorNegate 769 -> 1012.
2026-12-02 gfx/13-b client-text sweep (mp-1.3 universal): RotatePointAroundVector, MatrixMultiply43, VectorRotate, MatrixRotationX, IntersectPlanes exact with client text, KEPT (1.3 1839742 -> 1839886 with the Dx7 billboard). Com_Filter client text (toupper filter-first, qtrue/qfalse): 7 -> 9, reverted; gfx keeps its name-first spelling (TRIED 5395).
2026-12-02 client header helpers: I_sel as client ternary KEPT (R_WaterMipmaps 52 -> 7, 1.3 1839886 -> 1839931). I_clamp as client nested I_sel: size change, 48.9%, reverted.
2026-12-02 RB_SetIndexData late ebx save: assignment inside the if for Lock result, lockBytes copy local: inert; baseIndex dropped (offset >> 1 at return): 159 -> 248. Reverted.
2026-12-02 RB_SetIndexData 1.3 flags: ->used ? KEPT (exact); flags inline in the Lock call: inert; '!overflow && offset': size change 54%.
2026-12-02 R_CreateDevice 1.3 flags 'multithreaded *= MT; HW + multithreaded': 163 -> 304. Reverted.
- 2026-12-02 gfx-e R_GetConsoleIcon (1.3, 276): `unsigned int entry = (unsigned short)string[index]`: identical; `int value = (unsigned char)entry`: 288 (+12). Reverted. Retail loads the word as `xor ecx,ecx; mov cx,[..]` then copies to eax for value; ours movzx. Value slot cause (string home reuse) still open.
- 2026-12-02 gfx-e R_SetPicmip (1.3, 153): gfxow GAIN=1 walk run; `changed = true` moved between `picmip = minPicmip` and the global store: identical. Reverted.
- 2026-12-02 gfx-e R_SetPicmip (1.3, 153): `imageGlobals.picmip = minPicmip; picmip = imageGlobals.picmip;` in the clamp: 155 (+2). Reverted.
- 2026-12-02 gfx-e R_DownsamplePixelData (177): nextSample = bytesPerPixel * stride (Upsample sibling order), `next` declared at fn scope, no frac local (newSize - residual inline x3): all identical. Reverted. Retail keeps color[0] in edx, color[2] in ebx and `next` in a stack home; ours color[2] spilled and next in edx.
- 2026-12-02 gfx-e R_DownsampleMipMapBilinear (257): srcRowPitch computed before dstWidth/dstHeight: 260 (+3, R_WaterMipmaps 7 -> 8); `if (dstWidth && dstHeight)`: identical; `dst[rowIndex * texelPitch * dstWidth]`: size change (45.2%). Reverted.
- 2026-12-02 gfx-e Image_GenerateCubemapFunction (258): `float origin[3]` declared after rowBase/direction: identical (decl order inert). Diff is slot layout: retail faceAxis walker/face count at [esp+0x4c]/[esp+0x50], ours [esp+0x40]/[esp+0x44] (3 dwords lower). Reverted.
- KEPT 2026-12-02 gfx-e Image_GenerateCubemapFunction: plain `float right[3], up[3]` instead of axes[2][3] + right/up pointers: fn 258 -> 166, 1.3 99.172 -> 99.176% (+92 B).
- 2026-12-02 gfx-e Image_GenerateCubemapFunction (166 after right/up fix): origin declared last: identical. Left: origin slot (retail [esp+0x14], ours [esp+0x48]), face walker/count slots (retail 0x4c/0x50, ours 0x44/0x40), x87 order in the rowBase/direction copy. Reverted.
2026-12-02 gfx-c R_AddStaticModelWithCull 1.3 (143): final store as rg.smodelDyncs[smodelIndex].viewCount (twin R_AddStaticModelDirect form): fn 288 -> 304, size change. Reverted. viewCount local declared after instance: inert 143. Residue = reg colour (retail ecx/edx for viewCount/dpvsGlob after the cull call, eax pushed for stackLevel arg).
2026-12-02 gfx-c R_ProjectPortal 1.3 (352): invW computed after the x sum: inert; x and y stores together after both sums: inert. Reverted.
2026-12-02 gfx-c R_MarkFragments 1.3 (769): dists[4] written out as n[2]*p[2] + n[1]*p[1] + n[0]*p[0] - radius: that dot now matches retail term order (y,z,x emit), but fn 769 -> 1035 (slot/reg cascade later), score 99.172 -> 99.157. Reverted. Lead: term order fixable locally; needs a paired change that keeps the rest.
2026-12-02 gfx-c R_MarkFragments 1.3: same z,y,x write-out on both dists[4] and dists[5]: 1026, 99.158%. Reverted. 3 builds on R_MarkFragments family/ProjectPortal with no gain; parked.
2026-12-02 gfx-b R_SkinXModel memcpy through a surfs local (retail builds dst in edi): byte-identical, inert. Reverted.
2026-12-02 gfx-b R_SkinXModel PreSkin loop: `int index = 0;` declared before surfPos, `for (; ...)`: 347 -> 339, 1.3 1840116 -> 1840124. Kept. Left: index/surfPos still esi/edi swapped vs retail.
2026-12-02 gfx-b R_SkinSceneDObj index declared before cursor (the R_SkinXModel win): inert 390. R_SkinXModel index declared before needSkinningSurf too: inert 339. R_AddXModelSurfaces count declared at the top: inert 175. All reverted.
2026-12-02 gfx-b R_PreSkinXSurface (195; retail frontEndDataOut in ecx loaded before the renderer read, ours eax): 1.3-only GfxBackEndData *data local for the temp-skin block: inert. needed = vertCount * (ternary) operand swap: inert. Reverted.
- 2026-12-02 R_LoadSurfaces KEPT indexBase = load->fileBase + indexLump->fileofs (reuse the lump pointer; commuted/&fileBase[] forms inert): 603 -> 71, .text diff 14928 -> 14396.
- 2026-12-02 R_LoadSurfaces (71): &load->fileBase[indexLump->fileofs]: inert; int lmapIndex = (short)lightmapIndex local (sibling form) for merge: inert. Left: retail folds +1 of &lmapMergeInfo[i] into lea disp (lea eax,[eax+eax*4+5]), ours inc+lea; ecx/eax swap at add 0x44; indexBase reloads header (retail) while ours reads indexLump. Reverted.
- 2026-12-02 R_LoadWorldInternal (176, inlined R_LoadLightGridColors: retail loads fileBase before the lump fields): Com_Memcpy src &load->fileBase[lump->fileofs]: size change 42.6% (inline decision moves). Reverted.
- 2026-12-02 R_LoadSurfaces vertex loop IV order (retail bumps dst before src; ours src first), scratch ~/cltest/ls p1-p4: in/out pointer locals (either or both) flip the order only with out declared first, but every pointer-local form unrolls the loop (81 -> ~245 asm lines) = size change. Not built.
2026-12-02 gfx-b XSurfaceRotateNormal row 0 natural order (n0,n1,n2): XSurfaceGetVerts 200 unchanged, inert. Reverted. Skinned arg regs: both callers (R_SkinXModelSurface, R_SkinXModelCmdSurface) differ only in 'mov ecx,edi' vs retail 'mov edx,edi' (2 lines each), so the convention is callee-chosen; no caller-side shape to change.
2026-12-02 gfx-b R_SkinXSurfaceBlended 'if (weights) {...} else ++in;' (retail falls through into the weighted path): fn size changes, 1.3 48.511% drift. Reverted.
2026-12-02 gfx-b R_SkinXSurfaceBlendedDx7Sse 'in' declared before 'remaining' (retail reads verts first): fn 342 unchanged, 1.3 1840682 -> 1840663. Reverted.
2026-12-02 gfx-b R_PreSkinStaticSurface (141 B; retail surfaceIndex in edi, out in esi, ours swapped): skinned 'out' declared at fn top: inert. Reverted.
2026-12-02 gfx-b R_PreSkinStaticSurface GfxStaticSurface *surface local hoisted to after the material store: 141 -> 406 B, 1.3 1840682 -> 1840404. Reverted.
2026-12-02 gfx-b XSurfaceGetVerts pos local in the rigid loop only: 200 -> 202, total -2. Reverted.
2026-12-02 gfx-b R_SkinXSurfaceSkinned: boneOffset declared before out (assigned after): inert. Dx7 branch inverted (boneOffset != -1 -> RigidDx7 first, else-if chain): inert. Callers unchanged (R_SkinXModelSurface 1). Reverted.
2026-12-02 gfx-b R_PreSkinStaticSurface cached-path pointer formed before the cachedLods test: inert. Reverted.
2026-12-02 gfx-b XSurfaceGetVerts rigid vertCount assigned before the for: inert. boneOffset local dropped from the test (surf->boneOffset != -1, re-read inside): fn shrinks 736 -> 704, drift 51.1%. Reverted.
- 2026-12-02 R_LoadSurfaces vertex-loop IV order, real build (base 71): block-scope out = &verts[index]: size change 39.8% (unrolled); fn-scope out = verts walked by index: inert (copy-propagated); out walked by ++out with src indexed: size change 39.6%. Reverted, 3 builds no gain.
- 2026-12-02 R_LoadOccluders KEPT out->vertices statement first in the loop body: 413 -> 410, 1.3 1840674 -> 1840676.
- 2026-12-02 R_LoadOccluders (410) vertexCount moved up next to vertices: size change 42.95%. Reverted.
- 2026-12-02 R_LoadPortals KEPT R_SetDpvsPlaneSides(&out->plane) (outPlane kept for the copy): 222 -> 206, 1.3 1840676 -> 1840692.
- 2026-12-02 R_LoadPortals (206): VectorCopy(plane, out->plane.coeffs) 265; out->plane.coeffs[3] = -plane[3] 265 (both worse). KEPT outPlane = &portals[index].plane declared before out: 206 -> 205, 1.3 1840692 -> 1840693. Residue: retail reloads coeffs[0] from memory before the side test, ours forwards the copy register.
- 2026-12-02 R_LoadOccluders (410) outPlane declared at the top of the plane loop body: size change 43.3%. Reverted. The +0xc bias on in never appeared in any real-build form tried this round.
2026-12-02 RB_TessSunBillboard offset[4] (frame pad try): inert, 155 lines unchanged.
2026-12-02 RB_TessSunBillboard inline clip[3]*w/h/bias per vertex (no offset array, Mac has none): 155 -> 326 worse. Reverted.
2026-12-02 RB_ExecuteRenderCommands 1.3 C++ bool touchImages = deviceLost != 0 (retail forwards al=1 from the set path): 328 -> 337 worse. Reverted.
2026-12-02 R_ImageList_f sizeKB = mem / 1024.0f (pool slot 10 vs 1/1024): identical build. Reverted.
2026-12-02 R_ImageList_f inline 10.0f > mem*k compare (10 textually first): fn 2 -> 179, pool order unchanged (TessCylinderDx7 163). Reverted; pool order is not plain textual order inside one statement.
2026-12-02 R_CreateDevice 1.3 'DWORD behavior = HW + (enabled != 0) * MT' local then pass: 163 -> 298. Reverted.
2026-12-02 RB_GaussianFilterImage 1.3 sourceImage load hoisted above RB_VirtualToSceneRadius (retail loads esi at top, stores after the pushes): inert (152). Reverted.
2026-12-02 RB_GaussianFilterImage 1.3 filter.sourceImage stored first (before finalTarget): 152 -> 85 KEPT.
2026-12-02 gfx-b R_SkinSceneDObj (Mac shape): one function-scope loop index 'i' shared by both loops: inert. No state local (cullState cast at each use): inert. Reverted.
2026-12-02 gfx-b R_AddXModelSurfaces ent local declared after the loop: fn 304 -> 288 slot, drift 49.7%. Reverted.
2026-12-02 gfx-b R_PreSkinStaticSurface: staticSurfs + surfaceIndex form: inert; one top 'out' shared by the cached path (cast) and the skinned path: inert. Reverted.
2026-12-02 gfx-b R_SkinSceneDObj surfBuffer..surfCount in a block scope: inert. Reverted.
2026-12-02 gfx-b R_SkinXSurfaceBlendedDx7Sse no dst copy (out stepped directly; retail spills out to the loop slot [esp+0x14]): 342 -> 371. Reverted.
2026-12-02 gfx-b XSurfaceOptimizeRigid: size as (ternary) * vertCount: inert; no vb local (&surface->surfRigid.vb in the call): inert. Reverted.
2026-12-02 gfx-b R_AddXModelSurfaces full Mac shape (no sceneEnt local, scene.sceneEnts[entIndex] at each use, three debug-string calls): 175 -> 288, 1.3 99.206 -> 96.834. Reverted.
2026-12-02 gfx-b R_AddXModelSurfaces no sceneEnt local only: 175 -> 255, drift 96.836. Reverted.
2026-12-02 gfx-b R_SkinXModel 'for (surfPos = surfBuffer, index = 0; ...)': size +16, drift 48.9. Reverted.
2026-12-02 gfx-b R_SkinXSurfaceBlendedDx7Sse local order: (remaining, in, dst): 342 -> 337, total -14; (in, remaining, dst): 342 -> 331 but R_SkinXSurfaceSkinned 154 -> 172 (callee body moves the caller), total -8. Rejected. Lead: Dx7Sse's local order moves Skinned's bytes; find a Dx7Sse order that gains in both.
2026-12-02 gfx-b R_SkinXSurfaceBlendedDx7Sse (in, dst, remaining): same as (in, remaining, dst), 331 / Skinned 172. Cause seen: with 'in' read first, Dx7Sse's LTCG convention becomes surface=ecx, out=edx (retail surface=eax, out=ecx), but the out spill now lands at retail's [esp+0x14]. The surface register follows where the vertCount ends up (retail count in eax, in in edx; ours in in eax, count in ecx). Lead: an in-first form that keeps the count in eax, which should give back retail's eax/ecx convention and stop Skinned from worsening.
2026-12-02 gfx-b R_SkinXSurfaceBlendedDx7Sse in-first with a counted for loop (remaining in the for): identical to the while form (331 / Skinned 172). Reverted.
2026-12-02 RB_GaussianFilterImage pingPong[1] before [0]: inert (85). Reverted.
2026-12-02 RB_GaussianFilterImage finalTarget after pingPongs: inert (85). Reverted.
2026-12-02 RB_StretchPicRotateCmd radians local (Mac L663) before FastSinCos: inert (65). Reverted. Mac shows per-vertex inline helper scopes (L358-363 x/y/v) = vertices built by a helper, untried.
2026-12-02 gfx-d RB_ApplyGlowFilter 1.3 sourceImage via a local loaded after RB_VirtualToSceneRadius (GaussianFilterImage twin form): inert (48). Reverted.
2026-12-02 gfx-d R_SkinCachedVertices 1.3 normal copy locals: y,x,z 135; z,y,x 136 (copy order = retail z,y,x but slots z 0x20/y 0x1c/x 0x18 vs retail x 0x20/z 0x1c/y 0x18); `float xn, zn, yn;` then z,y,x assigns: identical 136. Slots follow assign order, not decl. Base 134. Reverted.
- 2026-12-02 R_LoadLightmaps: lmapData declared before lmapDataSize: inert. KEPT lump = &load->header->lumps[1] local for filelen/fileofs: 1103 -> 1098, 1.3 1840772 -> 1840777 (post gfx/13 merge base).
- 2026-12-02 R_LoadLightmaps short groupIndex on top of the lump local: still -16 B (42.68%). Reverted. KEPT R_LoadLightGridColors source pointer computed before the alloc (const byte *in = fileBase + lump->fileofs): inlined copy in R_LoadWorldInternal 176 -> 33, out-of-line copy 0 -> 73, 1.3 1840777 -> 1840855.
- 2026-12-02 R_LoadLightmaps (1098): pageSize = wide0 << 20 times high0: 1101 (worse); lump local moved above R_BuildLightmapMergability: size change 42.68%. Reverted. load still in ebx, 0x200 still in ebp.
- 2026-12-02 R_BuildLightmapMergability: groupCount declared just before placed: 247 -> 298. Reverted.
- 2026-12-02 R_LoadLightGridColors both copies: src local after the alloc, and alloc result in a colors local then stored: both give out-of-line 0 / inlined R_LoadWorldInternal 176 (= original); only src-before-alloc gives 73 / 33. Kept that (net +78).
- 2026-12-02 lump-local sweep: in r_bsp_load_obj only R_LoadSurfaces/Lightmaps/Occluders/Portals/WorldInternal still differ (all other loaders exact, left alone). R_LoadOccluders lump local for lumps[18]: inert (410).
- 2026-12-02 R_LoadLightmaps (1098, base 1840855): widths/heights interleaved per index: 1101 (worse); groupIndex/placed = 0 declared before the memset (retail keeps a zero in ebx across memset+alloc: cmp eax,ebx, groupIndex/placed stores from ebx): -16 B size change, 0x200 still in ebp. Named-constant / sizeof*count forms for the 0x200 alloc not built: same constant after folding. Reverted.
- 2026-12-02 gfx-e Image_GenerateCubemapFunction volatile rowOffset (after right/up fix): VectorMA(rowBase, row + 0.5f, up, direction) replacing copy+adds: 768 (-32, size); plain `rowOffset = row + 0.5f`: 784 (-16); `row + 0.5` (double): same 784; rowOffset at fn scope: same 784. Reverted. Retail row block: rowBase[0..1] fld'd onto x87, rowBase[2] copied as int to direction[2], rowOffset fstp to [esp+0x3c] and used as fmul memory operand, direction[0/1] = up*ro + st, direction[2] += up[2]*ro. The memory round trip still needs a real cause.
- 2026-12-02 gfx-e R_DownsamplePixelData: inner loop as `int next = ...; while (next <= 0) { ...; next += newSize; }`: fn identical (177). Reverted.
- 2026-12-02 gfx-e R_DownsamplePixelData: next = residual - oldSize + newSize: identical. Reverted.
- 2026-12-02 gfx-e Image_LoadWavelet (441): mip loop as `for (dimension = 1; cond; ++levels) dimension <<= 1;` gives retail's shl-then-inc order but 442 (+1), picks unchanged; plus int width/height locals feeding decode and the loop: 560 B size change. Reverted. Named walk (NAMES=1): pick order dimension (n3 0x24) -> eax, one dims temp (0x1c), levels (0x1a) -> ecx; retail needs width/height temps above dimension and levels (width eax, height ecx, dimension edx, levels edi).
- 2026-12-02 gfx-e R_DownsamplePixelData: next computed at the top of the column body (before the color loads): 183 (+6); `residual += newSize` first in the inner body: identical. Reverted. Retail spills next into the bytesPerPixel param home ([esp+0x60]) and reloads/stores it per inner iteration.
- 2026-12-02 gfx-e 1 B SIB cases: R_CopyCubemapShot targa[offset + 18], (targa + 18)[offset]: identical; Material_CacheShaderText text = buffer + nameLength + 1: identical. Reverted.
- 2026-12-02 gfx-e Image_Register retail Alloc/if(!Load) form + Material_FinishLoadingTexdef single-exit 'bool loaded' (to bring back retail's mov al,1 path): size ripple, FixupBinary start 0x1001c700 (+0x10), 1.3 46.7%. Reverted.
- 2026-12-02 gfx-e Material_FinishLoadingTexdef bool-loaded single exit: alone 394 -> 419 (FixupBinary), FinishLoadingTexdef exact; 'loaded = true' default + if (!image) loaded = false: FixupBinary 336 B size change. Reverted.
2026-12-02 gfx-d RB_TessSunBillboardDx7 1.3 clip sum as (m1*s1 + m2*s2) + m0*s0 and scale*clip[i] written out (retail fld m2 first, fld scale first): fully inert (49), operand order not from source order. Reverted.
2026-12-02 gfx-d RB_TessXModelSkinnedCached 1.3 'int stride = renderer; stride = stride == 2 ? 36 : 64;' (retail shares edi for renderer+stride): inert (75). Reverted.
2026-12-02 gfx-d RB_DrawTextQuad 1.3 y1/y2 as width[1] then += org[1] (retail loads width first): 37 -> 39, total -2. Reverted.
2026-12-02 gfx-c round 2 (base after gfx/13 merge 1840753 99.206%): R_MarkFragments dists[4] z,y,x write-out alone: 1035, 99.191%. It fixes the dists[4] order and the pointIndex-loop slot pair (0x10/0x14), but flips the loop dot (fld [ebx+4] first, retail [ebx]) and later fld/fmul operand orders. DotProduct(points[0], normals[4]): identical (c2 canonicalizes). Plus the loop dot written out x,y,z: size change (46.6%).
2026-12-02 gfx-c R_MarkFragments dists[4] z,y,x + edge01/edge21/scaledNormal block-scoped in the tri loop: same as dists[4] alone (1035). Reverted. 5 builds, parked. Next: what pins the pointIndex-loop dot order once dists[4] changes (maybe normals[4] via VectorCopy vs axis[0] directly).
2026-12-02 gfx-c R_PointLightRanksBefore int return + retail compare + deltaA declared at its use (own statement): 165 -> 166, 99.206 -> 1840750 (-3). Reverted.
2026-12-02 gfx-c R_MarkFragments dists[4] = DotProduct(axis[0], points[0]) - radius: 1049, 99.191%. Reverted.
2026-12-02 gfx-c R_PointLightRanksBefore Bool kept, deltaA declared at its use: identical (165).
2026-12-02 gfx-c R_PointLightRanksBefore deltaA in its own block (distA outside): identical (165). Reverted. R_CreateShadowCookie pad: not built (no new lead beyond the 11-30 level-dump notes).
2026-12-02 gfx-c R_ProjectPortal x accumulated directly in screenSpaceWinding[index][0] (array the only spelling, *= invW): identical (352). Reverted.
2026-12-02 gfx-c R_DrawShadowCookies retail first is a byte (sete [esp+3]); bool first on current base: 832 (-16, 50.3%); + clearColor via Vector4Set: identical 832. Retail stores clearColor as 4 immediates after the count load and has no zero register; ours holds 0.5 in eax and 0 in ebx/ebp. Reverted.
2026-12-02 gfx-c KEPT R_DpvsPlaneSetDist: coeffs[3] = dist - DotProduct(point, coeffs) (local, point first): SetDistAndSides 12 -> 8, SetDist 6 unchanged, 1.3 1840753 -> 1840757.
2026-12-02 gfx-b R_SkinXSurfaceBlendedDx7Sse round 5 (base after merge 1840951, Dx7Sse 342, Skinned 154). Base already has retail's convention (surface eax, out ecx); only out's separate home [esp+0xc] and the in/count registers differ (retail in edx, count eax). Every variant that changes the first reads flips the convention and costs Skinned +18 (a 'mov edx,ecx' at the call):
  (remaining, in, dst) and (remaining, dst, in): 337, surface eax / out edx, total 1840937.
  no dst copy on (remaining, in, dst): 371, frame 0x38 (retail 0x48, so dst is a real slot), Skinned 189.
  (dst, in, remaining) with --remaining before the memcpy (retail loads count before the copy, dst after): 342, out arrives eax, 1840932.
  (dst, in, remaining) as if (remaining <= 0) return; do {} while (--remaining): 350, 1840924.
  All rejected. The named walk (gfxow NAMES=1) hit an AssertionError (696) inside gfxow.sh; no names were printed.
2026-12-02 gfx-b R_SkinXSurfaceBlendedSse (retail frame 0x88 = more xmm spills): coords unpack moved after the weight loop: size 576 -> 592 slot, drift 48.8. normalColor first shuffle before the weight loop: same size drift. Reverted.
2026-12-02 gfx-b R_SkinXSurfaceSkinned out = variant; if (cached >= 0) out = lock + offset (lane D fresh-local/if shape): fn 208 -> 192, drift 48.6. Reverted.
2026-12-02 gfx-b R_SkinXSurfaceBlendedSse with a 'GfxVertex *dst = out;' copy (stores via dst): Skinned's prologue becomes retail's (modelSurface edx, surface eax, bones esi; was ecx/edi) but Skinned keeps out in ecx and is 16 short (192 vs slot 208), drift 48.58. Same coupling as the index-loop form (11-30). On top of it, all inert for Skinned (192, 172 diff): boneOffset read before out; typed out locals per renderer branch; boneOffset == -1 as the outer if. Remaining gap: retail gives boneOffset ecx (Rigid's arg) and keeps out in edi; ours gives out ecx (Blended* arg) and boneOffset edx.
2026-12-02 gfx-b BlendedSse dst copy + Skinned 'const bool rigid = boneOffset != -1' tested in both renderer branches: NO drift (Skinned back to its 208 slot), BlendedSse prologue now retail (out edx -> edi = out+0x20), fns differ 142 -> 138, but bytes 14130 -> 14175 (BlendedSse 488 -> 501, Skinned 154 -> 190: setne flag + ebp frame, out still not in edi), 1.3 1840951 -> 1840903. Rejected. Same dst + Skinned without a boneOffset local (surface->boneOffset at each use): Skinned 192, drift. Reverted.
- 2026-12-02 R_LoadLightmaps zero-in-ebx chase (base 1098): groupIndex/placed = 0 hoisted before memset (+ short groupIndex): 1552 B, 1298; group->wideCount in the tile loop instead of wideCopy: identical. Retail preheader reloads wideCopy through the group pointer after the tileCount guard and divides by memory. KEPT short groupIndex + scaleX/scaleY/wideCopy declared inside the tile loop + wide/high read as groupInfo[groupIndex].x (group pointer only for wideCopy): size back to 1568, 1098 -> 967, 1.3 1840855 -> 1841082.
- 2026-12-02 R_LoadLightmaps (967): interleaved 512 stores 970 (worse); bytesPerPixel declared first: inert; header-relative lumps[1] with fileofs first: size change 42.68%. KEPT lump local with lmapData (fileofs) before lmapDataSize: 967 -> 966, 1.3 1841082 -> 1841083.
- 2026-12-02 R_LoadLightmaps (966): oldIndex read after row/col (retail loads reorder[] after the idiv): size change 42.68%; dst offset as rows * row * wide: inert. Reverted. Residue: retail keeps the group pointer (lea) and stores the sign-extended groupIndex to a slot; product order wide-then-row in the dst offset.
2026-12-02 gfx-d RB_TessSunBillboardDx7 1.3 column pointer local (column[8]*sun[2] + column[4]*sun[1] + column[0]*sun[0]): inert (49). Reverted. Note: gfxow.sh needs an absolute TREE path and a short prefix (cave < 688 B: '?RB_TessXModelSki' fits, '?RB_TessXModelSkinnedC' does not).
2026-12-02 gfx-d R_SkinCachedVerticesDx7 1.3 normal copy locals before AxisTransformVector: z,y,x inert (44); x,z,y 50. Retail slots n0 0x14, n1 0x18, n2 0x1c with n2 loaded first; ours n1/n2 swapped. Reverted.
2026-12-02 gfx-d RB_TessXModelSkinnedCached colour walk (gfxow '?RB_TessXModelSki'): pop order xsurf, stride, renderer temp (n3 0x16), buffer; renderer temp is a nameless node popped after stride, so it cannot take stride's edi. Lever: make the renderer value a node popped before stride (not yet found; local/same-var forms inert).
2026-12-02 gfx-c R_DpvsPlaneSetDist written out point[k]*coeffs[k] x,y,z: 1840426 (-331, 175 fns). Reverted. Standalone SetDist copy (6) still loads coeffs first on all three terms.
2026-12-02 gfx-c R_AddStaticModelWithCull if (!outside) { store; publish } form: identical (143). Reverted.
2026-12-02 gfx-c R_AddBevelPlanes VectorCopy(bevelVerts[0], bevelVerts[4]) moved after R_GetSidePlaneNormals (callee never reads [4]): 231 -> 352. Reverted.
2026-12-02 gfx-c R_PortalClipPlanes normal-plane block via R_DpvsPlaneSetDistAndSides(plane, winding[index], 0.001f): PortalClipPlanes -> 32, 1840727. Reverted.
2026-12-02 gfx-c KEPT R_AddBevelPlanes: bevel plane dist + sides via R_DpvsPlaneSetDistAndSides(&planes[planeCount], bevelVerts[index], 0.001f): 231 -> 177, 1.3 1840757 -> 1840812 (99.209%).
2026-12-02 gfx-c R_AddBevelPlanes (on 5265ed79) bevel test DotProduct(windingNormals[v], coeffs): 177 -> 181. Reverted. Left: retail pushes the R_GetSidePlaneNormals args inside the 4th unrolled unproject.
- KEPT 2026-12-02 gfx-e: Image_Register else arm as 'if (Image_LoadFromFile(newImage)) image = newImage; else image = 0;' plus Material_FinishLoadingTexdef single exit through bool loaded: Image_Register exact, FixupBinary 394 -> 8, sizes all retail, 1.3 99.216 -> 99.244%.
- KEPT 2026-12-02 gfx-e: Material_FixupBinary constants pointer local assigned first, then stored (same lever as textures): FixupBinary exact, +8 B.
- 2026-12-02 gfx-e R_DrawConsoleText without stringRemaining (&maxChars) retested after the Image_Register fix: still 480 B (16 short), 44.6%. Reverted.
- 2026-12-02 gfx-e Image_GenerateCubemapFunction origin declared inside the face loop: identical (166). Reverted.
2026-12-02 gfx-d R_SkinCachedVerticesDx7 1.3 normal copy locals y,z,x (the R_SkinCachedVertices form): 44 -> 36 KEPT (1.3 +8). y,x,z 46; z,x,y 52.
2026-12-02 gfx-d R_WaterFFT 1.3 loop tests as 'water->N != (1 << log2N)' and log2M declared (= 0) after the first loop: 49 -> 10 KEPT (1.3 1841014 -> 1841053).
2026-12-02 gfx-d R_WaterFFT 1.3 column loop as FFT(H + column, ...) (no columnData walker): 10 -> 0, R_WaterFFT exact KEPT (1.3 1841053 -> 1841063).
- 2026-12-02 R_LoadLightmaps (966, base 1841658 after gfx/13 merge): dst offset (row * wide * rows + col): inert; wide/high via group pointer + wideCopy indexed (inverse of kept): 968; bytesPerPixel stores before the 512 stores: 973. Reverted.
- 2026-12-02 R_LoadOccluders (410): in declared at its initialiser: inert. Both builds keep in spilled to a stack slot (ours too); the only difference left at the loop top is the +0xc base offset and the jmp entry.
- 2026-12-02 R_LoadPortals (205): VectorCopy replaced by three coeff assigns through outPlane: inert. Reverted.
2026-12-02 gfx-c KEPT R_CreateOccluderEdgePlane: dist + sides via R_DpvsPlaneSetDistAndSides(plane, v0, 0.0f), frontal after: 13 -> 11, 1.3 1841008 (99.220%, on merged gfx/13).
2026-12-02 gfx-c R_MarkFragments normals[5] via VectorNegate(axis[0], normals[5]): 769 -> 1012. Reverted.
2026-12-02 gfx-c KEPT R_StaticModelBounds: first max test as 'if (maxs[0] < dot)' (retail fcom form): 202 -> 40, 1.3 1841008 -> 1841172 (99.228%).
2026-12-02 gfx-c R_StaticModelBounds (on 5ccec689) running-sum dots in retail emit order: 40 -> 49. Reverted. Left: retail emits each dot in exact source term/operand order, ours reverses terms 1/3.
2026-12-02 gfx-c R_SetShadowViewParms (6, projectedMins/Maxs slots swapped vs retail): decl order swapped: inert; decls moved to fn top: inert.
2026-12-02 gfx-c R_SetShadowViewParms both min/max compares operand-swapped: 6 -> 16. Reverted.
2026-12-02 gfx-c R_PUBLISH_STATIC_MODEL ent local before sceneEnt (retail computes entities[] first): Direct 58 / WithCull 143 identical. Reverted.
2026-12-02 gfx-c R_PortalClipPlanes 0.001f - DotProduct(winding[index], plane->coeffs) on the new base: identical (2). Reverted.
2026-12-02 gfx-c R_FilterEntityIntoCells_r split test as maxs[t] > localMins[t]: 24 -> 32. Reverted.
2026-12-02 gfx-d R_SkinCachedVerticesDx7 1.3 on the y,z,x copy: retail param order (axis, smodelIndex, baseVert, normalAxis, vertCount, src, material, out): fn 36 -> 33 but caller R_SkinStaticModelCachedCmd 26 -> 30, total 1841063 -> 1841062. Reverted (net -1).
2026-12-02 gfx-d cmp-operand sweep over every differing fn (fnd side, swapped cmp pair on the same line): only Image_LoadWavelet (lane D) and Com_Filter (call-order swap of the two toupper calls, already in TRIED 11-28). No lane-E hit.
2026-12-02 gfx-d RB_RenderDrawSurfList 1.3 'bool mergeable; if (entityIndex == previousEntity) mergeable = true; else {...}' (retail sets cl=1 only on the equal path): 234 -> 892, total -686. Reverted.
2026-12-02 gfx-d R_SkinCachedVerticesDx7 1.3 params (axis, smodelIndex, normalAxis, baseVert, vertCount, src, material, out): Dx7 36 -> 32, caller R_SkinStaticModelCachedCmd 26 -> 29, net +1 (1841527). KEPT. TRIED-5742 order (baseVert before normalAxis): 33/30, net -1.
2026-12-02 gfx-d RB_RenderDrawSurfList 1.3 'bool mergeable = true;' moved above 'ignored = false;': inert (234). Reverted.
2026-12-02 gfx-c KEPT R_StaticModelBounds per-vertex 'const float *v = vert' alias used in dot0 only: 40 -> 37 (merged base 1841828, 99.264%).
2026-12-02 gfx-c KEPT R_StaticModelBounds v alias in all three dots: 37 -> 33, 1841832.
2026-12-02 gfx-c R_StaticModelBounds (with v alias) dots written reverse + operand-flipped: identical (33); term text order is canonicalized.
2026-12-02 gfx-c R_StaticModelBounds dot declared in the vertex loop: identical (33).
2026-12-02 gfx-c R_StaticModelBounds + 'const vec3_t *a = axis' alias: 33 -> 41. Reverted.
2026-12-02 gfx-c R_PointLightRanksBefore 'const float *posA = a->position' alias: identical (165).
2026-12-02 gfx-c R_MarkFragments 'const float *normal = axis[0]' for scaledDot: 769 -> 1026. Reverted.
2026-12-02 gfx-c R_CellSurfaces 'GfxWorld *world = rgp.world' alias: identical (91).
2026-12-02 gfx-c R_FilterStaticModelIntoCells_r split test as maxs[t] > localMins[t]: 31 -> 39. Reverted.
- 2026-12-02 lever sweep on r_bsp_load_obj differing fns (base 1841825 after gfx/13 merge): no compare-operand mismatches left in any of them (all cmp/test diffs are register colour); R_DpvsPlaneSetDistAndSides does not fit R_LoadPortals (dist comes from CM plane[3], not a point). R_BuildLightmapMergability int *firstRow = coupling[first] (retail keeps the row pointer in ebp across the += and best loops): size change 42.64%. R_LoadSurfaces merge as load->lmapMergeInfo + (short)idx: inert (71). Reverted.
- 2026-12-02 Com_Filter (7; only unowned differing fn in gfx_fr_base besides lane-C inline copies): casesensitive compares spelled *name == / != *filter: 9; toupper operands swapped (filter left) at the 3 sites: 9; if (!casesensitive) branch first: 125. Reverted. Cause: ours reuses al (*filter loaded for the casesensitive compare) as the first toupper arg, retail reloads *name first.
- 2026-12-02 R_BuildLightmapMergability frame read: ours has one extra 4-byte slot at 0x4c (coupling at 0x50 vs retail 0x4c); it holds the &coupling[0][first] column pointer, which retail parks in the free slot 0x24. Same value count, different slot packing. Not built.
- 2026-12-02 R_DrawShadowCookies KEPT clearColor declared inside the cookie loop (retail stores it after the count guard, hoisted): 651 -> 650, 1.3 1841825 -> 1841826.
- 2026-12-02 R_DrawShadowCookies (650): bool first on top of in-loop clearColor: still 832 (-16, 50.39%). Ours keeps a zero in ebx/ebp (section-result compare, count compare, clearColor[3]); retail tests with test reg,reg and stores 0 as an immediate, and pushes ebp/esi/edi only after the section call. Reverted.
- 2026-12-02 R_CreateShadowCookie (488): no GfxBackEndData data local: inert. Retail frame 8 (sub esp,8) vs ours 4 (push ecx), and retail pops the CG_UsedDObjCalcPose arg right after the call (add esp,4) where ours merges it into a later add esp,8. Reverted.
2026-12-02 gfx-b v6 (BlendedSse dst + Skinned rigid flag) on 2548ba0c: 1.3 1841825 -> 1841777, fns differ 139 -> 135; exact now: R_SkinXModelSurface, R_SkinXModelCmdSurface, R_SkinXModelCmd, R_SkinRigidXModelCmd (each was 1 B). v6 + Skinned without the flag, Rigid call first in each renderer branch: Skinned 192, drift. Reverted.
2026-12-02 gfx-b v6 with the boneOffset/rigid flag read before out: Skinned 192, drift. Reverted.
2026-12-02 gfx-b v6 Skinned without flag, rigid calls through an 'int rigidOffset' block local: 192, drift. Reverted.
2026-12-02 gfx-b v6 Skinned no flag, boneOffset != -1 as the outer if (Rigid calls first): 192, drift (c2 normalizes the layout). Reverted.
2026-12-02 gfx-b v6 Skinned no flag, out via 'cachedOffset < 0' test and a cacheBase local: 192, drift. Reverted.
2026-12-02 gfx-b v6 with 'const bool blended = boneOffset == -1' instead of rigid: identical to v6 (1841777). Retail BlendedSse also has a loop-entry jmp + pad (jmp; lea esp,[esp]; nop) and spills in->normal-side loads to [esp+0x70]; not reached.
2026-12-02 gfx-b v6 BlendedSse dst declared after in/remaining: identical to v6. Reverted.
- 2026-12-02 gfx-e R_DownsampleMipMapBilinear: srcPos/dstPos set before the early return: call convention now retail (dst in eax, srcHeight on the stack; R_WaterMipmaps exact, frame 0x24 vs retail 0x28) but fn 257 -> 283, net -19 B (99.248 -> 99.247). Plus a dstRowPitch local: +16 size. Reverted; lead: this convention plus retail's early dstWidth*texelPitch slot.
- 2026-12-02 gfx-e R_DownsampleMipMapBilinear retail convention form + rowIndex * (texelPitch * (srcWidth >> 1)): same 283. Reverted.
- 2026-12-02 gfx-e Image_LoadWavelet mip loop compares variable-first (decode.width > dimension ...): identical (441). Reverted.
- 2026-12-02 gfx-e R_DownsampleMipMapBilinear convention form + dstRowPitch: block-scoped in the if (before the row loop): 368 B size change; at fn scope with `dst + dstRowPitch * rowIndex`: product now computed early like retail but the convention flips back (srcHeight in eax) and 368 B. Reverted. Any separate product local costs +16 here.
- 2026-12-02 gfx-e Image_GenerateCubemapFunction rowOffset without volatile: macro-style `direction[i] = rowBase[i] + up[i] * (row + 0.5f)` and elementwise copy + plain `float rowOffset = row + 0.5f` + `+=`: both 768 (-32 size). Reverted. The volatile accounts for exactly retail's fstp/fmul-mem round trip; no plain form keeps rowOffset in memory.
- KEPT 2026-12-02 gfx-e R_GetConsoleIcon: loop reads through a local copy 'const short *text = string' (return text + index): 276 -> 234, 1.3 99.255 -> 99.257%.
- 2026-12-02 gfx-e R_DrawConsoleText: text local copy of string for the loop: identical; plus &maxChars (no stringRemaining): still 480 (16 short). R_GetConsoleIcon value via 'int value = entry; value &= 255': identical. Reverted.
- 2026-12-02 gfx-e R_DownsamplePixelData: src read through a local copy (in): identical. Reverted.
- 2026-12-02 gfx-e Image_LoadWavelet: fileHeader read through a local copy for the flags/dims[2] test: identical. Reverted.
- 2026-12-02 gfx-e R_GetConsoleIcon (234): entry = text[index] without cast, text as const unsigned short *, do/while loop under if (*limit > 0): all identical. Reverted. Left: retail loads entry as xor ecx,ecx; mov cx,[..] and copies to eax for value; no loop-head jmp.
2026-12-02 gfx-d R_SkinStaticModelCachedCmd 1.3 (on the new Dx7 param order): src + baseVert locals before the call 29 -> 37; src local only: inert (29). Reverted.
2026-12-02 gfx-d R_WatersEquivalent 1.3 Dot2Product(w1, w0): inert (10). Reverted.
2026-12-02 gfx-d RB_GetCodeImage 1.3 params (code, image, samplerState): the three callers (SetSamplerFromArgument, SetPixelShaderArguments, SetupPassDx7) 4 -> 2 each (lea order now retail), but RB_GetCodeImage itself 0 -> 44, total -38. Reverted. Lead: keep that order and find the body form that keeps the callee exact.
2026-12-02 gfx-d small tail: RB_TessRailCore, RB_ChangeState_1, R_WaterHkt, R_StoreWindowSettings, RB_TraceSunVisibility, RB_AverageLightColors, RB_FitDirectionalLight differ only in pool addresses: 0.125 (__real@3e000000) sits at 0x1019be50 vs retail 0x1019be34 (users r_dpvs, r_image, r_init R_CreateParticleCloudBuffer, rb_light). Not built.
2026-12-02 gfx-d RB_RenderDrawSurfList 1.3 'if (!worldSpace || !previousWorldSpace) mergeable = false;' instead of mergeable = worldSpace && previousWorldSpace: 234 -> 857. Reverted.
2026-12-02 gfx-d RB_GetCodeImage swapped params (image, samplerState): the whole 44 B body diff is esi/edi swapped (image edi, retail esi); the callee's register per param follows param position, so the swap that fixes the callers' lea order breaks the callee. Callers' lea order with the original params is evaluation order, not param order. Reverted.
2026-12-02 gfx-d pool 0.125 (__real@3e000000): users are identical in both builds (r_dpvs 10006df8/10006fb4, r_image 10011dae, rb_light x6, r_init R_CreateParticleCloudBuffer). Retail slot 0x1019be34 sits between rb_backend 6.2831855 (be30, RB_StretchPicRotateCmd FastSinCos) and r_xsurface 1/65536 (be38); ours at be50 right after r_dpvs 0.25 (owner r_dpvs). Pool order follows the LTCG codegen first-use order across functions (rb_light, r_init, r_dpvs own constants at scattered slots), so the earliest-generated 0.125 user in ours precedes retail's. Moving it needs the F-order (compile slot) of the r_dpvs users, lane C.
2026-12-02 gfx-b walk (gfxow '?R_SkinXSurfaceS', NAMES=1): Skinned pops surface 0x2b, out 0x27, boneOffset 0x18, bones 0x18, modelSurface 0x18. out beats boneOffset by 0xf. Split out per renderer branch via an inline helper: Skinned 208 -> 224, drift 48.5. Reverted.
2026-12-02 gfx-b R_SkinXSurfaceSkinned boneOffset read inside each renderer branch (shorter range): 154 -> 186, 1.3 1841875 -> 1841841. Reverted. 3 builds on Skinned this round, moved on.
2026-12-02 gfx-b R_AddXModelSurfaces 'const float *origin' alias instead of the ent local: 304 -> 288 slot, drift 49.7. Reverted.
2026-12-02 gfx-b R_SkinSceneDObj pointer aliases (surfs local for the memcpy, DSurface_s *surface in the PreSkin loop, byte *matOffset = skinCmd.matOffset): all inert 390.
2026-12-02 gfx-b R_AddXModelSurfaces materials alias (const Material *const *materials): 175 -> 248, 1.3 1841875 -> 1841799. Reverted.
2026-12-02 gfx-b R_AddXModelSurfaces surfCount local (loop bound + count): 304 -> 288 slot, drift 49.75. Reverted.
- 2026-12-02 R_DrawShadowCookies zero-register chase (base 650): bool first set by if (!section) first = true: 832 (-16). bool first + clearColor declared right before R_ClearShadowCookieTarget: size back to 848 and the prologue matches retail byte for byte (no zero register), but 708 because clearColor is stored in the loop instead of retail's preheader immediates; clearColor at the top of the inner block: 709. Cause: clearColor[3] = 0 in the preheader is what makes the zero web; retail has it in the preheader without one. Reverted.
- 2026-12-02 param-local-copy lever: R_BuildLightmapMergability reorder copy / groupInfo copy: inert (247); R_CreateShadowCookie shadows copy: inert (488). Copy-propagated away. Reverted.
- 2026-12-02 R_DrawShadowCookies clearColor placement on the 848 form (bool first, saved as branch night/a-sc848 a6a33501b, fn 708, total -57 vs base): non-const aggregate at fn top: 832; element stores at loop top (0 element first): 832; vec4_t + Vector4Set at loop top: 832. Every pre-loop form brings back the ebx zero and the 0.5 held in eax; retail stores 0.5 x3 and 0 as immediates before the loop. Also the 848 form stores the in-loop colour with 0.5 in eax (not immediates). Not landed.
2026-12-02 gfx-c R_PointLightRanksBefore 'const float *posB = b->position' alias: identical (165).
2026-12-02 gfx-c R_StaticModelBounds 'XSurface **list = surfaces' alias for the surface load: 33 -> 40. Reverted.
2026-12-02 gfx-c R_FilterStaticModelIntoCells_r 'int cellIndex = node->cellIndex' local: identical (31).
2026-12-02 gfx-c R_AddStaticModelWithCull 'const float *bounds = instance->mins' alias: identical (143).
2026-12-02 gfx-c R_PointLightRanksBefore param copy 'const GfxLight *lightA = a' for the position read: identical (165).
2026-12-02 gfx-c R_PointLightRanksBefore param copy 'const GfxLight *lightB = b' for radius + position: identical (165). Param-slot lever does not move this frame.
2026-12-02 gfx-c R_ProjectPortal param copy 'const vec3_t *points = winding': identical (352).
2026-12-02 gfx-c R_MarkFragments surfCount declared first: identical (769).
2026-12-02 gfx-c R_MarkFragments 'vec3_t edge' at fn scope: identical (769).
2026-12-02 gfx-c R_MarkFragments 'vec3_t delta' at fn scope: identical (769).
2026-12-02 gfx-c R_MarkFragments guarded do/while surface loop (to drop a surfCount ref; slot dump shows ours surfCount weight 4, retail's slot sits 0xc higher = after the weight-3 texCoordScale/triIndex/surfIndex group): 769 -> 1026. Reverted.
2026-12-02 gfx-c R_MarkFragments: retail's surfCount slot [esp+0x48] is shared with triIndex (add 3 / cmp indexCount), ours [0x3c] with a float temp. 'int count = surfCount' after the call as loop bound: fn 1696 -> 1712 (size change). Reverted.
2026-12-02 gfx-c R_ProjectPortal slot dump: only screenSpaceWinding is a packer item (0x420); the extra 4 B is the x spill temp from colouring, not a slot item, so param-copy/decl levers cannot move it.
2026-12-02 gfx-c R_MarkFragments triIndex declared in the for-init: identical (769).
- 2026-12-02 gfx-e R_DownsamplePixelData: bytesPerPixel copied to a local first: identical. Reverted.
- 2026-12-02 gfx-e FFT: param renamed input, body works on a local copy 'data = input', radix-4 pa = input (no volatile): R_WaterFFT 192 size change (51.3%), same as every no-volatile form. Reverted. Cubemap/DrawConsoleText: retail stores no local into a param slot (only lea of maxChars), so the param-slot lever has no target there.
- 2026-12-02 gfx-e Image_GenerateCubemapFunction direction block-scoped in the row loop: identical (166). Reverted. Note: ours has direction at [esp+0x14] and origin at [esp+0x48]; retail has them the other way (origin 0x14, direction 0x40).
- 2026-12-02 gfx-e Image_GenerateCubemapFunction rowBase VectorMA moved inside the row loop: 643 (worse). Reverted.
- 2026-12-02 gfx-e R_ImageList_f: 'const float smallSizeKB = 10.0f;' declared first in the fn and used in the compare: identical (pool order unchanged; constant-propagated, a declaration is not a first use).
2026-12-02 gfx-d RB_SetSamplerFromArgument 1.3 'byte *state = &samplerState;' before RB_GetCodeImage: inert (4). Reverted.
2026-12-02 gfx-d R_ProjectPortal 1.3 'area / 8.0f' for 'area * 0.125f': identical (352), 0.125 slot stays 0x1019be50 (owner r_dpvs). The other use is 'w < 0.125f' (compare, no alternate spelling). Pool slot is not set by spelling inside R_ProjectPortal. Reverted.
2026-12-02 gfx-d RB_DrawTextInSpace param-slot lever: GfxColor local copy inert; text local copy 54 -> 395 (worse); font local copy inert; yPixelStep read through `const float *yStep` -> EXACT (1.3 1841875 -> 1841929). Kept.
- 2026-12-02 cross-TU helper check: only Vector4Set (TU_STATIC in com_math.h, out-of-line copy only in r_bsp_load_obj.obj) fits a vec4 set; in r_shadowcookie it inlines at compile time (= the 832 Vector4Set try), so no real cross-TU form exists. const aggregate at loop top + bool first was already 832 (round 9). Not built.
- 2026-12-02 R_LoadOccluders (410, base 1841929): const int *firstVertex = &in->firstPortalVertex at loop top for the vertices store: inert. Reverted.
- 2026-12-02 R_CreateDevice (163): multithreaded * MT + HW operand order: inert. Reverted.
- 2026-12-02 RB_TessSunBillboard KEPT (lane E lead) float w = width, h = height declared at fn top (after the Dx7 branch), used for offset[2]/offset[0]: 155 -> 137, 1.3 1841929 -> 1841947. Same locals declared just before offset[]: inert.
- 2026-12-02 RB_TessSunBillboard KEPT offset[1] (-0.001) computed before offset[0]: 137 -> 113, 1.3 1841947 -> 1841972.
- 2026-12-02 RB_TessSunBillboard (113): clip[3] as (m[1][3]*sun[1] + m[2][3]*sun[2]) + m[0][3]*sun[0]: inert (canonicalized; retail loads m[2][3]*sun[2] first). Frame still 0x5c vs 0x64.
- 2026-12-02 RB_ExecuteRenderCommands (328): touchImages = dx.deviceLost first, set path touchImages = dx.deviceLost = 1: 367 (worse). Reverted.
- 2026-12-02 RB_UpdateViewportConstants (127): GfxViewport viewport declared first: inert. Retail keeps normalized[1] and half[1] in separate slots (fst [0x18]/[0x20], frame 0x34) where ours reuses one slot (0x24, frame 0x28).
- 2026-12-02 R_CreateDevice (163): unsigned int multithreaded: inert. Reverted.
2026-12-02 gfx-b walk v6 Skinned: surface 0x2b, out 0x2a, bones 0x1b, boneOffset 0x18, modelSurface 0x18 (base: out 0x27). v6-dst + boneOffset before out (no flag): 192 drift. v6-dst + SSE test via an inline helper: 192 drift.
2026-12-02 gfx-b R_SkinSceneDObj SLOTS walk ('?R_SkinSceneD'): items surfaceCount (w4), obj (w4), unnamed temp id 0x100 (w4), boneMatrix 3, boneCount 3, lods 2, command 5, skinCmd 8, surfaces 3, surfBuffer 3. Ours shares one slot [esp+0x14] between state and obj; retail keeps state at +8, obj at +0x1c. R_SetSceneEntSkinned calls replaced by '*state = 4' (5 sites): byte-identical (1841929). Reverted.
2026-12-02 gfx-b R_SkinSceneDObj obj read right after the state pointer (before the cmpxchg): size +16 (784), drift 49.0. Reverted. SLOTS temp 0x100 is unnamed, so it is a compiler temp (likely the CSE'd &sceneEnt->cullState), not the 'state' local.
2026-12-02 gfx-b R_SkinSceneDObj 'long cullState = *state' value local for the first test: identical (1841929). Reverted.
- 2026-12-02 gfx-e Image_GenerateCubemapFunction row block: direction[i] = rowBase[i] + up[i]*rowOffset (volatile kept): 768 (-32); rowBase[0/1] float locals + int copy of [2] + +=: 784 (-16). Reverted.
- 2026-12-02 gfx-e Image_GenerateCubemapFunction VectorCopy(rowBase, direction) + volatile rowOffset + VectorMA(direction, rowOffset, up, direction): 768 (-32 size); SLOTS: direction weight 16 -> 10 (now below up 13), origin still 9 < right 16. Retail's column loop is direction += right (not a per-column VectorMA), so the per-column rebuild idea does not fit retail. Reverted.
- 2026-12-02 gfx-e cubemap note: retail's face block (origin zero + component stores, right/up zero, x2 stores, VectorScale on right and up) is the same code as ours apart from slot addresses, so the item refs (weights) should match; the slot difference must come from entry sharing (origin is dead after rowBase, so it can share an entry with a later array) or the order of creation, not from use counts. Next: log packer phase 2 (entry members and offsets, bp 0x10790e62/0x10790eb5) on gfx.
- 2026-12-02 gfx-e cubemap row block, retail read: rowBase[0..1] forwarded onto x87 from the copy, [2] copied as int, rowOffset in memory used as fmul operand => source = struct/Vector copy rowBase->direction, then direction[i] += up[i] * rowOffset with rowOffset a memory float. VectorCopy + volatile + VectorMA puts rowOffset back in a register (fst) and drops the copies (768). Still no plain form keeps rowOffset in memory.
- 2026-12-02 gfx-e Image_GenerateCubemapFunction 0.5*right folded into origin before the row loop + per-row VectorMA(origin, rowOffset, up, direction): 768 (-32 size), stopped. Retail asm hoists rowBase = origin + right*0.5 before the row loop and reads rowBase (not origin) per row, so per-row origin forms do not fit retail.
2026-12-02 gfx-d RB_StretchPicRotateCmd param-slot lever: RB_AdvanceCmd(state) at the end inert (65); sine/cosine declared at function top inert; state read through a local copy inert. Retail frame stays 0x24 vs ours 0x20.
2026-12-02 gfx-d RB_TessSunBillboard `float w = width, h = height;` locals used for offset[0]/[2]: 155 -> 137 (total bytes 13162 -> 13144); not kept, the fn moved to lane A mid-try. Lead for lane A.
2026-12-02 gfx-d round 2 param-copy sweep. A scan for diff lines where one side reads [esp+] and the other a register found only RB_GaussianFilterImage, R_SkinStaticModelCachedCmd, R_SkinCachedVerticesDx7, R_WaterNormalMap and RB_GenerateGaussianFilterChain; all but R_SkinStaticModelCachedCmd turn out to be scheduling/register diffs, not param-slot ones. Builds: R_SkinStaticModelCachedCmd skinBuffers local copy inert (29); skinCmd local copy with all reads redirected inert (29); RB_TessSunBillboardDx7 `float w = width, h = height;` inert (49). The rest of the ranking (FresnelTerm, RB_BuildSprite, RB_TessXModelSkinnedCached, RB_SunSpriteScreenFraction, RB_GetObjectiveColorDx7, ...) shows no param-slot diff, so not built.
2026-12-02 gfx-d RB_StretchPicRotateCmd inline vertex helper: skipped. The only 2D vertex setter is RB_SetVertex2D, and retail calls it out of line. The Mac x/y/v scopes (L358-363) match RB_SetVertex2D's own params/local inlined on Mac; no separate helper exists in our source or retail.
2026-12-02 gfx-c R_MarkFragments delta from outVerts[pointIndex].xyz (retail walks two pointers esi/esi+0x14 in the texcoord loop): 769 -> 1009. Reverted.
2026-12-02 gfx-c R_MarkFragments walking 'vert' pointer (++vert in the texcoord loop): 770 (base 769). Reverted.
2026-12-02 gfx-c R_MarkFragments outVerts assigned after the R_AddMarkFragment call (call takes &verts[returnedPoints]): size change (1712). Reverted.
2026-12-02 gfx-c R_MarkFragments outVerts assigned before fragment: identical (769).
2026-12-02 gfx-c R_MarkFragments 'const unsigned short *tri' index pointer: size change (1664). Reverted.
2026-12-02 gfx-c R_MarkFragments length test via VectorLengthSquared(scaledNormal) (retail shares edge's slot with edge01, ours with scaledNormal): 769 -> 1017. Reverted.
2026-12-02 gfx-c R_CellSurfaces surfNodes local dropped (surf from world->surfaces[start + i]): 91 -> 379. Reverted.
2026-12-02 gfx-c R_PointLightRanksBefore radius locals dropped (inlined in the return): size change (208). Reverted.
2026-12-02 gfx-c R_MarkFragments 'const float *sn = scaledNormal' alias for scaledDot: identical (769).
- R_MarkFragments slot map (retail vs ours, esp offsets): retail first-loop edge and edge01 share 0x18, scaledNormal 0x2c, scaledDot 0x38, texCoordScale 0x44, triIndex shares surfCount's 0x48, delta 0x4c; ours edge shares scaledNormal (0x18), edge01 0x48, scaledDot 0x2c, texCoordScale 0x38, surfCount 0x3c shared with delta. Retail texcoord loop walks two pointers (esi = vert, eax = vert+0x14), ours one. scaledDot: retail emits source term order (sN[2]a[2], sN[1]a[1], sN[0]a[0]).
2026-12-02 gfx-c R_MarkFragments edge21 computed before edge01: 769 -> 829. Reverted.
- 2026-12-02 (gfx-a) RB_UpdateViewportConstants SLOTS: ours packs halfViewportSize+normalizedViewport into one 8 B entry (fffffff8), viewportCenter+viewport share fffffff0..; retail keeps both. Tried center = normalized*0.5f + offset (keeps normalized live): fn 127 -> 316 (size change), total -205. Reverted.
- 2026-12-02 (gfx-a) RB_TessSunBillboard SLOTS: ours identity 64 + clip 16 + offset 12 = 0x5c, no shared entries; retail 0x64 needs 8 B more (two extra stack dwords, likely w/h floats spilled). Not built yet.
- 2026-12-02 (gfx-a) RB_TessSunBillboard: offset array -> scalars dz/dy/dx (same order): fn 113 -> 204, total -91. Reverted.
- 2026-12-02 (gfx-a) RB_TessCylinderDx7 (66 difflines): center[1]/[2] written endpos+origin (retail loads origin first for [1],[2]): inert, c2 picks the same load order. `desired` folded into the I_fround call: inert (desired/fistp slots still 4 B higher than retail). Remaining: fmul const 0x1019bf5c vs bf58 (pool order), CheckOverflow lea base reg swap.
- 2026-12-02 (gfx-a) RB_CheckOverflow `vertexCount + tess.vertexCount`: inert (Cylinder lea base swap stays). Caller arg `2 + vertCount`: inert.
- 2026-12-02 (gfx-a) R_CreateDevice SLOTS: only `present` (0x38) on stack, so the diff is pure register rotation from the flags lea. `multithreaded = HW + multithreaded*MT;` then pass it: 163 -> 298. Reverted.
- 2026-12-02 (gfx-a) R_BuildLightmapMergability (lane D drop-counter lever): placedInGroup removed, loop counts tileCount down: 247 -> 298. Reverted.
2026-12-02 gfx-b R_SkinSceneDObj SLOTS phase 2: ours frame (low->high) surfaceCount, obj, temp, temp, boneCount, boneMatrix, lods, command, skinCmd, surfaces, surfBuffer; all four low ones weight 4. Retail puts the state spill lowest ([esp+8] with 2 pushes) and surfaceCount/obj at +8/+0xc, so retail's temps outrank them. skinCmd.surfCount from sceneEnt->surfCount (to lower surfaceCount's weight): 390 -> 616. Reverted.
2026-12-02 gfx-b R_PreSkinStaticSurface named walk ('?R_PreSkinSt'): surfaceIndex 0x45, surfPos 0x43, surface 0x40, skins 0x3c. surfaceIndex wins the first callee-saved register (esi); retail gives it edi, so retail ranks surfPos above it (gap 2).
2026-12-02 gfx-b XSurfaceGetVerts named walk ('?XSurfaceGetV'): top pops unnamed temp 0x474, mat 0x348, vert 0x2e7, blend 0x2b4, boneOffset 0x1ee, boneMatrix 0x1e6, pVert 0x1d6; surf 0x1a and vertCount 0x10/0x32 are near the bottom, so the entry surf/vert eax/ecx swap comes from low-priority volatile picks, not from the callee-saved order.
2026-12-02 gfx-b R_PreSkinStaticSurface cached path written through surfPos casts (no cached out local): inert 141 (base 1841972).
2026-12-02 gfx-b R_PreSkinStaticSurface MaterialHandle row alias (materials[surfaceIndex]): inert 141. 3 builds this round, no movement of the surfaceIndex/surfPos order.
2026-12-02 gfx-b R_AddXModelSurfaces named walk ('?R_AddXModelS'): sceneEnt 0x7a, surface 0x31, index 0x30, material 0x2c, ent 0x2a. Ours surface gets ebx, ent ebp; retail the reverse, so retail ranks ent above surface (gap ~7). The surfType local (tried 12-02) lowers surface's uses but changes size.
2026-12-02 gfx-b R_AddXModelSurfaces: (surfaceType_t *)surface as the draw-surf arg: inert; ternary inverted (!= 5 ? entIndex : 2047): 175 -> 176. Reverted.
- 2026-12-02 gfx-e R_DownsamplePixelData: inner loop as if (next <= 0) do { ... } while ((next += newSize) <= 0): identical (177). Reverted.
- KEPT 2026-12-02 gfx-e R_DownsamplePixelData: inner loop driven by residual alone, 'while (residual + newSize - oldSize <= 0)' (no next variable): 177 -> 47, 1.3 99.272 -> 99.279%.
- 2026-12-02 gfx-e R_DownsamplePixelData (47 after the residual loop): top color stores 2,1,0: 51; frac inline: 260; inner src[k] * newSize: identical; top 0,2,1: identical. Reverted. Left: colour rotation (ours color0 edi / color1 ebx / temp edx, retail color0 edx / color1 edi / temp ebx).
- 2026-12-02 gfx-e Image_LoadWavelet: levels as unsigned int: identical (441). Reverted.
2026-12-02 gfx-d round 3 slot dump (SLOTS=1 NAMES=1 gfxow). RB_StretchPicRotateCmd packs 12 items: cosine/heightCos/heightSin w5; halfWidth/halfHeight/centerX/centerY w4; leftX/topY w3; 3 unnamed w2. widthCos/widthSin/sine have NO slot item in ours (kept on x87 or in a param slot). Retail spills widthCos/widthSin to [esp+0x3c]/[esp+0x40]. Try: rightX/bottomY locals (centerX+widthCos, centerY+widthSin) to change use counts: 65 -> 248, reverted. Lead: make widthCos/widthSin need a stack home (use count / live range) without new named sums.
2026-12-02 gfx-d R_SkinCachedVertices slot dump: xn/zn/yn, xb/zb/yb, xt/zt/yt all weight 4, data w6. In fnd, the normal and binormal slots already match retail (x 0x18, y 0x1c, z 0x20; later loads identical on both sides). The remaining diff is the order of the copy STORES (retail y,x then z after the first fmul), i.e. scheduling, not slot order. Use-count reordering does not apply; not built.
2026-12-02 gfx-d RB_DrawLines3D: the remaining diff is the FP term order in the hand-ordered xyz[][] transform sums (TRIED 5675: c2 canonicalises). No vec3->vec4 implicit-w helper exists in universal (only MatrixTransformVector44 with in[3]), so a helper form is not available. Named walk not run.
2026-12-02 gfx-d round 4 RB_RenderDrawSurfList (234) named walk. Tool note: the gfxow prefix must be short ('?RB_RenderDra'); '?RB_RenderDrawSurfList' overflows the 688 B c2 cave (assert 699/690) and the old ow.txt is silently kept. Pops: entityIndex n3 0x42 before lightmap 0x2a. fnd shows registers ALREADY match retail (entityIndex ebp, lightmap ebx, material edi, esi zero); the old swap note is stale. The first diff is block layout: retail puts the `ignored = 1; continue` block right after the `mov cl,1; jmp` edge of the entity test, ours at the end; the rest of the diff is that shift. Tries: `if (!decal && has) ignored = false; else { ignored = true; continue; }` inert (234); `bool mergeable = true;` moved above the check 234 -> 239. Reverted.
2026-12-02 gfx-d RB_DrawLines3D: walk not run; its diff is FP term order (no register pick involved), which the colour walk does not show.
2026-12-02 gfx-d round 5: gfxow.sh now deletes ow.txt before each run (shared ~/gfx_tools/g13/ow/gfxow.sh line 4).
2026-12-02 gfx-d RB_RenderDrawSurfList ignore-block placement (base 234). Inert (234): (a) rest of body wrapped in `if (!decal && has) { ignored = false; ... } else { ignored = true; continue; }`; (b) the same wrap with the tess call inside and no continue. Worse: `ignored = true; if (...) continue; ignored = false;` 880; `bool mergeable;` + `else mergeable = true;` on the entity test 892. Reverted. c2 gives the same layout for every equivalent if/else/continue shape. Not tried, because they change behaviour: the ignore test inside the entity-change branch, or after the entity block. Next: a different inline shape for RB_HasTechnique/RB_IsDecalHidden (the block comes from their exits) or a goto to one shared label.
- 2026-12-02 (gfx-a) drop-named-var lever (lane D), all inert at base 1842102: R_LoadOccluders `outPlane` (410), R_DrawShadowCookies `drawSurfs` (650), RB_ExecuteRenderCommands `disabled` (328), R_LoadLightmaps `wideCopy` (966). c2 already folds these copies.
- 2026-12-02 (gfx-a) round 18 loop-driver lever (base 1842102):
  - R_LoadOccluders (410): up-counting `for (remaining = 0; remaining < count; ++remaining, ++in, ++out)`: inert. `in[remaining].x` indexed instead of ++in: 488. vertices store moved after the planes loop: 413. Retail's `in` bias +0xc is not driven by the loop form.
  - R_DrawShadowCookies (650): `bool first` alone (clearColor stays in loop): size 832. Repeat of round 9 class; skip.
  - R_BuildLightmapMergability (247): retail holds &coupling[first][0] in ebp across the merge loop; `int *firstRow = coupling[first]` in the merge loop: size 608 (-16), 340; also in the best loop: 507. Reverted.
  - R_LoadLightmaps: retail indexes widths/heights by k in a register ([esp+ebx+0x84]); ours strength-reduces to pointers. Not built.
2026-12-02 gfx-d round 6 RB_RenderDrawSurfList (234): RB_IsDecalHidden single exit through a bool local: main inert, its out-of-line copy 0 -> 27. RB_HasTechnique as one `if (t != -1 && techniques[t]) return true;`: main inert, copy 0 -> 18. goto to a shared label at the loop end: inert (234). goto to a label in an `if (0)` block right after the entity test (mergeable declared above the test): 239 (= the mergeable move alone, so the label itself is inert). All reverted. The layout of this block does not follow source placement.
2026-12-02 gfx-d drop-a-rebuildable-variable lever (lane D PIN): RB_StretchPicRotateCmd without the leftX/topY locals (inline centerX - widthCos / centerY - widthSin): 65 -> 61, 1.3 1841972 -> 1841976, KEPT. Size changes (reverted): no widthCos/widthSin locals 608 B; no heightSin local 640 B; no centerX/centerY locals 608 B. RB_GenerateGaussianFilterChain: no curPass (&filterPass[passCount]) inert (68); loop driven by curPass alone, passCount = curPass - filterPass: 576 B size change. RB_TessXModelSkinnedCached without the buffer local: inert (75). R_SkinCachedVertices without the vertex local (out[vertexIndex]): 134 -> 161. Reverted.
- 2026-12-02 (gfx-a) round 19 (base 1842106):
  - R_LoadLightmaps k loop: source already indexes widths[k]/heights[k] with a plain int k; retail's arrays sit 0x10 apart ([esp+ebx+0x84]/[+0x74]), so a struct-array {width,height} form contradicts the frame. Not built.
  - R_LoadNodesAndLeafs (82): child index as `if (child < 0) child = nodeCount - 1 - child;` instead of the ternary: 114. Reverted. Retail duplicates the lea*3 into each arm of the ternary.
  - R_AddShadowReceivers (82, ecx/edx swaps only): split `continue` for techniques[32] / casterIndex: inert. techSet local: inert.
  - R_FinishLoadingAabbTrees_r (139; retail child addr = offset + children): call result in a temp assigned after `child`: inert. `childIndex + tree->children`: inert.
  - R_PopulateCandidates / R_DrawShadowCookieOverlay / R_CombineLightmapsForDx7 / R_SetShadowViewParms: diffs are address drift and an .rdata constant shift only, no source cause.
2026-12-02 gfx-b (clean base 99.279%) R_SkinXSurfaceSkinned without the surface local (modelSurface->surf.xsurf at each use): 154 -> 160. Same on v6 (BlendedSse dst, no flag): 192, drift. Reverted.
2026-12-02 gfx-b R_PreSkinStaticSurface without the material local (re-read sceneEnt->materials[surfaceIndex]): size +64, drift 43.97. Reverted.
2026-12-02 gfx-b R_SkinSceneDObj without the size local (cursor - surfBuffer at each use): size +16, drift 49.0. Reverted.
2026-12-02 gfx-b R_SkinSceneDObj loop driven by size alone (surfBuffer + size, no cursor): 390 -> 442. Reverted.
2026-12-02 gfx-b R_AddXModelSurfaces without the count local (result folded into triCount): 175 -> 221. Reverted.
2026-12-02 gfx-b R_SkinXSurfaceBlendedDx7 'GfxVertexDx7 *dst = out' alias for the memcpy target: 17 -> 13, 1.3 1842102 -> 1842106. Kept. v6 + Rigid without its dst copy: Rigid shrinks (128), drift.
2026-12-02 gfx-b v6 callee tries (base d5c77add 1842106): v6 alone 1842058; + BlendedDx7/Blended dst alias: Skinned stays 190; + Rigid reads in/count before bone: inert; + BlendedSse 'if (remaining <= 0) return; do {} while (--remaining)': BlendedSse 501 -> 476 (base 488), total 1842083 (-23 vs base). The same do-while on the plain base: inert. Blended 'GfxVertex *dst' alias on the base: -1. Skinned stays 190 in all (out still ecx).
2026-12-02 gfx-b on v6+BlendedSse do-while: Rigid early return + do-while: Rigid 26 -> 32, total -6; BlendedDx7Sse early return + do-while: 342 -> 350. Skinned 190 throughout. Reverted.
2026-12-02 gfx-c R_MarkFragments scaledNormal block-scoped in the tri loop: identical (769).
2026-12-02 gfx-c R_MarkFragments edge01 renamed to a function-scope edge shared with the first loop (retail packs them together): 769 -> 985. Reverted.
2026-12-02 gfx-c R_MarkFragments facing test split into two ifs: identical (769).
2026-12-02 gfx-c R_MarkFragments scaledDot via DotProduct(scaledNormal, axis[0]): identical (769).
2026-12-02 gfx-c R_MarkFragments triangle counter (tri < indexCount/3, triIndex = 3*tri): size change (1744). Reverted.
2026-12-02 gfx-c R_MarkFragments decode: retail stores triIndex=0 into [esp+0x48], the address-taken surfCount slot (lea 0x48 push before R_BoxSurfaces_r); the loop bound is a copy at [0x40], with a pointer walk [0x28] and index [0x24]. Ours already walks the pointer the same way (bound [0x2c], ptr [0x28], idx [0x24]); only triIndex's slot differs (ours 0x20). triIndex declared next to surfCount: identical (769).
2026-12-02 gfx-c R_MarkFragments surfCount in its own block, copied to an outer surfaceCount bound: identical (769).
2026-12-02 gfx-c R_MarkFragments explicit GfxSurface **surfIter walk: 769 -> 1009. Reverted.
2026-12-02 gfx-c R_MarkFragments cached 'GfxSurface *surf = surfaces[surfIndex]': size change (1680). Reverted.
2026-12-02 gfx-c R_MarkFragments tris block-scoped in the surface loop: identical (769).
2026-12-02 gfx-c R_MarkFragments returnedFragments = 0 moved above normals[4] (retail zeroes [0x10] mid dists[4]): 769 -> 1150. Reverted.
2026-12-02 gfx-c R_MarkFragments returnedFragments/returnedPoints init order swapped: identical (769).
- 2026-12-02 gfx-e drop-a-variable sweep: cubemap rowOffset written inline as (row + 0.5f) x3 (struct copy kept): 784 (-16); Bilinear convention form + no srcRowPitch: 336 (-16); + no dstHeight: 368 (+16). Reverted.
- 2026-12-02 gfx-e R_DownsamplePixelData colour rotation (named walk on 47 B build): picks src 0x23e, newSize 0x20c, residual 0x14c, frac 0x108 (-> edx), then the two colour temps tied at 0xe8 (-> edi, ebx). Retail = frac below the colour temps (colours edx/edi, frac ebx). frac at fn scope: identical. Lever: lower frac's n3 below 0xe8 without inlining it (inline = 260).
- 2026-12-02 gfx-e R_DownsamplePixelData frac * src[k] operand order: identical. Reverted.
- 2026-12-02 gfx-e R_DownsamplePixelData (47) frac/colour batch, 10 builds: frac = oldSize - residual before the update 54; color[k] = color[k] + ... 47; unsigned frac 47; frac folded back into residual 218; frac two-step 47; frac declared at column top 47; top init src[k] * residual 47; I_fround(color[k] * colorScale) 47; residual += first in the inner body 83; src = src + nextSample 47. All reverted; colour rotation unchanged.
2026-12-02 gfx-d round 6 RB_RenderDrawSurfList (234): RB_IsDecalHidden single exit through a bool local: main inert, its out-of-line copy 0 -> 27. RB_HasTechnique as one `if (t != -1 && techniques[t]) return true;`: main inert, copy 0 -> 18. goto to a shared label at the loop end: inert (234). goto to a label in an `if (0)` block right after the entity test (mergeable declared above the test): 239 (= the mergeable move alone, so the label itself is inert). All reverted. The layout of this block does not follow source placement.
2026-12-02 gfx-d drop-a-rebuildable-variable lever (lane D PIN): RB_StretchPicRotateCmd without the leftX/topY locals (inline centerX - widthCos / centerY - widthSin): 65 -> 61, 1.3 1841972 -> 1841976, KEPT. Size changes (reverted): no widthCos/widthSin locals 608 B; no heightSin local 640 B; no centerX/centerY locals 608 B. RB_GenerateGaussianFilterChain: no curPass (&filterPass[passCount]) inert (68); loop driven by curPass alone, passCount = curPass - filterPass: 576 B size change. RB_TessXModelSkinnedCached without the buffer local: inert (75). R_SkinCachedVertices without the vertex local (out[vertexIndex]): 134 -> 161. Reverted.
- 2026-12-02 gfx-e Material_ParseRuleSetCondition default arm: Bool matched = Material_MatchToken(...) then ((matched != 0) - 1) & 2: identical (52). Reverted. Material_LoadPassSamplerDx7 (48, fail tail layout) not retried: all if/return shapes in TRIED.
- 2026-12-02 gfx-e Material_ParseCodeConstantSource_r convention (round 22): current HEAD is already cdecl (dead address use inside _r) and 544 B = retail, 11 diff bytes left (text/routing in ebx/edi swapped vs retail edi/ebx). Dropping static with the in-body address use: identical. Address use moved into the caller Material_ParseConstantSource, or extern with no address use: register params again, _r 592, 47.5%. Reverted. Only the in-body address use gives cdecl; static vs extern and forward decls don't matter.
- 2026-12-02 gfx-e R_DrawConsoleText &maxChars form (480 B, 44.6%) side diff: retail keeps string in esi, font in ebp, and reloads style from its stack home at each R_AddCmdDrawText; ours puts string in edi, font in esi, style in ebp. Retail also has a 6 B `lea ebx,[ebx+0]` loop-head pad. The 16 B gap = the style reloads + pad, so style must lose its register. Reverted.
- 2026-12-02 gfx-e Image_LoadWavelet last-use compare vs retail: retail keeps width/height in eax/ecx through the levels loop (dimension in edx, levels in edi) and reuses them for totalSize (imul eax,ecx; imul eax,[bpp]); ours reloads. Tried int width/height locals copied into decode: in the loop + totalSize, loop only, totalSize only: all 560 B (+16), 45.5%. Reverted.
2026-12-02 gfx-d round 7 RB_StretchPicRotateCmd (base 61, 1.3 1842106). Tries:
- heightCos declared before heightSin: 85.
- widthSin before widthCos and heightSin before heightCos: 92.
- heightSin positive with the +/- signs flipped: 287.
- swap form (no widthCos/widthSin; leftX/rightX/topY/bottomY named): 592 B, size change.
- heightSin/heightCos line before the widthCos line: 592 B, size change.
- widthCos and widthSin as separate statements: inert (61).
- `-sine * halfHeight`: 77.
All reverted.
2026-12-02 gfx-d RB_DrawLines3D GAIN=2 walk ('?RB_DrawLin'; NAMES=1 + GAIN=2 overflows the cave at 688 B, so no names): 33 I / 65 P / 15 X integer picks only. The diff is x87 term order, which the walk does not cover. RB_GetObjectiveColorDx7: its diff is the known floor(float) copy-placement tie (TRIED 4867/4868), not built.
- 2026-12-02 (gfx-a) round 20 (base 1842110):
  - R_LoadNodesAndLeafs (82): pointer per arm `child >= 0 ? &nodes[child] : &nodes[n-1-child]`: size +16 (336), 216. `8 * (child >= 0 ? child*3 : (n-1-child)*3)` byte offset: 176. Reversed arms `child < 0 ? ... : child`: inert.
  - R_AddShadowReceivers (82): copy through a GfxDrawSurf local: size -16. `0x100 & flags` operand order: inert.
  - R_FinishLoadingAabbTrees_r (139): child pointer computed before the call and passed in: 176.
  - NAMES walk not run: gfxow.sh/mkc2ow.sh dies with `AssertionError: 690` (patch offset check) on this tree.
2026-12-02 gfx-b v6 (1842087) BlendedSse: input loads reordered (tangent, position, normal at use, binormal at use): size -16 drift; + coords late: 576 slot, 521. Full GfxVertex stage (_mm_store_ps into an aligned vertex, then stream from loads): frame becomes retail's 0x88 (so retail has a 64-byte vertex local) but fn grows to 656, drift. Reverted.
2026-12-02 gfx-b v6 BlendedSse vertex-local probes: position staged via vertex + reload: 0x88 frame, size +32; dead store only: +16 (not real source anyway); normalIn staged in vertex.normal and read back in the normalColor shuffle: same size, frame 0x78, 476 -> 488; + coords staged in vertex.texCoord: 506. Lead: retail's 0x88 frame holds a 64-byte GfxVertex; find the staging form that keeps the size (retail folds one stack read into 'shufps xmm,[esp+0x10]').
2026-12-02 gfx-c R_AddStaticModelWithCull 'int level = stackLevel' param copy: fn identical (143), total +4 (tie). Reverted.
2026-12-02 gfx-c R_AddStaticModelWithCull cullDist compare written 'dist > cullDist': identical (143).
2026-12-02 gfx-c R_AddStaticModelToCell smodelIndex local dropped (expression used twice): size change (112). Reverted.
2026-12-02 gfx-c R_PUBLISH_STATIC_MODEL 'if (entIndex < 0) break;' form: R_AddStaticModelDirect identical (58).
2026-12-02 gfx-c R_AddWorldSurfaceWithCull bounds passed as tris->bounds[0]: identical (27).
2026-12-02 gfx-c R_AddWorldSurfaceWithCull 'int level = stackLevel' copy: identical (27).
2026-12-02 gfx-c R_FilterStaticModelIntoCells_r plane local taken before the localMins store: 31 -> 132. Reverted.
2026-12-02 gfx-d round 8 RB_StretchPicRotateCmd commuted adds only (forms that round the same; base 61): widthCos + centerX inert; heightSin/heightCos first on the v3 sums inert; widthSin + centerY inert; heightSin + (centerX + widthCos) on v2 is 221. Reverted.
2026-12-02 gfx-d ~/gfx_fr_base.txt refreshed from gfx-13 0e9b16435 (138 fns, 12982 B).
2026-12-02 gfx-d RB_ApplyGlowFilter (48): finalTarget stored after the ping-pong targets (retail store order): 48 -> 33, 1.3 1842106 -> 1842121, KEPT. Left: retail schedules the radius fld before the sourceImage store. filter + sourceImage store moved above the width/height read: 64, reverted. RB_GaussianFilterImage sourceImage stored after the ping-pongs: 85 -> 152, reverted.
2026-12-02 gfx-d R_PickMaterial / RB_TraceSunVisibility (3 B each): the only diff is the fmul constant address, ours 262144.0f at 0x1019be40, retail 0x1019be44. This is .rdata pool placement (4 B shift), not code. Not built.
- 2026-12-02 (gfx-a) round 21 (base 1842125; walks use <=12-char prefixes):
  - R_AddShadowReceivers (82) NAMES walk: the swapped regs are unnamed temps (material chain, struct copy). materialIndex local: inert. `GfxDrawSurf *dst` then `*dst = *surf`: inert.
  - R_FinishLoadingAabbTrees_r (139) NAMES walk: pops tree, child, tris, temps, surf, totalTreesUsed; retail addresses child as offset+children. No child local (index tree->children[childIndex] in the axis loop): size 464, reverted.
  - R_IsShadowReceiverOutside (15, `plane` pointer bias +8 ours vs +4 retail): `i < 5`: 16. Pointer walk ++plane: inert. coeffs*bounds operand order: inert. `sum <= -coeffs[3]`: 44.
  - R_LoadMiscModel (15) SLOTS: ours packs origin+ground (shared 16 B entry, weight 0x11) below instance (4 B, weight 4); retail puts instance lowest. instance declared right before R_CreateStaticModel: 608. Reverted.
- 2026-12-02 (gfx-a) round 22 (base 1842125):
  - R_IsShadowReceiverOutside: KEPT `const byte *side = plane->side;` with side[k] in the sum: 15 -> 10 (+5, f03571b5d). Bias now side+1 (0x11) vs retail coeffs+1 (+4). Inert or worse: planes[i].x indexing (inert), `float dist = coeffs[3]` read first (73), pointer loop `plane != planes + 5` (size +16), coeffs pointer local (inert, alone and with side), side declared before plane (inert).
  - R_LoadMiscModel: gndLt lookup moved before R_CreateStaticModel to overlap origin/ground: 386 (call order). smodelCount++ must stay before R_CreateStaticModel (callee reads smodelCount - 1). No real extra use exists for instance; not faked.
2026-12-02 gfx-b BlendedSse retail stack map (v6 after merge 1842102): XVertexInfo offset at +0x30, normal +0, binormal +0x10, tangent +0x20. Retail homes: [esp+0x10] normalIn (stored then reloaded for the vector transform, read again by shufps for normalColor), [esp+0x20] position result, [esp+0x30] coords, [esp+0x40] normal result, [esp+0x70] bone row 2. Retail load order: offset, bone rows, normal, tangent, binormal.
  Builds: inputs as an __m128 vecIn[3] array: identical to v6 (scalarised). position computed before the input loads: -16 B, drift. + coords late: 576, 516. + normalIn staged in vertex.normal: 544, frame 0x78. normalIn homed in vertex.normal for both uses (no normalIn local): 544, frame 0x78, 497. + position streamed via vertex.xyzw: 560. + texCoord streamed via vertex.texCoord: 576 slot, 520, frame 0x78. All reverted.
2026-12-02 gfx-b v6 BlendedSse (1842102) bone rows as named __m128 locals, transforms open-coded: normal/binormal loaded late 560 B drift; all inputs loaded at the top (offset, rows, normal, tangent, binormal): 576, 511, frame still 0x48. Reverted. v6 parked.
2026-12-02 gfx-b R_SkinSceneDObj matOffset loop reads sceneEnt->u.obj (not the spilled obj): 390 -> 388, 1.3 1842125 -> 1842126. Kept.
2026-12-02 gfx-b R_SkinSceneDObj R_DebugModelSurfaces gets sceneEnt->u.obj: 388 -> 385, 1.3 1842126 -> 1842129. Kept.
2026-12-02 gfx-b R_SkinSceneDObj R_PreSkinXSurface gets sceneEnt->u.obj: size -16, drift. Reverted.
2026-12-02 gfx-b R_SkinXModel XModelGetBasePose(sceneEnt->u.model): size +16, drift 43.9. Reverted.
2026-12-02 gfx-b R_SkinXModel xdebug DObjSetModel gets sceneEnt->u.model: 339 -> 331, 1.3 1842129 -> 1842137. Kept.
2026-12-02 gfx-b R_SkinXModel XModelBad debug path DObjSetModel(sceneEnt->u.model): size +16, drift. Reverted.
2026-12-02 gfx-c R_AddWorldSurfaceWithCull nested scope with planes/bounds locals before the call: fn 27 -> 113 and a layout shift (44.5%). Reverted. Baseline after merge 1842125 (99.280%).
2026-12-02 gfx-c R_AddWorldSurfaceWithCull bounds local before the dvar test: 27 -> 47. Reverted.
2026-12-02 gfx-c R_AddWorldSurfaceWithCull 'DpvsPlane *cullPlanes = planes' copy: identical (27).
2026-12-02 gfx-c R_AddWorldSurfaceWithCull tris read inline after the dvar test: same layout shift as the nested scope (fn 113, 44.5%). Reverted.
2026-12-02 gfx-c R_PUBLISH_STATIC_MODEL without the sceneEnt local (sceneEnts[entIndex] twice): R_AddStaticModelDirect 58 -> 140. Reverted. NAMES walk with '?R_AddStaticModelDirect' asserts in gfxow (691); '?R_AddStatic' walks R_AddStaticModelToAabbTree_r instead.
2026-12-02 gfx-c R_PUBLISH_STATIC_MODEL entity arg as scene.def.entities + entIndex: identical (58).
2026-12-02 gfx-c 1.0 port check of gfx/13 changes since 7e572ce6: shared forms give 1.0 1836911 (99.218%) vs 1835028 (99.116%) with the old forms (+1883). Every changed fn gains or holds on 1.0 except out-of-line R_LoadLightGridColors (0 -> 73); guarding it (old form for 1.0) matches the out-of-line copy but the inlined copy in R_LoadWorldInternal goes 33 -> 175 (net -77), so it stays shared. No guards added.
- 2026-12-02 gfx-e round 23, R_DrawConsoleText on the &maxChars base (480 B): int drawStyle = style copy for the draw call, Font_s *drawFont = font copy, both copies: all still 480 B (16 short), 44.6%. Param-copy lever does not demote style here. Reverted.
- 2026-12-02 gfx-e round 23, Material_ParseCodeConstantSource_r first-use order: routing read through a local copy: identical (11 diff). elemCount loaded into a local before the "." match: 576 B, 47.6%. Reverted.
- 2026-12-02 gfx-e round 24 tool note: gfxow NAMES=1 now overflows the cave (689/690 > 688) unless the prefix is very short; '?Mat' works with NAMES=1 GAIN=1, GAIN=2 works only without NAMES. The '?Mat' walk covers several Material_* fns and the node ids don't say which fn, so the text/routing tie in ParseCodeConstantSource_r could not be isolated.
- 2026-12-02 gfx-e round 24 Mac STABS for R_DrawConsoleText (macshape.txt L417): locals iconWidth, iconHeight(reg), xOfs, iconY(reg), iconWasFound, iconHorzFlip(reg), convertedString, stringRemaining, curColor = our current shape; the extra scopes are inlined R_GetConsoleString/R_TextWidth bodies (Mac only). Nothing new to copy.
- 2026-12-02 gfx-e round 24 ParseCodeConstantSource_r text/routing swap: typeInfo pointer hoisted to the top: 576 B, 47.6%. index store moved after Com_ParseInt: 37 diff (was 11), 99.278%. typeInfo local at the Class test: identical. Reverted.
- 2026-12-02 gfx-e round 25 ParseCodeConstantSource_r (FMARK walk: text n3 0x13 vs routing 0x10 in the callee-saved pass): Com_Parse before the Class test: 32 diff (was 11), 99.279%. Com_UngetToken after the three stores: 39 diff, 99.278%. rowCount store first in the ; arm: 33 diff, 99.279%. Reverted.
2026-12-02 gfx-d round 9 RB_ApplyGlowFilter (33): sourceImage local loaded before RB_VirtualToSceneRadius and stored after it: inert. `float radiusY, radiusX;` declaration order: inert. width/height read before the radius call: 249. Reverted.
2026-12-02 gfx-d 262144.0f slot: not its own problem. Retail pool from 0x1019be30: 6.2832, 0.125, 1/65536, 1/256, 162.97, 262144, -FLT_MAX, 16, 0.25. Ours is the same run without 0.125, which sits at be50 after r_dpvs 0.25. Every constant from be34 to be4c shifts by 4 because of that one 0.125 slot (TRIED 5323/6070). The retail references to be34 are the same users as ours (r_dpvs 10006dfa/10006fb6, r_image 10011db0, rb_light x6), so no first-use reorder inside my files moves it. Its codegen-order slot belongs to lane C (r_dpvs) or to an inlined helper that is gone. Not built.
2026-12-02 gfx-d round 10 pool 0.125 (__real@3e000000), retail be34 vs ours be50.
- Which TU holds it: the retail users at 10011db0 are in r_init R_CreateParticleCloudBuffer, not r_image. r_dpvs's first uses run 0.125 (l.580), 0.25 (l.605), 0.125 (l.616), so its reversed pool is 0.25 then 0.125. That matches ours at be4c/be50, so r_dpvs (R_ProjectPortal) holds the kept copy in ours. In retail r_dpvs still holds 0.25 (be50) but 0.125 comes from a function codegen'd between RB_StretchPicRotateCmd (6.2832, be30) and the r_xsurface 1/65536 user (be38).
- Builds:
  - RB_AverageLightColors: extra dead call RB_IsDecalHidden next to its XSurfaceTransfer stand-in. Byte-identical.
  - R_CreateParticleCloudBuffer: new dead-call stand-in RB_IsDecalHidden. Byte-identical.
  - R_ProjectPortal: dead-call stand-in XSurfaceTransfer. Byte-identical (score, fn diffs and the pool unchanged).
  - Two link failures: RB_SetVertex2D and RB_SetMaterialTime are static/inlined, with no external symbol.
  All reverted. Dead-call stand-ins do not move these functions' codegen slots.
- Not tried: `/ 8.0f` spellings. They emit the same 0.125 constant, so the order within one TU cannot change which TU holds the copy.
2026-12-02 gfx-d round 11 codegen log (KNOWLEDGE same day). RB_AverageLightColors: stand-in removed: codegen #420, 1.3 1842125 -> 1841939 (34 fns change); stand-in XSurfaceFreeBuffers instead of XSurfaceTransfer: identical to base. Reverted.
2026-12-02 gfx-d round 12 RB_AverageLightColors stand-in to the inlined leaf RB_IsLogging: codegen #420 (= no stand-in), 1.3 1841939. Reverted. Level rule in KNOWLEDGE same day.
2026-12-02 gfx-d round 13 search for a dropped 0.125 helper in rb_backend / r_xsurface:
- Mac 1.3 MP decompile (refrences/cod2-mp-macho/PC/gfx_d3d): rb_backend.c, r_xsurface*.c have no 0.125, /8 or 0.0625 term. Mac-only helpers checked: RB_SetClipSpaceVertex, RB_SetVertex3DWorld, RB_SetLineVertex, RB_WriteQuadIndices, RB_WriteLineQuadIndices, RB_CheckTessOverflow4, RB_BeginSurface2D, XSurfaceTransformPosWeighted, plus the benchmark set RB_TestFillPass3D(_impl) and RB_BenchmarkRepeatedCalls_impl (constants 0, 1, 90, 0.9, 60 only).
- Mac 0.125 users match ours exactly: r_dpvs (x4), r_init particle cloud, rb_light (avg *0.125f*0.5f, ambient).
- KisakCOD: rb_backend 0.125 is the CoD4 glyph pop/resize in RB_DrawTextWithCursor, not CoD2; xmodel.cpp trace DIST_EPSILON 0.125 is a double, and there is no trace code in the gfx dll.
- Folded constants: /O2 without fast fp does not fold x*0.5f*0.25f, so no rb_backend function in the level can carry a hidden 0.125.
No real helper found; nothing restored. The 0.125 slot stays open: no source in the references explains retail's be34 owner.
- 2026-12-02 (gfx-a) round 23:
  - R_IsShadowReceiverOutside (10): `float c1 = plane->coeffs[1]` read first: 73. coeffs local after side: inert (round 22).
  - R_SetShadowViewParms (6, projectedMins/Maxs slots swapped vs retail): declaration order swapped: inert (equal weights, order not from declaration).
  - R_CreateShadowCookie (488) cold re-read lever (lane B): `scene.def.entities[entIndex]` in the debug block instead of `ent`: size +16; `scene.sceneEnts[entIndex].cent` for CG_CullIn: size +32. Reverted. No other cold paths with spilled locals in my unmatched fns.
- 2026-12-02 (gfx-a) round 24 R_SetShadowViewParms (6) slot tie: declaration swap, if-order swap, renames (upper/lower, boxMin/boxMax), (max + min) operand order: all inert. See KNOWLEDGE.
2026-12-02 gfx-b cold re-read sweep (base 468dea14 1842142), all reverted: PreSkinStatic Material_UsesDx7GridLighting(sceneEnt->materials[surfaceIndex]): size +16 drift; R_CacheStaticModelSurface(..., sceneEnt->materials[surfaceIndex]): +64 drift; AddXModelSurfaces count = scene.sceneEnts[entIndex].surfCount: 175 -> 257 (96.9); PreSkinXSurface DObjGetSurface(obj, surface->modelIndex, ...): 195 -> 274; lods[surface->modelIndex]: size +16 drift; R_SkinXModel rigid command.surfCount = sceneEnt->surfCount: +16 drift.
2026-12-02 gfx-c R_SkinXModel rigid command.surfCount = sceneEnt->surfCount (cold re-read): 1.3 1842125 -> 1842138, R_SkinXModel -> 335. Kept. Same in R_SkinSceneDObj: 385 -> 389. Reverted.
2026-12-02 gfx-c R_SkinSceneDObj skinCmd.surfCount from sceneEnt->surfCount: identical (385).
2026-12-02 gfx-c R_SkinSceneDObj frontend cmd selector reads sceneEnt->surfCount: 385 -> 389. Reverted.
2026-12-02 gfx-c R_SkinSceneDObj matOffset loop bound sceneEnt->surfCount: 385 -> 375, 1.3 1842138 -> 1842148. Kept.
2026-12-02 gfx-c R_SkinSceneDObj skinCmd.surfCount re-read on top of the bound re-read: 375 -> 378. Reverted.
2026-12-02 gfx-c R_SkinXModel surfCount store before the memcpy: 1842148 -> 1842141. Reverted.
2026-12-02 gfx-c R_SkinSceneDObj surfCount stored before the memcpy: 375 -> 374, 1.3 1842148 -> 1842149. Kept.
- 2026-12-02 gfx-e round 26 ParseCodeConstantSource_r tail shapes: '[' arm written as early-return (token[0] != '[' warns first): 83 diff, 99.272%. `else if (token[0] == '[')`: identical (11). Reverted.
- 2026-12-02 gfx-e round 26 FMARK walk '?Mat': Material_LoadPassSamplerDx7 pops only 2 nodes (text 0x12, no tie) and Material_ParseRuleSetCondition has no pair within 4 (0x78/0x78 pi pair is same-name); both diffs are block order / bool-convert shape, not register ties.
- 2026-12-02 gfx-e round 27 cold re-read sweep (lane B lever) over lane D diffs: no candidate. Remaining diffs in Material_ParseShaderArguments (18), Material_SetPassShaderArguments (8), Material_PreloadShaderText (22) are scratch eax/ecx/edx picks and store order; the warning/error calls already read params from their stack homes in both builds; no spilled local with a cold use found in r_image*/r_font/r_screenshot/fft diffs either.
- 2026-12-02 gfx-e round 27 Material_PreloadShaderText (retail stores cachedCount before the size multiply): cachedCount local, (shaderCount + libraryCount) re-written in the alloc, assignment chained inside the alloc: all identical (22). Reverted.
- 2026-12-02 gfx-e round 28 stand-in replacement: FFT pa = data, pb = pa + stride (no volatile): 51.3% (R_WaterFFT size); pb = &data[stride], pa = pb - stride: same. Cubemap rowOffset = (float)row; rowOffset += 0.5f (no volatile): 784 (-16), 45.4%. Reverted; both stand-ins stay.
2026-12-02 gfx-d 0.125 file placement: all 9 retail be34 reference sites sit inside R_ProjectPortal (r_dpvs 10006dfa/10006fb6), R_CreateParticleCloudBuffer (r_init 10011db0), RB_AverageLightColors (rb_light 10036cdd..cf4) and RB_FitDirectionalLight (rb_light 1003750c..520), at the same addresses and objs as ours. No retail rb_backend/r_xsurface function inlines a 0.125 user, so the placement is identical and not the cause.
2026-12-02 gfx-d R_SkinCachedVertices (134): normal through `vec3_t normal; VectorCopy(in->normal, normal);` 181; y,x copies with z read inside the AxisTransformVector call 135. Reverted.
2026-12-02 gfx-d round 14 AxisTransformVector body (com_math, shared; base 1842134, R_SkinCachedVertices 134 / Dx7 32): `axis[i][#] * x` operand order inert; `y*a1 + x*a0 + z*a2` inert; `z*a2 + (x*a0 + y*a1)` 1841893 (160/84). Reverted.
2026-12-02 gfx-d RB_DrawLines3D: the 8 xyz rows as a static inline RB_TransformLinePoint(transform, in, out) with plain x,y,z,w order: rb_backend grows +0x70 (an out-of-line copy is emitted, fn moves 10031c10 -> 10031c80), score 50.8%. Reverted. Explicit grouping in retail order was already byte-identical (TRIED 5675), so not rebuilt.
2026-12-02 gfx-d round 15 cold re-read sweep. Differing fns in my files with a late print/error call: RB_TessXModelSkinnedCached, R_RecoverLostDevice, RB_ChangeState_1 (1 B, pool), R_CreateDevice (lane A). None keeps a spilled local across a cold call:
- RB_TessXModelSkinnedCached: log first, cold block already reads tess.material; diff = registers for the renderer value and backEndData chain.
- R_RecoverLostDevice: diff = retail 3 B alignment pad (lea esp,[esp+0]) before the RB_CalcSunSpriteSamples call after the r_xxx dvar block, i.e. a jump target ours does not align.
Builds (RB_TessXModelSkinnedCached, base 75): log test moved above the RB_EndSurface test 263; stride as `!= 2 ? 64 : 36` 78. Reverted.
- 2026-12-02 (gfx-a) round 28 R_SetShadowViewParms (6) chain order: `scale = -(min - max)`: code changes (407). KisakCOD shape `projectedMaxs[i] < coordinate` / `projectedMins[i] > coordinate`: 16. Kisak keeps the max-first span line like ours. Tuple-order hook at 0x10788642 not written yet.
2026-12-02 gfx-b round 18 on merged gfx/13 3abc1c53 (base itself drifts: 813904 43.865%, PreSkinStatic at 0x1001f480 diff 465), all reverted: PreSkinStatic fresh `byte *dst = surfPos` in cached path and in uncached path: both inert (465, same total); AddXModelSurfaces ent declared late before debug call: total 808293, fn 283; ent re-read scene.def.entities[entIndex].origin: total 808295, fn 281 (both lower total than base).
2026-12-02 gfx-b round 18 rerun on clean merge ace7cd42 (1842149), all reverted: AddXModelSurfaces ent declared late: size -16 (288), 49.7% drift; ent re-read scene.def.entities[entIndex].origin: same drift; PreSkinStatic fresh `byte *dst = surfPos` cached / uncached path: inert (141). PreSkinXSurface SLOTS phase 2: frame matches retail (only slot volatile addr at [esp+0xc]); whole 44-line diff is frontEndDataOut eax/ecx vs needed swap in the temp-skin block. Tried needed + tempSkinPos operand swap: inert (195); GfxBackEndData *temp local: size +16 drift.
2026-12-02 gfx-c R_SkinXModel: 88af54ad (xdebug DObjSetModel from sceneEnt->u.model) beats e0a7971c (rigid surfCount re-read); the two together change size. Restored 88af54ad, dropped e0a7971c: 1.3 1842153, R_SkinXModel 331.
2026-12-02 gfx-c R_SkinSceneDObj DObjGetRotTransArray(sceneEnt->u.obj): 374 -> 702. Reverted.
2026-12-02 gfx-c R_SkinSceneDObj R_XModelDebugAxes gets sceneEnt->u.obj (sed also hit R_SkinXModel's copy): 374 -> 652. Reverted.
2026-12-02 gfx-c R_SkinSceneDObj surfCount stored before surfs: identical (374).
2026-12-02 gfx-c R_SkinSceneDObj 'GfxBackEndData *data = frontEndDataOut' for surfPos/surfsBuffer (FMARK shows frontEndDataOut coalesced with surfaceCount/boneCount): 374 -> 382. Reverted.
- 2026-12-02 gfx-e round 29 FFT pragma test: drop #pragma optimize("y", off), keep volatile pa: FFT 544 -> 560, R_WaterFFT moves, 79.0%. Drop both pragma and volatile: FFT 560, 55.3%. Kept pragma, no volatile (round 28): 51.3%. So the pragma buys its own 16 B (frame form) and is not what makes the no-volatile forms shift; both stand-ins are independent.
2026-12-02 gfx-d round 16 R_RecoverLostDevice padding (34): the Mac 1.3 decompile shows no loop there. The inlined code before the RB_CalcSunSpriteSamples call is R_FinishLoadingModels (r_optimizeXModels test + ri.DB_EnumXAssets); RB_CalcSunSpriteSamples' own GetData loop stays out of line (it is called). R_FinishLoadingModels written as `if (enabled) DB_EnumXAssets(...)` instead of the early return: inert (34; r_model is lane B's, reverted). The retail 3 B `lea esp,[esp+0]` is real extra code (same fn size, ours 3 B shorter + int3), source unknown.
2026-12-02 gfx-d RB_TessXModelSkinnedCached named walk ('?RB_TessXM'; the longer prefix overflows the cave). Ours pops xsurf 0x28, stride 0x17, an unnamed temp 0x16, surface 0x0b, buffer 0x06. The renderer value is an unnamed short temp (edx in ours). Retail puts it in edi, the same register stride takes right after (`mov edi,eax`), so retail coalesces renderer->stride. Ours does not. No source form tried yet that ties them (`int renderer` local inert before; `!= 2 ? 64 : 36` 78).
2026-12-02 gfx-d round 17: R_RecoverLostDevice padding is a 16-byte alignment of the join after the r_optimizeXModels block (the RB_CalcSunSpriteSamples call at 1.3 retail 10013a10). 1.3 uses a 7 B `lea esp,[esp+0]` (8da42400000000) and its only jumper is the forward je at 100139f3; there is no backward edge. 1.0 retail aligns the same join with `jmp +3; lea ecx,[ecx]`. Ours aligns neither. Source cause unknown (c2 aligned a forward join here).
2026-12-02 gfx-d build alarm: gfx/13 at 047772637 (merge night/c, the r_model.cpp R_SkinXModel `sceneEnt->surfCount` re-reads) scores 1.3 813904 (43.9%, size change). 6204dda30 = 1842142. The single-variable stride try on RB_TessXModelSkinnedCached was built on the broken base, so it is unscored.
2026-12-02 gfx-d round 18 RB_TessXModelSkinnedCached single-variable stride (`int stride = renderer; stride = stride == 2 ? 36 : 64;`), clean base 1842149: inert (75). Reverted.
2026-12-02 gfx-d aligned forward joins: scanned 1.3 retail for nop pads (8da42400000000 / 8d4900 / 8d642400) ending on a 16-aligned address that only forward jumps reach. 20 hits; all but R_RecoverLostDevice are in matched code: R_LoadXModelSkins 10020670, R_LoadCullGroups, R_ResampleImage x2, R_CubemapLightingForDir, Image_LoadWavelet, RB_GenerateGaussianFilterChain, jpeg/CRT. In R_LoadXModelSkins the aligned join is the `skins[lod][index] = material` merge after if/else INSIDE a loop. So c2 aligns joins with high block weight (in loops). R_RecoverLostDevice's join has no loop around it in our source, which suggests retail's join had loop weight (e.g. the code around it sat in or after a loop in retail's inline tree). Not resolved.
2026-12-02 gfx-d round 19 R_RecoverLostDevice: retail and ours have the same call list. All 17 call lines line up 1:1 in the fnd side-by-side (TestCooperativeLevel vcall, 2 ri.Printf, ri.DB_EnumXAssets x2, 10 direct calls in the same order), and the only diff is the 7 B alignment pad. So retail inlines no extra looping callee there. There is no STANDINS file in this tree and no noinline on R_ReloadLostImages / Material_ReloadDeviceObjects / R_FinishLoadingModels. Not an inlining difference.
2026-12-02 gfx-c R_SkinSceneDObj rigid command.surfCount stored before surfs: identical (374).
2026-12-02 gfx-c R_SkinSceneDObj skinCmd.surfs stored before the matOffset loop: 374 -> 382. Reverted.
2026-12-02 gfx-c R_SkinSceneDObj skinCmd.boneCount stored before the matOffset loop: 374 -> 389. Reverted.
2026-12-02 gfx-b round 19 (base a45d9951 1842153): PreSkinXSurface factor into own int (ternary): inert; needed = vertCount * factor: inert; pos = tempSkinPos read first: inert; stride as if/else on fresh local (36/64): EXACT, +204 (1842357), KEPT 2c43bcf8. PreSkinStatic same stride if/else: own fn 141 -> 143 but total +54 (1842411 on top of 2c43bcf8): reverted per own-fn gate, owner call. AddXModelSurfaces (walk: surface 0x31 > ent 0x2a; retail ent=ebp, surface=ebx, ours swapped): surfType local: 175 -> 224; ent declared before sceneEnt: 251. PreSkinStatic one out hoisted above cached path: inert; cached out before R_UsedCached: inert.
- 2026-12-02 (gfx-a) RB_TessSunBillboard SLOTS+CHAIN: our entries are identity 64, clip 16, offset 12 (0x5c, under the 0x80 sort threshold, creation order). Retail 0x64 has 8 more bytes, and the Mac STABS list only sunPosition/identity/vert as named locals (clip and offset are not named there), so the extra 8 bytes are compiler temps or a different local set, not an order effect; slotpred/chainsim cannot reach it.
- 2026-12-02 (gfx-a) RB_TessSunBillboard: clip loop over 4 components (w folded into the loop): 113 -> 115. Reverted. The Mac inner scope (L223-239: sunPosition, identity, transform, vert, scale) is the Dx7 body (RB_TessSunBillboardDx7 sits right above at L215+ in our rb_sky.cpp and has a transform and scale), inlined on Mac; on PC it stays a separate function (0x1003b330), so it does not explain the PC frame. Mac's own function-level locals for the DX9 path are identity plus two unnamed temps.
- 2026-12-02 (gfx-a) round 34: R_EnumerateDisplayModes split defaultIndex -> exact (1fcba81d3). RB_StretchPicRotateCmd and R_PointLightRanksBefore: retail frames are 4 B bigger (0x24/0x20; R_PointLightRanksBefore keeps deltaA apart from deltaB), not order-only; not built. R_AddAabbTreeSurfaces_r (slot entry {temp 0x11a, i} vs {i, i} swapped; temp is a CSE of the WithCull branch): `surfIndex + i` instead of ++surfIndex: size change, reverted.
- 2026-12-02 gfx-e round 30 R_DrawShadowCookies on the night/a-sc848 form (848 B, 708 diff, 99.278%): retail stores clearColor once before the loop as immediates (3x 0x3f000000 then 0, right after the cookieCount load, before the loop guard je), then i = 0 from xor ecx. In-loop forms (const init, non-const init, element stores in order and reversed): all identical 848/708, eax = 0.5 per iteration. Pre-loop forms (const at fn top, after R_BeginDrawGroupLoop, before it, with int i declared outside the for, non-const at loop top): all 832 (-16), ~50.4%. Not kept; the 848 size needs the stores inside the loop, retail's placement needs them before it.
- 2026-12-02 gfx-e round 31 R_DrawShadowCookies pre-loop clearColor (sc848 base): zero-init {0.5,0.5,0.5} pre-loop/in-loop/before the loop call: same as the explicit 0 (832 / 848). Ternary or if-set `first`: 832. FMARK walk on the pre-loop form: `first` and `i` share one web (_first/_i node, popped in the callee-saved pass) = the zero register. Breaking it: `bool sectionOpen = R_BeginDrawGroupSection(1);` ... clearColor before the loop ... `bool first = !sectionOpen;` gives 848 with clearColor stored before the loop (retail placement) but 752 diff (99.276%): sectionOpen now lives in bl across the loop call (retail does sete [esp+3] at once) and 0.5 still goes through eax, not immediates. Not kept; next: keep the early sete with a separate web for i.
- 2026-12-02 gfx-e round 31 ternary -> if/else sweep (lane B lever) on lane D diffs: Image_LoadWavelet faceCount if/else: identical (441); R_ImageList_f printf format via if/else local: identical (2); R_GetConsoleIcon material if/else: 336 (+16), 44.9%. Other ternaries in lane D are in exact fns, static asserts or returns of bool. Reverted.
| R21 | ALIGNLOG hook 0x107c4d85 | only inline-asm ALIGN labels hit (8, CRT/Com_Memcpy); compiled-code pads come from 0x1078a5c4 decider, decoded into KNOWLEDGE | no source edit |
| R22 | R_FinishLoadingModels if-form instead of early return (inlined into R_RecoverLostDevice) | inert, RecoverLostDevice still 34 | reverted |
| R23 | R_RecoverLostDevice: do{sunSprite store}while(0) | inert 34 | reverted |
| R23 | R_RecoverLostDevice: for(i<1) around sunSprite store | inert 34 | reverted |
| R24 | RB_RenderDrawSurfList: flagged (loop-header) labels logged, ours = one (0x97/0x9b); retail and ours both have only the one loop-head pad (lea ecx,[ecx+0]) | alignment is not the 234 B cause; it is block layout | no edit |
| R24 | R_RecoverLostDevice calls R_OptimizeAllModels (Mac decompile) instead of R_FinishLoadingModels | inert 34 | reverted |
| R25 | read c2 writers 0x10718a2e / 0x10731249 | loop restructure + flag inheritance on block fold; no source shape on the R_RecoverLostDevice path | parked |
2026-12-02 gfx-c ternary sweep: R_AddBevelPlanes projected[0]/[1] ternaries as if/else: identical (base 1842371).
2026-12-02 gfx-c ternary sweep: R_FrustumClipPlanes axisSign as if/else: identical (13).
2026-12-02 gfx-c ternary sweep: R_FilterEntityIntoCells_r 'front == back ? front : -2' as if/else result: identical (24).
2026-12-02 gfx-c ternary sweep: R_CreateSmodelCacheVertexBuffer size ternary as if/else local: identical (already exact).
2026-12-02 gfx-c ternary sweep: R_DpvsPlaneSetDistAndSides sides as an if/else loop: AddBevelPlanes 177 -> 453, CreateOccluderEdgePlane 11 -> 87. Reverted.
2026-12-02 gfx-c ternary sweep: R_DpvsPlaneSetDistAndSides sides as three if/else: AddBevelPlanes 177 -> 181. Reverted. r_marks has no runtime ternaries; r_light/r_staticmodel_load_obj ternaries are in matched fns.
| R26 | ternary->if/else local: RB_TessXModelSkinnedCached stride (rb_tess:885) | inert 75 | reverted |
| R26 | RB_RenderDrawSurfList materialIndex if/else | inert 234 | reverted |
| R26 | RB_RenderDrawSurfList lightmap if/else | 234->243 worse | reverted |
| R26 | RB_RenderDrawSurfList materialTime if/else | inert | reverted |
| R26 | RB_RenderDrawSurfList currentEntityLighting if/else | inert | reverted |
| R26 | RB_DrawSurfTechnique (inlined) technique 12:9 if/else | inert | reverted |
| R26 | RB_ApplyFilterPasses target if/else (RB_GaussianFilterImage 85) | inert | reverted |
| R26 | RB_RenderDrawSurfList worldSpace || chain -> if/else | 234->858 size change | reverted |
| R26 | stride if/else: RB_TessXModelRigid, RB_DrawOptimizedTessSurface, RB_DrawTessSurface (both), R_CreateSmodelCacheVertexBuffer | all already exact, total inert | reverted |
2026-12-02 gfx-b round 20 ternary -> if/else local sweep (base 0a413527 1842371): XSurfaceOptimizeRigid size stride if/else: EXACT +153 (1842524), KEPT 5729e9b3. R_AllocSkinnedCachedVerts stride if/else: inert (already exact). R_SkinXModel cmd = surfaceCount > 10 ? 7 : 6 as if/else: size drift 49%. R_SkinSceneDObj same: inert (374). AddXModelSurfaces drawEnt = surfType == 5 ? 2047 : entIndex as if/else: inert (175). R_RenderScene cullView / R_DecomposeSort ent if/else: inert (already exact). Open candidate: PreSkinStatic stride if/else (+54 total, own fn 141 -> 143), held per own-fn rule.
| R27 | RB_TessXModelSkinnedCached stride: if/else on `int stride` local (rb_tess:885) was built in R26: inert 75 | - | reverted |
| R27 | RB_RenderDrawSurfList `if (sort != previousSort) {...}` + `if (!ignored)` tess | size change 1232 | reverted |
| R27 | RB_RenderDrawSurfList same-sort `{ if (ignored) continue; } else {...}` | size change 1232 | reverted |
| R27 | RB_RenderDrawSurfList same-sort `if (ignored) continue; tess; continue;` | inert 234 | reverted |
| R27 | RB_RenderDrawSurfList `ignored = hidden || !hasTech; if (ignored) continue;` | 234 -> 831 | reverted |
| R27 | R_SkinCachedVertices normal via vec3_t component copies y,x,z / y,z,x | 134 -> 168 both | reverted |
| R27 | R_SkinCachedVertices offset copied y,x,z into vec3_t before MatrixTransformVector43 | size change | reverted |
| R27 | RB_AddQuadStamp (in RB_BuildSprite) VectorCopy(up, binormal) -> 3 component copies | inert 11 | reverted |
- 2026-12-02 (gfx-a) round 35 split lever on +4/+8 frames: RB_UpdateViewportConstants half[0] stored before normalized[1] (overlap the arrays): size -16. `-(normalizedViewport[1] * 0.5f)` in the constant call (keep normalized live through CSE): 317. Reverted.
- Frame-size sweep (ours | retail): RB_StretchPicRotateCmd 0x20|0x24, RB_TessSunBillboard 0x5c|0x64, RB_UpdateViewportConstants 0x2c|0x34, R_PointLightRanksBefore 0x1c|0x20, R_SkinXSurfaceBlendedSse 0x48|0x88 (ours smaller); R_BuildLightmapMergability 0xf44|0xf40, R_DrawConsoleText 0x430|0x42c, R_ProjectPortal 0x424|0x420 (ours bigger by 4: one extra entry to merge away).
- 2026-12-02 (gfx-a) ternary -> if/else local lever (lane B), all inert: R_AddShadowReceivers materialIndex and entIndex; R_LoadNodesAndLeafs child index into a nodeIndex local; R_BuildLightmapMergability maxCount.
- 2026-12-02 (gfx-a) R_BuildLightmapMergability (frame 0xf44 vs 0xf40) SLOTS: 4 B entries highCount, lmapCount, groupCount, wideCount, tileCount, placed plus two unnamed (w2 just below coupling, w5); the w2 one is the column-pointer temp retail parks in a free slot. `remaining` inlined into the while: inert. Named `const int *row = coupling[index]` in the first search: 404. Reverted.
- 2026-12-02 (gfx-a) R_AddMarkFragment (6): the diff is only which stack parameter is read first (retail's first ebp load is the first stack param, ours a later one); swapping dists/normals in the signature and call: fn unchanged, caller -10. Reverted.
- 2026-12-02 (gfx-a) <60 B sweep: R_AddMarkFragment param copy (normals or dists through a local): 6 -> 142 both. Com_Filter client operand order at the two `==`/`!=` toupper lines (cod2engine mp-1.3 text): 7 -> 9 (our gfx text deliberately differs there). R_LoadWorldInternal (33) is the inlined R_LoadLightGridColors with `in` computed before the alloc (round-13 tradeoff with the 73 B out-of-line copy). R_SetShadowViewParms (6) no code-neutral form (chain rule). R_CombineLightmapsForDx7/R_PopulateCandidates/R_DrawShadowCookieOverlay: address drift only.
2026-12-02 gfx-b round 21 (base 659270f7 1842524): R_SkinXModel / R_SkinSceneDObj cmd = surfaceCount > 10 ? 7 : 6 as int local (ternary): both inert (331, 374).
2026-12-02 gfx-b round 22 (base 5933f5ff 1842524): R_CreateSmodelCacheVertexBuffer stride if/else: inert (already exact). R_SkinSceneDObj: SLOTS phase 2 order surfBuffer, surfaces, skinCmd, command, lods, obj, boneCount, boneMatrix, surfaceCount; diff = retail reloads sceneEnt->u.obj [ebp+4] and sceneEnt->surfCount [ebp+0x10] every matOffset iteration, ours keeps obj in esi and surfaceCount in ebx (memory not treated as clobbered by ri.DObjGetMatOffset), plus two spill slots [esp+0x1c]/[esp+0x24] swapped. Tried surfCount store after memcpy: 375 (inert/-1); matOffset written via byte pointer: inert (374).
2026-12-02 gfx-b round 23 (base 1842524). R_SkinSceneDObj reload cause hunt: ri is a plain global filled by memcpy in r_init (no restrict/noalias/const anywhere, GfxSceneEntity plain struct, sceneEnt non-const param). Calling the common.cpp DObjGetMatOffset wrapper instead of ri.: 376 (inert); loop arg obj local: 389 (worse); DObjBad(sceneEnt->u.obj): inert. c2 still keeps obj in esi / surfaceCount in ebx across the ri call; cause not found. VectorCopy -> components (lane C lever): XSurfaceTransfer offset: exact fn broke (66 B); XSurfaceTransferDx7 offset: size drift 51%. No VectorCopy-into-local sites in r_model/r_xsurface.
2026-12-02 gfx-c R_OccluderBehindPlane DotProduct(vertex, coeffs) swap: identical (IsOccluderOutsideView 2, PortalClipPlanes 2).
2026-12-02 gfx-c R_OccluderBehindPlane explicit dot (coeffs[0]*v[0] first, v alias): identical. The 2 B is which of ecx/esi holds coeffs vs vertex, not term order.
2026-12-02 gfx-c R_FrustumClipPlanes explicit 4-term dot in retail's emitted order (row alias): 13 -> 39. Reverted.
2026-12-02 gfx-c R_DpvsPlaneSetDist explicit dot y,x,z order: OccluderEdgePlane 11 -> 42, AddBevelPlanes 177 -> 250. Reverted.
2026-12-02 gfx-c R_FilterEntityIntoCells_r localMins copied y,x,z (retail load order): 24 -> 19, 1.3 1842524 -> 1842529. Kept.
2026-12-02 gfx-c R_FilterEntityIntoCells_r localMaxs copied x,z,y: 19 -> 191. Reverted.
2026-12-02 gfx-c R_FilterStaticModelIntoCells_r localMins copied y,x,z: 31 -> 30, 1.3 1842529 -> 1842530. Kept.
2026-12-02 gfx-c R_FilterStaticModelIntoCells_r localMins copied z,x,y: 30 -> 29, 1.3 1842531. Kept.
- 2026-12-02 gfx-e round 32 R_DrawShadowCookies sectionOpen form (sc848 + clearColor before the loop + first set after it, for-loop i): base 848/752 (99.287% vs clean 99.293%). Element stores, non-const array: identical (eax 0.5 kept). int sectionOpen: 832. first computed early (firstSection = !section, then first = firstSection after clearColor): 848/756; sete goes to bl and is copied to [esp+0x13] later. Retail stores the sete straight to [esp+3], pushes ebp/esi/edi after the section block and pushes ebx only inside the loop guard (shrink-wrapped); ours pushes ebx at the top because first's value lives in bl. Not kept.
2026-12-02 gfx-b round 20 ternary -> if/else local sweep (base 0a413527 1842371): XSurfaceOptimizeRigid size stride if/else: EXACT +153 (1842524), KEPT 5729e9b3. R_AllocSkinnedCachedVerts stride if/else: inert (already exact). R_SkinXModel cmd = surfaceCount > 10 ? 7 : 6 as if/else: size drift 49%. R_SkinSceneDObj same: inert (374). AddXModelSurfaces drawEnt = surfType == 5 ? 2047 : entIndex as if/else: inert (175). R_RenderScene cullView / R_DecomposeSort ent if/else: inert (already exact). Open candidate: PreSkinStatic stride if/else (+54 total, own fn 141 -> 143), held per own-fn rule.
- 2026-12-02 gfx-e round 33 R_DrawShadowCookies PARKED: no Mac STABS entry for it (macshape.txt has none), and no real-source way found to keep `first` in memory (any struct/array holder would be invented). Best shape logged in rounds 31-32 (sectionOpen form, 848/752).
- 2026-12-02 gfx-e round 33 R_DrawConsoleText SLOTS walk (frame 0x430 vs retail 0x42c): entries convertedString 0x400, curColor 0x10, iconY, iconMaterial, stringRemaining, one unnamed pair (two temps merged, weight 3+2), iconHeight, iconWidth, xOfs, 2 bool bytes. The extra 4 B entry is stringRemaining (the &maxChars form gives 0x42c = retail, but 480 B because style takes ebp). iconY dropped (inline in the call) or block-local: identical (257). Reverted.
2026-12-02 gfx-b round 24 (base 1842531). R_SkinSceneDObj: our matOffset loop does emit the real indirect call (call [0x101d4bf0], same slot as retail), no devirtualization. memcpy->loop diff: retail stores sceneEnt->surfCount before the memcpy (ours after), and after the xdebug block retail reloads [ebp+0x10]/[ebp+4] where ours uses the surfaceCount spill ([esp+0x18] -> ebx) and obj spill ([esp+0x24] -> esi), i.e. c2 forwards both stores past R_DebugModelSurfaces and the ri call. R_DebugModelSurfaces non-const sceneEnt param: inert (374). R_SkinXModel walk/diff: retail index=esi, surfPos=edi, ours swapped, plus spill slots [esp+0x24]/[esp+0x28] swapped; surfPos declared before index: size drift 49%.
2026-12-02 gfx-b round 25 (base 1842531). R_SkinSceneDObj escape check: retail and ours both pass &sceneEnt->cullState to InterlockedCompareExchange (import 0x1010c028) and sceneEnt to the same in-tree callees; no extra ri.* call takes sceneEnt in retail. memcpy dst as frontEndDataOut->surfsBuffer + offset: inert; surfs local for store + memcpy: inert. R_SkinXModel named walk: index 0x76 (popped first) vs surfPos 0x65; retail index=esi, surfPos=edi. while-loop with ++index at end: inert (331); surfPos = &surfPos[bytes]: inert.
2026-12-02 gfx-b round 26 (base 1842531). R_SkinXModel: next = surfPos + bytes via if/else on bytes: inert (331); bound written surfaceCount > index: 332. R_SkinSceneDObj: GfxBackEndData *data local for surfs: inert (374); memcpy with explicit void*/size_t casts: inert. R_AddXModelSurfaces: drawEnt = entIndex then if (surfType == 5) drawEnt = 2047: size -16 drift. Note: round-20 inert drawEnt if/else had slipped into 5729e9b3; reverted in f86ae35c (base unchanged 1842531).
2026-12-02 gfx-b round 27 (base 1842531). R_SkinXSurfaceBlended (288): the diff is the R_TransformRigidVertex call contract. Retail (right column of fnd side, checked with objdump at 1001eb4a) pushes tangent and offset and passes bone in eax, same as retail Rigid at 1001efca; ours keeps tangent in edx and pushes bone. Retail callee 1001e470 takes bone in eax and reads tangent from [esp+8]. Tried: param order (position, tangent, normal, binormal, out, bone): Blended 288 -> 237, callee 49 -> 76, total drifts to 48.6% (size change elsewhere); retail-order operand rewrite of the callee body (generated from retail fld/fmul pairs): fully inert (MSVC canonicalizes commutative operand order, callee stays 49); bone->axis[2] / axis[0] as last arg (bad semantics, test only): 286 / 288. R_SkinXSurfaceSkinned and XSurfaceGetVerts: side diffs only, no builds.
2026-12-02 gfx-b round 28 (base 1842531). R_TransformRigidVertex param-order sweep (callers Blended + Rigid updated): (position, tangent, normal, binormal, out, bone): Blended 288 -> 237 but R_SkinXSurfaceRigid shrinks 144 -> 128 (retail slot is 144), everything after shifts -16, 48.6%; (position, tangent, normal, bone, binormal, out): -48, Blended 288; (position, tangent, bone, normal, binormal, out): -18, Blended 288; (position, binormal, normal, tangent, out, bone): Blended 235, Rigid 128, 48.6%. Retail contract (right column): stack (offset, tangent), eax = bone, esi = binormal, edi = normal, ecx = &vertex; with bone last ours gets bone in a register but Rigid then keeps dst/remaining in registers instead of retail's per-iteration spills, so it is 16 B short.
- 2026-12-02 gfx-e round 34 R_DrawConsoleText &maxChars form, FMARK GAIN walk: P order iconWasFound 0x26, font 0x1a, string 0x17, style 0x02 (style just above zero, so it still gets ebp). do-while form: 480. Split the draw block (`if (convertedString[0]) draw;` then `if (convertedString[0] && iconWasFound) xOfs += ...`): 496 B = retail size and frame 0x42c, string esi / font ebp / style reloaded = retail registers, diff 374 (99.295% vs clean 99.301%); + curColor as four component copies (lane C lever): prologue now matches retail, diff 357 (99.296%). Left: our split re-tests convertedString[0] (mov al/test al) after the draw call where retail tests bl at once. Nested form + component copies: still 480. Not kept (score below clean).
- 2026-12-02 gfx-e round 35 R_DrawConsoleText split + component-copy form (357): second if as hasText local: 371; iconWasFound first: 369; nested `if (convertedString[0]) if (iconWasFound)`: 357 (same). HEAD form stays (257). Cubemap VectorCopy sweep (lane C lever): struct copy -> component copies 0,1,2 and 2,0,1 (volatile rowOffset kept): 768 (-32), 45.2%. Reverted.
- KEPT 2026-12-02 gfx-e R_GetConsoleIcon: read text[index] twice (`int value = text[index] & 255; switch ((unsigned short)text[index] >> 8)`) instead of one unsigned short entry local: 234 -> 54, 1.3 1842531 -> 1842724. Retail's xor ecx / mov cx / movzx shape. Case 19 moved before case 17: 244 (worse). int entry / int value copy: identical.
- KEPT 2026-12-02 gfx-e R_GetConsoleIcon EXACT: on top of the double read, `++index` before the CL_GetHudMsgIconMaterialName call (42 alone) and case 19 written before case 17 (12 alone): exact, 1.3 1842724 -> 1842781. Case order in source decides block order here once the switch shape matches.
- 2026-12-02 gfx-e round 36 R_SetPicmip (153, retail stores the new picmip from eax, ours stores edi): clamp written on imageGlobals.picmip like the bump/spec clamps: 154; chained `imageGlobals.picmip = picmip = minPicmip`: identical; compare local, store global only: 154. Reverted.
| R28 | MatrixTransformVector43 out[0] term order x,z,y and z,x,y (com_math, shared) | inert: R_SkinCachedVertices 134, total 1842531; the x87 load order does not follow source order (scheduler tie) | reverted |
| R28 | RB_RenderDrawSurfList `!mergeable` first in the change test | 234 -> 875 | reverted |
| R28 | RB_RenderDrawSurfList `bool mergeable;` set in both arms (== previousEntity arm first) | 234 -> 892 | reverted |
| R28 | RB_RenderDrawSurfList `int mergeable` | 234 -> 885 | reverted |
| R28 | RB_RenderDrawSurfList change test as `(...) ? true : !mergeable` | size change | reverted |
| R28 | RB_RenderDrawSurfList materialTime set before mergeable | size change | reverted |
| R28 | RB_RenderDrawSurfList `if (!worldSpace || !previousWorldSpace) mergeable = false;` | 234 -> 857 | reverted |
| R29 | RB_RenderDrawSurfList `!(materialTime == previousTime)` | inert 234 | reverted |
| R29 | RB_RenderDrawSurfList change test inverted to `if (all equal && mergeable) {} else` | inert | reverted |
| R29 | RB_RenderDrawSurfList material/lightmap/tech `goto changeSurface`, time/mergeable in own if | inert | reverted |
| R29 | RB_RenderDrawSurfList `GfxEntity *entities` local (Mac shape) for worldSpace/materialTime | inert | reverted |
| R29 | same plus currentEntity = &entities[entityIndex] | 234 -> 892 | reverted |
| R29 | RB_RenderDrawSurfList sort decode via R_DecomposeSort (Mac helper, r_scene.cpp) | inert, bytes identical (cross-TU inline) | reverted |
| R29 | RB_RenderDrawSurfList Mac nested mergeable if/else-if | 234 -> 819 | reverted |
- 2026-12-02 gfx-e round 37 double-read lever sweep: no other byte/high-byte split in lane D or rb_* differing fns (R_GetConsoleString already exact; rb_logfile only). R_DownsampleMipMapBilinear (257; retail computes dstWidth*texelPitch into ebp right after the shifts, src in ebx): dstPos index as rowIndex * (texelPitch * (srcWidth >> 1)) or rowIndex * (srcWidth >> 1) * texelPitch: identical; rowIndex * texelPitch * dstWidth: 368 (+16). Reverted.
- 2026-12-02 gfx-e round 38 twin order: Image_LoadWavelet with Image_CountMipmapsForFile like its exact twins Bitmap/Dxtc: 560 (+16); faceCount right after Image_Setup like the twins: 576; both: 560. R_DownsampleMipMapBilinear has no matched sibling with the same body. Reverted.
- 2026-12-02 gfx-e round 38 FFT side diff (384): retail keeps data in ebx, stride in edx and the swap walker in esi; ours has stride ebx, data esi, walker edx. Explicit walker `a = data; ...; i++, a += stride` (volatile kept): FFT 528 (-16) but R_WaterFFT 2 diff (62.5%); same plus no volatile: FFT 560, 51.5%. b computed before a: identical. Reverted.
| R30 | RB_RenderDrawSurfList `GfxEntity *entities` at function top, all uses | 234 -> 1185 | reverted |
| R30 | RB_ExecuteRenderCommands deviceLost set as if / else-if | inert 328 | reverted |
| R30 | RB_ExecuteRenderCommands deviceLost set via switch | 328 -> 331 | reverted |
| R30 | RB_TessCylinderDx7 center[1..2] operand order endpos+origin | inert 163 | reverted |
| R30 | RB_TessCylinderDx7 center via VectorAdd + VectorScale | size change | reverted |
| R30 | RB_TessCylinderDx7 loop: first vertex tex1, color, tex0 right after its xyz (split chained stores) | 163 -> 74, +89 | KEPT 46593fcee |
| R30 | RB_TessCylinderDx7 second vertex tex1, color, tex0 | 74 -> 65, +9 | KEPT |
| R30 | RB_TessCylinderDx7 cap vertices per vertex: xyz, tex0, tex1, color (RB_TessCylinder shape) | 65 -> 30, +35 | KEPT |
| R30 | RB_TessCylinderDx7 nextY before nextX (RB_TessCylinder form) | inert | reverted |
| R31 | twin pairs in my files: no Dx7/DX9 pair with one side exact besides the cylinder (TessSunBillboard 113/49, SkinCachedVertices 134/32, GetObjectiveColorDx7 has no twin) | - | - |
| R31 | R_SkinCachedVertices texCoord before normal (Dx7 order) | 134 -> 200 | reverted |
| R31 | RB_TessSunBillboardDx7 VectorCopy loop -> four VectorCopy statements | 49 -> 45 | KEPT 544309678 |
| R31 | RB_TessSunBillboardDx7 `scale * clip[i]` explicit | inert | reverted |
| R31 | RB_ExecuteRenderCommands touchImages via if/else 1/0 | size change | reverted |
- 2026-12-02 gfx-e round 39 FFT walker form (528, R_WaterFFT 2): block compare vs retail (registers masked): retail is 6 insns longer; the gap is in the radix-4 block, where retail indexes pc/pd off pa/pb ([pa+stride*2]) and loads ImagA, RealC, ImagC, RealA with extra fld/fxch pairs (two partial sums kept on the x87 stack), ours shl-builds pc and folds the sums. Walker + saved loads in retail order: 528 (494 diff); + pc/pd as &pa[2*stride]: 528; both: 528. Reverted. Next: the radix block's t1/t2 sums shape on the walker form.
2026-12-02 gfx-b round 29 (base 1842531). Rigid reload shapes on top of bone-last param order: while + bone re-read per pass: Rigid 128 (48.6%); indexed for-loop with hoisted bone: Rigid 128, Skinned 192; indexed for + bone re-read: Rigid back to 144 but Skinned shrinks 208 -> 192 (48.6%); for bound surface->vertCount: Rigid 160. Blended stays 237 in all. Twin lever (copy matched Dx7 twin): BlendedDx7Sse `--weights; ... while (weights)`: own 342 -> 329, +342 total (R_GetConsoleIcon also went exact), KEPT 4261de83; BlendedDx7Sse color/texcoord stored before the weights like the twin: +343 but own 347, reverted; both together: size drift. Blended same countdown: 288 -> 177, +112, KEPT df912d41. BlendedSse same countdown: 488 -> 492, reverted. Blended `if (weights) {...} else ++in;` twin branch order: size -16 drift.
2026-12-02 gfx-b round 30 (base after merge 1842985). Bone-last params + Rigid indexed for-loop with per-pass bone re-read, on top of df912d41: no drift now (Rigid 144, Skinned at 1001f230 208), Blended 177 -> 126, but Rigid 26 -> 117 and Skinned 154 -> 172, total -185 (1842800); reverted. Skinned side diff (corrected sides): retail takes modelSurface in edx and bones in eax (kept in esi), ours modelSurface in ecx and bones in edx; the whole 67-line diff is that contract plus bl/dl temp choice.
2026-12-02 gfx-b round 31 (base after merge 1843043). v6 patch (BlendedSse dst copy + do-while, Skinned rigid flag) re-applied on current night/b: Skinned 208 -> 224, 48.9% drift; dead. XSurfaceGetVerts: skinned-branch loop vertCount-- instead of --vertCount: inert (200); XSurfaceRotateNormal out[0] term order n0,n1,n2: fully inert (same bytes), so term order in these sums is canonicalized too; the diff is surf in eax (retail) vs ecx (ours) and the x87 schedule that follows. BlendedSse with the Dx7Sse store order: not applicable (Sse version has no scalar color/texcoord stores, all four outputs are streamed).
2026-12-02 gfx-b round 32 (base after merge 1843043). XSurfaceGetVerts register leads: verts read before boneOffset: 200 -> 236; test surf->boneOffset directly (no local): size -32 drift (51%); mat via if/else on boneOffset then if (mat): size -32 drift. BlendedSse side diff (right = retail): retail frame sub esp,0x88 (ours 0x48), retail keeps out as edi = out + 0x20 (a pointer into the vertex, not out itself), retail enters the loop with a jmp to an aligned top (ours falls through after the guard), and retail spills normalIn to [esp+0x10] and position to [esp+0x20]/[esp+0x70]; ours spills binormal/normal inputs instead. Structural, not a countdown-style tweak.
2026-12-02 gfx-b round 33 (base 1843043). Mac demo STABS (macshape.py on the demo Mach-O) for the SIMD skin path: locals vertIndex, vertCount, weightCount, vertex, inOffsetBoneWeight, inNormalColor, inBinormalTexCoordX, inTangentTexCoordY, localNormal/Binormal/Tangent/TexCoord; an indexed for-loop, no mid-vertex output cursor (AltiVec version, shape guide only). BlendedSse: for (vertIndex < vertCount) with ++out: inert (488); same with out[vertIndex] stores: 501; position computed before the three input loads: size -16 drift. XSurfaceGetVerts with the skinned branch first (boneOffset == -1): 200 -> 680.
2026-12-02 gfx-b round 34 (base 1843043). BlendedSse Mac local layout: skipped, renaming the same loads is inert by construction. R_PointLightRanksBefore (retail frame 0x20, ours 0x1c): deltaA declared at its use: inert; `vec3_t deltaA, deltaB` order: inert; deltaB in its own block scope: inert; `vec3_t delta[2]` used directly: 165 -> 163; `vec3_t delta[2]` with `float *deltaB = delta[0], *deltaA = delta[1]`: 165 -> 162, +3, KEPT. After it ours is 0x28 (too big): retail overlaps deltaB with the radius scratch at [esp], keeps radiusB 0xc, radiusA 0x10, deltaA 0x14..0x1c.
- r40 FFT walker + radix-4 t1r/t2r/t1i/t2i named sums, all sums before stores: FFT 528 B (size change), diff 502, score drop. Reverted.
- r40 FFT walker + named sums, pc store before pa: FFT 512 B, diff 488, score drop. Reverted. FFT time-box closed.
- r40 R_LoadLightmaps (966, same size): drift starts at widths/heights/bytesPerPixel init. Interleaved w/h stores 969; wide0 before high0 968; both 971; array decl order (bpp first, either w/h order) 966 no change. All reverted. Retail keeps bpp=4 in ecx and puts bpp lowest on the stack; decl order does not move it.
- r41 R_LoadLightmaps slots: gfxow only relinks existing objs, build first. Base weights bpp 6, widths/heights 7 (bpp gets the higher slot, retail has it lowest). No tried form moved the weights: aggregate init, src via locals, inner loop without rowBytes, format inline, stride via bpp. Diffs: agg 964, srcloc (src += rows*width*bpp) 959, both 957 KEPT; fmtsetup/inner 966 no change.
| R32 | RB_TessSunBillboard 4-vertex copy loop -> four VectorCopy4 | 113 -> 94, +13 | KEPT |
| R32 | RB_TessSunBillboard clip loop (3) unrolled | inert | reverted |
| R32 | RB_TessSunBillboard `float offset[4]` | inert | reverted |
| R32 | RB_TessSunBillboard offsets before RB_SetTessQuad | 94 -> 156 | reverted |
| R32 | RB_TessSunBillboard width/height used directly (no w,h copies) | 94 -> 112 | reverted |
| R32 | RB_TessSunBillboard `float scale = clip[3]` for offsets | inert | reverted |
| R32 | RB_TraceSunVisibility end loop -> VectorMA | inert 3 | reverted |
| R32 | RB_UpdateViewportConstants normalized/half grouped per axis | size change | reverted |
| R32 | fixed-count loop scan: every other <=4 loop in rb_* is in an exact function (DrawTextInSpace, Benchmark3D, DrawSunSprite*, AddQuadStamp*, ScaleCodeMatrix, DrawGridSampleBox, GenerateGaussianFilter2D) | - | - |
2026-12-02 gfx-b round 29 (base 1842531). Rigid reload shapes on top of bone-last param order: while + bone re-read per pass: Rigid 128 (48.6%); indexed for-loop with hoisted bone: Rigid 128, Skinned 192; indexed for + bone re-read: Rigid back to 144 but Skinned shrinks 208 -> 192 (48.6%); for bound surface->vertCount: Rigid 160. Blended stays 237 in all. Twin lever (copy matched Dx7 twin): BlendedDx7Sse `--weights; ... while (weights)`: own 342 -> 329, +342 total (R_GetConsoleIcon also went exact), KEPT 4261de83; BlendedDx7Sse color/texcoord stored before the weights like the twin: +343 but own 347, reverted; both together: size drift. Blended same countdown: 288 -> 177, +112, KEPT df912d41. BlendedSse same countdown: 488 -> 492, reverted. Blended `if (weights) {...} else ++in;` twin branch order: size -16 drift.
| R33 | Mac STABS (macshape) RB_TessSunBillboard locals: sunPosition, identity, a D3DMATRIX temp, vert, two unnamed L0 locals; inlined Dx7 adds transform, scale. No offset array | - | - |
| R33 | RB_TessSunBillboard without offset[] (clip[3]*w/h inline in the vertex adds, Mac shape) | 94 -> 309 | reverted |
| R33 | R_CreateShadowCookie mins/maxs pointer locals for size/SetShadowViewParms/box copies | inert 488 | reverted |
| R33 | R_CreateShadowCookie: retail frame 8 uses only one slot (0x18 = ent); the 4 B gap shifts every param offset (the whole 488 B). Same class as the open 8-byte frame note in KNOWLEDGE (callee alignment propagation) | - | not built |
| R34 | RB_TessSunBillboard `D3DMATRIX projection = identity` temp for the stack store | inert 94 (copy-propagated). macshape `local L91 D3DMATRIX` is a type entry, not a local | reverted |
| R34 | R_CreateShadowCookie: retail and ours have the same 8 calls, so no extra inlined callee explains the frame | - | - |
| R34 | R_CreateShadowCookie cookie->fade stored before shadowViewParms | 488 -> 484, +4 | KEPT |
| R34 | R_CreateShadowCookie box VectorCopies before the lookup matrix | fn -2 but total -1 (twice) | reverted |
| R34 | R_CreateShadowCookie m[i][1] = -m[i][1] | size change | reverted |
| R34 | R_CreateShadowCookie fade before `data` local | inert | reverted |
| R34 | R_CreateShadowCookie `ent` declared before `sceneEnt` | 484 -> 473, +11 | KEPT 1060ecf6a |
- 2026-12-02 (s1) 0.125 pool: unreferenced extern `float XSurfacePoolStandIn(float v){return v*0.125f;}` before XSurfaceFreeBuffers: NOT dropped by the linker (kept at 1002e080), its constant lands at 1019bde4 (leaf compiled in an early level), 1.3 -> 51.637%. Unreferenced externs survive; a dropped retail user must be something else. Reverted.
- 2026-12-02 (s1) RB_DrawRawSurface green spill slot (ours -0x21 = frame+3, retail frame+0; SLOTS walk: green is a 1-byte entry placed densest-last below rawSurf, retail behaves as if green had 4-byte alignment): all 24 decl orders of the 4 byte temps (best = current 4 lines), function-scope byte decls (inert), char (inert), int/unsigned temps (26), int green only (22), short (size change). Reverted.
- 2026-12-02 (s1) R_CopyCubemapShot SIB order ([ecx+eax+0x12] vs retail [eax+ecx+0x12]): 7 index spellings (offset+18, (targa+18)[offset], *(targa+18+offset), +0 terms...) inert; pixel pointer local inert; source pointer local 8; pixel*4 form 19; 4*(...) inert. Reverted.
- 2026-12-02 (s1) R_AddXModelSurfaces decl/def order: ent first 58, surface before ent inert 50, counts first 58, const ent inert, split decl/assign 58, ent last 58. Reverted.
- 2026-12-02 (s1) RB_ExecuteRenderCommands: touchImages as merge var (if(!touchImages){...; touchImages = dx.deviceLost;}), unsigned char, else-arm assign, 'lost' local: all 16 (value in bl from the start). KEPT: test dx.deviceLost, keep the touchImages copy: exact.
- 2026-12-02 (s1) Material_ParseRuleSetCondition default arm: Material_MatchToken returning C++ bool (all decls): total -29; bool + direct ternary: -29; Bool local + ternary, result = ternary, if/return pairs (both senses), (matched?1:0)-1 & 2, cast(? 0 : 2), bool local != 0: all 26 (still neg/sbb fold). Reverted.
- 2026-12-02 (s1) RB_GenerateGaussianFilterChain (retail: bottom-tested loop 'jl top' then its own return epilogue, ebx loaded once before the loop; ours jge exit + ebx reload + jmp top): return passCount after the 2D call (or +1), returns for both breaks, while-loop form: all size changes (53%). Reverted.
- 2026-12-02 (s1) R_DumpSceneEntities (retail case 0/1 load u.* into edi = dying sceneEnt; ours ecx/edx): sortedIndex local, pointer-plus form: inert (20); ent before sceneEnt: 106; explicit cases 4..9: inert; (int) cast on bmodel diff: inert; case 3 first in source: case 3 regs = retail (eax/edx) and total +7, but block order then differs from retail (case blocks follow source order), cases 0/1 still not edi. Reverted.
- 2026-12-02 (s1) R_CopyCubemapShot dead reads at fn top ((void)targa, (void)source, if(0) store, dead local, (void)targa[0]/source[0]): all inert. Dead-read renumbering does not move this lea tie.
- 2026-12-02 (s1) FresnelTerm reflectance forms: running sum 11, rs*=rs/rp*=rp inert, rp first inert, rs squared before rp 11, rp*=rp inert. Reverted.
- 2026-12-02 (s1) R_DownsampleMipMapBilinear: Mac STABS has a dstRowPitch local. `int dstRowPitch = texelPitch * (srcWidth >> 1)` (or dstWidth*texelPitch) after srcRowPitch, dstPos = &dst[rowIndex * dstRowPitch]: retail's early `imul ebp,ecx` hoist appears, but 368 B (+16, 45%): ours still passes srcHeight in eax and src on the stack (src -> ebp, spilled); retail passes src in eax (-> ebx) and srcHeight on the stack. Also tried: `if (dstWidth && dstHeight)`, srcHeight test first, srcPos/dstPos set in the else arm, srcPos/dstPos set before the 1x1 check, srcWidth*texelPitch spelling, plus-forms: none flips the arg registers. Next: find what makes src a register arg (KNOWLEDGE 294 rule: param stays on stack when its first use is late).
- 2026-12-02 gfx-a (lane A, base 2e884142b 1843070). Side-read correction: fnd.sh left = ours, right = retail. Rows 6371/6385/6386 read it reversed for R_SkinSceneDObj and R_SkinXModel: retail does NOT reload sceneEnt->u.obj / surfCount in the matOffset loop (obj esi, count ebx), stores surfCount after the memcpy, and R_SkinXModel's xdebug DObjSetModel uses the `model` local; retail R_SkinXModel index = edi, surfPos = esi.
- 2026-12-02 gfx-a R_SkinSceneDObj back to the retail structure (obj in the loop and debug call, bound surfaceCount, surfCount after memcpy): 374 -> 390, 1.3 -15. Loop now = retail; residue is the spill-slot order (state/IV temp vs surfaceCount/obj) and an eax/ecx/edx rotation in the tail. Not kept alone.
- 2026-12-02 gfx-a R_SkinXModel xdebug DObjSetModel(model) (revert of 88af54ad): 331 -> 339 alone, but fixes the model/boneCount slot swap. Kept together with the PreSkinStatic fix below.
- 2026-12-02 gfx-a R_PreSkinStaticSurface `int pos = tempSkinPos` local + 1.0 store order: surfaceIndex/surfPos registers flip to retail (edi/esi) but `pos += needed` is load/add/store, no RMW: size change, 48.97%. Reverted.
- 2026-12-02 gfx-a R_PreSkinStaticSurface 1.3 tempSkin block = the exact twin R_PreSkinXSurface text (stride if/else, variant = buf + pos, then pos += needed): PreSkinStatic 141 -> 0 AND R_SkinXModel (with the model revert) 339 -> 0 via the callee convention (surfPos in esi); 1.3 1843070 -> 1843549. KEPT.
- 2026-12-02 gfx-a 1.0 check after 69dd5536: 1.0 1837847 -> 1837817 (R_SkinXModel 1.0 goto form re-rolls on the model local; 1.0 retail also pushes the model spill). Fixes: PreSkinStatic stride if/else for 1.0 too (1.0 PreSkinStatic 26 -> 0), and R_TransformRigidVertex uses the 1.3 running-sum text in both builds (retail 1.0 and 1.3 bodies are identical; 1.0 fn 86 -> 49). 1.0 -> 1837881, 1.3 unchanged 1843549. KEPT.
- 2026-12-02 gfx-a R_SkinSceneDObj on the retail-structure tail (390 B), all inert (390, total 1843534): size local reused for the per-surface bytes (Mac locals have no bytes); `int index = 0` before cursor (R_SkinXModel form); `*state = 4` exits; no state local (volatile cast at each use); test the original cullState then take the state local (coordinator scratch-test lever); `surfaces + index`; boneMatrix declared before surfaces. Split `!surfaceCount` / `!boneMatrix` exits: loop pad, size change (49.1%). SLOTS: ours frame 0 surfaceCount, 4 obj, 8 IV temp, 0xc state (all w4); retail 0 state, 4 IV temp, 8 surfaceCount, 0xc obj (exactly reversed); boneCount 0x10 / boneMatrix 0x14 already retail. Exact twin R_SkinXModel has surfaceCount w6 and its state temp w5.
- 2026-12-02 gfx-a R_SkinXSurfaceBlendedSse index for-loop (out[vertIndex] stores) on 69dd5536: no drift any more (Skinned stays 208/172), prologue now byte-equal to retail through `mov edi,edx; add edi,0x20; mov ebx,ecx`; fn 488 -> 501, total -14. Remaining: retail jumps over a loop-head pad to an aligned top, frame 0x88 (normalIn spilled at +0x10 and reloaded, position +0x20, coords +0x30, normal +0x40, axis[2] +0x70), inner loop countdown with its own aligned head. On top of it: inner countdown 518 (-31), `if (weights) {...} else ++in` 507 (-20), both: size change. Skinned on top (mac decl order out/surface/boneOffset 178, ternary out 172, separate cachedOffset local 172, test surface->boneOffset with the local for args 194): none flips modelSurface to edx. Not kept.
- 2026-12-02 gfx-a R_SkinXSurfaceBlendedDx7Sse decl order (sweep of 5): `dst; in; remaining` (twin R_SkinXSurfaceBlendedDx7 order) = `in; remaining; dst` = `in; dst; remaining`: Dx7Sse 329 -> 316, Skinned 172 -> 154, 1.3 1843549 -> 1843581, 1.0 1837881 -> 1837913. KEPT. `remaining; in; dst` size change (906921); `remaining; dst; in` 331 (-2). R_TransformRigidVertex param order (48 orders, position/tangent first): none beats the current order (best others 64 at -18). XSurfaceGetVerts test original surf->boneOffset with the local for mat (3 forms): size change (951440, fn 673).
- 2026-12-02 gfx-a R_SkinXSurfaceSkinned on e3553ca23 (154 B; retail modelSurface in edx, surface stays in eax, out in edi; ours modelSurface ecx, surface edi, out ecx): surface after the out if/else 160; boneOffset first via modelSurface->surf.xsurf 158; out/surface/boneOffset declared then assigned 158; boneOffset right after surface 158; out declared first 154 (inert); out = variant then override if cached: size change; inverted cache test 159; byte *out: build fail (void arithmetic on variant). BlendedSse `_mm_empty()` first: inert; `remaining` before `in`: size change. None kept.
- 2026-12-02 gfx-a R_SkinXSurfaceBlended weighted branch first (`if (weights) {...} else ++in`, retail layout `je else`): size change (901256); ours then loses the inner loop-head pad (retail `jmp head; lea esp,[esp]`), and the x term of the inlined R_BlendSkinPosition flips operand order. Same with the inner loop as while / for: 901270. Unflipped while / for: 288 (from 177). Not kept. Retail out-of-line R_BlendSkinPosition (12 B) computes axis[1]*in[1] before axis[2]*in[2] while the copies inlined in Blended use axis[2] first, so one text cannot match both. BlendedDx7 13 B and part of Blended/BlendedSse = the 0.125 pool slot (retail be34, ours be50), already open in TRIED 5245-5719.
- 2026-12-02 gfx-c R_LoadNodesAndLeafs (82): child pointer stored per arm (if/else, Q3 form): 194 (per-arm *3 like retail, but the s_world.nodes load hoists above the test; retail loads it after the join). Commuted `child + nodes` per arm: identical 194. Reverted.
- 2026-12-02 gfx-c KEPT R_FinishLoadingAabbTrees_r child bounds as ExpandBounds(tree->children[childIndex].mins, tree->children[childIndex].maxs, tree->mins, tree->maxs) with no child local (Mac has no child/axis locals): 139 -> exact, 1.3 1843070 -> 1843209. (5729 tried ExpandBounds on a child local: inert; 6234 no child local with an axis loop: size change.)
- 2026-12-02 gfx-c R_LoadLightGridColors retail form retest (src after the alloc): out-of-line exact (load kept live across the alloc -> LTCG passes it in edi like retail; the src-before form makes it a stack arg), inlined copy in R_LoadWorldInternal 176 (fileBase lands in esi after the lump reads; retail loads it into edi right after the alloc call, then a scratch rotation shifts every later push). Net 1843131 vs 1843209: kept src-before.
- 2026-12-02 gfx-c KEPT R_LoadOccluders in the Mac shape: no in/out pointer locals, every access indexed as diskOccluders[occluderIndex].x / occluders[occluderIndex].x (Mac locals occluderIndex, planeIndex, edgeIndex, occluderCount, diskOccluders, occluders, planeIndices, plane, sideplanes, diskEdges, edges), plus a block `int firstPlane` read right after the planeCount store (keeps the planeIndices pointer out of the inner loop like retail). c2 then strength-reduces diskOccluders[i] to an IV biased +0xc in a stack slot, entered by the pad jmp: 410 -> exact, 1.3 1843209 -> 1843626. firstPlane read before the planeCount store: 10 B (load order). Scratch ~/cltest/oc/oE (fully indexed, no firstPlane: bias but planeIndices reloaded per plane) and oF (with firstPlane) show the same.
- 2026-12-02 gfx-c R_LoadSurfaces (71) int lmapIndex local for the merge index: inert. The residue is retail `lea eax,[eax+eax*4+5]` vs ours `inc eax; lea eax,[eax+eax*4]` for &load->lmapMergeInfo[idx] (same size).
- 2026-12-02 gfx-c KEPT R_LoadLightmaps merge stores written as load->lmapMergeInfo[oldIndex].x (no merge pointer; Mac has none): retail's `lea edx,[eax+eax*4]` + [eax+0x14..] addressing, 957 -> 953, 1.3 1843626 -> 1843630.
- 2026-12-02 gfx-c KEPT R_LoadLightmaps tile copy as R_CopyLightmap(src, widths[k], heights[k], bytesPerPixel[k], images[k], col, row, wide) + src += widths[k]*heights[k]*bytesPerPixel[k] (Mac shows R_CopyLightmap inlined; the hand-expanded loop was the old form): c2 inlines it, size kept, bpp array moves to the lowest slot like retail; 953 -> 859, 1.3 1843630 -> 1843726. (TRIED 4279 said the call was not inlined on the 11-09 tree.) Left: load in ebx (retail ebp) and 0x200 kept in ebp for the later push (retail keeps 0 in ebx instead).
- 2026-12-02 gfx-c R_BuildLightmapMergability (247/85 lines): tileCount and remaining folded into expressions: identical. Kisak shape (function-scope index/other shared by all loops, maxCount kept): frame 0xf40 = retail and 51 lines, but fn 608 (-16, size change 43%); retail still has a jmp-entered aligned head on the first merge inner loop and reloads lmapCount there. Same plus maxCount dropped (wideCount = ternary; highCount = wideCount): size back to 624, frame 0xf40, but 275 lines (ternary result spilled; retail keeps it in eax and copies it to two homes). Full Kisak rewrite (names, mergedCount): 441 B. All reverted.
- 2026-12-02 gfx-c KEPT R_LoadLightmaps `if (!lump->filelen)` (tests the field, lmapDataSize kept for the later use; coordinator test-original lever): 859 -> 857, 1.3 1843726 -> 1843728. Testing the field in both places: size change. No lump local (header->lumps[1] read at each use, any order, &fileBase[]): size change 43% (4 forms).
- 2026-12-02 gfx-c R_LoadPortals (205/77 lines): copy via out->plane + sides via outPlane 1843667; no outPlane (copy via portals[index].plane, sides &out->plane) 1843666; sides via &portals[index].plane 206 B (1843727); open-coded coeff copy through outPlane: identical. All keep c0 forwarded from the copy register (retail reloads it). Reverted.
- 2026-12-02 gfx-c R_LoadNodesAndLeafs (82/62 lines): leaf loop indexed inLeaf[index] with ++out: 68 lines, -77; sizeof-first alloc + nodeCount+leafCount: identical; nodeIndex/leafIndex names: identical; if (nodeOrLeafIndex < 0) fixup form: 82 lines. Reverted.
- 2026-12-02 gfx-c R_LoadSurfaces (71/29 lines): merge passed inline + lmapMergeInfo[...].index re-indexed: 74 lines -359; &lmapMergeInfo[0] + idx and (int)(short) index: identical. Reverted.
- 2026-12-02 gfx-c KEPT R_LoadLightmaps `int totalImageSize = wide0 * high0 * 0x400000` for the alloc and the memset (Mac reg local totalImageSize): 857 -> 848, 1.3 1843728 -> 1843737. Inert: placed/groupIndex declared apart, group pointer after wide/high. tileCount folded into the loop test + placed add: size change.
- 2026-12-02 gfx-c R_LoadPortals cross product: retail loads each product's left operand first (source order); ours swaps the two hull[0][0] terms. PerpendicularVector(plane, portals[index].hullAxis[0]) + Vec3Cross(plane, out->hullAxis[0], out->hullAxis[1]) gives retail's order on all three products (65 lines) but 207 B (1843735); hull reads through portals[index] / an axis pointer local fix 1 of 2 (69-73 lines, no byte gain). Combined with 3 copy/sides forms: no gain (1843677/1843737). Residue is still the c0 side test forwarded from the copy register. Reverted.
- 2026-12-02 gfx-c R_LoadLightmaps images[1..3]: retail multiplies pageSize*wide0 three times (no CSE) with wide0 in ebx and push 0x200 literal; ours CSEs one product and keeps 0x200 in ebp. Tried: k loop images[k] = images[k-1] + pageSize * wide0 (220 lines, same bytes); groupInfo[0].wideCount instead of wide0 (unrolled and loop): inert; groupInfo fields for both factors: -9; widths[k]*heights[k]*bytesPerPixel[k] products (loop and unrolled, two factor orders): size change (array loads not folded). Reverted.
- 2026-12-02 (s1) R_MarkFragments: the first loop's edge written into edge01 (Mac shape: no `edge` local, edge01 reused) gives retail's whole stack-slot layout (edge01 at frame 0x8, surfCount 0x30; SLOTS walk: our scaledNormal+edge shared entry was the 0x8 one). Diff lines 311 -> 209 but bytes 769 -> 985 (total -218): what is left are independent ties (dists[4] x87 term order 2,0,1 vs retail 1,2,0 with retail `add ecx,4` pointer for points[0][1]; tris ebp/triVerts esi vs retail swapped; scaledDot/len x87 order; unrolled clip copy scheduling; loop pads). Reverted. Also inert on top of edge01: tris/triVerts decl order; dists[4] as DotProduct(points[0], normals[4]); worse: DotProduct(axis[0], ...), explicit component forms.
- 2026-12-02 gfx-a round 2, loop-head pads in the SSE skin loops (single-TU lab /tmp-copy of tuprobe.sh with /DGFX_VERSION=13; plain tuprobe.sh fails on GFX_VERSION, and `grep -F R_SkinXSurfaceBlended` picks BlendedSse, use `?R_SkinXSurfaceBlended@@`). Dx7Sse inner loop as while(weights){--weights;...} / for(;weights;--weights) / for index: the head gets a pad in the lab, but c2 copies the counter (`mov edx,ecx`) and moves `in` to eax: full build size change (907657, fn 359). `do ... while (--weights)`, `--weights` first or last in the do body: no pad, no gain. BlendedSse outer forms (index, for countdown, either with weights-first): no outer pad (lab head offsets below explain why); index + weights first is the closest text (lab 223 diff lines vs 244), full build 507 (TRIED above). Blended flipped with do / while / for inner: no pad in all four.
- 2026-12-02 gfx-a R_TransformRigidVertex parameter position lab (bone and binormal inserted at every position into position,normal,out,tangent; 30 orders), callee entry read: bone is a register param (eax) only when declared after out, and then out drops to the stack (`mov ecx,[esp+8]`). In every order only two of {bone, out, binormal} get scratch registers; none gives retail's bone + out in registers with binormal on the stack (`fld [edi+4]; mov edx,[esp+8]; fmul [eax+0x10]`). Not kept.
- 2026-12-02 gfx-c round 2 R_LoadLightmaps (848, base 1844597 after gfx/13 merge d756357bb). Ours is 1558 B real (retail 1555, both pad to 1568), so any change of more than about 5 B smaller hits 1552 (42.68%). Retail: wide0 in ebx and multiplied three times by (high0 << 20), a zero web in ebx (cmp filelen,ebx; groupIndex/placed stores), push 0x200 literal. Ours: 0x200 in ebp shared by the six 512 stores and the lightmaps alloc push, wide0 read from memory, one product. All tried forms keep the single product and ebp=0x200:
  - images as a k loop of bytesPerPixel[k-1]*widths[k-1]*heights[k-1]*{wide0*high0 | high0*wide0 | high0 first | wide0*(...)}, loop or unrolled, with aggregate, loop (Mac/opencod2 shape: i<3 then [3]) or per-statement init: the arrays are forwarded, the constant is reassociated to (wide*high)<<20, CSE'd (with totalImageSize in the unrolled form), all 1552.
  - wide0/high0 locals dropped (groupInfo[0] fields at every use, loop and unrolled), pageSize * groupInfo[0].wideCount in a loop: same bytes or -5/-11.
  - heights copied from widths (aggregate {widths[0..3]}, loop heights[i] = widths[i], chained): 0x200 still in ebp; loop forms 1552.
  - inlined helper R_LightmapSubImageEnd(image, w, h, bpp, wide, high) in a k loop: still CSE'd, plus an out-of-line copy (793662). Reverted.
  - Mac 1.3 STABS locals for this function: buf, len, image, groupInfo, reorder, subImgBytes, subImgWidth, subImgHeight, reg totalImageSize, oldLmapIndex, oldLmapBaseIndex, reg lmapSubIndex, tileIndex, groupCount (no wide0/high0/pageSize/images names). The Mac GL renderer differs, so the shape is a hint only.
| R35 | R_AddAabbTreeSurfaces_r Mac locals: fn-scope childIndex/surfNodeIndex/surfIndex/smodelChildIndex shared by both branches' loops | 16 -> 6, 1843070 -> 1843080 | KEPT |
| R35 | R_AddStaticModelDirect/WithCull Mac locals: smodelDync pointer local in Direct + fn-scope entIndex/sceneEnt in both (macro uses caller's) | identical 58/143 | reverted |
| R35 | R_IsAabbOutsideView/R_AabbNeedsChildClipping params (bounds, planes, planeCount, stackLevel): caller loads arg regs right to left, retail loads bounds last | AabbTree 6 -> 0 exact, 1843080 -> 1843086 | KEPT |
| R35 | R_IsBoundsOutsideView params (bounds, planes, planeCount, stackLevel), same rule | R_AddWorldSurfaceWithCull 27 -> 0 exact, R_AddStaticModelWithCull 143 -> 59, 1843086 -> 1843204 | KEPT |
| R35 | R_PointLightRanksBefore B-side delta as three float scalars dx/dy/dz + vec3_t deltaA (SLOTS: frame 0x20 = retail, deltaA entry on top) | 165 -> 168 (slots permuted) | reverted |
| R35 | ... + `bool` return + `return distA * radiusB >= distB * radiusA`: radiusB 0xc / radiusA 0x10 = retail, tail exact (mov eax,1), caller unchanged; + A dot spelled x-first gives retail z-first x87 order | 167, 22 difflines (left: B scalars dz,dy,dx at 0,4,8 vs retail x,y,z; dists in wrong entries) | reverted (fn > 162) |
| R35 | ... `float dz, dy, dx;` declared reversed | identical | reverted |
| R35 | ... no named dists (DotProduct inline in the return) | size change 208 (46%) | reverted |
| R35 | R_ProjectPortal min/max ifs read through `const float *point = screenSpaceWinding[index]` declared after the stores (stores stay direct): x*invW no longer forwarded via an fst temp, frame 0x420 = retail | 352 -> 7, 1843204 -> 1843556 | KEPT |
| R35 | R_ProjectPortal first compare as `(*(screenSpaceWinding + index))[0]`: identical; compares as `ssw[i][0] < mins[0]`: worse (124 lines) | - | reverted |
| R35 | R_ProjectPortal x term reads `winding[index][0]` (not the xyz local): retail fld xyz[0] / fmul m[0][0] order | 7 -> 3 (only the 0.125 pool slot left), 1843556 -> 1843560 | KEPT |
| R35 | R_PointLightRanksBefore distB via Vec3DistanceSq (B only), A explicit, bool + retail compare: inlined `dir` stays an aggregate and merges with deltaA | 165 | reverted |
| R35 | R_PUBLISH_STATIC_MODEL: `XModel *model = instance->model;` local for the XModelGetName arg | Direct 58 -> 0, WithCull 59 -> 0, 1843560 -> 1843681 | KEPT |
| R35 | publish block: `const char *name = ri.XModelGetName(...)` local: Direct 13 lines (base 13), DebugGlobals *debug local: 17 | - | reverted |
| R35 | R_AddShadowReceivers (82, ecx/edx rotation from the material load on): techniqueSet/technique/surface locals, no material local, split continue, materialIndex local, merged `& 0x3ff`/`& 0xfff` outside the ternary (entIndex merged: size change), drawSurfCount split stores, shadowViewParms local: all identical | 28 lines | reverted |
| R35 | R_AddShadowReceivers: key-only forms (`scene.drawSurfs[i].sort`, no key local, surf after the continue, no surf pointer), Mac-style fn-scope locals, bounds/ent forms, R_SortKeyEntIndex/R_SortKeyMaterial helpers (either or both) | 28 lines, inert | reverted |
| R35 | R_AddShadowReceivers: entIndex/material via the Mac R_DecomposeSort(key, &entIndex, &material, &lmapIndex) (r_scene, retail out-of-line copy 10024310) | 82 -> 0, 1843681 -> 1843767 | KEPT |
- 2026-12-02 (s1) POOL class (17 fns): one shift. Retail pools 0.125 at 1019be34 ahead of 1/65536, 1/256, 162.97, 262144, -FLT_MAX, 16, 0.25; ours pools it last (1019be50). The retail and ours users of 0.125 are the same four (R_ProjectPortal, RB_AverageLightColors, R_CreateParticleCloudBuffer, RB_FitDirectionalLight). Tried: dead `float u = vertCount * 0.125f;` and an always-return branch in XSurfaceTransfer (codegen window): pool unchanged (c2 pools only emitted references). A volatile 0.125 local changes the size. A static helper `x * 0.125f` reached only through `if (0)` from XSurfaceTransfer: kept in the image (size change, 51.7%), and as a leaf it pools 0.125 far earlier. Open; see the gfx-d CODEGEN entry in KNOWLEDGE.
| L5 | RB_DrawSurfTechnique param orders (technique, lightmap, entityIndex) / (entityIndex, lightmap, technique) / (lightmap, entityIndex, technique), for RB_RenderDrawSurfList's ecx/edx load order | RenderDrawSurfList 17 -> 19 / 21 / 35 difflines, total same or worse | reverted |
| L5 | RB_GenerateGaussianFilterChain with a Mac `passLimit` param (callers pass 16): c2 keeps it a real param (cmp edi,[esp+x]), but top-tested while + no curPass gives retail's layout (ebx reload above the head, exit falls through, duplicated epilogue) | lab 13 -> 13/22 | reverted |
| L5 | RB_GenerateGaussianFilterChain top-tested `while (passCount < 16)` + no curPass (filterPass[passCount] / filterPass, Mac locals have no curPass): lab 0. while with curPass 8, do-while without curPass 13, passCount set in if/else 15-19 | 68 -> 0, 1.3 1845558 -> 1845626 | KEPT |
| L5 | RB_RenderDrawSurfList loop driver: up-counting `iteration < count`, `iteration != count`, `remaining != 0`, `drawSurf += step` before the counter step (both drivers) | 17 / 19 / 19 / 17 / 17 difflines (base 17), total same or -1 | reverted |
| L5 | Lab check: rb_imagefilter single-TU lab reproduces RB_GenerateGaussianFilterChain (13 = real) but not RB_GaussianFilterImage (31 vs 14) or RB_ApplyGlowFilter (12 vs 6); rb_backend lab gives RB_RenderDrawSurfList 353 ins vs 350 (real build same size), so use real builds there | - | note |
- 2026-12-02 (s1, real builds) R_LoadLightmaps images[1..3] as array-index forms (CoD4 shape `&images[k-1][wide0 * (high0 << 20)]`, locals or groupInfo[0] fields): 1845617 (-9); same in a k loop: 1845623 (-3); unsigned pageSize, mixed operand order: inert. Products stay CSE'd. Reverted.
- 2026-12-02 (s1, real builds, base 1845626) R_MarkFragments stacked on edge01 (retail slot layout): edge01 alone 1845408 / 209 lines; + no `fragment` local (fragments[returnedFragments] at each use; Mac has no such local) 1845364 / 213; + DotProduct/VectorLengthSquared for scaledDot 1845385 / 219; + Mac declaration order: same as edge01; + nofrag + dot 1845349 / 191 (closest shape, bytes still lower). Residue at 191: two pointer-offset temps for normals[p][1]/[2] swap slots [0x10]/[0x14], which swaps the dot terms (retail 1,2,0, ours 2,1,0); dists[4] terms (retail 1,2,0 with an `add ecx,4` points pointer); later blocks shift. Reverted.
- 2026-12-02 (s1, real builds) R_BuildLightmapMergability CoD4-style `maxTextureSize = enabled ? vidConfig.maxTextureSize : 1024; wideCount = highCount = maxTextureSize / 1024` (ternary or if/else): fn 608 (-16, 42.6%), c2 divides after the join; retail divides inside the true arm and loads 1 in the false arm, which is our current `enabled ? size / 1024 : 1`. highCount = wideCount copy: 1845355, 291 lines. Reverted.
| R36 | R_PointLightRanksBefore B delta as dx/dy/dz scalars + vec3_t deltaA, bool + retail compare (SLOTS walk): 60 -> 34 lines but total 1843767 -> 1843763; entries dx+distA / dy+distB / dz, retail needs dx+distB / dy+distA | -4 | reverted |
| R36 | R_DpvsPlaneSetDist body forms (no coeffs local, swapped dot, mixed naming, -dot + dist): out-of-line copy inert (12 lines, lab) | - | reverted |
| R36 | R_DpvsPlaneSetDist params (point, plane, dist) (lab: also dist-first/point-first orders exact; plane-first inert) | out-of-line copy 12 -> 0 lines, +6 | KEPT |
| R36 | R_DpvsPlaneSetDistAndSides params (point, plane, dist) | 6 -> 0 lines, +8 | KEPT |
| R36 | R_OccluderBehindPlane (lab, both copies scored): `const float *coeffs = plane->coeffs` for the dot with `plane->coeffs[3]` direct (also swapped / dist-first) makes the inlined copy in R_IsOccluderOutsideView exact but the out-of-line copy 0 -> 4 lines (full build 1845572 -> 1845570). Helper R_DpvsPlaneDistToPoint, param order (plane, occluder), vertex pointer, vertices local, count local, walking pointer, caller loop forms (for, index, plane local, do/while): never both | best -2 | reverted |
| R36 | R_CreateOccluderEdgePlane (8 lines, inlined SetDistAndSides dot sum/operand order): normal pointer local for Vec3Normalize, frontal store first, &v0[0], SetDist body forms (lab with com_math): inert | - | reverted |
| R36 | R_FrustumClipPlanes (6 lines, 4-term dot sum order 1,2,3,0 vs retail 1,3,0,2): all 48 explicit spellings (24 term orders x both operand orders) instead of DotProduct4 (lab) | 54 lines each | reverted |
| R36 | R_FilterEntityIntoCells_r localMins/localMaxs copy orders (lab, 6 x 7 incl. explicit localMaxs): full build best localMins z,x,y + explicit localMaxs x,y,z 34 -> 23 lines but size change (-175); z,x,y + VectorCopy 30 lines, -4 | - | reverted |
| R36 | R_AddBevelPlanes (lab): projected order, bevelVerts[4] copy orders, planeCount before the call, invW inline, vert pointer, R_UnprojectPoint as inline function (+8 instrs): no help. Doubled parens on 7-9 of the 12 unproject statements: 38 -> 18/20 (scheduler slot count), not kept for the natural form below | - | reverted |
| R36 | R_AddBevelPlanes: R_UnprojectPoint macro as one expression per component (`u[c] = m[0][c]*p[0] + m[1][c]*p[1] + m[3][c]`) instead of the `=`/`+=`/`+=` chain: the R_GetSidePlaneNormals pushes move into the 3rd unrolled unproject like retail | 38 -> 4 lines, 1845572 -> 1845749 | KEPT |
| R36 | R_CreateShadowCookie (lab, 3 x 6 orders of data/fade/viewParms and boxMin/boxMax/firstCasterDrawSurf; also an inline CG_UsedDObjCalcPose wrapper: inert; `scene.def.entities[entIndex].reType`: size): firstCasterDrawSurf stored before the box copies | 112 -> 88 lines, 1845749 -> 1845752 | KEPT |
- 2026-12-02 gfx-l6 KEPT: R_CreateDevice 1.3 flags as `DWORD behavior = enabled ? HW | MT : HW;` passed to R_CreateDeviceInternal: 46 -> 0 (exact), 1.3 1845558 -> 1845738, 1.0 1839563 (unchanged, 1.3-only code). Lab (single TU) also found it (58 -> 20) although its base differs from the real build.
- 2026-12-02 gfx-l6 KEPT: R_DumpSceneEntities case blocks with named block locals (`const DObj_s *obj = sceneEnt->u.obj;`, `const XModel *model = ...u.model;`, `const GfxBrushModel *bmodel = ...u.bmodel;`): 20 -> 0 (exact) both builds, 1.3 1845738 -> 1845840, 1.0 1839563 -> 1839665. Any one or two of the three locals alone: 16-20.
- 2026-12-02 gfx-l6 KEPT: R_AddModelRefEntity sceneEnt declared first, before ent (retail schedules the sceneEnt imul into the scale-compare block): 6 -> 0 (exact) both builds, 1.3 1845840 -> 1845881, 1.0 1839665 -> 1839706. sceneEnt between ent and the copy: size change; between the copy and the scale test: size change; after the copy with ent->scale test: 11; memset on scene.sceneEnts[entIndex] then the local: 20.
- 2026-12-02 gfx-l6 KEPT: R_AddXModelSurfaces tail as three R_AddScaledDebugString calls (one per show dvar, va("%i", triCount/vertCount/surfCount)), no count local: 50 -> 0 (exact) both builds, 1.3 1845881 -> 1846063, 1.0 1839706 -> 1839888. c2 cross-jumps the three call tails, the va arg becomes a scratch temp (ecx) instead of a user var in the dead sceneEnt reg, and ent/surface take retail's ebx/ebp. Same with early returns per branch; a `const char *text` local: 53.
- 2026-12-02 gfx-l6 KEPT (step, not final shape): R_PointLightRanksBefore with B delta as float scalars dx/dy/dz, distB = `dz*dz + (dy*dy + dx*dx)`, distA = Vec3DistanceSq(a->position, rg.viewOrg) (its inlined dir is retail's deltaA aggregate at +0x14), Bool return of `distA * radiusB >= distB * radiusA ? 1 : 0` (mov eax,1 tail and callers keep test al): frame 0x20 = retail, 60 -> 22 lines, 1.3 1846063 -> 1846072, 1.0 1839888 -> 1839897. Left: B scalar slots (retail dx [esp] with tmp+distB, dy [esp+4] with distA, dz [esp+8]; eval z,y,x). The unparenthesized sum gives retail's eval order but slots z,y,x (22 lines, total -5); c2 reassociates every unparenthesized order to the same code; slot order follows eval order for user scalars.
- 2026-12-02 gfx-l6 R_PointLightRanksBefore also tried (all with scalars B + Vec3DistanceSq A unless noted): int return (callers test eax, -2 B); bool return 22/-5; if/return 1/0 26; unsigned char 26; decl `float dz, dy, dx` / `float dx, dy, dz` then assign: inert; z-first defs 30; `distB = dz*dz; distB += ...` 24; float delta[3] for B 52; B in a block scope: inert; dist[2] array 46; vec3 deltaB + VectorLengthSquared 52; B via Vec3DistanceSq + A scalars 56; Vec3DistanceSq(rg.viewOrg, a->position) 34; parens `dx*dx + (dz*dz + dy*dy)` 22/-5, `(dz*dz + dy*dy) + dx*dx` 22/-5, `dy*dy + (dz*dz + dx*dx)` 24, `dx*dx + (dy*dy + dz*dz)` 22/-5. vec3 deltaB explicit + Vec3DistanceSq A 52; scalars + explicit vec3 deltaA 30.
- 2026-12-02 gfx-l6 R_DrawConsoleText: &maxChars + `if (!iconWasFound) continue;` in the draw block: 480 B (16 short); stringRemaining + continue: inert. On the &maxChars base: continue before the icon block, for-loop with xOfs init, `x + xOfs`, `xScale * width`, `convertedString[0] != 0`, else-continue chains: all 480 (style keeps ebp); memcpy after xOfs 480/91; `int pixelHeight` block local in the icon block: 496 B but still string edi/font esi/style ebp, 99 lines, total -154. Reading: retail = string allocated before font (string esi, font ebp; style cannot take edi because edi is GetConsoleIcon's register param while style is live), ours ranks font above string so string takes edi and style gets ebp.
- 2026-12-02 gfx-l6 R_InitFrameBackendData 1.3 (retail lea commands right after the viewParmCount store, s_cmdList store last): s_cmdList at the 1.0 position, before viewParmCount, between the debug stores (2 positions): lea hoisted above all zero stores (2 lines each, -2 B); GfxCmdArray *cmdList local at the 1.0 spot stored at the end: inert; DebugGlobals *debug local: inert.
- 2026-12-02 gfx-l6 R_SetPicmip global tail (cap tests/stores imageGlobals.picmip, no reload in the changed block, setDvars reads imageGlobals.picmip) with manual branch as global-only store, picmip local + store, chained (current), or a manualPicmip block local: all 67 lines, 1.3 -251 (picmip/bump locals swap eax/ecx through every branch table). Same base with the cap comparing the picmip/bump/spec locals: inert 67.
- 2026-12-02 gfx-l6 Image_TrackFullscreenTexture: single-TU lab base 40 lines vs real 4 (LTCG image-in-eax convention lost), so lab sweeps (if/else, default-arm switch, ternaries) are not usable here; not built in the real tree (all those forms already in TRIED).
| R37 | RB_SetShadowCookieCmd (2 lines, fade store after the zero store): RB_SetCodeConstant as a __forceinline/inline function instead of the macro makes it exact in the lab, but the real build changes sizes elsewhere (1845820 -> 943592 / 968586); doubled parens on the args/size reads: inert | - | reverted |
| R37 | RB_TessSunBillboardDx7 clip loop written as four statements (c2's own unroll orders the m[2]/m[1] loads differently) | 45 -> 8, 1.3 1846334 -> 1846356 | KEPT |
| R37 | RB_TessSunBillboardDx7 clip sum term orders (18 perms/groupings in the loop), running chain, sun locals, down loop, row pointer, temps | none below base 42 in the loop form | reverted |
| R37 | R_WaterNormalMap `++previousRow` before `previousX = index++` (retail bumps the H pointer IV first) | lab 14 -> 12, 1.3 +8 | KEPT |
| R37 | R_WaterNormalMap `index = 0` before the previousX/previousRow setup | lab 12 -> 4, 1.3 1846356 -> 1846379 | KEPT |
| R37 | R_WaterNormalMap: pixels += 4 last, index++ split, dy before dx, sqrt sum chain/parens/orders, value0/value1 operand order or parens, previousRow before previousX, all 24 float decl orders | inert or worse; left: one fld/fmul swap on dy * scale | reverted |
| R37 | RB_DrawTextQuad y1 as a chain or `((width[1] + org[1]))` | fn 37 -> 18, total -2 (twice, also with the Dx7 unroll); z1 one expression 26, -16 | reverted |
| R37 | RB_TessSunBillboard 3-component loop hand-unrolled, 12 term orders/groupings | none below 62 | reverted |
| R37 | RB_GaussianFilterImage radius call after the image/size reads, or after the filter stores (real build) | size change | reverted |
| R37 | R_AddBevelPlanes inner loop: normal pointer walk, plane pointer local, down loop; coeff copy as 6 scalar orders or memcpy | inert or worse (4) | reverted |
| R37 | RB_TessSunBillboard clip as running chains (3-row 66, all rows 108), doubled parens (60, paren artifact, real 62) | worse | reverted |
| R37 | RB_DrawLines3D xyz rows as chains / plain chains (real build) | size change | reverted |
| R37 | R_TransformRigidVertex / Dx7 d sums as one expression | inert | reverted |
| R37 | R_WatersEquivalent: Vec2Multiply as a chain (lab 16 -> 12, + mag1 first lab 8): real build inert (16) / 20; Dot2Product body orders, chain, parens, call order: inert in lab; R_IsShadowReceiverOutside sum as chain or dist local (worse, 24-32), doubled parens (inert) | - | reverted |
| R37 | R_DownsamplePixelData accumulate orders 2,0,1 (while body / after loop), doubled parens on a product (real builds) | inert or worse | reverted |
| R37 | RB_TessCylinder center: VectorAdd+VectorScale (size change), lodParms subtraction folded in, stores 2,1,0 (real builds) | worse (44 -> 54) | reverted |
| R37 | RB_RenderDrawSurfList mergeable = true moved to an else branch, or equal-entity branch first (real builds) | total -686 (size/tie change) | reverted |
| R37 | R_FrustumClipPlanes j loop hand-unrolled (4 orders, 176-180), split into two loops (66/72), statements swapped (44); DotProduct4 body as chain/pairs/right fold/parens (36-46), DotProduct + a[3]*b[3] (inert) | worse | reverted |
| R37 | RB_TessCylinder / Dx7 center as 0.5f * (origin + endpos) or doubled parens on origin[1..2] (real build) | inert | reverted |
| R37 | RB_TessSunBillboardDx7 vertex copies as explicit stores: vertex 1 in 0,2,1 order lab 10 -> 8, other orders/vertices inert | not kept (contrived order for 2 lines) | reverted |
- 2026-12-02 gfx-l6 round 2 (base 1846334 after the gfx/13 merge), four-rule scan over my files (setcc in retail diff rows, `mov R,[R+x]` dying-pointer loads, retail mov+jmp into a shared call, float sums). Hits were few; results:
  - R_LoadSurfaces (71): retail loads indexLump->filelen into the dying indexLump reg (rule 2) because its indexBase reads load->header->lumps[9].fileofs again. `indexBase = load->fileBase + load->header->lumps[9].fileofs` (also reversed, &fileBase[...], int local, +=, int cast): the filelen/test block becomes retail but fileBase is loaded into ecx before the add (retail folds it as `add eax,[esi+4]`), 2 B longer, 1.3 -558. Reverted.
  - R_AddStaticModelToCell (60): `GfxCell *cell` + count + staticModels block locals with early return: 22 -> 21 lines, total unchanged (cellIndex/smodelInst registers still swapped, ours folds cell->aabbTree into an address mode where retail keeps cell in edi). Not kept. tree-only staticModels local or cell local alone: 22.
  - R_BlendSkinPosition (12): y-term statement first gives the out-of-line copy exact but 1.3 -12 (inlined copies want z first, TRIED 5509). Single-expression and parenthesized pair forms: inert 12.
  - R_XModelDebugAxes (6, end transform x row (p2,p1)+p0 in retail, ours (p1,p0)+p2): explicit end rows with parens: inner pair still commuted (p1 first) and the start transform reorders, 24 lines; x row only parenthesized: 34-36; start and end fully explicit (4 inner orders): size change (897k). Reverted.
  - Material_ParseRuleSetCondition (52): retail `test eax,eax; setne al; xor ecx,ecx; test al,al; setne cl; dec ecx; and ecx,2; mov eax,ecx` fits rule 1 (bool then two-constant ternary into a local), but every such form is already in TRIED 5487/6463 (26 lines); not rebuilt.
  - Skipped as already in TRIED (same mechanism): R_LoadPortals (sides reload), R_LoadLightGridColors (inlined vs out-of-line), XSurfaceFree*/XModelUnoptimize (vb store tie), Image_GenerateWaterColor, R_SkinStaticModelCachedCmd/R_SkinCachedVerticesForRenderer (dvar/baseVert register swap), R_LoadNodesAndLeafs, Image_GenerateCubemapFunction.
  - R_StaticModelBounds (33 B, rule 4): parenthesized `(t1 + t2) + t3` dots: 33 -> 22 lines (+4); text order inside the pair (pair swap, operand swap, both, commuted top) all identical, running `dot +=` sums worse (34-36). Reading axis through `const vec3_t *a = axis` set inside the vertex loop: 22 (+8; row 1 exact); same with the `v` alias dropped (vert[] read directly): 18 lines, 33 -> 21 B, 1.3 1846334 -> 1846346, 1.0 1840159 -> 1840171. Kept. `a` declared before `v`: 26; `a` set outside the loop: 26; declaring `a` at the top (any slot) but assigning it in the loop: identical 18. Left: rows 0 and 2 inner products still in the other order, plus a 4-insn surface-load register rotation.
  - R_XModelDebugBoxes/Axes (6/6 B, end transform rows of the inlined MatrixTransformVector, rule 4 + alias): `const vec3_t *entAxis = ent->axis;` right before the end MatrixTransformVector call, used only there: Boxes 6 -> 0 (exact), Axes 6 -> 4 B, 1.3 1846346 -> 1846354, 1.0 1840171 -> 1840179. Kept. Axes alias placement: before the second TransformVectorByAnimMat 4 (same); at loop top 30 lines (-24); used for start too -74; separate startAxis alias 6; separate endPoint array: size change. Fully explicit end rows with parens (no alias): 24 lines.
  - R_TransformRigidVertex (49): `const float (*axis)[4] = bone->axis` alias for every row: -28 (with or without operand swaps); all products operand-swapped (no alias): -4. Reverted.
  - Alias lever follow-ups, all reverted: XSurfaceGetVerts (200 B; mostly an eax/ecx swap from the entry) rigid-loop `pos` alias -2, normal local dropped -116, parenthesized helper rows -5, skinned-loop `vmat` local -257. R_PointLightRanksBefore `posB`/`org` pointer aliases for the B deltas: inert (22). R_BlendSkinPosition `axis` (+ `origin`) alias in the helper: inert (12). R_TransformRigidVertexDx7 all products operand-swapped -4, `axis` alias -12. R_StaticModelBounds on top of the keep: `*vert` for vert[0] inert, `a` set before the vertex loop inert (18).
  - Material_ParseRuleSetCondition (52) default arm, rule 1 into the existing `result` local: `bool matched = ... != 0; result = matched ? SUCCESS : ERROR; return result;` 26 (= base, still neg/sbb), new `status` local 26, `result = MatchToken(...) ? ... ; return result;` 26, `result = (matched - 1) & ERROR` size change.
  - R_XModelDebugAxes (4 B left) entAxis alias at bone-loop level or function level: 24 lines, -18. Reverted; the per-call alias stays.
| L5r2 | RB_UpdateViewportConstants lab sweep (42 forms: normalized array or inline, Vec2Scale, center = half + offset / copy then += / copy before the offsets / Vector2Add, offset array or scalars, half or offset first): best 59 = scalar offsets (size change, 76 vs 81 ins); every array form 60-61, frame stays 0x28 | - | reverted |
| L5r2 | RB_DrawLines3D transform rows in retail term order with explicit sum parens `((p1 + p2) + p3) + t[k]` (lever 11): term grouping now retail except the pair order in rows [0][2]/[1][2]; products with parens too 61, retail order without parens 67 (= base) | 67 -> 57, 1.3 1846399 -> 1846408 | KEPT |
| L5r2 | RB_DrawLines3D product operand order: all products written reversed: identical (c2 orders `a*b` itself); `const float *transform` inside the loop: size change; `p0/p1 = v[i]->xyz` aliases: inert; m+p aliases 61; verts[2*lineIndex].xyz direct 69; `const float *m = transform;` inside the loop (lever 12): other products flip, same 57 but +8 B | 1.3 1846408 -> 1846416, 1.0 1840224 -> 1840241 | KEPT (m alias) |
| R38 | RB_DrawTextQuad y1 chain recheck on bdf92a3cd with per-function ranks: the only function that changes is RB_DrawTextQuad itself, 37 -> 39 B (try13's 18 was diff lines, not bytes). Not a near-keep | - | reverted |
| R38 | RB_TessXModelSkinnedCached xsurf fetched before the stride ternary (retail coalesces the renderer read into stride's edi) | 75 -> 8 lines, 1.3 1846399 -> 1846474 | KEPT |
| R38 | RB_TessXModelSkinnedCached args.vertexCount stored before args.primCount | 8 lines -> exact, 1846478 | KEPT |
| R38 | RB_TessXModelSkinnedCached skinnedCacheVb local, baseVertex stored first | inert | reverted |
| R38 | RB_GetObjectiveColorDx7 `time - floorf(time)` | 31 B (6 lines) -> 2 lines, 1.3 1846478 -> 1846502 | KEPT |
| R38 | RB_GetObjectiveColorDx7 floor(float) overload: lab exact but the real build moves the floor(float) copy (size change, 1682247); whole fraction in doubled parens 4 lines (+9 real, paren artifact); floor in a float/double local, fraction after the min/max block, chain, double subtract, blend parens/chain; color stores with parens, single casts, int temp | worse or inert | reverted |
| R38 | RB_BuildSprite (viewParms load one slot early after FastSinCos): radians inline, scale parens/chain/split decl, up before left | inert or worse | reverted |
| R38 | RB_TessCylinder / Dx7 overflow test: RB_CheckOverflow helper in the DX9 body, manual test in the Dx7 body, (vertCount + 2) parens, vertCount first (real builds) | inert (total identical) | reverted |
| R38 | RB_SetSamplerFromArgument (lea esi/edi order before RB_GetCodeImage): RB_GetCodeImage params (code, image, samplerState) -38 total; non-static, image/samplerState decl swap: inert | - | reverted |
| R38 | R_InitFrameBackendData (lab): GfxBackEndData *data local from s_backEndData[smpFrame] (65), s_cmdList from s_backEndData[smpFrame].commands (inert, +2 ins), data local for frameCount..s_cmdList (15) | worse | reverted |
| R38 | R_CreateOccluderEdgePlane frontal stored before the SetDistAndSides call (20) or at the top (14), Normalize result named (inert) | worse | reverted |
| R38 | R_IsOccluderOutsideView loop as indexed for (< or !=, 58), do/while (inert), for with pointer bump (7) (lab) | worse/inert | reverted |
| R38 | .rdata pool: 10.0f and 0.0009765625f swapped (ours 10.0 at 1019bf58, retail 0.0009765625 first); costs 4 B in each of RB_TessCylinder, RB_TessCylinderDx7, R_ImageList_f. 10.0f pool users: R_ImageList_f (r_image) and the material version parse (r_material_load_obj); R_ResetShadowCookies stores 10.0f as an immediate (no pool). Not my files; lead for lanes 5/6 | - | not tried |
| R38 | R_NearestPointOnWinding (term [1] fld/fmul swap in the loops): point alias inside the loop, DotProduct arg order (loops, first/last), spelled-out dot in retail term order with 8 operand orders, with/without parens | inert (8) or much worse (146) | reverted |
| R38 | RB_TessSunBillboard (94): the whole residue is an 8-byte larger retail frame (0x64 vs 0x5c), with every slot shifted by 8 between offset[] and clip. Same open class as the R_CreateShadowCookie frame gap | - | not tried |
| R38 | 0.125f pool slot (costs 2-4 B in RB_AverageLightColors, RB_FitDirectionalLight, R_PopulateCandidates, R_SetupDpvsForDir, RB_TessRailCore, RB_QuerySunVisibility, RB_TraceSunVisibility, R_PickMaterial, R_ProjectPortal): retail 0.125 is at 1019be34 right after 2*pi and before 1/65536 (skinning), ours at 1019be50 after 0.25. The users are the same in both (R_ProjectPortal, R_CreateParticleCloudBuffer, RB_AverageLightColors, RB_FitDirectionalLight). The first two also use 0.25, which retail places late, so retail's first 0.125 user must be RB_AverageLightColors or RB_FitDirectionalLight compiled before the skinning code | - | lead |
| R38 | RB_AverageLightColors compile-slot stand-in callee R_PickWaterFrequencies / PointInCircleFromUniformDeviates / RB_GetObjectiveColorDx7 instead of XSurfaceTransfer (real builds): total identical, 0.125 slot unchanged; no stand-in -189 | inert | reverted |
- 2026-12-02 gfx-l6 round 3 (base after the gfx/13 merge bdf92a3cd: 1.3 1846399, 1.0 1840224), LEVERS_1202 over my files:
  - R_SkinXSurfaceBlendedDx7Sse (316, lever 7 statement order): `__m128 normalIn = _mm_load_ps(in->normal);` before the position transform (retail loads in->normal before bone row 0, as the BlendedSse twin does): 108 -> 79 lines, 1.3 1846399 -> 1846443, 1.0 1840224 -> 1840268. Kept. Normal transform before position: 114 (-49); offsetIn + normalIn locals first: 121 (+19). On top of the keep, blend loop: weight before transformed, offsetIn local, weight before bone: all inert (79). Left: blend loop loads blend->offset before the bone rows (retail after) and schedules the weight fild early; first-weight/blend constants sit 4 B apart in the pool.
  - R_StaticModelBounds (21 B, lever 12 per row): which rows read through the `a` alias vs the `axis` param and `vert[]` vs a `v` alias, one row at a time: row 0 via `axis` (rows 1-2 via `a`): 18 -> 14 lines, 1.3 1846443 -> 1846448, 1.0 1840268 -> 1840273. Kept (row 2 now exact; row 0 inner pair still swapped and row 1's first product operands flip). Others: row 0 a+v 26, axis+v 26; row 2 axis+vert 18, a+v 34, axis+v 38; on top of the keep: row 1 axis+vert 22, a+v 18, axis+v 34, row 0 axis+v 26; alias declared just before row 1: identical (14).
  - R_SkinSceneDObj (374): retail structure (obj + surfaceCount in the matOffset loop and debug call) 62 -> 76, -14 (spill slots then come out ours surfaceCount/obj/surfPtr/state from frame+0, retail state/surfPtr/surfaceCount/obj); on top of it lever 13: obj/surfaceCount pre-declared at the top in either order, and the full Mac 1.3 declaration order (skinCmd, skinRigidCmd, warnCount, surfaceCount, boneCount, i, lods, surfaces, obj, boneMatrix, surfaceIndex, surfBuf, surfPos, size) with and without the retail structure: all identical to their bases (76 / 62). Slot order here is not declaration-driven. boneMatrix declared before obj: inert. Reverted.
  - R_SkinXSurfaceSkinned (154, lever 2): test `surface->boneOffset == -1` and keep the boneOffset local only for the Rigid calls: -39 (both branches) / -38 (Dx7 branch only). Reverted.
  - SSE helpers R_SkinPositionSse/R_SkinVectorSse parameter order swapped (lever 4; position, vector, both): inert (by-reference __m128, not x87).
  - R_TransformRigidVertexDx7 (28 B, lever 12 per row): `const float (*axis)[4] = bone->axis` used only in normal rows 0 and 2 (row 1 and the position rows keep bone->axis): 28 -> 12 lines (12 B), 1.3 1846448 -> 1846464. NOT KEPT: session closed before the 1.0 check, reverted; first thing to re-apply and verify on 1.0 next round. Other splits: all normal rows 20 (+8), rows 1+2 36, 0+1 32, 0 only 24, 1 only 44, 2 only 24; on top of rows 0+2, position rows 3/4/5 and pairs: 16-40, none better. Next: text operand swaps of the three products still flipped (row 1 axis[2][1]*normal[2], row 2 axis[2][2]*normal[2], position row 2 axis[1][2]*position[1]), not built.
  - R_TransformRigidVertex (49) per-group alias (normal, binormal, tangent, xyzw rows): -40 / -24 / -8 / -4. Reverted.
  - R_XModelDebugAxes (4 B): `const float *endPoint = point` for the end call: identical (4); declared before the second TransformVectorByAnimMat: 6. Reverted.
- 2026-12-02 evening (base b9a2d9c4f, 1.3 1846568):
  - Per-file compile flags (flagsw.sh, real 1.3 builds): r_model, r_shadowcookie, r_marks, r_image_load_obj, universal/fft, rb_backend, r_font x /Oa /Ow /Oy- /Ob1 /Op /Oi-: best +0 (fft /Oa /Ow /Ob1 /Oi-, r_marks /Ob1 are no-ops), all others lose (r_shadowcookie /Oa /Ow -49, fft /Oy- -87, /Op -184k..-693k). r_bsp_load_obj (earlier run, base 1846399) x the same plus /Os /G7: /G7 no-op, all others lose. No per-file flag lead; the existing #pragma optimize("p") pairs stay function-local. The first sweep run was invalid: flagsw.sh did not rebuild the previous TU at baseline, so each TU carried the last TU's /Oi- object (fixed in the script).
  - Lead "com_math.h vs client header": FloatAsInt(const float *) and the out-of-line VectorScale4 are already PINNED for gfx (KNOWLEDGE 2026-11-25, TRIED r_dpvs head), so the client reference/macro forms do not apply; I_clamp's only user R_OutdoorWorldToTexel is already exact with the if-form. Nothing to build.
  - R_NearestPointOnWinding (8 lines, the y product of the remainder-loop body: retail `fld [plane+4]; fmul [pt]`), single-TU lab: DotProduct(points[index], plane), plane[3] + DotProduct, `const float *point` alias (both orders), first/last also swapped, `const DpvsPlane *plane` with plane->coeffs (KisakCOD signature), all 24 local declaration orders x first/last statement order, `distance > nearest`, `last > first`, initialised first/last declarations: all identical (8) or worse. Expanded products (any order or parens) 52-146, (double) on either operand 157-164, double distance 50-74. Not in the Mac demo STABS. Open: no source lever found for the remainder-loop operand role; R_FurthestPointOnWinding has the same diff.
- 2026-12-02 gfx-c lane (base a9a0d1f1c, 1.3 1846584, 1.0 1840409):
  - KEPT R_DrawConsoleText: `xOfs = 0.0f` before the curColor memcpy: 1.3 1846585, 1.0 1840410 (+1 each, fn lines 102 unchanged). Other orders of memcpy/xOfs/stringRemaining on HEAD: 1846582, 1846576 (x2), 1846575. Icon block order H,W,Y: 1846578; H,Y,W: 1846530. Reverted.
  - Image_GenerateCubemapFunction column step VectorAdd(right, direction, direction) (retail loads right first): identical; c2 orders the commutative fadd itself.
  - Image_GenerateCubemapFunction fully volatile `volatile float rowOffset = row + 0.5f`: same size, 1846459 (-125); volatile reads give `fld ro; fmul up`, retail is `fld up; fmul [ro]`. Reverted.
  - Image_GenerateCubemapFunction row block with block scalars `x = rowBase[0], y = rowBase[1]`, direction[2] copy, plain rowOffset, direction[0/1] = x/y + up*ro: size change (840360). c2 copy-propagates x/y and enregisters rowOffset (`fld up; fmul st(1)`). Reverted.
  - Image_GenerateCubemapFunction face-size arg `4 * r * r`, `r * 4 * r`, faceBytes local, `* sizeof(int)`: all identical (1846585).
- 2026-12-02 lane B r_marks (base a9a0d1f1c, 1.3 1846584, 1.0 1840409; rsw.py real 1.3 builds):
  - R_CellSurfaces (50 lines; retail cell in edi/world in edx, ours swapped): Mac decl order (index, cullGroupIndex, group, surfNodes, surf, tris), cullGroupIndex/index first, `rg.markCount == cell->...` operand order, `surfNodes = world->surfaces + start`, `surfNodes = world->surfaces; surfNodes += start` (lever 9), group block-scoped, surf/tris block-scoped: all identical (1846584, 50). Reverted.
  - R_MarkFragments dists[4] `(n1*p1 + n2*p2) + n0*p0 - radius` (retail 1,2,0): 1846334 (321); unparenthesized 1,2,0 spelling: 1846299 (341). z,y,x dists[4] paired with loop dot DotProduct(points, normals) / parenthesized 1,2,0 (both operand roles) / z,y,x write-out: size change (867k). Reverted.
  - R_MarkFragments scaledDot `(z + y) + x` parens (retail emits z,y,x, ours 1,2,0): 1846334 (341); length sum `(z + y) + x` parens (retail z,y,x, ours 0,1,2): 1846334 (341); both: 1846344 (335). Reverted.
  - R_MarkFragments tris/triVerts register tie (retail tris esi, triVerts ebp; ours swapped, carries into the texcoord loop vert register): triVerts statement first via surfaces[surfIndex]->tris: 1846164 (356); triVerts via surfaces[surfIndex]->tris after tris: 1846164 (356); `vertices + firstVertex`: identical. Reverted.
- 2026-12-02 (gfx-a, base a9a0d1f1c, 1.3 1846584 / 1.0 1840409) R_CreateShadowCookie frame pad (retail sub esp,8):
  - Seeds in R_SetShadowViewParms: `double coordinate` gives the pad (fn 88 -> 78) but changes SVP (retail spills coordinate as a float dword; SVP 6 -> 490 B, total -507). `double scale`, `double invLength` (SVP) and `double dist` (R_IsShadowReceiverOutside): size breaks (569751 / 937938 / 939188).
  - On the coordinate seed: + `cookie->shadowViewParms = R_AllocViewParms()` 40; + fade stored after R_SetShadowViewParms 38; fade-after without the alloc 72.
  - Dead `double unused = 0.0;` at the top of R_AddShadowReceivers also seeds the pad but costs -233 elsewhere; at the top of R_SetShadowViewParms it seeds with SVP unchanged.
  - KEPT: SVP dead-double stand-in + R_AllocViewParms + fade after R_SetShadowViewParms + firstCasterDrawSurf after the box copies (38 -> 12) + sceneEnt declared before ent (12 -> 2): 1.3 1846584 -> 1847066, 1.0 1840409 -> 1840890. Left: fade param load vs shadowViewParms reload order (2 lines).
  - R_IsShadowReceiverOutside pointer-bias forms not rebuilt (exhausted 11-23..12-02).
- 2026-12-02 (gfx-a lane, base 173368829, 1.3 1847290 / 1.0 1843027) frame-size class:
  - KEPT RB_TessSunBillboard: `float size[2] = {h, w}` scaled in place through `float *scaled = size` (after offset[1]), offset[0]/[2] read back from size: frame 0x64 = retail, fn 58 -> 34 lines, 1.3 1847301, 1.0 1843038 (+11 each). Left: clip[3] finishes after the projection copy; offset[1] lands at F+0xc (retail F+4).
  - Same lever, other orders: size {w, h} scaled before offset[1] 1847162 (46, frame 0x64); size via Vec2Scale (TU_STATIC, emits an out-of-line copy into rb_sky) frame 0x64 but 1023819/1023821 (size shift); Vec2Scale(size, 1.0f, size) after the reads: frame 0x5c.
  - Double forms (all real 1.3 builds): `(double)clip[3] * h` and `* w` (CSE'd) frame 0x64 but a referenced qword temp, 1847131; `double s = clip[3]` 1846955, one use 1847104 (frame 0x64, s stored/reloaded); single-use (double) casts on z/h/w: frame 0x5c (1847138/identical/identical); `-0.001` double literal 1847138; double w or h copies 1846874; double w,h 1020566; double bias 1847138; double o1 1847108; `(float)s` uses 1036436; dead `double unusedScale = 1.0` multiply 1847272. Unused/propagated float size[2] copy into w/h: 1847272 (frame 0x5c).
  - MatrixIdentity44(identity.m) + RB_SetProjectionMatrix(&identity) (Mac calls): byte-identical total (1847290). Reverted.
  - RB_StretchPicRotateCmd / RB_UpdateViewportConstants / R_PointLightRanksBefore: not built this round (time box). Mac SP RB_UpdateViewportConstants is a different design (helper with &xOffset/&yOffset), no shape oracle. Mac radians in RB_StretchPicRotateCmd is const float, not a double seed.
- 2026-12-02 (gfx-c lane 3, lab-faithful, base 1.3 1847290 / 1.0 1843027) R_LoadNodesAndLeafs (lab 64): leaf loop `out[index]` with ++inLeaf (inverse of TRIED 6490) 64, both indexed 70, stores reversed 64; child `nodeCount + (-1 - child)` 64, inverted ternary 72, `nodeCount - child - 1` 64, `nodes + (...)` 64; CoD4 childIndex loop with `(&out->front)[childIndex]` 64, same with per-arm if/else store 73; header: inLeaf after the nodeCount store 68, totalCount local (store before or after the size) 64, `(leafCount + nodeCount) * sizeof` arg 64. Mac C-style fn-scope decls (nodeIndex, leafIndex, nodeOrLeafIndex, inNode, inLeaf, out, nodeCount, leafCount) in 16 orders: all 64. Child forms: if/else into a local (block or fn scope, with or without a child temp) 64 (if-converted), if/else inverted 72, in-place reassign (`if (c < 0) c = ...`, `if (c >= 0) ; else`, `c = c >= 0 ? c : ...`, fn-scope nodeOrLeafIndex) all 84. Nothing kept.
- 2026-12-02 (gfx-c lane 3, lab-faithful) R_BuildLightmapMergability (lab 87): fn-scope `index` and `other` shared by all loops (Kisak/Mac C style) 44 lines, frame 0xf40, but 199 vs 205 instructions (= the 608 B size change of TRIED 6487); `index` alone shared 87. On top of it all 44 (inert): fn-scope first/best/placedInGroup, `placedInGroup = 1` in the single branch (Kisak mergedCount), tileCount folded, merge `a = a + b` either order, used decl first, index/other decl at top or swapped, best loop on index, merge loop on other; full C-style block with maxCount in 25 decl orders (lmapCount or maxCount at every position) 44; without maxCount 313. Row-pointer local `int *row = coupling[first]` (before or inside the placedInGroup loop, 9 use splits, coupling[first][best] kept 2D): 77..281. Retail's 6 extra instructions: &coupling[first][0] hoisted to ebp, first*0x7c in ebx, lmapCount spilled to its home and reloaded in the best loop latch, `mov ebx,esi` at exit, jmp over the loop-head pad. Nothing kept.
- 2026-12-02 (gfx-c lane 3) R_LoadSurfaces / R_LoadPortals / R_LoadLightmaps: residues re-read (fnd side) and match rows already in TRIED (IV bump order, folded +5 merge lea, c0 forwarded copy, 0x200 web); no new form built.
- 2026-12-02 s2 Material_LoadPassSamplerDx7 on top of the `||` form: tail `!= 0` / `!!` return: fn 8 but 1847084 (LoadPassSamplersDx7 loses its match, as TRIED 5415); `? 1 : 0` 13; `if (match) return 1; return 0;` identical. `&&` chain of all four: 11; `&&` of three with nested tail and `||` of two: identical to the kept form.
- 2026-12-02 s2 R_DrawShadowCookies `first` as bool / Bool / `== 0` bool on the current head: size change (939272). Same as 11-30.
- 2026-12-02 s2 RB_RenderDrawSurfList 1.3 leftover (ebx/ebp swap entityIndex vs lightmap, RB_DrawSurfTechnique arg load order, cmp operand order): local declaration order sweeps inert. R_TransformRigidVertexDx7: text swaps and plain sums dead (only the axis alias for rows 0/2 kept).
- 2026-12-02 s2 rsw.py leaves the LAST variant's DLL in the tree; rebuild with try13 before reading fnd or section diffs (a stale variant DLL showed 0x10-shifted pointer tables in .rdata).
2026-12-02 gfx-b lane B2 (base 988826115, 1.3 1847309, 1.0 1843047). R_TransformRigidVertex param order + weights-first Blended: bone-last orders give the callee retail's bone-in-eax but Rigid then keeps bone in eax across the call and loses its loop entry (Rigid 144 -> 128, drift 903937). Lab sweep of 30 bone-last orders (position before tangent): all worse for Rigid (51+ lines) without a reload. With `volatile bone` in Rigid (same stand-in as RigidDx7): (position, normal, binormal, tangent, out, bone) = Rigid exact in the lab; next best pos/nor/tan/bin 4, pos/tan/nor/bin 6. KEPT (below).
2026-12-02 gfx-b B2 R_TransformRigidVertex per-row `axis` alias (lab greedy over 12 rows, then all pair additions): best rows 0, 6, 8 (normal x, tangent x, tangent z) 60 -> 36 lines; singles: rows 2/3/6/9 alone worse, all-alias 60, pairs on top of 0x141 none better. KEPT: 1.3 1847486 -> 1847510, 1.0 1843224 -> 1843248.
2026-12-02 gfx-b B2 R_SkinXSurfaceBlended twin text `GfxVertex *dst = out;` first + `memcpy(&dst[vertIndex], ...)` (as exact BlendedDx7): inlined blend x term now retail (`fld in[0]; fmul axis00`), 1.3 1847510 -> 1847514, 1.0 1843248 -> 1843252. KEPT. Helper `axis` alias per row (7 masks, with and without dst): inert for Blended. Left in Blended and BlendedDx7: retail stores out to its slot before the loop guard (ours after), plus the 0.125 pool slot.
2026-12-02 gfx-b B2 out-spill-before-guard residue in Blended and BlendedDx7 (lab): `dst` declared after in/vertCount 2, vertIndex at fn scope 2, `dst + vertIndex` 2, while(remaining) countdown 4, `volatile dst` 36; `memcpy(dst, &vertex, ...); ++dst;` inside the index for-loop: 0 for both. KEPT on both: 1.3 1847514 -> 1847535, 1.0 1843252 -> 1843273. Both twins now differ only by the 0.125 pool slot.
- 2026-12-02 (gfx-a lane round 2, base d621a9331, 1.3 1847388 / 1.0 1843058):
  - RB_UpdateViewportConstants (61 lines) SLOTS dump: ours already keeps every float pair as an 8-byte aggregate (inv w10, center w6, rt w3, half w3, normalized w2, viewport 16 w12; viewportOffset never in memory); half shares normalized's entry and center shares viewport's (frame 0x28). Retail 0x34 = inv 8 + rt1 as a 4-byte scalar + center 8 (half0 written there first) + normalized/offset shared 8 + half 8 + viewport 16. So the gap is entry sharing and offset becoming an aggregate, not scalarisation.
  - Lab (labsw, all with frame 0x28): named pointer aliases for every subset of normalized/half/offset/center 60-61; init then `*=`/`+=` through an alias, 16 subsets 61-72; 2-iteration loops over each array (viewport read as `(&viewport.x)[k]`), 16 subsets 60-61; rt as two scalars 69; center seeded from half before the offsets (both or [0] only) inert; normalized[1] after half[0] 67. Nothing below 60, no frame change.
  - RB_StretchPicRotateCmd caller-pad check (real 1.3 builds): dead `double unused` in RB_SetVertex2D 1826368, RB_TessOverflow identical, RB_Set2D 1847259, RB_SetTessTechnique identical; StretchPic frame stays 0x20 in all, so it is not on an aligned walk and its +4 is not the callee-seed pad.
  - RB_StretchPicRotateCmd slot ties (real 1.3 builds): `float halfHeight, halfWidth;` declared first then assigned identical (1847388); `heightCos = halfHeight * cosine` identical; heightCos before heightSin 1847364 (88 lines). Frame stays 0x20 in all.
  - R_PointLightRanksBefore (lab only; lab base 49 vs retail 61 ins, 70 lines, so the lab copy is not faithful at this head): distA/distB pre-declared in either order, only one pre-declared, dx/dy/dz pre-declared too: identical (70); distA computed before distB 72.
- 2026-12-02 s2 R_MarkFragments on the closest shape (edge01 + no fragment local + DotProduct/VectorLengthSquared scaledDot; base 1847398, 311 lines): shape alone 1847121 / 191; + dists[4] as `((n[1]*p[1] + n[2]*p[2]) + n[0]*p[0]) - radius` (either operand order) 1847174 / 161; first-loop dists in the same parenthesized 1,2,0 order: size change (867116). Left at 161: retail reloads points and keeps `&points[0][1]` (add ecx,4) for the dists[4]/[5] y term, the unrolled clip-point copy schedule, loop pads. Reverted, parked.
- 2026-12-02 s2 RB_ApplyGlowFilter filter field store orders (23 permutations, passCount last): none above base. RB_TessCylinderDx7 with the exact twin's inline overflow test (2 operand orders) or RB_CheckOverflow(2 + vertCount, ...): identical (50).
- 2026-12-02 (gfx-c lane C2, real builds, base 1.3 1847388 / 1.0 1843058) R_SkinCachedVertices copy-order sweep, one block at a time (normal n, binormal b, tangent t; the dot's x87 term order follows which copy slot each component lands in). From n,b,t = yzx,yzx,yzx: n xyz 1847384, xzy 1847387 (fn 74 -> 60, slots = retail but row 0 keeps source order), yxz 1847387, zxy 1847388, zyx 1847386. On n=xzy: b xyz 83, xzy 80, yxz 91, zxy 90, zyx 87; t xyz 82, xzy 80, yxz 93, zxy 92, zyx 87 (all 18473xx). On b=t=yxz: n xyz 94, xzy 97, yxz 99, yzx 400, zxy 388, zyx 386. On n=yzx b=t=yxz: b xyz 93, xzy 92, yzx 92, zxy 95, zyx 95; t xyz 99, xzy 98, yzx 96, zxy 97, zyx 99. KEPT n=yzx, b=yxz, t=yxz: 1.3 1847388 -> 1847400, 1.0 1843058 -> 1843071, fn 74 -> 56 difflines.
- 2026-12-02 (gfx-c lane C2, base 1847400 / 1843071) upload macro lock call reading dx.smodelCacheVb directly (no vb local for the lock, or none at all): Dx7 32 -> 28 but R_SkinCachedVertices 56 -> 68, 1847364; re-tuning b/t copy orders under it: best 1847363. Reverted.
- 2026-12-02 (gfx-c lane C2) R_SkinCachedVerticesForRenderer param order (stack params axis, normalAxis, baseVert, material, skinBuffers keep their pinned relative order; register params smodelIndex/vertCount/src moved): smodelIndex first 1847384; after baseVert 1847441 (fn 0); vertCount,src before baseVert 1847394; after material 1847441 (fn 0); smodelIndex second 1847383; src before vertCount 1847392. KEPT (axis, normalAxis, baseVert, vertCount, src, smodelIndex, material, skinBuffers): ForRenderer 22 -> 0, R_SkinStaticModelCachedCmd 24 -> 0, Dx7 32 -> 16; 1.3 1847400 -> 1847456, 1.0 1843071 -> 1843126.
- 2026-12-02 (gfx-c lane C2, base 1847456 after the ForRenderer param order) R_SkinCachedVerticesDx7 normal copy orders re-tested on the new caller shape: xyz 1847444, xzy 442, yxz 446, zxy 440, zyx 448; yzx stays. Left in Dx7 (16 lines): ecx/edx swap on the normal[1]/[2] copy loads and the lock call loading the VB before the size/offset args (direct-read macro is net negative, see above).
- 2026-12-02 s2 RB_DrawLines3D tail restore through `bits` (`*bits = stateBits[1] & ~0xe; *bits |= 4`, `*bits &=`, state temp, both via stateBits[1]): size change (977422) on 1.3. Per-row symbol paths: only row 0 via verts[2 * lineIndex].xyz pays (+6 both, kept); matrix rows via `transform` all worse; row combos worse.
- 2026-12-02 s2 R_AddStaticModelToCell all 5 other param orders (lab, SYM prefix): identical 22 lines. Registers do not follow its param order.
- 2026-12-02 l6 Material_LoadPassSamplerDx7 (1.3 builds): `||` of all four then return 1: -4; `!(A && B && C && D)`: -4; else-if chain: identical; flag of all four (`ok = A && B && C && D`): -3; `ok = A && B; if (!ok || !C)`: identical. A flag of the first three (`Bool/int/bool ok = A && B && C; if (!ok) return 0;`, also `failed = !A || !B || !C` and `return ok`) makes the fn exact, but LTCG then expands the ';' Com_MatchToken inline in LoadPassSamplersDx7 (0x310 -> 0x350, drift, 883018). Same with D or B through Material_MatchToken. Caller with its own copy of the chain (with or without the flag): caller size change (882991). Base form with D through Material_MatchToken: identical.
- 2026-12-02 l6 Material_ParseShaderArguments: `name` inlined into the Material_DefaultShaderArgument call, one fn-scope index for all three loops (Mac constantIndex), both: identical (22).
- 2026-12-02 l6 Material_SetPassShaderArguments: Mac decl order (constants, table, result, success at fn scope), fn-scope success only: identical (14); one Release exit via if/else: -12.
- 2026-12-02 l6 Material_PreloadShaderText lab: cached pointer local 48, split/reversed count decls, `&cached[shaderCount]`, list pointers declared first: all 24 (base).
- 2026-12-02 l6 Material_SetPassShaderArguments alloc size in a local (the PreloadShaderText lever): -9 (fn 18). Reverted.
2026-12-02 gfx-b B2 round 2 (base 9b102cff5, 1.3 1847624, 1.0 1843294), all dead, nothing kept:
  - R_SkinXSurfaceBlendedSse lab, 20 combos of loop (while / for ++out / for with stepped dst / out[vertIndex] / vertex pointer) x weights-first x countdown weight loop: best 219 lab lines (base 238) but every better form changes instruction count (size). Residue is xmm spill allocation (retail frame 0x88), not loop shape.
  - R_TransformRigidVertex (36 lines, 9 swapped fld/fmul pairs; all three normal[2] products load the vector first, retail the axis): lab greedy over 24 toggles (per-row bone `axis` alias flip + per-row vector-param alias nrm/bnm/tng/pos): no toggle below 36. Per-row statement form (one unparenthesized expression / left-nested parens instead of the d chain), greedy over 24 toggles: none below 36.
  - R_SkinXSurfaceSkinned lab: out ternary first / after surface, out+surface+boneOffset declared then assigned (if/else and ternary), boneOffset via modelSurface->surf.xsurf, out if/else first: all byte-identical (111). Skinned's colouring follows its callees' bodies only; all six call contracts already match retail.
  - R_SkinXSurfaceBlendedDx7Sse lab, 16 combos: twin index for-loop with stepped dst, `*(const __m128 *)blend->offset` arg, block-local blend bone: all inert (77); top-tested inner `while (weights)`: 147.
  - XSurfaceGetVerts (real build): Mac shape with two block-scoped `mat` locals in the skinned branch (L188 rotate, L192 transform): fn 232 unchanged, total -10. Reverted.
- 2026-12-02 gfx-a lane la (base 727109d0f, 1.3 1847692) FFT param order: log2_count is the only register param (data, stride, bitSwap, trigTable are stack [ebp+8..0x14] in both builds); log2_count at positions 0, 2, 3, 4 (callers updated): all byte-identical (1847692, FFT 262). Register-param position does nothing for an out-of-line fn; Mac signature stands.
- 2026-12-02 gfx-a lane la FFT volatile stride stand-ins in the radix-4 block (retail reloads stride from [ebp+0xc] and builds one stride*8 reg): block-local `s = *(volatile unsigned long *)&stride` for pb/pc/pd/step: size change (1163751); same without volatile pa: 956694; volatile only in pb: 1847608 (272); pc/pd/step only: 1847665 (281); pb = pa + s: 1847610 (281). Dead.
- 2026-12-02 gfx-a lane la R_DownsamplePixelData register params newSize (ecx) / src (eax) moved through 10 positions (stack order oldSize, stride, bytesPerPixel, dst kept, callers updated): all byte-identical (1847692, 76). Mac signature confirms the original order anyway.
- 2026-12-02 gfx-a lane la Image_LoadWavelet declaration order (lever 13; Mac declares totalSize first and sizeForLevel/face/faceCount at fn scope): totalSize first; Mac order totalSize, decode, size, face, faceCount; same without size; face + faceCount at fn scope; size at fn scope; faceCount + totalSize at fn scope: all byte-identical score (1847692, 125). Slot order (retail faceCount 0x10, size 0x14, totalSize 0x18; ours totalSize 0x10, faceCount 0x14, size 0x18) does not follow declarations here. Volatile stand-in has no target (no retail reload that ours caches).
- 2026-12-02 gfx-a lane la R_DownsamplePixelData Mac declaration order (residual, column, color[3], colorScale, nextSample) on the current color[3] + residual-loop base: inits colorScale, nextSample, residual 1847692 (76, identical); nextSample, colorScale, residual identical; residual initialised first 1847686 (78); inits at the declarations 1847686 (78). Reverted.
- 2026-12-02 gfx-l5 (base 4255f480f, 1.3 1847377 / 1.0 1843047), all real 1.3 builds, all reverted:
  - R_DrawShadowCookies, `bool first` + forms not tried before: cookie pointer walked with i (`++i, ++cookie`), clearColor pre-loop or in-loop; indexed `shadows->cookies[i].f` with no cookie local, pre/in-loop; `int i` at fn scope before first; positive-if body instead of continue; `int i = 0;` then clearColor then `for (; ...)` (bool and int first); count read into a local before clearColor: all bool forms 832 B (939338/939340), int first 1847376. Pre-loop bool form read: the zero register (ebx, pushed at entry) serves exactly the section compare, the count compare and clearColor[3]; ours stores clearColor before the count load, retail after the count test.
  - R_CreateShadowCookie (2 lines, fade load vs shadowViewParms reload after R_SetShadowViewParms): memcpy for the matrix copy, `(cookie->shadowViewParms)->` parens, a `const D3DMATRIX *proj` taken before the fade store: inert; matrix copy before the fade store: 1847314. Scheduler pick (the rep movs chain goes first in ours); parked.
  - RB_DrawTextQuad (retail loads width[1] before org[1] in both y sums): alias pointers `wa = width` / `oa = org` declared before y1, used per row in y1/y2 (all splits) and y2 written `width[1]` first: all inert (no loop, the alias is copy-propagated). Doubled parens `((width[1] + org[1]))` on y1 / y2 / both / y2 as one expression: 1847375 / 1847377 / 1847373 / 1847375; on this base the parens do not even move the y1 load. Parked as an operand-order tie.
  - Image_GenerateCubemapFunction half-step folded into origin in place (`VectorMA(origin, 0.5f, right, origin)`, rows copied from origin, no rowBase): 784 B (-16), frame 12 B smaller. Retail keeps rowBase as its own slot (frame 0x54..0x5c); the retail slot map is origin 0x14, right 0x20, up 0x2c, row 0x38, rowOffset 0x3c, direction 0x40, face walker/count 0x4c/0x50, rowBase 0x54, pixel temp 0x60.
  - R_DrawConsoleText split draw block (`if (cs[0]) draw; if (cs[0] && iconWasFound) xOfs += ...`) on the current head: with stringRemaining 1847183; with &maxChars (no stringRemaining) 9 lines but 1847243 (fn 256 -> 388 B): the body is retail except one extra `mov al,[esp+0x60]; test al,al; je` (the second cs[0] test is a reload, since the draw call may write the array), which shifts everything after it by 8. `iconWasFound && cs[0]` order or the bump moved into the icon block: size change / 1847231.
  - R_DrawConsoleText second test through a copy taken before the draw call (&maxChars base): `int hasText = convertedString[0]` = retail registers and a single test, 10 lines, 1847255; only `movsx eax,BYTE PTR [esp+0x48]; test eax,eax` is 1 B longer than retail's `mov al,[esp+0x48]; test al,al`, so the rest shifts by 1. `& 0xff`, `(Bool)` cast: same 1847255. `Bool/bool hasText = cs[0] != 0` or a Bool ternary: second test threaded away but `setne al; test al,al` left (1847229). Byte-typed copies (char, Bool, byte, const char, char with `!= 0` tests): 480 B (copy-propagated back to the nested form, style keeps ebp). Flag set in the draw block (`drawn = 1`, Bool/int/bool, before or after the call): 480 B. int copy with the first test direct or `iconWasFound && hasText`: 1847231 / size change.
  - R_DrawConsoleText int-copy follow-ups (&maxChars base): `(char)hasText` or `(Bool)hasText` in both tests: 8 lines, 1847255; now `test al,al` like retail and the only body diff left is `movsx eax,BYTE PTR [esp+0x48]` (5 B) vs retail `mov al,...` (4 B) plus the prologue order. `hasText & 0xff` tests 1847240; (char) on one test only 1847227. hasText declared at fn scope: same 1847255; int copy with stringRemaining: size change. Byte-width copies through a conversion (`char = cs[0] & 0xff`, `(char)(cs[0] | 0)`, `(Bool)(cs[0] & 0xff)`, `(unsigned char)(int)cs[0]`, `(char)(int)cs[0]`): all 480 B (folded early). First test direct + int copy for the second: copy kept live in edi and tested again (1847231). Icon block split on a second `if (iconWasFound)`: identical to head (stringRemaining) / 480 B (&maxChars).
- 2026-12-02 (gfx-c lane, base 727109d0f 1.3 1847692 / 1.0 1843579) R_AddStaticModelToCell lab (22 lines): cell local first then tree from it 21, cell local with no tree (cell->aabbTree x3) 20 (world moves to edi), no smodelIndex local 42, smodelIndex first 21, early return / count local / cells+i / decl order 22; cell local + tree read again via world->cells[cellIndex] 23-28, all four via world->cells 27. KEPT: `cell = &world->cells[cellIndex]; smodelIndex = ...; tree = cell->aabbTree;` test on tree, call passes `cell->aabbTree`: lab 0 for all 6 param orders, real 1.3 1847755 (+63, fn exact, caller R_FilterStaticModelIntoCells_r 20 -> 14), 1.0 1843642 (+63).
- 2026-12-02 (gfx-c lane, on e0a934052) R_FilterStaticModelIntoCells_r (14 lines after the callee fix) lab copy-order sweep, localMins 6 orders x localMaxs (VectorCopy + 6 orders) x plane local / none: x,y,z localMins (or VectorCopy) with VectorCopy localMaxs 6 lines, all others 10-36. Real 1.3 with VectorCopy(mins, localMins): fn 14 -> 6 but 1847755 -> 1847753 (load order x,y,z vs retail z,x,y shifts byte alignment). Left: retail hoists the node->u.node.plane load right after the first store of each copy. On VectorCopy: memcpy for one or both copies 31-60, plane local before the first type store 47, no plane local 27, localMaxs block first 54, test via plane->dist 35, volatile node read in the first type store inert (6). Reverted to z,x,y.
- 2026-12-02 (gfx-c lane) R_FrustumClipPlanes (6 lines, j=0 dot terms ours 1,2,3,0 vs retail 1,3,0,2; j=1..3 both 3,1,2,0) lab, 32 forms: axisPlanes operand order, `row = &matrix[j * 4]` alias for the axisPlanes row / the dot / both, `side = sides[i]` alias in the dot, DotProduct4 args swapped: best is the current source (6); side alias or swapped args 10, row alias 22+.
- 2026-12-02 (gfx-c lane, real builds) RB_TessCylinderDx7 tail copies indexed by the loop variable (`vertices[first]`, `vertices[first + 1]`, as the exact twin RB_TessCylinder does with `vert`) instead of vertCount: fn 50 -> 46, 1.3 1847755 -> 1847762, 1.0 1843642 -> 1843649. KEPT. Plus nextY-before-nextX on top: identical (inert, as R30).
- 2026-12-02 (gfx-c lane, real builds on 150d7a8f2, base 1.3 1847762) RB_TessCylinderDx7 (46; same 46-line slot residue as RB_TessCylinder in 1.3 and 1.0: retail shares the I_fround fistp temp with rgba at +0x18, ours gives it its own slot): `float step = 1.0f / segments` local size change (1057552); rgba declared first, no `color` local (rgba.packed at each store), sine/cosine declared first: all identical (46). The fistp temp and `x` copy come from the shared I_fround inline (com_math.h), not touched.
- 2026-12-02 (gfx-c lane) R_CellSurfaces Mac shape (locals triSurfIndex, cullGroupIndex, group, surf, tris; surf walks with ++surf, no surfNodes): identical bytes (50 lines, 1847762). R_AddSurfaceToList and R_BoxSurfaces_r are exact, so the callee contract is not the cause; cell (retail edi) and world (retail edx) are two global webs whose colours are swapped in ours.
- 2026-12-02 (gfx-c lane, real builds on 150d7a8f2, base 1.3 1847762) R_CellSurfaces (50): if-wrapped body instead of the early return, `markCount` local, block-scoped `world = rgp.world` in the loop, `groupIndex` local, `rgp.world->surfaces + start`: all identical. KEPT: the `*surfCount >= surfListSize` break folded into the inner for condition (`surfNodeIndex < group->surfaceCount && *surfCount < surfListSize`, same behaviour): cell now lives in edi from entry and edi is pushed first like retail; fn lines 50 -> 52 (scratch picks rotate, world in ebx vs retail edx) but 1.3 1847762 -> 1847809 (+47), 1.0 1843649 -> 1843696 (+47).
- 2026-12-02 (gfx-c lane) R_SkinCachedVerticesDx7 (16): normal copy declaration order with assignments kept y,z,x (`float zn, yn, xn;` etc., 5 orders): identical (registers follow assignment order, not declaration). Per-row symbol path (src[vertexIndex].normal vs in->normal, 7 masks): 38-44 lines, 1847722-1847726 (worse).
- 2026-12-02 (gfx-c lane) R_CreateOccluderEdgePlane (8): `const float *point = v0` passed to R_DpvsPlaneSetDistAndSides identical; `DpvsPlane *edgePlane = plane` (or both) 10, 1847709; `float *coeffs = plane->coeffs` for Vec3Cross and Vec3Normalize 12, for the cross only 12, for the normalize only identical.
- 2026-12-02 (gfx-c lane, on 81f525a17) R_CellSurfaces on the kept loop-condition form (52): condition operands swapped size change (871284); `surfListSize > *surfCount` 1847807; if-wrapped body, markCount local, block `world`, groupIndex local, Mac walking surf, Mac / reversed declaration order, block-scoped surfNodes: identical (1847809); explicit `if (cell->cullGroupCount > 0)` guard 1847496; guarded do/while back to 50 lines / 1847762; cullGroupIndex = 0 before the markCount store identical. Left: head scratch rotation (retail loads cullGroupCount into ecx before the markCount store) and world in ebx vs edx.
- 2026-12-02 (gfx-c lane) R_FilterStaticModelIntoCells_r lab (14): localMins/localMaxs declared inside the `type < 3` block (Mac nesting) with VectorCopy(mins, localMins): 0 lines with any plane form (local, block local, none); same arrays at `side == 3` block scope 6; z,x,y copy with block arrays 12-14. KEPT (Mac shape, no plane local): fn exact, 1.3 1847809 -> 1847835, 1.0 1843696 -> 1843722.
- 2026-12-02 (gfx-c lane, on b5e330dfe, base 1.3 1847835) R_CreateOccluderEdgePlane frontal store position on the SetDistAndSides form: before the SetDist call 20 / 1847785, before Vec3Normalize 10 / 1847801, at the top 14 / 1847563. R_FrustumClipPlanes Mac scope (fn-scope i/j, named `scale` local or fn-scope, fn-scope axisSign/axis; 17 lab forms): all 6 (inert).
- 2026-12-02 (gfx-c lane) upload macro (R_SkinCachedVertices/Dx7): named `offset` before the vb load identical; named `lockSize` (with or without offset): Dx7 unchanged (16), R_SkinCachedVertices 56 -> 54, 1.3 1847835 -> 1847836, 1.0 unchanged 1843722. KEPT (lockSize only). Dx7's lock still loads the VB before the offset (retail after).
- 2026-12-02 (gfx-c lane, on b8b32bc8f, base 1.3 1847836) R_CellSurfaces head rotation (52): `rg.markCount == cell->writable.markCount` 54 / 1847835; outer `cell->cullGroupCount > cullGroupIndex` 54 / 1847835; `group = rgp.world->cullGroups + ...` identical; inner `group->surfaceCount > surfNodeIndex` 56 / 1847834. R_AABBTreeSurfaces_r is already exact (loop-condition lever not needed there). R_SkinCachedVerticesDx7 lock: dx9 twin matches retail with the VB loaded first (its args already in registers); Dx7's late VB load is scheduling context, not macro text.
- 2026-12-02 (gfx-c lane) RB_TessCylinderDx7 / RB_TessCylinder rgba in its own block (copied out to `color`), Dx7 only or both twins: identical (46 each, 1847836). The fistp/rgba slot sharing residue stays.
- 2026-12-02 (gfx-b scope lane, real builds, base 1.3 1847859 / 1.0 1843745) R_FilterEntityIntoCells_r (19) Mac scope: fn-scope `side` alone identical; VectorCopy(mins, localMins) on the old while form 24 / 1847854; block-local `GfxCell *cell` for the leaf link alone identical. KEPT: twin shape (`for (;;)`, leaf test first with the `cell` block local, then the split) 6, plus VectorCopy(mins, localMins) with `vec3_t localMins; vec3_t localMaxs;`: exact on both, 1.3 1847878 (+19), 1.0 1843764 (+19). Incremental builds; needs a clean build before accept.
- 2026-12-02 (gfx-b scope lane) tools/scopescan.py: per non-exact fn, our local declaration scopes vs the Mac STABS blocks. Open depth mismatches (not built yet): R_LoadPortals out/plane fn scope in Mac; XSurfaceGetVerts scale/s block-level (mat already TRIED 6675); R_LoadSurfaces material fn scope, merge one level up; RB_DrawLines3D lineIndex/delta/offset fn scope; RB_StretchPicRotateCmd material in a block; RB_RenderDrawSurfList entityIndex/material/lightmap fn scope; Material_ParseCodeConstantSource_r token/source fn scope; Image_TrackFullscreenTexture platform fn scope; RB_ShowLightVisCachePoints x/y/z/dx/dy/dz fn scope; R_XModelDebugAxes axis/color/start/end fn scope; R_ImageList_f image/descs/format fn scope; RB_ChangeState_1 function/bias/scale fn scope. Image_LoadWavelet face fn scope already TRIED 6679 (inert).
- 2026-12-02 (s2, real builds) R_LoadLightGridColors src-after forms vs the kept src-before (1.3 1847859): fileBase local before the alloc 1847710; direct `load->fileBase + lump->fileofs` arg, `&load->fileBase[lump->fileofs]`, `lump->fileofs + load->fileBase`: all 1847781 (out-of-line exact, inlined R_LoadWorldInternal 64 lines). Reverted.
- 2026-12-02 (s2) RB_SunSpriteScreenFraction x87 term order (retail _34,_24,_14; ours _24,_34,_14): source term order of all three sums (4 forms) inert; matrix pointer local 1847855; no sunPos local 1847855; decl order inert. sunPos assigned before viewParms: ours becomes _14,_24,_34 (still reversed vs retail), 1.3 +2, 1.0 +2, KEPT.
- 2026-12-02 (s2) RB_DrawFrameColorDebug color 1 stores: 2,3,1,0 / chained 255s first / 3,2,1,0: 1847817 (-44); chained zeros first either way: identical. Reverted.
- 2026-12-02 (s2) R_LoadPortals Mac scopes (out/plane at fn scope, base 1847880): fn-scope decls alone identical; dropping the outPlane alias (any scope/order) fn 77 -> 69 lines but total 1847818. Reverted.
- 2026-12-02 gfx-a lane la2 slot lever (base 0052ec217, 1.3 1847859). Image_GenerateCubemapFunction: origin/right/up as one `float faceVecs[3][3]` (references origin/right/up into it): same size, one 38/36 packer entry, fn 166 -> 156 lines but 1847748 (-111; right/up move off their retail offsets because direction still packs first). + `VectorCopy(rowBase, direction)` row copy on top: size change (844679). Reverted.
- 2026-12-02 gfx-a lane la2: no other target built. RB_StretchPicRotateCmd and RB_UpdateViewportConstants frames are <= 0x80, so c2 skips the density sort (creation order + sharing, no weight lever); R_MarkFragments, R_SkinSceneDObj, R_DrawShadowCookies residues are code shape (see their rows above), not packer order.
- 2026-12-02 gfx-l6 KEPT (1.3 only, gated `#if GFX_VERSION >= 13`): FFT radix-4 pass as x87 `__asm` (retail order: saved loads A.i, C.r, C.i, A.r, A.r, C.r, fxch/faddp/fsubrp pairs, `dec ecx; lea edi; lea esi; jnz`), no `#pragma optimize("y", off)` on 1.3 (the asm gives the frame). 1.3 1847859 -> 1848059 (+200, 99.600%), FFT 262 -> 50 difflines, R_WaterFFT stays exact. 1.0 not built (owner stop): 1.0 keeps the old C block and pragma under `#else`, so 1.0 compiles the same code. Measured on the ungated text; the gated text preprocesses to the same 1.3 code. Left: frame 0x24 vs retail 0x20 and slot order (wr/wi, mmax/bitshave); retail reads trigTable[m << bitshave] as a struct copy (`mov ecx,[ecx+eax*8]` then [ebp-0x20]/[ebp-0x1c]), try `complex_s w = trigTable[m << bitshave]` (the 11-25 Mac-locals form gave a 0x20 frame).
- 2026-12-02 gfx-l6 Mac line tables (tools/linecmp.py, tools/macdis.py, tools/maclines.py: STABS N_SLINE from the Mac MP 1.3 Mach-O, fallback SP demo; lines come before N_FUN in Apple order). R_LoadPortals: Mac lines 1549-1560 are plane, VectorCopy, coeffs[3], R_SetDpvsPlaneSides (both inlined), cell, vertices, vertexCount, hullPointCount, hullPoints, PerpendicularVector, Vec3Cross = our order (Vec3Cross form already tried, 207 B). R_SetPicmip: Mac body is a Mac-only version (VRAM query, lines 55-94 PC-only), no order oracle. FFT: Mac C radix-4 (lines 69-97) has the opposite sign convention to PC retail; nothing (lines 98-193) is compiled on Mac. Not in the Mac tables as functions (inlined or PC/SSE-only): R_LoadLightmaps (inlined in R_LoadWorldInternal, use `FN@CALLER:lo-hi`), R_SkinXSurfaceBlendedSse/Blended/BlendedDx7Sse, R_SkinCachedVertices, R_PointLightRanksBefore (R_GetPointLightPartitions lines 97-116 are a different helper), Material_ParseRuleSetCondition, RB_DrawTextQuad, R_TransformRigidVertex.
- 2026-12-02 (s2) FFT radix-4 asm ungated (both versions, no y-off pragma, no volatile pa): 1.0 1843766 -> 1843966 (+200, FFT 384 -> 184 B), 1.3 1848080 (= gated). KEPT.
- 2026-12-02 gfx-l5 R_DrawConsoleText byte-width copy, round 2 (base gfx/13 0052ec217, 1.3 1847859, all real 1.3 builds, all on &maxChars + split draw block, all reverted). Best: `int hasText = convertedString[0];` + `(char)hasText` in both tests + curColor as four component copies: 4 lines, 1847754; prologue now = retail, only `movsx eax,BYTE PTR [esp+0x48]` (5 B) vs retail `mov al` (4 B) left (same without component copies: 8 lines, 1847737). Same 4 lines: `(signed char)` on the second test, second test nested as `if ((char)hasText) if (iconWasFound)`, init `(char)(convertedString[0] + 0)`. `short` copy: plain tests 10 / 1847713, `(char)` tests 8 / 1847718. `unsigned int` copy of `(unsigned char)cs[0]` with `(unsigned char)` tests: 8 / 1847737 (movzx, same 1 B). `const char *text = convertedString` and `text[0]` tests: 9 / 1847725 (reload kept). 480 B (threaded early, style back in ebp): fn-scope `char hasText`; int copy in the nested form; char copy tested as `(int)hasText`, `(hasText & 0xff)`, `(char)(hasText + 0)`, `hasText ? 1 : 0`, `(int)hasText != 0`, plain/`& 0xff` mixed; signed char / unsigned char / Bool copies with `(char)` tests; char copy with `(signed char)` / `(unsigned char)` tests; `if (!cs[0]) goto icon;` nested form.
- 2026-12-02 (s2) FFT twiddle as a struct copy `complex_s w = trigTable[m << bitshave]; float wr = w.real, wi = w.imag`: 1.3 1848080 -> 1848250, 1.0 1843966 -> 1844136 (+170 each), FFT 50 -> 4 lines. KEPT.
- 2026-12-02 (s2) FFT outer loop `for (mmax = 4, bitshave = 5; ...; mmax = iStep, bitshave--)` (retail stores mmax before bitshave): FFT exact on both, 1.3 1848264, 1.0 1844150 (+14 each). KEPT. Init-only comma form 1848260.
- 2026-12-02 (s2) Material_LoadPassSamplerDx7 three-test flag + `if (!ok) return 0; if (ok && !Com_MatchToken(';')) return 0;` (labelled stand-in): fn exact, caller keeps the ';' call; 1.3 1848294 (+30), 1.0 1844179 (+29). KEPT. `if (ok) ok = match` 871297 (size change), `ok && !match; return ok` 883008, if(ok) block 883058.
- 2026-12-02 gfx-a lane la3 inline-asm scan (base f1af971ce clean: 1.3 1848080, 1.0 1843966 = 99.599%), no build changed. All 106 non-exact 1.3 fns checked for the FFT asm signs (Mac line gap, param reloads, no loop-head pad, non-MSVC x87/SSE). Only FFT has them. Rejected: R_SkinXSurfaceBlendedSse / BlendedDx7Sse (loop heads padded `lea esp,[esp+0]; nop` / `lea ecx,[ecx+0]`, int->float via fild/fmul/fstp + movss, `dec edx ... test edx,edx; jne`, rep movs copy in Dx7: compiled intrinsics; residue = xmm spill slots), Image_LoadWavelet (no x87/SSE, register picks), XSurfaceGetVerts (padded loop, pool 0x1019be38/3c offsets + x87 operand order), R_SkinSceneDObj (call loop, slot/reg picks), R_DownsamplePixelData and every fistp fn (rounding already the asm form, residue is reg picks / pool), R_PointLightRanksBefore (float temp slot order), FresnelTerm (3 lines, x87 stack cleanup), RB_UpdateViewportConstants / Image_GenerateCubemapFunction / R_MarkFragments / R_SkinCachedVertices (frame/slot/operand order). No retail fn has a frame type different from ours. Scripts: ~/gfx_tools/g13/asmsign/
- 2026-12-02 (s2) Image_GenerateCubemapFunction row block (base 1848294): VectorCopy/VectorMA forms with the volatile rowOffset store, plain rowOffset, or `volatile float rowOffset`: all size changes (840-844 K); struct copy + `volatile float rowOffset`: 1848169. Retail keeps rowBase[0..1] in x87 and int-copies only [2]. Reverted.
- 2026-12-02 (s2) R_LoadLightmaps group pointer forms (wide/high via group->, group at fn scope, group after wide/high, no group local): fn-scope/after identical; via group/no group size change (792013). Reverted.
- 2026-12-02 gfx-b Mac block-scope round (base 9a6dfe309, clean 1.3 1848294, 1.0 1844179; real 1.3 builds, total byte-identical each time = inert, all reverted): Image_TrackFullscreenTexture platform at fn scope, then Mac decl order (platform, memory, screenWidth, screenHeight): inert (4 lines; retail evaluates the switch value before loading vidConfig.width). Material_ParseCodeConstantSource_r token/index/source at fn scope: inert. XSurfaceGetVerts scale in the numWeights block: inert (232). RB_DrawLines3D lineIndex, delta[2], offset[2][2] (arrays too), transform, invWidth/invHeight at fn scope in Mac order: inert (53). RB_RenderDrawSurfList material/lightmap/entityIndex at fn scope: inert. RB_StretchPicRotateCmd material in its own block: inert. R_LoadSurfaces material + surf loop index at fn scope: inert. Scalar scope moves are dead in this TU set; the array-scope lever (R_FilterStaticModelIntoCells_r) did not carry to DrawLines3D.
- 2026-12-02 gfx-b twin lever scan (same base): twin groups with a non-exact member (Dx7/Sse/Cmd/Pixel-Vertex/Nearest-Furthest name pairs from the map): only RB_SetPixelShaderArguments (twin RB_SetVertexShaderArguments exact), RB_SetupPassDx7 (twin RB_SetupPass exact) and R_SkinXModelCmd (twin R_SkinXModel exact) have an exact sibling, and their residues are the RB_GetCodeImage lea order (TRIED 6066/6069) and the Skinned ecx/edx convention (TRIED 6047), not a shape difference. Other pairs are both non-exact (TransformRigidVertex, SkinCachedVertices, TessSunBillboard, TessCylinder, Blended*).
- 2026-12-02 gfx-b R_TransformRigidVertex (36 lines) per-row alias toggle, all 12 rows one at a time (real 1.3 builds via rsw.py): every toggle worse or inert (row0 bone 56, row1 alias 52, row2 alias 60 = Dx7 twin pattern, row3 56, row4 60, row6 bone 40, row7 44, row8 bone 48, row9 40, row10/row11 inert 36; row5 build failed). Current split is a local optimum. Reverted.
- 2026-12-02 gfx-b RB_TessSunBillboard clip[3] moved after the matrix-stack store (retail stores clip[3] after the second rep movs): over-shoots, whole clip[3] chain after both copies, 34 -> 44 lines, 1.3 1848294 -> 1848248. Reverted.
- 2026-12-02 (s2) R_CellSurfaces Mac shape (triSurfIndex at fn scope): decl order/rename only identical; no surfNodes (`&rgp.world->surfaces[group->startSurfIndex + triSurfIndex]`) 1847943. Reverted.
- 2026-12-02 (s2) SSE helpers by value (`__m128 in`): R_SkinPositionSse only 1848252 (-42, BlendedSse lines unchanged 236); R_SkinVectorSse or both: size change (903 K). Reverted.
- 2026-12-02 (s2) RB_TessSunBillboard sun pointer assigned before matrix: identical; w/h copies after the pointers 1848276. Reverted.
- 2026-12-02 (s2) R_PointLightRanksBefore (22 lines; retail B sum = A's (z,y)+x order, dx slot 0): Vec3DistanceSq for B 1848282; sum dz+dy+dx or dx+dy+dz flat 1848280; dy before dx 1848292; dx/dy/dz pre-declared identical; diff[] array + VectorSubtract 1848282. Reverted.
- 2026-12-02 (s2) R_LoadNodesAndLeafs child pointers (retail scales child*3 inside each branch): ternary of pointers size change; if/else pointer stores 1848181; if (child < 0) child = ...; 1848262. Reverted.
- 2026-12-02 gfx-a lane la3 (base c3655f7c3, 1.3 1848294 / 1.0 1844179) Image_GenerateCubemapFunction row block on top of `faceVecs[3][3]` (origin/right/up), real 1.3 builds, all reverted:
  - component copies (or VectorCopy) + `*(volatile float *)&rowOffset` store + `+=`: 768 B (844689, 46 lines). Slot map is now retail's exactly (direction weight drops to 12), rowOffset is stored and reloaded like retail. Left: rowBase[0..1] come in as fadd memory operands (retail holds them in x87 and pops them with fstp st(0)) and [2] is not int-copied, 32 B short.
  - same with rowBase as three scalar locals: 768 B, 34 lines (scalars pack at retail's 0x54/0x58/0x5c), same row block.
  - plain rowOffset with component copies, VectorMA(rowBase, ro, up, direction), VectorCopy + VectorMA(direction, ...), explicit sums with only [2] copied, rowBase built per element, scalar rowBase: all 840449 / 840456 (rowOffset in x87, everything forwarded).
  - block scalars x/y + [2] copy + volatile store (with or without separate copy stores): = the component-copy form (x/y copy-propagated).
  - struct copy + plain rowOffset: 800 B, 1847917 (rowOffset held in x87, popped with fstp st(0)); struct copy + `volatile float rowOffset`: 1848183; struct copy after or before x/y copies: 1848183.
- 2026-12-02 gfx-a lane la4 (base c3655f7c3, 1.3 1848294) Image_GenerateCubemapFunction in the Mac shape (vec3_t facePos, vec3_t faceVecs[3], pixelWidth, per-row `VectorMA(faceVecs[0], 0.5f, faceVecs[1], facePos)` then a block `float scale = t + 0.5f; VectorMA(facePos, scale, faceVecs[2], facePos)`, column loop callback / ++pixelIndex / VectorAdd(facePos, faceVecs[1], facePos)), real 1.3 builds, all reverted:
  - plain for loops (v1): 784 B (844727) but only 33 diff lines: the body equals retail up to the first scale use (hoisted rowBase temps, rb0/rb1 held in x87, rb2 int copy, retail slot map). Left: ours `fst [scale]; fmul [up0]`, retail `fstp [scale]; fld [up0]; fmul [scale]` (+4 B), then the column-loop pad.
  - v1 + scale declared at fn scope first, `faceVecs[2][i] * scale` spelling, fn-scope s/t ints, volatile store of scale (with VectorMA or explicit +=), `(float)t + 0.5f`, `VectorMA(facePos, t + 0.5f, ...)` with no scale: all identical to v1 (844727). `t + 0.5` (double): 844725. scale defined before the first VectorMA (VectorMA or explicit +=): 844264. `#pragma optimize("p", on)` on the fn: 1796682.
  - Old `int t = 0; ...; if (resolution > 0) for (; t < resolution; ++t)` frame around the same body (v2): 800 B but 1847815 (pixelIndex kept in memory and stepped per row instead of retail's per-face esi + res*res); no guard = v1. v2 + scale not in a block, fn-scope s/t, explicit += for the second VectorMA: all 1847815.
- 2026-12-02 gfx-a lane la5 (base c3655f7c3, 1.3 1848294 / 1.0 1844179) Image_GenerateCubemapFunction on the Mac shape (v1): `const float *s = &scale` (VectorMA or explicit +=), `float scale[1]` (VectorMA or explicit +=): all identical to v1 (844727). KEPT: fn-scope `float scale = 0.0f;` before faceAxis (or after pixelWidth), assigned per row: 800 B, 14 lines, 1.3 1848451 (+157), 1.0 1844336 (+157). Left: the column VectorAdd loads facePos and adds faceVecs[1] (retail the other way) and one mov order at the face end.
- 2026-12-02 gfx-a lane la6 (base dd7ee9f49, 1.3 1848451) first-reference lever follow-ups, real 1.3 builds, all reverted:
  - Image_GenerateCubemapFunction column VectorAdd order (14 lines): `vec3_t facePos = {0,0,0}` at the top: size change (849902); `facePos[0] = 0.0f` dead store at the top (before or after scale): 1847962 (the store is kept, facePos escapes); VectorAdd(faceVecs[1], facePos, facePos), facePos declared after faceVecs or first: identical (1848451).
  - RB_SunSpriteScreenFraction (24, term order): `(z + y) + x` parens on all three sums 1848449; `z + (y + x)` identical; a dead `clip[2] = _33*s2 + _23*s1 + _13*s0` before clip[3] or after clip[1]: identical. Dead reads of a stored local do not move these global/indirect loads.
- 2026-12-02 gfx-b R_LoadLightmaps whole-body Mac shape (Mac decl list buf/len/image/subImgBytes/subImgWidth/subImgHeight/totalImageSize/oldLmapIndex/oldLmapBaseIndex/lmapSubIndex/tileIndex/groupCount at fn scope; i<3 init loop then [3]; image[k] = image[k-1] + bytes*w*h[k-1]*wide0*high0 loop; buf/len from header; outer for with `oldLmapBaseIndex += groupCount`; groupCount = wide*high; tileIndex % / wide inline; Mac merge order index, scale0, scale1, shift = col * scale[] readback). Gains: load moves to ebp and the 512 stores interleave w/h like retail. Loses: 1552 padded (size change, 791992, base 1848294 / fn 222). Partial forms on top (scaleX/scaleY locals + old merge order, old high0/wide0/pageSize images, wideCopy/row/col locals, scale locals at loop top): all 1552 (787898..791997). Retail frame is 0x218 (Mac readback form 0x210). Reverted; the shape lever does not carry here, keep the src/col/row/scale body.
- 2026-12-02 (s2) RB_UpdateViewportConstants first-reference dead inits at the top (viewport.x, viewportCenter[0], halfViewportSize[0..1], normalizedViewport[0]): identical; viewportOffset[0] 1848443. Reverted.
- 2026-12-02 gfx-l6 R_LoadPortals full Mac shape (fn-scope portalIndex/portalCount/cellIndex/in/out/plane, out[portalIndex] and in[portalIndex] indexing, no portals/outPlane locals, cplane_t plane, VectorCopy + R_SetDpvsPlaneSides(&out[i].plane) + Vec3Cross): 1.3 1848294 -> 1848234, fn 77 -> 77. Gives retail's coeff reload but loads all three sides before testing (same as the 12-02 no-outPlane form); Vec3Cross also flips the hull product operand order. With the explicit cross: fn 69 but 1848232. float plane / count-first decl order / sides via a pointer local: same or worse. Reverted. Mac `to` at L1550 is VectorCopy's inlined param, not a source local; L1533 (missing) is likely the count local dropped from STABS.
- 2026-12-02 gfx-l6 R_LoadSurfaces indexBase = load->fileBase + load->header->lumps[9].fileofs (retail re-reads header, ours reuses indexLump): 1.3 1848294 -> 1847736, fn 71 -> 124 (either operand order). Reverted. Mac R_LoadSurfaces is a different (packed-vertex) version, not a shape source for this fn.
- 2026-12-02 gfx-l5 Mac-shape rewrites (base 88e944cca, 1.3 1848294, 1.0 1844179):
  - KEPT R_DrawConsoleText: curColor as four component copies (Mac uses the com_vector.h Vector4Copy inline, L456-459) instead of memcpy, on the HEAD (stringRemaining) form: 1.3 1848306, 1.0 1844191 (+12 each). Component copies before `xOfs = 0.0f`: 1848305. A `static inline Vector4Copy` helper with the same body: fn size change (831626). Mac passes &maxChars and never uses its stringRemaining local (declared only); Mac `text`/`x`/`maxChars` block locals are the inlined R_TextWidth/R_DrawConsoleIcon params, no lever. Mac x87 association for iconWidth (ph * xScale * iconWidth) differs from retail PC (iconWidth * ph * xScale = ours): not a lever.
  - Image_LoadWavelet whole Mac shape (Mac is the same hunk-buffer algorithm plus a byteswap copy: fn-scope totalSize/decode/pixels/from/to/width/height/sizeForLevel/face/faceCount in Mac order, Image_SetupFromFile and Image_CubemapFace calls, while loop with --decode.mipLevel at the end, width/height/sizeForLevel = I_max(...) * ... * decode.bpp): byte-identical to head (1848294, 125) as long as the inline levels loop stays; any variant with decode.mipLevel = Image_CountMipmapsForFile(fileHeader) - 1 (Mac L125, inlined L58-69) makes the fn 0x230 vs retail 0x220 (846955). Dead: the residue is the levels-loop colouring only.
- 2026-12-02 gfx-c lane lc (base 88e944cca: 1.3 1848294, 1.0 1844179). R_AddMarkFragment real parameter order (clipPoints, normals, dists, maxPoints, verts, fragment): R_AddMarkFragment exact (12 diff lines -> 0). The 8-param CoDUO/CoD1 form (numClipPoints, clipPoints, numPlanes, ...) with 3/6 passed: our LTCG keeps numPlanes on the stack, 1847748, dead. Kept the 6-param form.
  - R_MarkFragments Mac shape sweep on top (Mac declaration order, fn-scope delta, Vector2Copy clip copy re-indexed per statement, outVerts[pointIndex] in the texcoord loop, DotProduct scaledDot + split ifs): with edge01 reused in the first loop + fragment local + explicit normals[5] negation: 1.3 1848333 (149 lines), 1.0 1844218. KEPT. Same with `edge` local: 1848332 (257); VectorNegate normals[5]: 1848319; no fragment local (fragments[rf].x, our IV points at +6 pointCount, retail at the base, +1 B lea disp8 shifts the loop pad): 1848302 (167); vert pointer in the clip loop: 1848052; vert/delta in the texcoord loop: 1848333 (285); explicit z,y,x scaledDot: 1848330; joined facing test: 1848332. Old body with the new call: 1848293. Residue at 149: dists[4] term order + loop dot (retail 1,2,0), slot pair 0x10/0x3c swapped, clip copy schedule, scaledDot x,y order, 0.25f constant address (ours 0x1019be4c, retail 0x1019be50).
  - On the kept shape (1848333): dists[4] as `((n1*p1 + n2*p2) + n0*p0) - radius` 1848313 (165); same for dists[5] too 1848313; scaledDot written z,y,x 1848325 (161); both 1848305. Reverted. R_SkinSceneDObj not rebuilt this lane (62 lines; residue = spill-slot order + surfCount store vs memcpy, all rows above).
  - R_SkinSceneDObj (base 1848333, 62 lines): Mac has no firstMaterial/offset locals; one `int i` taking the material InterlockedExchangeAdd result: identical (62); `i` for both Interlocked results: identical bytes (64 lines). Reverted.
- 2026-12-02 gfx-s1 R_SetPicmip first-reference dead inits (base 1848451, fn 2 lines, store from edi): `int picmip = 0;` at fn top or above texMem, `int minPicmip = 0;`, `int minPicmip = 2;` at the very top, `bool changed = false;` at top, `picmipBump = 0, picmipSpec = 0` at top: all identical (1848451, 2). Also `picmip = imageGlobals.picmip = minPicmip;` 1848449, `if (minPicmip > picmip)` 1848449/6, compare `imageGlobals.picmip < minPicmip` identical. Reverted. Retail clamp compares the bump/spec locals in ecx/esi (ours compiles the global compares to the same regs).
- 2026-12-02 gfx-s1 R_DrawShadowCookies first-reference dead inits (base 1848451, 848 B, 164 lines; retail frame slots first 0 (byte at +3), i 4, receiverCount 8, clearColor 0xc; ours i 0, first 4): fn-top `int i = 0;` (with or before `int first;`), `int first = 0;` then assign, fn-scope `int receiverCount = 0;` / `int casterCount = 0;` / `const ShadowCookie *cookie = 0;`: all identical 1848451/164, slots unchanged. `bool first = false;` then assign (alone or with `int i = 0;`): 832 B, 939835. Reverted.
- 2026-12-02 gfx-l5 copy-form sweep (base 7dade3ee5, 1.3 1848463, 1.0 1844348). Every non-exact 1.3 fn (lane skips excluded; 1.0 has no extra non-exact fns) scanned for memcpy, struct copies, Vector/Vector2/Vector4 copies, `*(T *)` casts and component runs, plus a per-fn count of rep movs, fld/fstp, fst, fild and int mov load/store, ours vs retail: equal in every fn except RB_UpdateViewportConstants (slot sharing), R_DrawConsoleText (the stringRemaining copy, see 6715) and register-pick fns (R_LoadNodesAndLeafs, R_LoadLightGridColors, R_LoadSurfaces, R_LoadPortals, Image_LoadWavelet, R_InitFrameBackendData). Retail copy forms already = ours at RB_SetShadowCookieCmd / R_CreateShadowCookie / both sun billboards (rep movs), RB_TessPoly (Mac L94-97 VectorCopy + Vector2Copy), RB_BuildSprite (Mac L317 VectorCopy), R_LoadSurfaces vertex loop (int moves; Mac is a different CColorConverter version), R_PointLightRanksBefore (position[3] int copy), XSurfaceGetVerts (Mac L199 VectorScale, retail order = ours). Real 1.3 builds, all byte-identical to base, reverted: RB_UpdateViewportConstants viewport as memcpy, four component copies, inlined `RB_GetViewport(&viewport)` (plain or `if (!...) return`); RB_DrawFrameColorDebug color as GfxColorArg (.array/.packed); RB_TessSunBillboard + Dx7 projection copy as memcpy, identity as `*(const D3DMATRIX *)identityMatrix44`. The copy-form lever has no unused sites left in the non-exact list.
- 2026-12-02 gfx-s1 XSurfaceGetVerts (base 35a426f08: 1.3 1848502, fn 232 lines; residue = surf/vert eax/ecx swap through the whole fn + x87 term order): `vert` declared last: identical. Mac block-local `mat` at both blend-path calls (L188/L192 scopes): 1848492 (232). `boneOffset = XSurfaceGetBoneOffset(surf)`: identical. Mac order `vert = XSurfaceGetVertexInfoArray(surf)` then the helper: 1848466 (240). Plain vert-first: 1848466 (240), swap unchanged, rows 1/2 flip instead. `blend = vert + 1` before `if (numWeights)` with `vert = blend` after (no else): 1848385 (297). All reverted. Statement/declaration order does not move the swap; next lever is which web is busy at surf's first pick (c2rr13-style pick log). R_SkinCachedVertices/Dx7 not reached (no Mac data for either).
- 2026-12-02 gfx-b first-reference lever scan (base cd5880345, 1.3 1848451, 1.0 1844336). Script over all 104 non-exact 1.3 fns for the cubemap signature (retail fstp to an esp slot then a memory-operand use, ours fst/stack) and for swapped fld/op operand pairs: only RB_UpdateViewportConstants, Image_GenerateCubemapFunction (la6 did it), RB_GaussianFilterImage (scheduling, not operand order) and FresnelTerm on plain locals; every other swap (RB_DrawLines3D, RB_TessCylinder/Dx7, R_TransformRigidVertex/Dx7, R_LoadPortals, R_PortalClipPlanes, R_AddBevelPlanes, R_IsOccluderOutsideView, R_StaticModelBounds, R_WatersEquivalent, XSurfaceGetVerts, RB_DrawTextQuad) is loads through pointers, where the lever does not apply.
  - RB_UpdateViewportConstants top dead inits: renderTargetSize[0]/[1], invRenderTargetSize[0]/[1], normalizedViewport[1], viewportCenter[1], half0+center0: identical; viewportOffset[1] 1848455 / 1844340 (fn 61 -> 59); on top of it, rt1/norm0/norm1/cen0/cen1/half0/half1/inv1, viewport.x, rt0, inv0 or the declaration moved first: identical; viewportOffset[0] after (or before) [1]: 1848466 / 1844351 KEPT. Frame stays 0x28 (retail 0x34).
  - FresnelTerm top dead inits of result, rs, refl, sumAngle, diffAngle, refractedAngle, sinRefracted, incidentAngle: identical; rp 1848447. Reverted.
- 2026-12-02 (gfx-c lane lc2, base 01e17df1a: 1.3 1848502) parameter-order scan of all 103 non-exact 1.3 fns (~/gfx_tools/g13/porder: scan.py push lists per call site, slots.py arg-slot first-read order + register args, argpair.py aligned arg-slot reads). No push-order or arg-slot mismatch left besides the skipped lanes; every other hit is a register rename (R_CellSurfaces, R_LoadNodesAndLeafs, Material_SetPassShaderArguments, R_DrawConsoleText) or local slot layout (RB_TessSunBillboard). One convention mismatch: R_LoadLightGridColors out-of-line copy takes load in edi in retail, ours on the stack. Allocating before computing the source (`colors = Hunk_AllocInternal(len); Com_Memcpy(colors, fileBase + fileofs, len)`) makes the copy exact and edi like retail, but the inlined copy in R_LoadWorldInternal goes 33 -> 64 lines (eax/ecx/edx scratch rotation one step off from the block on): 1848424 (-78). Same 1848424 with `in` after the alloc, `in` declared at the top, fileBase local, colors local, `fileofs + fileBase`, `&fileBase[fileofs]`; len local 1847770; header reread for the length 804463 (size change, caller 13 lines). Reverted, 1.0 not built.
- 2026-12-02 gfx-l6 R_BuildLightmapMergability (85, real 1.3 builds, base 1848451), all reverted:
  - First-reference dead inits at the top (`int X = 0;`, X moved to fn scope) for lmapCount, first, best, placed, groupCount, wideCount, tileCount, remaining: identical; highCount 1848444 (99). On the Kisak shape (fn-scope index/other, 608 B, 46 lines) every dead init incl. maxCount/placedInGroup: identical; highCount 60.
  - Loop-counter sharing, all 32 splits of the 5 loops over fn-scope index/other: the code has only two outcomes. Current form (85) unless the first-search inner loop and the best loop share one `other`; then the Kisak form (608 B, 46). Nothing in between.
  - Row pointer `int *row = coupling[first]` on the Kisak shape, before the placedInGroup loop (row1) or inside it (row2), use splits A merge +=, B merge copy, C best compare: row1 C keeps 624 B but 170 lines (1848322), row1 AC 244, row1 BC 209; row2 C 79 but 608 B; the rest 106..261, size change. Dead init of first/lmapCount/best/row on top: inert.
  - Not run (session end): unsigned first/best/placedInGroup, flipped `if (tileCount < 2)` branch order, nested `if (!used[index])` instead of continue (variant files in ~/gfx_tools/g13/lab/tmp/l6bm/v4.py, v5.py).
- 2026-12-02 gfx-a lane la7 (base 5f6ab5e5d, 1.3 1848451) SSE skin fns, real 1.3 builds, nothing kept:
  - R_SkinXSurfaceBlendedSse (236 lines) first-reference lever: fn-scope `__m128 normalIn;` (plain or `= _mm_setzero_ps()`), fn-scope `normalIn, position, coords, normal` in retail slot order, offsetIn temp first, normalIn before bone: all identical (236). Position before normalIn: size change (903520). Spill slots are not declaration-driven here.
  - BlendedSse normalIn as a memory home (retail stores it to [esp+0x10] and reloads it): `_mm_store_ps((float *)&normalIn, ...)` or via m128_f32: retail store/reload shape but a lea and size change (899968, 199 lines); only the final shuffle via `_mm_load_ps((const float *)&normalIn)`: 903517; both the R_SkinVectorSse arg and the final shuffle via the address (or m128_f32): 1848429 (-22, 218 lines, frame still 0x48, lea ecx,[esp+0x40]); on top: binormalIn/tangentIn by address 1848405, offsetIn by address size change (909052); `if (weights) {...} else ++in` 1848444 (-7, 212 lines); + weight before transformed same; + R_SkinPositionSse by value 1848402; R_SkinVectorSse by value size change; coords before normal 1848436. Base with the branch flip alone 1848421. Retail keeps position in xmm7 across the blend loop (ours in [esp+0x10]) and spills normalIn/position/coords/normal/axis[2]; ours spills position/axis[1]/axis[0]/normal.
  - R_SkinXSurfaceBlendedDx7Sse (79): fn-scope `__m128 position; __m128 normal;` (either order), fn-scope bone, normal declared before position, normalIn before bone: all identical (79; run on the BlendedSse branch-flip tree, Dx7Sse bytes unchanged). R_SkinXSurfaceSkinned not reached (its colouring follows BlendedSse, which did not move).
- 2026-12-02 (gfx-l5, Gemini) FresnelTerm lab sweep (12 variants: Kisak exact/I_fabs, minimal Mac locals, early returns float/double, double refraction, scoped rs/rp, inline Square, ternary clamp, rp-before-rs decls): best stays 3 lines (baseline); no improvement.
- 2026-12-02 (gfx-l5, Gemini) R_BuildLightmapMergability lab sweep of l6bm v4.py and v5.py: K_u_b and K_nest drop to 44 diff lines (199 vs 205 insns, size shorter than retail 624 B).
- 2026-12-02 (gfx-l5, Gemini) RB_GaussianFilterImage / RB_ApplyGlowFilter real sweep (10 variants: Mac exact order pingPong[0..1] before width/height, dead inits radiusY/radiusX, /480.0f, rad-first, local ry, v2s after width/height): all inert (1848517) or size change (996003/998199).
- 2026-12-02 (gfx-l5, Gemini) KEPT RB_StretchPicRotateCmd: `float cosine, sine;` + `float stepX[2] = { cosine * halfWidth, sine * halfWidth }; float stepY[2] = { -(sine * halfHeight), cosine * halfHeight };` fixes frame 0x20 -> 0x24 = retail, cosine/sine and halfWidth/halfHeight slots, and drops 68 -> 10 diff lines (1.3 1848517 -> 1848545 +28, 1.0 1844402 -> 1844440 +38). Follow-up 10 variants on final 10 lines (vcast after steps, sep assigns, Vector2Set, Mac mul order, only stepY/stepX array, ushort local, radians local, no parens, 2x2 array): best stays 10 lines (only_stepY_arr / cos_sin_arr2).
