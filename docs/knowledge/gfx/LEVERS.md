# gfx c2 levers (one page)

Read this page, not all of KNOWLEDGE.md (200 KB) or TRIED.md (1.1 MB). For a function, `grep -n FN docs/KNOWLEDGE.md docs/TRIED.md`.
State 2026-12-05 end: gfx/13-l5 dfb943ffe, 1.3 1854328 (99.938%), 1.0 1850242 (99.938%).

## Levers that paid (real C, same machine code elsewhere)

| Lever | What it moves | Paid on |
|---|---|---|
| Symbol id = first IL reference, not declaration. Dead init `T x = 0;` earlier, or a moved first use | user-local ids -> x87 term order, fld role | R_WaterNormalMap, RB_DrawLines3D (`transform = 0`), R_LoadLightmaps (`int row = 0`) |
| Pointer local used 3+ times keeps its own base in the burst walk (id<<5 hash); final symbol stays param-based. Single-use locals vanish. Each element needs one param-based use | loop-pass burst ids | both R_TransformRigidVertex, R_SkinCachedVertices row 0, R_LoadPortals, R_CreateOccluderEdgePlane (store-only alias) |
| Local TYPE (`unsigned short vertex`) and one flat sum instead of a `+=` chain | single burst entries | RB_DrawTextQuad exact |
| Redundant paren layers: each layer around a binary expr = one zero-code scheduler node; the COUNT matters (2 and 4 can be base, 3 exact) | x87 schedule | R_SetShadowViewParms (3), R_StaticModelBounds / RB_DrawLines3D (4), rb_sky rows (0) |
| Static callee parameter order = argument copy creation order (reverse) | arg move order on a scheduler tie | RB_DrawSurfTechnique -> RB_RenderDrawSurfList exact |
| Mask/shift inside each ternary arm instead of outside splits a web | colour worklist n3 order | RB_RenderDrawSurfList |
| Disp-0 pointer local (`byte *pixels = targa + 18`) | address term key | R_CopyCubemapShot |
| Statement swap of independent assignments | first-reference ids | R_DownsamplePixelData, R_BuildLightmapMergability |

## Rules (PINNED)
- x87 operand order and fld role = one merge sort, larger key first; product key need<<24|nodes<<16|((k0+2*k1+0x30)&0xffff); final-key ties keep first-pass order.
- Burst walk: outside loops starts at 0x100, walks tuples in order; new op 1, store 1, addressed load 3, disp-0 load 2, 0x269 node 1, seen 0, call args last-first. Loops get own segments; derived addresses walked backwards.
- Commutative operand order in source, paren layers and casts do NOT stop CSE and are inert for roles.
- Colour: worklist by n3 highest first, tie by [node+0x44]. Stack packer: list sorted by weight (H refs after colouring); only order within a weight group is free, set by spill/reload positions, not ids.
- Scheduler: one pass after RA; prio = height + successors + 32 load + 1 store; tie = block creation order.

## Dead ends (do not repeat)
Blind sweeps over all differing fns: single/double/triple/4/5-layer parens, statement swaps/moves, ternary<->if, arm swaps, `op=` spelling, operand swaps, dead inits, hoists to every position. ~6000 builds today for ~60 B. Unused locals and dead reads never move ids.

## Open, per fn (bytes): what retail needs
- R_SkinSceneDObj 239: boneMatrix one fewer H ref (weight 2) while still loaded in both arms; retail = variant A (debug fed loopObj).
- R_LoadLightmaps 174: three identical `(high<<20)*wide` imuls NOT merged (one shl, 3 copies). c2 unroll+CSE in 107d6bc9 merges every tried form; find a shape unrolled after that pass.
- R_SkinCachedVertices 120: row 0 re-made axis+24 needs +-1 id; normal block needs a normalAxis[0][0] read before it.
- R_LoadNodesAndLeafs 64: leaf IV temp must colour esi (copy relation to out's web).
- R_BuildLightmapMergability 50, R_LoadSurfaces 33: instruction selection / stack slots.
- R_CellSurfaces 45: cullGroupIndex register piece spans the bounds chain; continue edges must land on its reload.
- R_DrawShadowCookies 40: 0.5f stored as immediates (retail) vs register; stand-in in place.
- R_DownsamplePixelData 40: frac/newSize web needs <= 5 refs (n3 below 0xe8).
- RB_DrawLines3D 35, R_StaticModelBounds 10, R_FrustumClipPlanes 13, RB_TessSunBillboard 6: single-id shifts that no tried form isolates.
- R_RecoverLostDevice 34: retail 7 B pad = an aligned join; R_InitFrameBackendData 20, R_LoadPortals 4, Image_GenerateWaterColor 9: scheduler ties.
- .rdata 4 + RB_TessCylinder(Dx7)/R_ImageList_f/Material_LoadPassShader: float pool 10.0 vs 1/1024 = LTCG compile order.
