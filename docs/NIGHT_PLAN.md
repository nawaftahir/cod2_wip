# gfx 1.3 night push to 100% (owner goal, 1.3 only)

Base: gfx/13 d39be9f0, clean 1.3 99.172% (.text 14928 B in 141 fns, .rdata 89 B, .data 0).
100% = whole file SHA-256 identical to retail 1.3. 1.0 gets the edits ported afterwards.

## Lanes (each owns whole source files; never edit another lane's file)

| Lane | Worktree / branch | Files | Top fns (diff B) |
|---|---|---|---|
| A | gfx-a / night/a | r_bsp_load_obj.cpp | R_LoadLightmaps 1103, R_LoadSurfaces 603, R_LoadOccluders 413, R_BuildLightmapMergability 247, R_LoadPortals 222, R_LoadWorldInternal 176 |
| B | gfx-b / night/b | r_model.cpp, r_xsurface.cpp, r_xsurface_load_obj.cpp, r_scene.cpp | BlendedSse 488, R_SkinSceneDObj 390, R_SkinXModel 347, BlendedDx7Sse 342, Blended 288, R_PreSkinXSurface 195, XSurfaceGetVerts 200, R_AddXModelSurfaces 175, Skinned 154, XSurfaceOptimizeRigid 150 |
| C | gfx-c / night/c | r_shadowcookie.cpp, r_marks.cpp, r_dpvs.cpp, r_staticmodel_load_obj.cpp, r_light.cpp | R_MarkFragments 769, R_DrawShadowCookies 651, R_CreateShadowCookie 488, R_ProjectPortal 352, R_AddBevelPlanes 231, R_StaticModelBounds 202, R_PointLightRanksBefore 165, R_AddStaticModelWithCull 143 |
| D | gfx-e / night/d | r_image_load_obj.cpp, r_image.cpp, r_material_load_obj.cpp, fft.cpp, r_font.cpp, r_screenshot.cpp | Image_LoadWavelet 441, Material_FixupBinary 394, FFT 384, R_GetConsoleIcon 276, Image_GenerateCubemapFunction 258, R_DownsampleMipMapBilinear 257, R_DrawConsoleText 257, R_DownsamplePixelData 177, R_SetPicmip 153 |
| me | gfx-d / night/me | rb_*.cpp, r_init.cpp, everything else | RB_ExecuteRenderCommands 328, RB_RenderDrawSurfList 234, RB_TessCylinderDx7 163, R_CreateDevice 163, RB_TessSunBillboard 155, RB_GaussianFilterImage 152, small tail, .rdata pool |

## Tools (parallel-safe)

- `bash ~/gfx_tools/g13/m13.sh gfx-X Fn1 Fn2` : build, score, each fn's diff bytes, changes vs base.
- `bash ~/gfx_tools/g13/fnd.sh gfx-X Fn side` : one-fn side-by-side vs retail (`<<` marks diffs).
- Scratch compiler (seconds, no link): ~/cltest/<dir>/cc.sh (see ~/cltest/ls). Loops reproduce; scheduling may not.
- c2 colour walk: client-1.3/tools/c2opwalk13.sh (see client-recon skill, KNOWLEDGE 17).

## Accept rule (every edit)

1. One cause per build. Keep it only if the target fn's diff drops AND the total score does not drop.
2. A size change shows as the score falling to ~40-55%: reject at once (fn size must stay retail).
3. Commit kept edits on the lane branch (identity Nawaf, short message, no Co-Authored-By).
4. Log every try (kept or not) as one line in docs/TRIED.md; a confirmed cause goes in docs/KNOWLEDGE.md (PINNED).
5. Read docs/TRIED.md rows for a fn before touching it; skip forms already tried.
6. Real source only: no byte arrays, no new asm, no unlabelled stand-ins.

## Levers that paid (try these first, in order)

1. Text from a SHA-identical sibling: client/server source for shared code, the sibling fn in the same TU for twins (RB_SetIndexData took RB_SetVertexData's `->used` form).
2. Data placement: a retail address in the .bss tail (0x109be65c..) = function-local static.
3. Helper call instead of open-coded math (VectorCopy, I_sel ternary), but only where the retail shape fits (VectorCopy on 2+ triples unrolls x4).
4. New pointer local to rename loads (`const float *normal = vert->normal;`): moves x87 order/registers.
5. Statement/declaration scope (block-scoped locals change slot packing), loop shape (do/while vs for, index vs pointer walk).
6. Re-read reload-vs-forward: removing a pointer local can restore retail's reload (R_LoadPortals).

## Merge protocol (me)

Lane branches merge into gfx/13 one at a time; after each, `sh ~/gfx_tools/cb13.sh <gfx-13>` must not drop the 1.3 score.
After a merge, every lane does `git merge gfx/13` before its next build, and ~/gfx_fr_base.txt is refreshed from gfx-13.
