# gfx 1.0 next session (written 2026-11-29)

Tree: gfx/one at .worktrees/gfx-one, HEAD 1a11c4aa, not pushed. Release build 1,828,928 / 1,851,392
(98.787%), .text exact 0x10a090. The 11-28 session went 98.765% -> 98.787% in ~6 h: too slow.

Measure: `sh ~/gfx_tools/scripts/release.sh` then `python3 ~/gfx_tools/scripts/so.py
build/codex_boundsoutside_1016_02/release/gfx_d3d_mp_x86_s.dll`; one fn: `/tmp/pr.sh SYM TU VA` or
`gfx_fdiff.py DLL VA VA`. `make check` needs DXSDK (CI only).

What paid on 11-28 (KNOWLEDGE.md has the rules):
- Param order of static/noinline helpers with 4+ params (LTCG custom convention follows declaration
  order): R_AddDrawSurf +232, R_TransformRigidVertex(+Dx7) ~+120, small ones. Sweep tool
  `/tmp/psweep.py FUNC FILES...` (release build per order; probe builds fail on cross-TU signature
  changes). Converged: every 4+ param helper with an unmatched caller is swept (TRIED.md 11-28/29).
- `4 *` instead of `<< 2` in byte packing (RB_PackGridKey exact).
- Inlined bool helper as `if (x) return true; return false;` (R_GenerateSceneCommands exact).

Dead (do not repeat): operand swaps, term-order permutations, pointer-local naming, decl order,
bool if-form elsewhere, dozens of per-function spelling probes. Residue is LTCG register colouring,
stack-slot order and scheduling ties.

Next, change approach (cheap single-function probing is exhausted):
1. Run two lines in parallel: a second worktree off gfx/one so builds never queue.
2. Biggest blocks first (w28 list: R_LoadSurfaces 286, R_LoadLightmaps 264, R_SkinXSurfaceBlendedSse 174,
   RB_RenderDrawSurfList 169, R_MarkFragments 167, R_PortalClipPlanes 148, XSurfaceGetVerts 129):
   transcribe from opencod2/Mac STABS/KisakCOD shape (locals, inline scopes, loop form) instead of
   tweaking ours.
3. Client levers not yet used here: value into its own local before a call, dead early reference to
   flip imul/scratch order, Kisak loop shapes for site counts (client-recon skill catalogue).
4. A sweep of R_SkinXSurface{Rigid,RigidDx7,Blended,BlendedDx7,Skinned} was left running at
   session end; check `git status` is clean and /tmp/pz_*.out for a score > 1,828,928.
