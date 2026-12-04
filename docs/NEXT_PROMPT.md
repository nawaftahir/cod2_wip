gfx 1.3 (gfx_d3d_mp_x86_s.dll) to 100% without regressing 1.0. Tree: cod2_wip/.worktrees/gfx-l5, branch gfx/13-l5.
Start: 1.3 1853576 / 1855488 (99.897%), 1.0 1849485 / 1851392 (99.897%), HEAD 7b8c23770 (clean).
Read docs/NEXT_SESSION.md top section, KNOWLEDGE.md (lines 580+), TRIED.md rows from 2026-12-04. Grep TRIED before every try.
Silent, percentages only. Commit as Nawaf (git -c user.name=Nawaf -c user.email=nawaf@local), no trailer, never push.
Verify both try13.sh and try10.sh before a commit; never two builds at once; log every try with numbers, tagged (gfx-l5, Claude).

Tools:
- python3 ~/gfx_tools/g13/lab/rsw.py gfx-l5 FN VARIANTS.py: real-build sweep, prints "total fnlines | name" per variant.
  VARIANTS.py: F='file.cpp'; V=[('name',[(F,old,new),...]),...] (each old must be unique in the file).
- bash ~/gfx_tools/g13/try13.sh gfx-l5 FN / try10.sh gfx-l5: score; fnd.sh gfx-l5 FN side: diff (right column = retail).
- cd workspace/build/codex_boundsoutside_1016_13/release && python3 ~/gfx_tools/g13/fnrank13.py: differing fns, bytes.
- SLOTS=1 bash ~/gfx_tools/g13/ow/gfxow.sh TREE '?Mangled': stack packer dump; ~/gfx_tools/g13/slotmodel/walk.py replays it.

The lever that paid on 12-04 (+22 B): helper copy vs twin split. LTCG keeps an out-of-line copy of an inline helper
even when nothing calls it. If retail's copy and its inlined twins need different source, give the helper the copy's
body, spell the twins out at the call sites, keep one labelled `if (0) Helper(0, ...)` so the copy keeps retail's register
convention. Paid: R_BlendSkinPosition, R_LoadLightGridColors. Dead: R_CopyLightmap, R_DpvsPlaneSetDistAndSides,
RB_VirtualToSceneRadius, RB_SetSamplerFromArgument, R_OccluderBehindPlane (TRIED 12-04).

Start with:
1. Remaining unreferenced retail copies (TRIED 12-04 list) whose inlined twins sit in a residue fn: check each copy is
   exact, then diff the twin region in the caller. Order of terms is usually inert; operand-register and IV choices are not.
2. Compile-slot dead-call sweep on R_SkinSceneDObj (was mid-run, no result): if (0) R_ReleaseAllModels() /
   R_FinishLoadingModels() / R_UnlockSkinnedCache() / R_GetIgnorePrecacheErrors() before `const DObj *obj`.
   Its residue is 4 weight-4 stack slots packed in exact reverse of retail (needs obj -1 and boneMatrix -1 H ref).
3. Then fnrank13 top down: R_SkinSceneDObj 239, XSurfaceGetVerts 198, R_LoadLightmaps 178, R_SkinCachedVertices 120,
   R_LoadNodesAndLeafs 82, RB_GaussianFilterImage 81, R_LoadSurfaces 71, RB_TessSunBillboard 68. All are heavily
   tried (30-80 rows each); only try shapes TRIED does not list.
Agents only for a function whose cause is already written down (one agent, one cause, own worktree, ~45 min).
