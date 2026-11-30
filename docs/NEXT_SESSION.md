# gfx 1.0 + 1.3 next session (written 2026-11-30)

One source tree builds both DLLs. Branch gfx/13 at .worktrees/gfx-13 (gfx/one fast-forwards to it),
not pushed. 1.3 code sits behind `#if GFX_VERSION >= 13`.

Scores (clean builds, same-offset vs retail): 1.0 98.802% (1829244), 1.3 96.685% (1793978); HEAD 57729bc3 + this doc.

Build:
- 1.0: `GFXW=<tree>/workspace sh ~/gfx_tools/scripts/release.sh` (last line = bytes)
- 1.3: `rm -rf workspace/build/codex_boundsoutside_1016_13; GFXW=<tree>/workspace sh ~/gfx_tools/scripts/release13.sh`
- Never run both links at once in one tree. Changing an `#if` or a header does not rebuild objects:
  wipe the build dir. Delete the dll before trusting a score (failed links leave the old one).
- Per-function diff: ~/gfx_tools/g13/fd13b.py MAP OURS RETAIL [cutoff]; frame scan
  ~/gfx_tools/g13/o2d/fscan.py; level dump ~/gfx_tools/g13/aln/ (alndbg13.sh + levels.py, bulk2.cmd
  for 1.0, ~6 min).
- 1.0 level dump needs build/aln/link.rsp (not in git; rebuild after a release build so objs + .exp exist):
  `docker run --rm --network none -v "$PWD:/w" -v "$PWD/work/src:/w/scratch/codex_boundsoutside_1016" -w /w <image from release.sh> sh -c "make -n -f work/tools/release.mk IN_IMAGE=1 SRCDIR=scratch/codex_boundsoutside_1016 B=build/codex_boundsoutside_1016_02 DBG=1 release" > /tmp/mk.txt`
  then take the second `link.exe /nologo /DLL ...` command (3 lines), join them, drop `wine .../link.exe` and the
  `> ...log` tail, turn `\\` into `\`, and point /PDB /OUT /MAP at build\aln\aln.{pdb,dll,map}; add /LIBPATH:Z:\psdk.
  Run from workspace/: `GFXW=$PWD sh ~/gfx_tools/g13/aln/alndbg13.sh ~/gfx_tools/g13/aln/bulk2.cmd`, then
  `mkdir -p build/c2s; cp ~/gfx_tools/g13/aln/memparse.py build/c2s/; python3 ~/gfx_tools/g13/aln/levels.py build/aln/aln.out`.
  bulk2.cmd misses the 1.0 edge lists; use a copy with `x /786432x 0xc00000` + `x /5767168x 0x4a00000` (~2200 nodes, ~15 min).

What paid on 11-30 (KNOWLEDGE.md + client-recon msvc71-c2.md have the rules):
- c2 stack-alignment level pass decoded. Levels add per call site; level-7 roots get `and esp,-8`,
  callers in between get 4-byte pads; address-taken and varargs callees add nothing; a leaf
  self-aligns only when no level-7 root reaches it.
- 1.3: R_WaterNormalMap rounds with inline asm (3 blocks) instead of 3 I_fround calls. This removed
  the call edge that made the whole backend align: 1.3 went 51% -> 96.7%.
- 1.3: RB_RenderDrawSurfList keeps a function-scope `nextDepth` (retail size, no drift after it).
- 1.0: a retail out-of-line copy with no callers but a pad means a caller inlined it. Call it in the
  source instead of open-coding (R_AddWorldSurfacesAndSky, +23).

Open leads, best first:
1. 1.3 .reloc is 62% same: reloc page 0x2f000 has 2 relocs fewer than retail, shifting the rest
   (~39 KB). Cause: retail inlines RB_SetDepthHackNearClip at the in-loop site of
   RB_RenderDrawSurfList (1002fc16). Writing the body out there gives the relocs but re-colours the
   function (+16 B). Next: keep that form and get ebp=entityIndex, ebx=lightmap back via statement
   order in the sort-decode block. TRIED.md has the try.
2. 1.0: RB_FullScreenColoredFilter has the same "pad but no caller" pattern. Route the glare/blind
   draw (rb_sky) and the feedback-blend and shell-shock draws (rb_backend) through it. Also check pads
   only in ours (Material_Init, R_GetConsoleIcon) and only in retail (RB_SetSamplerFromArgument,
   R_CreateShadowCookie) with a level dump.
3. Shared residue (same diff in both versions, so one fix pays twice): R_LoadLightmaps,
   R_PortalClipPlanes, XModelReadSurface, R_MarkFragments, FFT, RB_StretchPicRotateCmd,
   RB_DrawTextInSpace, RB_DrawLines3D. Test every fix on both builds.
4. 1.3 near-misses: R_WaterNormalMap (7 lines: water->N load order, one add), R_CreateDevice (one
   lea/mov), RB_SetIndexData (late ebx save, split `used += bytes`), R_PreSkinStaticSurface (direct
   add into backEndData+0x217c80; the `+=` form tried and lost).

Dead (do not repeat): see TRIED.md 11-28..11-30. Param sweeps are exhausted on 1.0; a global pointer
to I_fround is a stand-in, not source.
