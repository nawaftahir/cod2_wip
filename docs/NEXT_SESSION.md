# Update 2026-12-02 00:10
Clean gfx/13 74507f42: 1.3 99.151% (1839742), 1.0 99.106% (1834839). XSurfaceGetVerts normal-pointer locals landed late (KNOWLEDGE 12-02). Landed this session: RB_RenderDrawSurfList zero regs,
Material_LoadPassVertexDecl exact, R_LoadSurfaces tangent VectorCopy (IV bias; KNOWLEDGE 12-02). Scratch harnesses that reproduce
our build: ~/cltest/ls (LoadSurfaces vertex loop), ~/cltest/oc (LoadOccluders, o4 = retail inner plane loop).
Open leads: R_LoadOccluders outer loop (retail enters by jmp, `in` biased +0xc to firstPortalVertex; keep the o4 inner form);
R_ProjectPortal (retail reloads x from the array, ours forwards via fst temp); Image_LoadWavelet pure colouring
(width eax/height ecx/levels edi). Dead this round: ShadowCookies bool first, AddPointToBounds2D, wavelet helper/header dims.

# Update 2026-12-01 (late)
Clean: 1.3 99.072% (1838266), 1.0 99.096% (1834658). Tools: ~/gfx_tools/cb13.sh (clean both), ~/gfx_tools/g13/ow/gfxow.sh TREE PREFIX
(c2 colour walk; GAIN=1/2; short prefix or the cave overflows), ~/gfx_tools/g13/inl/gfxinl.sh TREE FN (inline cost/site counts).
Symbol-count sweep dead: residue is deterministic source shape, not hash ties. Near leads: RB_RenderDrawSurfList if/else entity
decode gives retail loop regs, only the entry zero colour is off (TRIED 12-01); R_LoadLightmaps `short groupIndex` PINNED but needs
0x200 out of ebp first; R_SkinXSurfaceSkinned out-vs-boneOffset priority gap 0x12; VertexDecl needs a no-code x0.5 branch.

# Update 2026-12-01 (session 2)

Clean builds of gfx/13 HEAD: 1.3 99.067% (1838179), 1.0 99.092% (1834573); Material_LoadTechniqueDx9/Dx7 exact (strlen before passSize, name from array end). Start was 98.769 / 98.824.
Clean build both: `~/gfx_tools/cb13.sh <tree>` (prints 1.3 then 1.0; retries a wine flake once).
Fast probe: ~/gfx_tools/s26/probe.sh needs build.log made from the release link line (see TRIED, gfx-d/e notes).

Levers that paid today (details PINNED in KNOWLEDGE.md):
- Mac locals: drop pointer locals retail lacks (R_AddBevelPlanes, R_LoadSurfaces merge, R_DrawConsoleText shape).
- Typed pointer walk instead of volatile (XModelReadSurface exact: `blend = (XBlendInfo *)vertPtr; ...; vertPtr = (byte *)(blend + 1);`).
- int instead of bool for a flag kept across the fn (R_DrawShadowCookies size back).
- Block-scoped macro local shares a slot retail keeps apart: declare at fn scope (R_SkinCachedVertices*).
- Pointer-local declaration order picks the loop IV base (RB_DrawLines2D exact).
- Inverted `if (!weights) ++in; else {...}` gives retail's loop-head pad (Blended pair, volatile dropped).
- Double store kept via an alias pointer (RB_DrawLines3D, volatile dropped).
- Inline asm rounding instead of I_fround call cuts the stack-align level (material/image pad chain).
- Re-test entries that were dead from the pad chain: Material_Register now exact.

Open, biggest 1.3 diffs: R_LoadLightmaps, RB_RenderDrawSurfList, R_MarkFragments, R_LoadSurfaces,
R_DrawShadowCookies (save placement), R_CreateShadowCookie (pad has no level source in callees),
R_SkinXSurfaceBlendedSse (needs Skinned to keep out in edi), Material_LoadPassVertexDecl (loop not rotated +
2 pads, 576 vs 592), Material_FixupBinary, Image_LoadWavelet, R_LoadOccluders, FFT (volatile pa).
Still-needed stand-ins: noinline R_GetLumpElemCount/R_LoadCullGroupIndices/R_UpdateGfxEntityBounds/
R_SkinGfxEntity/R_RegisterModel; #pragma optimize("p") pairs (may be real per-file flags).

