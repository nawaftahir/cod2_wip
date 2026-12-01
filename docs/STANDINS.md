# Stand-in audit (gfx 1.3, night/d after gfx/13 merge 2026-12-02)

Every `if (0)`, `#pragma optimize`, `volatile` and `noinline` in workspace/work/src. "Buys" is measured only where a removal build was run (cited TRIED lines); the rest are classed by kind, not measured.

Totals: 156 sites: noinline 91, volatile 28, pragma 21, dead-call 16

| Site | Function | Kind | Note in source | Buys | Real source? |
|---|---|---|---|---|---|
| script/script_public.h:1025 | ALIGNED | volatile |  | local codegen stand-in | not measured |
| script/script_public.h:1040 | ALIGNED | volatile |  | local codegen stand-in | not measured |
| universal/com_math.cpp:5 | - | pragma | Keep precise math separate from the shared quaternion instances. | per-function optimizer switch for retail codegen | MSVC pragma; IW may have used it, not measured |
| universal/com_math.cpp:828 | Vec3Normalize | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| universal/com_math.cpp:2085 | SinSquaredDeg | dead-call | stand-in: dead call only sets this function's LTCG compile slot. | LTCG compile-slot / literal placement (owner-approved stand-in, 11-18) | needs the original call graph; not measured |
| universal/com_math.cpp:2121 | RotationToYaw | dead-call | stand-in: dead call only sets this function's LTCG compile slot. | LTCG compile-slot / literal placement (owner-approved stand-in, 11-18) | needs the original call graph; not measured |
| universal/com_math.cpp:2261 | InfinitePerspectiveMatrix | dead-call | stand-in: dead call only sets this function's LTCG compile slot. | LTCG compile-slot / literal placement (owner-approved stand-in, 11-18) | needs the original call graph; not measured |
| universal/com_math.cpp:2464 | AngleNormalize180 | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| universal/com_math.cpp:3776 | irand | pragma | PINNED 1005e2b0: retail's jmp to 10058310 sits between irand and AxisToQuat. | per-function optimizer switch for retail codegen | MSVC pragma; IW may have used it, not measured |
| universal/com_math.cpp:3781 | TransformVectorByAnimMat | pragma |  | per-function optimizer switch for retail codegen | MSVC pragma; IW may have used it, not measured |
| universal/com_shared.cpp:175 | _copyDWord | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| universal/com_shared.cpp:231 | Com_Memcpy | noinline | optimized memory copy routine that handles all alignment cases and block sizes efficiently | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| universal/com_shared.cpp:352 | Com_Memset | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| universal/fft.cpp:28 | FFT_Init | pragma |  | FFT 16 B: without it FFT 560 vs 544, 79.0% (TRIED round 29) | MSVC pragma; IW may have used it, not measured |
| universal/fft.cpp:55 | FFT | volatile |  | makes FFT/R_WaterFFT keep retail size; every no-volatile form changes R_WaterFFT size (~-940k score, TRIED 5758/5788/5853/6095) | unlikely as written; real form not found |
| universal/fft.cpp:109 | FFT | pragma |  | per-function optimizer switch for retail codegen | MSVC pragma; IW may have used it, not measured |
| universal/q_parse.cpp:250 | SkipWhitespace | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| universal/q_shared.cpp:104 | Com_StripExtension | noinline | PINNED 10060350: called out of line by both retail callers. | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_bsp.cpp:103 | R_UpdateLightsFromDvars | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_bsp_load_obj.cpp:67 | R_GetLumpElemCount | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_bsp_load_obj.cpp:800 | R_ParseSunLight | dead-call | stand-in: dead call only sets this function's LTCG compile slot. | LTCG compile-slot / literal placement (owner-approved stand-in, 11-18) | needs the original call graph; not measured |
| gfx_d3d/r_bsp_load_obj.cpp:1164 | R_LoadCullGroupIndices | noinline | PINNED 100043d0: lump 11, Kisak name. | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_buffers.cpp:37 | R_FinishStaticVertexBuffer | volatile |  | local codegen stand-in | not measured |
| gfx_d3d/r_buffers.cpp:48 | R_FreeStaticVertexBuffer | volatile |  | local codegen stand-in | not measured |
| gfx_d3d/r_dpvs.cpp:103 | R_GetFarPlaneDist | noinline | PINNED: fog plane 101ce59c and near-plane pointer 101ce5b0. | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_dpvs.cpp:113 | R_IsPortalOccluded | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_dpvs.cpp:180 | R_IsPortalOccluded | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_dpvs.cpp:211 | R_IsBoundsOutsideView | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_dpvs.cpp:213 | R_IsAabbOutsideView | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_dpvs.cpp:215 | R_AabbNeedsChildClipping | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_dpvs.cpp:233 | R_AppendNearFarPlanes | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_dpvs.cpp:313 | R_AppendNearFarPlanes | noinline | PINNED 100062a0/95: near then far; input count is preserved when both absent. | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_dpvs.cpp:323 | R_IsBoundsOutsideView | noinline | PINNED 10006300/214: stack stamps skip planes proved inside by an ancestor. | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_dpvs.cpp:376 | R_IsBoundsOutsideViewNoStack | volatile |  | local codegen stand-in | not measured |
| gfx_d3d/r_dpvs.cpp:396 | R_IsAabbOutsideView | noinline | PINNED 100064b0/264: rejected occluder planes keep their parent stack stamp. | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_dpvs.cpp:436 | R_AabbNeedsChildClipping | noinline | PINNED 100065c0/157: unordered near-corner distances require child clipping. | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_dpvs.cpp:886 | R_ChopPortalWinding | dead-call | stand-in: dead call only sets this function's LTCG compile slot. | LTCG compile-slot / literal placement (owner-approved stand-in, 11-18) | needs the original call graph; not measured |
| gfx_d3d/r_dpvs.cpp:1157 | R_CullModelEntity | pragma |  | per-function optimizer switch for retail codegen | MSVC pragma; IW may have used it, not measured |
| gfx_d3d/r_dpvs.cpp:1211 | R_CullBrushEntity | pragma |  | per-function optimizer switch for retail codegen | MSVC pragma; IW may have used it, not measured |
| gfx_d3d/r_dpvs.cpp:1337 | R_IsPortalOccluded | noinline | PINNED 10009700/58; descriptive name, not recovered debug information. | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_dpvs.cpp:1593 | R_VisitPortalsForCell | dead-call | stand-in: dead call only sets this function's LTCG compile slot. | LTCG compile-slot / literal placement (owner-approved stand-in, 11-18) | needs the original call graph; not measured |
| gfx_d3d/r_image.cpp:98 | R_DownsampleMipMapBilinear | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_image.cpp:857 | R_ImageList_f | dead-call | stand-in: dead call only sets this function's LTCG compile slot. | LTCG compile-slot / literal placement (owner-approved stand-in, 11-18) | needs the original call graph; not measured |
| gfx_d3d/r_image.cpp:979 | R_DownsampleMipMapBilinear | noinline | PINNED 1000de10: source and destination may be the same mip buffer. | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_image_load_obj.cpp:576 | Image_GenerateCubemapFunction | volatile |  | forces retail's fild/fadd/fstp to a memory rowOffset; plain float: same size but fn diff 258->529 (TRIED 5836) | unlikely as written; every rewrite tried changes size (TRIED 5966-6194) |
| gfx_d3d/r_init.cpp:458 | R_BuildGammaTable | noinline | PINNED 10011f10: the existing I_fround expansion is accounted as assembly. | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_light.cpp:60 | R_ShutdownLightDefs | pragma | Point-light scene gathering. | per-function optimizer switch for retail codegen | MSVC pragma; IW may have used it, not measured |
| gfx_d3d/r_local.h:77 | - | volatile | InterlockedExchange'd with backEndData in RB_EndFrame | local codegen stand-in | not measured |
| gfx_d3d/r_local.h:321 | - | volatile |  | local codegen stand-in | not measured |
| gfx_d3d/r_local.h:322 | - | volatile |  | local codegen stand-in | not measured |
| gfx_d3d/r_marks.cpp:11 | R_LerpMarkPoints | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_marks.cpp:17 | R_CellSurfaces | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_marks.cpp:24 | R_LerpMarkPoints | noinline | Name unconfirmed; PINNED 0x100151e0 interpolates all eight clip-point floats. | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_marks.cpp:152 | R_CellSurfaces | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_material.cpp:106 | Material_AddToTable | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_material.cpp:259 | Material_AddToTable | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_material.cpp:447 | Material_BuildVertexDecls | noinline | PINNED 10016740: reload the declaration pointer after each device call. | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_material.cpp:819 | Material_AddToTable | noinline | Keep the accepted outlined body; historical name unconfirmed (EAX material, CX slot). | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_material_load_obj.cpp:152 | Material_ParseArrayOffset | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_material_load_obj.cpp:153 | Material_CodeSamplerSource_r | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_material_load_obj.cpp:211 | Material_ParseConstantArrayOffset | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_material_load_obj.cpp:213 | Material_ParseCodeConstantSource_r | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_material_load_obj.cpp:236 | Material_LoadPassVertexShader | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_material_load_obj.cpp:237 | Material_LoadPassPixelShader | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_material_load_obj.cpp:283 | Material_ParseArrayOffset | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_material_load_obj.cpp:284 | Material_CodeSamplerSource_r | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_material_load_obj.cpp:314 | Material_ParseConstantArrayOffset | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_material_load_obj.cpp:316 | Material_ParseCodeConstantSource_r | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_material_load_obj.cpp:324 | Material_LoadPassVertexShader | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_material_load_obj.cpp:325 | Material_LoadPassPixelShader | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_material_load_obj.cpp:375 | Material_LoadPassVertexShader | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_material_load_obj.cpp:376 | Material_LoadPassPixelShader | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_material_load_obj.cpp:420 | Material_ParseArrayOffset | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_material_load_obj.cpp:421 | Material_CodeSamplerSource_r | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_material_load_obj.cpp:437 | Material_ParseConstantArrayOffset | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_material_load_obj.cpp:439 | Material_ParseCodeConstantSource_r | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_material_load_obj.cpp:988 | Material_ParseArrayOffset | noinline | PINNED 10019480: leave the offset untouched on every parse/range failure. | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_material_load_obj.cpp:1004 | Material_CodeSamplerSource_r | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_material_load_obj.cpp:1007 | __declspec | dead-call |  | LTCG compile-slot / literal placement (owner-approved stand-in, 11-18) | needs the original call graph; not measured |
| gfx_d3d/r_material_load_obj.cpp:1125 | Material_ParseConstantArrayOffset | noinline | PINNED 10019970; descriptive name, not recovered PC debug provenance. | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_material_load_obj.cpp:1164 | Material_ParseCodeConstantSource_r | noinline | PINNED 10019a80: optional matrix rows and column-major source transposition. | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_material_load_obj.cpp:1167 | __declspec | dead-call |  | dead address use keeps Material_ParseCodeConstantSource_r cdecl (retail convention); without it register params, 592 B, ~47% (TRIED round 22) | address use only works inside the body; real source probably took the address (table/callback) somewhere not yet found |
| gfx_d3d/r_material_load_obj.cpp:1623 | Material_LoadPassVertexShader | noinline | PINNED 1001aa00: publish the shader before parsing its arguments. | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_material_load_obj.cpp:1635 | Material_LoadPassPixelShader | noinline | PINNED 1001aa50: pixel arguments have their own count and pointer fields. | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_model.cpp:18 | - | volatile |  | local codegen stand-in | not measured |
| gfx_d3d/r_model.cpp:19 | - | volatile |  | local codegen stand-in | not measured |
| gfx_d3d/r_model.cpp:41 | - | volatile | PC 1.0 model bounds/debug cohort, 1001d9f0--100201a3. | local codegen stand-in | not measured |
| gfx_d3d/r_model.cpp:156 | R_RegisterModel | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_model.cpp:201 | R_ConvertSurfaceBones | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_model.cpp:219 | R_RegisterModel | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_model.cpp:258 | R_ConvertSurfaceBones | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_model.cpp:278 | R_RegisterModel | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_model.cpp:319 | R_ConvertSurfaceBones | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_model.cpp:394 | R_RegisterModel | noinline | PINNED 100030d9/10003128 call this body out of line. | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_model.cpp:721 | R_UnlockSkinnedCache | volatile |  | local codegen stand-in | not measured |
| gfx_d3d/r_model.cpp:958 | R_SkinXSurfaceRigidDx7 | volatile |  | local codegen stand-in | not measured |
| gfx_d3d/r_model.cpp:1081 | R_PreSkinXSurface | volatile |  | local codegen stand-in | not measured |
| gfx_d3d/r_model.cpp:1163 | R_PreSkinStaticSurface | volatile |  | local codegen stand-in | not measured |
| gfx_d3d/r_model.cpp:1248 | R_ConvertSurfaceBones | noinline | PINNED 1001f5b0/84: convert only the bones selected by the surface bitset. | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_model.cpp:1289 | R_SkinXModel | volatile |  | local codegen stand-in | not measured |
| gfx_d3d/r_model.cpp:1436 | R_SkinSceneDObj | volatile |  | local codegen stand-in | not measured |
| gfx_d3d/r_model.cpp:1585 | R_UpdateXModelBounds | volatile |  | local codegen stand-in | not measured |
| gfx_d3d/r_scene.cpp:433 | R_UpdateGfxEntityBounds | noinline | PC 1.0 10023d40: resolve the scene record from the entity-array index. | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_scene.cpp:440 | R_SkinGfxEntity | noinline | PINNED 10023d70/61: bounds must precede DObj surface publication. | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_scene.cpp:1160 | R_SetLodOrigin | dead-call | stand-in: dead call only sets this function's LTCG compile slot. | LTCG compile-slot / literal placement (owner-approved stand-in, 11-18) | needs the original call graph; not measured |
| gfx_d3d/r_screenshot.cpp:17 | Vec3Normalize | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_screenshot.cpp:73 | R_FlipCubemapShot | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_screenshot.cpp:74 | R_CaptureCubemapShot | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_screenshot.cpp:75 | R_ClearForCubemapShot | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_screenshot.cpp:78 | R_CubemapShotAlpha | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_screenshot.cpp:79 | R_CopyCubemapShot | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_screenshot.cpp:80 | R_WriteCubemapShotAlpha | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_screenshot.cpp:81 | R_WriteCubemapShot | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_screenshot.cpp:482 | R_CubemapShotAlpha | noinline | PINNED 100265e0: the ray is normalized before using its Z for Fresnel alpha. | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_screenshot.cpp:493 | R_FlipCubemapShot | noinline | PINNED 100266f0: flip complete BGRA words, leaving the odd middle row alone. | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_screenshot.cpp:531 | R_CopyCubemapShot | noinline | PINNED 100267e0: preserve BGRA channel order after the18-byte TGA header. | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_screenshot.cpp:548 | R_WriteCubemapShotAlpha | noinline | PINNED 10026840: only the alpha byte is replaced, including for failed writes. | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_screenshot.cpp:561 | R_CaptureCubemapShot | noinline | PINNED 100268b0: failed capture still follows the flip/gamma path. | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_screenshot.cpp:570 | R_WriteCubemapShot | noinline | PINNED 10026920: release both buffers without clearing the saved face pointer. | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_screenshot.cpp:584 | R_ClearForCubemapShot | noinline | PINNED 100269c0; descriptive name, historical helper name unconfirmed. | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_shadowcookie.cpp:6 | - | pragma |  | per-function optimizer switch for retail codegen | MSVC pragma; IW may have used it, not measured |
| gfx_d3d/r_shadowcookie.cpp:243 | R_AddShadowReceivers | pragma | PINNED 100276d0/499: degenerate caster bounds do not allocate a cookie or view. | per-function optimizer switch for retail codegen | MSVC pragma; IW may have used it, not measured |
| gfx_d3d/r_shadowcookie.cpp:285 | R_CreateShadowCookie | pragma |  | per-function optimizer switch for retail codegen | MSVC pragma; IW may have used it, not measured |
| gfx_d3d/r_shadowcookie.cpp:412 | R_PopulateCandidates | pragma |  | per-function optimizer switch for retail codegen | MSVC pragma; IW may have used it, not measured |
| gfx_d3d/r_shadowcookie.cpp:462 | R_BuildShadowCookieList | pragma |  | per-function optimizer switch for retail codegen | MSVC pragma; IW may have used it, not measured |
| gfx_d3d/r_sky.cpp:112 | R_SetSunFromDvars | volatile |  | local codegen stand-in | not measured |
| gfx_d3d/r_staticmodel_load_obj.cpp:17 | R_QuantizeStaticModelColor | noinline | PINNED 10029780: the second retail copy of the rounded BGRA helper. | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_staticmodel_load_obj.cpp:39 | R_AddStaticModelToCell | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_staticmodel_load_obj.cpp:311 | R_AddStaticModelToCell | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_staticmodel_load_obj.cpp:401 | R_StaticModelBounds | volatile |  | local codegen stand-in | not measured |
| gfx_d3d/r_staticmodel_load_obj.cpp:487 | R_CacheStaticModelLighting | volatile |  | local codegen stand-in | not measured |
| gfx_d3d/r_staticmodelcache.cpp:77 | R_LightCachedVertex | volatile |  | local codegen stand-in | not measured |
| gfx_d3d/r_texturemem.cpp:94 | R_VideoMemory | dead-call | Stand-in: retail keeps an unreferenced "NULL device" literal at 10197600. | LTCG compile-slot / literal placement (owner-approved stand-in, 11-18) | needs the original call graph; not measured |
| gfx_d3d/r_utils.cpp:32 | R_IsBoundsOutsideView | noinline |  | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_utils.cpp:117 | R_PickMaterial | dead-call | stand-in: dead call only sets this function's LTCG compile slot. | LTCG compile-slot / literal placement (owner-approved stand-in, 11-18) | needs the original call graph; not measured |
| gfx_d3d/r_utils.cpp:183 | FresnelTerm | dead-call | stand-in: dead call only sets this function's LTCG compile slot. | LTCG compile-slot / literal placement (owner-approved stand-in, 11-18) | needs the original call graph; not measured |
| gfx_d3d/r_water.cpp:27 | R_WaterHkt | noinline | PINNED 1002c470: the cosine lookup is phase +255, not +256. | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_water.cpp:57 | R_WaterFFT | noinline | PINNED 1002c570: rows first, then strided columns. | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_water.cpp:73 | R_WaterNormalMap | noinline | PINNED 1002c620: overwrite real components with heights before differencing. | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_water.cpp:138 | R_WaterHeightMap | noinline | PINNED 1002c7b0: clamp by value -1, preserving unordered comparison behavior. | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/r_water.cpp:154 | R_WaterMipmaps | noinline | PINNED 1002c850: in-place luminance mips, including rectangular tails. | blocks LTCG inlining to keep an out-of-line copy | attribute; plausible as tidy source, not measured |
| gfx_d3d/rb_backend.cpp:755 | RB_AdvanceCmd | pragma |  | per-function optimizer switch for retail codegen | MSVC pragma; IW may have used it, not measured |
| gfx_d3d/rb_backend.cpp:821 | RB_Set2D | pragma |  | per-function optimizer switch for retail codegen | MSVC pragma; IW may have used it, not measured |
| gfx_d3d/rb_backend.cpp:1960 | RB_BlendSavedScreenCmd | dead-call | stand-in: dead call only sets this function's LTCG compile slot. | LTCG compile-slot / literal placement (owner-approved stand-in, 11-18) | needs the original call graph; not measured |
| gfx_d3d/rb_backend.cpp:2843 | RB_TestFillPass2D | pragma |  | per-function optimizer switch for retail codegen | MSVC pragma; IW may have used it, not measured |
| gfx_d3d/rb_backend.cpp:2895 | RB_Benchmark3D | pragma |  | per-function optimizer switch for retail codegen | MSVC pragma; IW may have used it, not measured |
| gfx_d3d/rb_light.cpp:467 | RB_AverageLightColors | dead-call | stand-in: dead call only sets this function's LTCG compile slot. | LTCG compile-slot / literal placement (owner-approved stand-in, 11-18) | needs the original call graph; not measured |
| gfx_d3d/rb_sky.cpp:213 | RB_SetTessQuad | pragma | PINNED 1003aed0: projected sun center, divided W and a fixed depth bias. | per-function optimizer switch for retail codegen | MSVC pragma; IW may have used it, not measured |
| gfx_d3d/rb_sky.cpp:218 | RB_TessSunBillboardDx7 | dead-call | stand-in: dead call only sets this function's LTCG compile slot. | LTCG compile-slot / literal placement (owner-approved stand-in, 11-18) | needs the original call graph; not measured |
| gfx_d3d/rb_sky.cpp:283 | RB_TessSunBillboard | pragma |  | per-function optimizer switch for retail codegen | MSVC pragma; IW may have used it, not measured |
| gfx_d3d/rb_tess.cpp:80 | - | pragma | Private name unconfirmed; PINNED 1003ee10/68 is an out-of-line two-pointer call. | per-function optimizer switch for retail codegen | MSVC pragma; IW may have used it, not measured |
| gfx_d3d/rb_tess.cpp:92 | RB_ParticleCloudOriginsMatch | pragma |  | per-function optimizer switch for retail codegen | MSVC pragma; IW may have used it, not measured |
| gfx_d3d/rb_tess.cpp:789 | RB_SetParticleCloudConstants | volatile |  | local codegen stand-in | not measured |
| gfx_d3d/rb_tess.cpp:790 | RB_SetParticleCloudConstants | volatile |  | local codegen stand-in | not measured |
| gfx_d3d/rb_tess.cpp:791 | RB_SetParticleCloudConstants | volatile |  | local codegen stand-in | not measured |
| jpeg-6b/jdhuff.c:369 | - | volatile |  | local codegen stand-in | not measured |

