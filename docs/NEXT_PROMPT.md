gfx 1.3 (gfx_d3d_mp_x86_s.dll) to 100%, then backport to 1.0. Tree: cod2_wip/.worktrees/gfx-13, branch gfx/13.
Start: 1.3 99.072%, 1.0 99.096% (clean, 74a17a0f). Read docs/NEXT_SESSION.md top two sections, KNOWLEDGE.md, TRIED.md
(12-01 rows), skill client-recon + reference/msvc71-c2.md. Silent, percentages only, commit as Nawaf, no trailer, never push.

Rule for this session: explain the cause first, then fix it. No source spelling without a compiler log that says why.
The residue is deterministic per-function source shape (symbol-count sweep 12-01: hash ties ruled out).

Tools (1.3 release build must exist in the tree):
- ~/gfx_tools/cb13.sh TREE: clean build both, prints 1.3 then 1.0 score.
- ~/gfx_tools/g13/ow/gfxow.sh TREE PREFIX: c2 colour walk (GAIN=1 pop order/priority, GAIN=2 per-block score). Short prefix.
- ~/gfx_tools/g13/inl/gfxinl.sh TREE FN: per call site inline decision, cost, site count.
- cd workspace/build/codex_boundsoutside_1016_13/release && python3 ~/gfx_tools/g13/fnrank13.py: differing fns.

Per function, in order:
1. Log ours (gfxow GAIN=0 for node->variable names, then GAIN=1/2) and read retail's code at the same address.
2. Write down the exact cause: which node gets which register and why (priority numbers), or which call inlines and why (count).
3. Change the source only where that cause says; one build per change. Keep the fn at retail size.
4. Record the cause in KNOWLEDGE.md (PINNED) even if the fix fails; add general rules to msvc71-c2.md.

Start immediately with these four, closest first:
1. RB_RenderDrawSurfList (rb_backend.cpp, 1.3 gate): apply probe A (entityIndex via if/else, TRIED 12-01): loop registers then
   match retail; only the entry zero goes to ebx (retail esi, shares actualTechnique) and the nextDepth/materialTime zero to esi
   (retail edi). Map probe A's nodes with GAIN=0 then GAIN=2, find why the zero shares lightmap's register, fix that.
2. R_LoadLightmaps (r_bsp_load_obj.cpp): `short groupIndex` is PINNED retail but leaves the fn 16 B short, because c2 holds
   0x200 in ebp (shared by six 512 stores and Hunk_AllocInternal(0x200)) so `load` goes to ebx. Log why 0x200 gets a colour node,
   remove that cause, then add `short groupIndex`.
3. R_SkinXSurfaceSkinned (r_model.cpp): with the BlendedSse index loop, `out` (node priority 0x2a) colours before boneOffset
   (0x18) and takes ecx; retail builds out in edi. Use GAIN=2 to see which blocks feed out's 0x2a and cut them.
4. Material_LoadPassVertexDecl (r_material_load_obj.cpp): at 592 B now via `|| !*token` (one extra cmp/je that retail lacks).
   Retail needs one x0.5 branch above the first MatchToken(".") that emits no code. Use gfxinl.sh to test candidates.
Then the rest of fnrank13 top down with the same method. Merge each win into gfx/13 after a clean cb13 build.
Agents only for a function whose cause is already written down (one agent, one cause, own worktree, ~60 min).