# gfx 1.0 + 1.3 next session (written 2026-11-30, evening)

One source tree builds both DLLs. Branch gfx/13 at .worktrees/gfx-13, not pushed. 1.3 code sits
behind `#if GFX_VERSION >= 13`. Real source: workspace/work/src/ (workspace/src/ is an old tree).

Scores (clean builds of 861a140b, same-offset vs retail): 1.0 98.824% (1829614), 1.3 98.769% (1832650).
Session start was 1.0 98.802%, 1.3 96.685%.

Unmerged at handoff: agents were still running on gfx/13-l1 (bsp/xsurface/water/staticmodel load)
and gfx/13-l4 (r_model, r_xsurface, r_scene). First thing: `git log gfx/13..gfx/13-l1` and
`..gfx/13-l4`, merge what paid, clean build both.

Build:
- 1.0: `GFXW=<tree>/workspace sh ~/gfx_tools/scripts/release.sh` (last line = bytes);
  percent: `python3 ~/gfx_tools/scripts/so13.py <dll> ~/cod2/test/dev/cod2_wip/binaries/windows/1.0/gfx_d3d_mp_x86_s.dll`
- 1.3: `GFXW=<tree>/workspace sh ~/gfx_tools/scripts/release13.sh`
- Clean = wipe workspace/build/codex_boundsoutside_1016*; files are root-owned, so remove them with
  `docker run --rm -v "$PWD:/w" --entrypoint sh <image from release.sh> -c "rm -rf /w/build/codex_boundsoutside_1016*"`.
- Never run two links at once in one tree. Changing an `#if` or a header does not rebuild objects.
  Delete the dll before trusting a score (failed links leave the old one).
- Ranking of differing fns (1.3): `cd workspace/build/codex_boundsoutside_1016_13/release && python3 ~/gfx_tools/g13/fnrank13.py`
  (diff bytes, addr, size, name, obj). 154 fns differ, 22.2 KB, all at retail addresses.
  .rdata/.reloc diffs follow from .text (reloc counts per page equal retail).
- Per-fn diff ~/gfx_tools/g13/fd13b.py MAP OURS RETAIL; frame scan ~/gfx_tools/g13/o2d/fscan.py.
- Mac symbols: ~/gfx_tools/measure/macshape.txt (SP demo STABS: locals, scopes, inlined helpers).
- Level dump (stack alignment): build/aln/link.rsp from the release link line:
  `docker run --rm --network none -v "$PWD:/w" -v "$PWD/work/src:/w/scratch/codex_boundsoutside_1016" -w /w <image> sh -c "make -n -f work/tools/release.mk IN_IMAGE=1 SRCDIR=scratch/codex_boundsoutside_1016 B=build/codex_boundsoutside_1016_02 DBG=1 release" > /tmp/mk.txt`,
  take the second `link.exe /nologo /DLL ...` command, join it, drop `wine .../link.exe` and the log tail,
  `\\` -> `\`, point /PDB /OUT /MAP at build\aln\aln.*, add /LIBPATH:Z:\psdk (1.3: _02 -> _13).
  Run `GFXW=$PWD sh ~/gfx_tools/g13/aln/alndbg13.sh <cmd>` with a copy of bulk2.cmd using
  `x /786432x 0xc00000` + `x /5767168x 0x4a00000` (~2200 nodes, ~15 min), then levels.py.

What paid today (rules in KNOWLEDGE.md / client-recon msvc71-c2.md):
- 1.3 RB_RenderDrawSurfList: in-loop depth-hack restore written in place (retail inlines it there) and
  the decal check as its own `if (...) { ignored = true; continue; }`: fixed the .reloc page,
  96.69% -> 98.75%.
- Retail out-of-line copy with no callers = a caller inlined it: call it in source.
  RB_FullScreenColoredFilter (+50 on 1.0), RB_SetSamplerFromArgument from RB_SetupPassDx7,
  Material_FinishLoadingTexdef from Material_FixupBinary (+64 both). Routing copies that have no
  retail pad changes nothing.
- Reuse a param instead of a new local (R_CopyLightmap matched); FFT shift = bitshave.
- Store order: R_CreateOccluderEdgePlane dist before frontal, dist via DotProduct.
- RB_StretchPicRotateCmd: truncate vertex to unsigned short after FastSinCos (+112).
- 1.3 RB_ExecuteRenderCommands: `touchImages = dx.deviceLost` (1.3 only; costs 1.0).

Open leads, best first:
1. Stack-alignment pads that differ, now with a working level dump:
   - Image_LoadLightmapWeights L7 -> Image_LoadBuiltin -> Image_Register -> Material_FixupBinary ->
     Material_LoadBinary -> Material_Register -> R_GetConsoleIcon/R_LoadFont: ours pads FixupBinary
     (0x4c vs 0x48), Material_Init, R_GetConsoleIcon; retail does not. Retail does not cut the chain
     at any edge checked. Once fixed, the `#pragma optimize("s")`/volatile stand-ins in the material
     loader can go.
   - R_CreateShadowCookie: retail pads (sub esp,8), ours not. No callee can carry the level; hypothesis
     = c2 root visit order (R_AddRefEntityToScene vs R_RenderScene reach R_SkinXModel first). Decode
     the root list order at 0x1087f4b4. Land with `cookie->shadowViewParms = R_AllocViewParms()`
     (bytes match, but alone it is 5 B short and drifts).
   - 1.0 fscan: 24 fns with 4-byte frame diffs (list in TRIED.md 11-30 l2 entry).