## Dead-call stand-ins: retail evidence

Why they exist: a dead call to a function that compiles later raises this function's LTCG compile level (lane E codegen rule), and c2 emits its float pool constants in first-user codegen order (KNOWLEDGE line 481). Each stand-in moves this function to the codegen slot that retail's .rdata pool order shows. Retail evidence = the float pool / literal layout in the retail dll, measured with the F-order oracle (TRIED 5243-5244, 5314).

| Site | Function | Dead call | Retail evidence |
|---|---|---|---|
| universal/com_math.cpp:2085 | SinSquaredDeg | vectosignedyaw | F-order oracle: com_math pool group order (TRIED 5243) |
| universal/com_math.cpp:2121 | RotationToYaw | YawVectors | pool group position, moved into retail's slot (TRIED 5241) |
| universal/com_math.cpp:2261 | InfinitePerspectiveMatrix | AngleVectors | same pool group as RotationToYaw (TRIED 5241, KNOWLEDGE 481) |
| gfx_d3d/r_bsp_load_obj.cpp:800 | R_ParseSunLight | R_LoadLightGridColors | F-order round 2/3, pool slot = retail (TRIED 5244) |
| gfx_d3d/r_dpvs.cpp:886 | R_ChopPortalWinding | R_FurthestPointOnWinding | TRIED 5244 |
| gfx_d3d/r_dpvs.cpp:1593 | R_VisitPortalsForCell | RB_TessOverflow | pool tail -0.125/0/2/0.0167 = retail, pool diff 35 -> 28 (TRIED 5314) |
| gfx_d3d/r_image.cpp:857 | R_ImageList_f | R_GetImageMemory | TRIED 5244 |
| gfx_d3d/r_material_load_obj.cpp:1007 | Material_CodeSamplerSource_r | address use | not a slot stand-in: keeps retail's plain cdecl (retail call sites push all args); see round 22 TRIED |
| gfx_d3d/r_material_load_obj.cpp:1167 | Material_ParseCodeConstantSource_r | address use | same: retail is cdecl with a tail jmp after the prologue; without it LTCG register params, 592 B (TRIED round 22) |
| gfx_d3d/r_scene.cpp:1160 | R_SetLodOrigin | R_InitFrameBuffer | TRIED 5244 |
| gfx_d3d/r_texturemem.cpp:94 | R_VideoMemory | R_DDEnumCallback(.., "NULL device") | retail keeps an unreferenced "NULL device" literal at 10197600; .text exact with it (TRIED 5366) |
| gfx_d3d/r_utils.cpp:117 | R_PickMaterial | R_ConvertColorToBytes | first-user pool slot (KNOWLEDGE 481) |
| gfx_d3d/r_utils.cpp:183 | FresnelTerm | R_IsBoundsOutsideView | TRIED 5244 |
| gfx_d3d/rb_backend.cpp:1960 | RB_BlendSavedScreenCmd | RB_TestFill | pool tail = retail (TRIED 5314) |
| gfx_d3d/rb_light.cpp:467 | RB_AverageLightColors | XSurfaceTransfer | without it slot #420, pool + 34 fns change, 1.3 -186; with it #1420 (KNOWLEDGE 483) |
| gfx_d3d/rb_sky.cpp:218 | RB_TessSunBillboardDx7 | RB_UpdateColor | TRIED 5244 |

Real-source form: the original likely had the extra call graph or a different TU order; none recovered. Line numbers in the evidence column point into docs/TRIED.md / docs/KNOWLEDGE.md as of 2026-12-02.
