gfx 1.3 (gfx_d3d_mp_x86_s.dll) to 100% without regressing 1.0. Tree: cod2_wip/.worktrees/gfx-l5, branch gfx/13-l5.
Start: 1.3 1853876 (99.913%), 1.0 1849785 (99.913%), HEAD 3e0531ff8 (clean). 65 fns / ~1.6 KB of .text left.
Read KNOWLEDGE.md lines 590+ (12-04/05 c2 rules) and TRIED.md rows from 2026-12-04/05. Grep TRIED before every try;
never repeat a logged form. Silent, percentages only. Commit as Nawaf (git -c user.name=Nawaf -c user.email=nawaf@local),
no trailer, never push. Verify try13.sh AND try10.sh before a commit. Log every try with numbers, tagged (gfx-l5, Claude).

## Tools
- try13.sh / try10.sh TREE [FN]: score. fnd.sh TREE FN side: diff (right = retail). fnrank13.py (run in the release dir).
- lab/rsw.py TREE FN VARIANTS.py: real-build sweep. V=[(tag,[(file,old,new[, 'all'])])]. Restores source at the end.
  Stop a sweep with `kill -INT <python pid>` (it restores in finally); never pkill -f a pattern your own shell contains.
- Four build trees: gfx-l5 (main) + gfx-m1/m2/m3 (branches gfx/13-m1..m3, reset them to gfx/13-l5 before use). Split a
  sweep's V list 4 ways and run one rsw per tree (~1 min per variant each): 362 variants took ~1.5 h.
- c2 hooks (all under `flock /tmp/gfx_c2tool.lock`, need a finished try13 build in the tree):
  ow/gfxow.sh (SLOTS/CHAIN/GAIN=2 colour walk), ow/gfxsch.sh (scheduler), ow/gfx-b/gfxpk.sh (local picks),
  ow/gfx-m3/gfxpm.sh TREE PREFIX K SHIFT (pick shift), ow/gfx-m3/gfxcost.sh (colour chooser costs),
  ow/gfx-m2/gfxph.sh + phk.py + scan.sh (tuple dumps per optimizer phase, x87 term-order keys and symbol ids),
  ow/gfxowh.sh (H ref origins). Agent brief: cod2_wip/.worktrees/GFX_C2_BRIEF.md (update its base numbers).

## Levers that paid 12-04/05 (+142 B 1.3). Apply each to every residue fn not yet covered.
1. Macro parentheses (c2 keeps redundant parens as IL node 0x269): `FastSinCos((x * 0.017453292f), ...)`
   (RB_BuildSprite, RB_StretchPicRotateCmd), `I_fround(((a + b) * 0.5f))`, `first = (DotProduct(..) + plane[3]);`
   (R_Nearest/FurthestPointOnWinding exact). Swept so far: computed call args (150) and assignment RHS (362) in
   differing fns. NOT yet swept: parens around compare operands / if conditions, return expressions, array index
   expressions, ternary arms, subexpressions inside a sum (pairs), and on pairs of sites (sites can cancel each other:
   first+last together = 0).
2. Size local before an alloc: `int size = n * sizeof(T); Hunk_AllocInternal(size);` (R_LoadNodesAndLeafs, R_LoadSurfaces
   sky). All other alloc sizes in differing fns were tried.
3. Single-use local folded into its use, in parens (RB_BuildSprite). Generator idea in TRIED 12-04.
4. x87 term order = c2 sort key from symbol ids (KNOWLEDGE, gfx-m2): ids are per function (params last-to-first, then
   locals in first-IL-reference order). Moving the FIRST READ of a user symbol shifts its id: XSurfaceGetVerts exact by
   reading `v` before `boneOffset`. Works only when the tied load's base is a user symbol; ties on loop-optimizer address
   symbols (ids >= 0x100) need lever 6.
5. Function-scope anonymous union where Mac STABS show `$_N:Tt=u4` (XSurfaceGetVerts). No other differing fn has one.

## Open mechanism leads (agent-sized, ~60 min each)
6. Loop-optimizer address-symbol burst (gfx-m2): ids come in (load, IV) pairs from 0x107615c6. One extra or missing
   creation before the run flips every tie in it. Find which source tuple each creation comes from (hook is built),
   then a source form adding or dropping one 0x263 load temp. Targets: R_AddBevelPlanes (coeff 0x60b needs +1),
   R_IsOccluderOutsideView, R_SkinCachedVertices, R_TransformRigidVertex(Dx7), RB_DrawLines3D, R_PortalClipPlanes.
7. Induction-pointer rebase (gfx-m3): R_LoadNodesAndLeafs leaf loop needs out+0xc updated in place (retail
   `add esi,0xc`); find where c2 emits op 0x12 `new = iv + off` and when it reuses the IV. Worth ~20 lines. Same
   pick-shift scan for R_CellSurfaces: K2 S8 fixes the inner loop.
8. R_SkinSceneDObj (239 B): its slot order comes from colouring (H refs = spill stores and reloads left after
   colouring, gfx-m1). It needs boneMatrix at weight 2. Find why retail spills boneMatrix less (GAIN=2 + gfxcost).
9. RB_GaussianFilterImage: the radius chain's heights decide the idle cycle where retail drops the 0xb store (TRIED).
Agents pay only with a concrete lead: one cause per agent, its own tree, merge their commits via cherry-pick.
