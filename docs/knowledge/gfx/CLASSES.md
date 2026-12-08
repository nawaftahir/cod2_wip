# gfx 1.3 differing functions by mechanism (clean d1d2cf4f, 99.331%)

Auto-tagged by ~/gfx_tools/g13/mech13.py (run in the 1.3 release dir): LAYOUT = instruction count differs (blocks/size inside the slot), BRANCH = only jump targets, POOL = only float-constant addresses, SLOT = only esp offsets, PRIO = only register names, SCHED = same masked instructions in another order, MIXED = registers plus order/operands (mostly ARGREG/colouring + schedule).

```
# LAYOUT 27 fns 7112 B
# MIXED 30 fns 3330 B
# SCHED 39 fns 1481 B
# PRIO 19 fns 75 B
# POOL 16 fns 28 B
# SLOT 3 fns 23 B
```

| tag | diff B | addr | size | function | obj | insn delta |
|---|---|---|---|---|---|---|
| LAYOUT | 957 | 0x10001fb0 | 1568 | R_LoadLightmaps | r_bsp_load_obj.obj | 1 |
| LAYOUT | 769 | 0x10015d90 | 1696 | R_MarkFragments | r_marks.obj | -1 |
| LAYOUT | 650 | 0x10027d20 | 848 | R_DrawShadowCookies | r_shadowcookie.obj | 4 |
| LAYOUT | 441 | 0x1000f3a0 | 544 | Image_LoadWavelet | r_image_load_obj.obj | 1 |
| LAYOUT | 410 | 0x10004430 | 576 | R_LoadOccluders | r_bsp_load_obj.obj | -3 |
| LAYOUT | 384 | 0x1005f280 | 544 | FFT | fft.obj | -4 |
| LAYOUT | 374 | 0x1001fc70 | 768 | R_SkinSceneDObj | r_model.obj | 2 |
| LAYOUT | 331 | 0x1001f8f0 | 896 | R_SkinXModel | r_model.obj | 1 |
| LAYOUT | 329 | 0x1001ec80 | 416 | R_SkinXSurfaceBlendedDx7Sse | r_model.obj | 2 |
| LAYOUT | 328 | 0x100340f0 | 608 | RB_ExecuteRenderCommands | rb_backend.obj | -1 |
| LAYOUT | 257 | 0x1000c4d0 | 496 | R_DrawConsoleText | r_font.obj | 2 |
| LAYOUT | 247 | 0x10001bc0 | 624 | R_BuildLightmapMergability | r_bsp_load_obj.obj | -1 |
| LAYOUT | 234 | 0x1002f850 | 1248 | RB_RenderDrawSurfList | rb_backend.obj | -1 |
| LAYOUT | 205 | 0x10004170 | 400 | R_LoadPortals | r_bsp_load_obj.obj | -1 |
| LAYOUT | 177 | 0x1001eb20 | 352 | R_SkinXSurfaceBlended | r_model.obj | -2 |
| LAYOUT | 172 | 0x1001f230 | 208 | R_SkinXSurfaceSkinned | r_model.obj | 2 |
| LAYOUT | 166 | 0x10010180 | 800 | Image_GenerateCubemapFunction | r_image_load_obj.obj | -2 |
| LAYOUT | 127 | 0x1003eb00 | 368 | RB_UpdateViewportConstants | rb_state.obj | -3 |
| LAYOUT | 84 | 0x10031c10 | 1344 | RB_DrawLines3D | rb_backend.obj | -1 |
| LAYOUT | 73 | 0x100025d0 | 80 | R_LoadLightGridColors | r_bsp_load_obj.obj | 5 |
| LAYOUT | 71 | 0x100029c0 | 1008 | R_LoadSurfaces | r_bsp_load_obj.obj | -1 |
| LAYOUT | 68 | 0x10035660 | 544 | RB_GenerateGaussianFilterChain | rb_imagefilter.obj | -5 |
| LAYOUT | 60 | 0x1002a5f0 | 80 | R_AddStaticModelToCell | r_staticmodel_load_obj.obj | 2 |
| LAYOUT | 58 | 0x10009480 | 240 | R_AddStaticModelDirect | r_dpvs.obj | -1 |
| LAYOUT | 54 | 0x1002c7a0 | 208 | FresnelTerm | r_utils.obj | 1 |
| LAYOUT | 52 | 0x100187c0 | 352 | Material_ParseRuleSetCondition | r_material_load_obj.obj | -1 |
| LAYOUT | 34 | 0x10013960 | 208 | R_RecoverLostDevice | r_init.obj | -1 |
| MIXED | 488 | 0x1001e8e0 | 576 | R_SkinXSurfaceBlendedSse | r_model.obj | 0 |
| MIXED | 473 | 0x10027ac0 | 512 | R_CreateShadowCookie | r_shadowcookie.obj | 0 |
| MIXED | 352 | 0x10006da0 | 608 | R_ProjectPortal | r_dpvs.obj | 0 |
| MIXED | 200 | 0x1002d320 | 736 | XSurfaceGetVerts | r_xsurface.obj | 0 |
| MIXED | 175 | 0x10024a70 | 304 | R_AddXModelSurfaces | r_scene.obj | 0 |
| MIXED | 163 | 0x10012910 | 368 | R_CreateDevice | r_init.obj | 0 |
| MIXED | 162 | 0x10015040 | 224 | R_PointLightRanksBefore | r_light.obj | 0 |
| MIXED | 153 | 0x1000d6a0 | 512 | R_SetPicmip | r_image.obj | 0 |
| MIXED | 143 | 0x10009570 | 288 | R_AddStaticModelWithCull | r_dpvs.obj | 0 |
| MIXED | 141 | 0x1001f4a0 | 480 | R_PreSkinStaticSurface | r_model.obj | 0 |
| MIXED | 139 | 0x10003d40 | 416 | R_FinishLoadingAabbTrees_r | r_bsp_load_obj.obj | 0 |
| MIXED | 97 | 0x10023d10 | 464 | R_DumpSceneEntities | r_scene.obj | 0 |
| MIXED | 94 | 0x1003b520 | 592 | RB_TessSunBillboard | rb_sky.obj | 0 |
| MIXED | 82 | 0x10027980 | 320 | R_AddShadowReceivers | r_shadowcookie.obj | 0 |
| MIXED | 82 | 0x10004730 | 320 | R_LoadNodesAndLeafs | r_bsp_load_obj.obj | 0 |
| MIXED | 75 | 0x10041590 | 288 | RB_TessXModelSkinnedCached | rb_tess.obj | 0 |
| MIXED | 61 | 0x1002f030 | 624 | RB_StretchPicRotateCmd | rb_backend.obj | 0 |
| MIXED | 49 | 0x1001e470 | 320 | R_TransformRigidVertex | r_model.obj | 0 |
| MIXED | 33 | 0x1002a750 | 448 | R_StaticModelBounds | r_staticmodel_load_obj.obj | 0 |
| MIXED | 30 | 0x10040600 | 992 | RB_TessCylinderDx7 | rb_tess.obj | 0 |
| MIXED | 28 | 0x1001e5b0 | 160 | R_TransformRigidVertexDx7 | r_model.obj | 0 |
| MIXED | 23 | 0x10040210 | 1008 | RB_TessCylinder | rb_tess.obj | 0 |
| MIXED | 20 | 0x10021400 | 208 | R_InitFrameBackendData | r_rendercmds.obj | 0 |
| MIXED | 18 | 0x1003b770 | 416 | RB_SunSpriteScreenFraction | rb_sky.obj | 0 |
| MIXED | 10 | 0x1002ce90 | 240 | R_WatersEquivalent | r_water_load_obj.obj | 0 |
| MIXED | 10 | 0x10027930 | 80 | R_IsShadowReceiverOutside | r_shadowcookie.obj | 0 |
| MIXED | 8 | 0x10006900 | 672 | R_NearestPointOnWinding | r_dpvs.obj | 0 |
| MIXED | 8 | 0x10006660 | 672 | R_FurthestPointOnWinding | r_dpvs.obj | 0 |
| MIXED | 7 | 0x1005eb10 | 576 | Com_Filter | com_shared.obj | 0 |
| MIXED | 6 | 0x10027680 | 688 | R_SetShadowViewParms | r_shadowcookie.obj | 0 |
| POOL | 3 | 0x1003b910 | 160 | RB_TraceSunVisibility | rb_sky.obj | 0 |
| POOL | 3 | 0x10036d00 | 2848 | RB_FitDirectionalLight | rb_light.obj | 0 |
| POOL | 3 | 0x10036c10 | 240 | RB_AverageLightColors | rb_light.obj | 0 |
| POOL | 3 | 0x1002c530 | 560 | R_PickMaterial | r_utils.obj | 0 |
| POOL | 3 | 0x10011c40 | 544 | R_CreateParticleCloudBuffer | r_init.obj | 0 |
| POOL | 2 | 0x1003b9b0 | 512 | RB_QuerySunVisibility | rb_sky.obj | 0 |
| POOL | 2 | 0x1000d960 | 1072 | R_ImageList_f | r_image.obj | 0 |
| POOL | 1 | 0x10041060 | 160 | RB_TessRailCore | rb_tess.obj | 0 |
| POOL | 1 | 0x1003d0b0 | 1456 | RB_ChangeState_1 | rb_state.obj | 0 |
| POOL | 1 | 0x1002c8a0 | 272 | R_WaterHkt | r_water.obj | 0 |
| POOL | 1 | 0x10029fe0 | 1056 | R_SortGfxAabbTree | r_staticmodel_load_obj.obj | 0 |
| POOL | 1 | 0x100280f0 | 576 | R_PopulateCandidates | r_shadowcookie.obj | 0 |
| POOL | 1 | 0x10028070 | 128 | R_DrawShadowCookieOverlay | r_shadowcookie.obj | 0 |
| POOL | 1 | 0x1001aa20 | 272 | Material_LoadPassShader | r_material_load_obj.obj | 0 |
| POOL | 1 | 0x10011610 | 208 | R_StoreWindowSettings | r_init.obj | 0 |
| POOL | 1 | 0x1000a550 | 208 | R_SetupDpvsForDir | r_dpvs.obj | 0 |
| PRIO | 16 | 0x10008160 | 464 | R_AddAabbTreeSurfaces_r | r_dpvs.obj | 0 |
| PRIO | 11 | 0x10019c90 | 544 | Material_ParseCodeConstantSource_r | r_material_load_obj.obj | 0 |
| PRIO | 8 | 0x1001ab30 | 224 | Material_SetPassShaderArguments | r_material_load_obj.obj | 0 |
| PRIO | 6 | 0x10005c30 | 32 | R_DpvsPlaneSetDist | i | 0 |
| PRIO | 5 | 0x1003f3a0 | 480 | RB_TessPoly | rb_tess.obj | 0 |
| PRIO | 4 | 0x10039f80 | 1152 | RB_SetupPassDx7 | rb_shade.obj | 0 |
| PRIO | 4 | 0x10039dc0 | 80 | RB_SetSamplerFromArgument | rb_shade.obj | 0 |
| PRIO | 4 | 0x100398f0 | 368 | RB_SetPixelShaderArguments | rb_shade.obj | 0 |
| PRIO | 4 | 0x10036180 | 672 | RB_ShowLightVisCachePoints | rb_light.obj | 0 |
| PRIO | 2 | 0x10007a20 | 128 | R_IsOccluderOutsideView | r_dpvs.obj | 0 |
| PRIO | 2 | 0x10007430 | 1440 | R_PortalClipPlanes | r_dpvs.obj | 0 |
| PRIO | 2 | 0x10001e30 | 384 | R_CombineLightmapsForDx7 | r_bsp_load_obj.obj | 0 |
| PRIO | 1 | 0x1003f280 | 80 | RB_ParticleCloudOriginsMatch | rb_tess.obj | 0 |
| PRIO | 1 | 0x10026bd0 | 96 | R_CopyCubemapShot | r_screenshot.obj | 0 |
| PRIO | 1 | 0x1001f810 | 160 | R_SkinXModelCmd | r_model.obj | 0 |
| PRIO | 1 | 0x1001f720 | 144 | R_SkinRigidXModelCmd | r_model.obj | 0 |
| PRIO | 1 | 0x1001f6d0 | 80 | R_SkinXModelCmdSurface | r_model.obj | 0 |
| PRIO | 1 | 0x1001f680 | 80 | R_SkinXModelSurface | r_model.obj | 0 |
| PRIO | 1 | 0x1001ca00 | 176 | Material_CacheShaderText | r_material_load_obj.obj | 0 |
| SCHED | 257 | 0x1000de30 | 352 | R_DownsampleMipMapBilinear | r_image.obj | 0 |
| SCHED | 177 | 0x10007000 | 1072 | R_AddBevelPlanes | r_dpvs.obj | 0 |
| SCHED | 134 | 0x1002b1a0 | 816 | R_SkinCachedVertices | r_staticmodelcache.obj | 0 |
| SCHED | 91 | 0x10015790 | 416 | R_CellSurfaces | r_marks.obj | 0 |
| SCHED | 85 | 0x10035a20 | 176 | RB_GaussianFilterImage | rb_imagefilter.obj | 0 |
| SCHED | 48 | 0x1001af30 | 96 | Material_LoadPassSamplerDx7 | r_material_load_obj.obj | 0 |
| SCHED | 47 | 0x10025d90 | 368 | R_DownsamplePixelData | r_screenshot.obj | 0 |
| SCHED | 45 | 0x1003b330 | 496 | RB_TessSunBillboardDx7 | rb_sky.obj | 0 |
| SCHED | 40 | 0x100240b0 | 128 | R_AddModelRefEntity | r_scene.obj | 0 |
| SCHED | 37 | 0x10032d30 | 448 | RB_DrawTextQuad | rb_backend.obj | 0 |
| SCHED | 33 | 0x10035ad0 | 288 | RB_ApplyGlowFilter | rb_imagefilter.obj | 0 |
| SCHED | 33 | 0x10004890 | 1264 | R_LoadWorldInternal | r_bsp_load_obj.obj | 0 |
| SCHED | 32 | 0x1002b7d0 | 656 | R_SkinCachedVerticesDx7 | r_staticmodelcache.obj | 0 |
| SCHED | 31 | 0x10039e10 | 368 | RB_GetObjectiveColorDx7 | rb_shade.obj | 0 |
| SCHED | 29 | 0x1002bac0 | 256 | R_SkinStaticModelCachedCmd | r_staticmodelcache.obj | 0 |
| SCHED | 29 | 0x1002a640 | 272 | R_FilterStaticModelIntoCells_r | r_staticmodel_load_obj.obj | 0 |
| SCHED | 27 | 0x100080d0 | 144 | R_AddWorldSurfaceWithCull | r_dpvs.obj | 0 |
| SCHED | 26 | 0x1001ef70 | 144 | R_SkinXSurfaceRigid | r_model.obj | 0 |
| SCHED | 25 | 0x1002ca60 | 400 | R_WaterNormalMap | r_water.obj | 0 |
| SCHED | 25 | 0x1002ba60 | 96 | R_SkinCachedVerticesForRenderer | r_staticmodelcache.obj | 0 |
| SCHED | 22 | 0x1001cb40 | 288 | Material_PreloadShaderText | r_material_load_obj.obj | 0 |
| SCHED | 19 | 0x10008600 | 336 | R_FilterEntityIntoCells_r | r_dpvs.obj | 0 |
| SCHED | 18 | 0x100305f0 | 288 | RB_DrawFrameColorDebug | rb_backend.obj | 0 |
| SCHED | 18 | 0x1001a370 | 864 | Material_ParseShaderArguments | r_material_load_obj.obj | 0 |
| SCHED | 14 | 0x1002e080 | 64 | XSurfaceFreeBuffers | r_xsurface_load_obj.obj | 0 |
| SCHED | 14 | 0x1002df90 | 48 | XSurfaceFreeVertexBuffer | r_xsurface_load_obj.obj | 0 |
| SCHED | 13 | 0x1002fe00 | 192 | RB_SetShadowCookieCmd | rb_backend.obj | 0 |
| SCHED | 13 | 0x1001ee20 | 336 | R_SkinXSurfaceBlendedDx7 | r_model.obj | 0 |
| SCHED | 13 | 0x10006be0 | 448 | R_FrustumClipPlanes | r_dpvs.obj | 0 |
| SCHED | 12 | 0x1001e650 | 112 | R_BlendSkinPosition | r_model.obj | 0 |
| SCHED | 11 | 0x1003fb20 | 496 | RB_BuildSprite | rb_tess.obj | 0 |
| SCHED | 11 | 0x10005d70 | 368 | R_CreateOccluderEdgePlane | r_dpvs.obj | 0 |
| SCHED | 9 | 0x10010870 | 80 | Image_GenerateWaterColor | r_image_load_obj.obj | 0 |
| SCHED | 8 | 0x1002e130 | 176 | XModelUnoptimize | r_xsurface_load_obj.obj | 0 |
| SCHED | 8 | 0x1000c9f0 | 160 | Image_TrackFullscreenTexture | r_image.obj | 0 |
| SCHED | 8 | 0x10005c50 | 96 | R_DpvsPlaneSetDistAndSides | i | 0 |
| SCHED | 7 | 0x1002cc90 | 192 | R_WaterMipmaps | r_water.obj | 0 |
| SCHED | 6 | 0x1001e070 | 960 | R_XModelDebugAxes | r_model.obj | 0 |
| SCHED | 6 | 0x1001dc90 | 992 | R_XModelDebugBoxes | r_model.obj | 0 |
| SLOT | 15 | 0x100031b0 | 640 | R_LoadMiscModel | r_bsp_load_obj.obj | 0 |
| SLOT | 6 | 0x10015a20 | 496 | R_AddMarkFragment | r_marks.obj | 0 |
| SLOT | 2 | 0x1002f530 | 336 | RB_DrawRawSurface | rb_backend.obj | 0 |
