# gfx 1.0 next session: handoff + prompt

## Numbers (gfx/one a464d24f, release link, measured 11-25 late)

Same-offset 1,700,176 / 1,851,392 = 91.83%. Wrong bytes: 151,216.

| Region | Wrong bytes | What it is |
|---|---|---|
| .text game block 0x10001000-0x10028000 | 94,041 | mostly drift from ~14 open 16-byte size steps (docs/steps.txt) |
| .text game 0x10028000-0x10041db0 | 20,670 | unmatched fn bodies (regalloc/sched ties), few steps |
| .text libs | 2,078 | CRT/D3DX residue |
| .rdata | 24,431 | string order, PDB path record, data layout |
| .reloc | 9,339 | follows .text drift; closes with it |
| .data | 109 | .bss/.data placeholders (rgp 128 B early) |
| headers | 2 | timestamp/checksum-type fields |

.text 0x10a090 and .reloc 0x135dc are exact. Session 11-25 went 1,643,541 -> 1,700,176 (+56,635).

## Fastest path (in order)

1. Size steps in the game block (94 KB at stake). Each balanced fix shifts whole pages back on offset.
   Loop: agent finds a size fix with tuprobe -> park patch in ~/gfx_tools/measure/sz + POOL.txt ->
   `szgain.py` predicts (re-link gfx-one release first and delete /tmp/szgain.pkl, else stale) ->
   `W=<worktree> szset.sh <label> <patches>` builds -> land if .text/.reloc exact and release so rises.
   Open steps: FFT convention (r_water, two steps, +12-13 KB each with partners), R_ConvertSurfaceBones +16,
   R_GenerateSceneCommands +16 (0x17f, needs 0x181), stubs 10020b00/10020b40 (+16 each, no confirmed name),
   IncludeClass +32 (unlocks the two parked -48 material helpers), RB_SaveLightVisHistory -16.
   Parked: XModelReadSurface +16, RegisterBuiltinImages +16 (single-TU only: full link drops .text 16 B,
   find which fn moves), R_BuildShadowCookieList -16.
2. Reloc balance: a set off by one reloc loses 15-50 KB. RDSL patch adds one; check every set.
3. .rdata (24 KB): string order + data placement after .text settles.
4. Same-size unmatched fns last: most near-misses are compiler ties (Material_Register esi push,
   RB_ShowLightVisCachePoints reload swap, IntersectPlanes, R_XModelDebugAxes/Boxes); 7 big fns are
   already byte-identical, check why the scorer leaves them unmatched.

Pitfalls: tuprobe takes `r_water.cpp`, `universal/fft.cpp` (wrong path = TU silently from BASE);
tuprobe exits 0 on compile errors (check .obj time); per-label release scripts only.

## Estimate (not a promise)

Easy steps are used up; each remaining one is a hard register/convention fix. At this session's rate
(~4 balanced sets landed in ~3 h), expect several sessions to clear the game block, then .rdata.
Whole-file SHA needs every byte; the last 1% (ties, headers, rdata order) is the slowest part.

## Prompt to paste

```
Continue gfx 1.0 (gfx_d3d_mp_x86_s.dll) to whole-file SHA 4553b22d...f634f6 in
cod2_wip/.worktrees/gfx-one on gfx/one. Read docs/NEXT_PROMPT.md, docs/NEXT_SESSION.md,
docs/KNOWLEDGE.md, docs/TRIED.md first. State: release same-offset 1,700,176 / 1,851,392,
.text 0x10a090, .reloc 0x135dc exact. Method: size-step pool (agents park patches in
~/gfx_tools/measure/sz, I predict with szgain.py after re-linking release, build sets with
szset.sh, land only exact .text/.reloc with higher release so). Start with the FFT calling
convention (both r_water steps) and the IncludeClass +32 / stub owners, 4 agents max in own
worktrees, tuprobe only. Commit as Nawaf, no Co-Authored-By, never push without "push it".
Report release same-offset after every landed set.
```