2. RB_DrawLines2D: retail steps its loop pointer via `&verts[2i].color` (+0xc), ours via
   `verts[2i+1].xyz[2]` (+0x18): most of its diff.
3. R_LoadPortals: plane copy through `portals[index].plane`, sides via `&out->plane` + Vec3Cross gives
   retail's read-back; still needs side stores in retail order (side1, side0, side2; side0 in edx)
   and `and al,0xc`.
4. RB_RenderDrawSurfList remaining: setne/test vs plain test/je into ignored block; entityIndex/lightmap
   in ebx/ebp swapped.
5. .rdata float pool: SetupDpvsForDir 0.125 slot (first user R_ProjectPortal compiled in pass 2 due to
   inlined Vector2Copy); R_ImageList_f 10.0 vs 1/1024 swap (try double constant).
6. Biggest same-size fns (RA/scheduling): R_LoadLightmaps, R_PortalClipPlanes, XModelReadSurface,
   R_LoadSurfaces, R_DrawShadowCookies, R_SkinXModel, R_MarkFragments.

Dead (do not repeat): TRIED.md 11-28..11-30. Any change that shrinks or grows a fn drifts everything
after it (1.3 falls to ~44-50%): keep sizes fixed unless the fn reaches retail size.
Disk: D: holds the WSL disk and is nearly full; wipe merged build dirs and finished worktrees.## Update 2026-12-02 pause: 1.3 99.172%, 1.0 99.116% (clean cb13 on c962459d). Owner: 1.3 only until 100%.

- PAID after c30866fb: RB_SetIndexData 1.3 flags read ->used (exact); RB_RenderThread data as a function-local static (exact, .data diff 0).
- Next lead: RB_TessSunBillboard (155): retail sums the projected rows as row0*m[0] first, ours row2 first (operand pairs
  0x10981bf0/0x10981c10 swapped); frame 0x64 vs ours 0x5c. Try the naming lever / VectorCopy / matrix local.

## Update 2026-12-02 late: 1.3 99.162%, 1.0 99.116% (clean cb13 on c30866fb)

- PAID: shared universal code copied verbatim from the SHA-verified client (cod2engine/archive/mp-1.3/src/universal):
  RotatePointAroundVector, MatrixMultiply43, VectorRotate, MatrixRotationX, IntersectPlanes all exact; I_sel as the
  client ternary (R_WaterMipmaps 52 -> 7). RB_TessSunBillboardDx7 VectorCopy (+4).
- Not paid: client Com_Filter (worse), client I_clamp (size change), FloatAsInt by reference (retail strings show the
  pointer form). Helper-form sweep results in TRIED 2026-12-02.
- Next: any fn shared with the client/server source is checked against that text first; scan is done for universal/,
  remaining work is gfx-only code.


