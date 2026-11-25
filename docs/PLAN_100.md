# gfx 1.0 plan to 100% (written 2026-11-25)

Start: gfx/one, so 1,613,320 / 1,851,392, game 1,700 / 2,123, .text 0x10a090, .reloc 0x135dc.
Read NEXT_SESSION.md, KNOWLEDGE.md and TRIED.md first. Every lane gets its own worktree
(`git worktree add .worktrees/gfx-<lane> -b gfx/<lane> gfx/one`) and merges gfx/one before each round.

## Rules for every lane
- At most 4 lanes building at once (8 cores; 9 parallel builds made each build 11 min instead of 3).
- Keep rule: .text 0x10a090, .reloc (pefile DATA_DIRECTORY[5].Size) 0x135dc, empty loss, so not lower.
- Size changes land only as balanced neighbour sets. Log every failed probe in TRIED.md.
- Coordinator merges each kept set into gfx/one, rebuilds, reports so and game fns, then reissues lanes.
- No git stash (shared stack); use WIP commits.

## Lane A: offsets, front to back (biggest so gain)
About 150 KB of game code (0x10002000-0x10027000) is correct but shifted by small size steps.
Step map: bind.json t vs gfx.map VA for bound fns (see NEXT_SESSION.md). Work steps in address order:
1. R_LoadLightmaps 0x606 vs 0x613 (retail recomputes (high0<<20)*wide0 three times, param in ebp, wide0 in ebx).
2. r_dpvs: ~/gfx_tools/measure/b5_portal_shadow_set.patch (needs step 1 +16 and R_CreateShadowCookie +16).
3. r_image: R_RegisterBuiltinImages -16 (Image_Register takes imageTrack in edi, retail eax).
4. r_material, r_model, r_outdoor/r_rendercmds/r_scene, r_staticmodelcache, r_xsurface, rb_light/rb_logfile.
First task: a script that prints every step with its owning function pair, so lanes pick from it.

## Lane B: binding roots (cheapest matched-fn gain)
Byte-identical callers wait on: RB_SetupPassDx7 (~20 fns; `default: goto` gives the 0..5 table,
still 48 B short), RB_GetCodeImage (ours saves ebx around returns, retail never writes ebx),
Material_Register (9), R_SetPicmip (8, store from eax not edi), Image_LoadWavelet (7).
Candidate set: SetupPassDx7 goto-default + pixelargs_set.patch = .text +0x10, 2,962 bound; needs a -0x10 partner.
Re-rank roots after each merge (root script in NEXT_SESSION.md notes: follow bind.json 'call' reasons).

## Lane C: compiler mechanisms (turns ties into repeatable fixes)
What paid this session were mechanisms, not one-off probes: running sums keep term order;
a plain reference to a global makes it address-taken (reload after each store, retail SIB order).
Study c2 per mechanism as the client did (C2 reverse pivot): LTCG register-parameter choice,
callee-save use around returns, inline budget per caller (MatchToken: 7 out-of-line sites),
recompute vs CSE (LoadLightmaps), const-table loop index vs pointer (InitPassOptionsDx7).
Output: a rule plus a predictor, then hand fixes to lanes A/B.
Owner decision pending: may labelled `if (0)` compile-slot stand-ins (allowed on the client 11-18) be used here?

## Lane D: data and strings (after code offsets settle)
"MatchToken: %s != %s\n" owner (~14.6 KB, needs lane C inline result), .bss gaps (KNOWLEDGE),
unnamed r_outdoor bodies 10020b00/10020b40 (need real names), FloatAsInt: drop the rb_fog extern copy
by giving the com_math.h inline a const float * parameter (asm lines unchanged, so the hash refresh is allowed)
together with RB_DrawLines3D +16.

## Finish line
Whole-file SHA-256 equal to 4553b22d...f634f6, then a boot/smoke test. Clean gate
(workspace/work/tools/build.sh --rebuild) before every merge to gfx/main; CI publishes the meter.

## 2026-11-25 late: size-patch pool (coordinator assembles)
Release-link byte map: libraries ~1.5 KB off; game block 0x10002000-0x10028000 (152 KB) is wrong only by drift (-16..-64)
from the 26 slot-size steps in docs/steps.txt. Lanes make ONE function reach retail's 16-byte slot size (bytes need not
match), park it as ~/gfx_tools/measure/sz/<retailVA>_<fn>_<+16|-16>.patch (git diff of that function only, made on gfx/one),
log it in ~/gfx_tools/measure/sz/POOL.txt (VA, fn, delta, relocs +-, tuprobe size ours->retail). The coordinator combines
opposite-sign patches into balanced sets and builds; a lone size fix is never judged by the full-build gate.
