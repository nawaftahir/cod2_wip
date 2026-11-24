# gfx 1.0 next session (written 2026-11-23)

Tree: gfx/one at .worktrees/gfx-one (not pushed). Gate build so=1,366,398, release build 1,366,442 / 1,851,392 (73.81%), .text exact 0x10a090, no loss.

Tools: ~/gfx_tools/scripts/combo.sh <label> (build), wbuild.sh <worktree> <label>, gfx_fdiff.py, rwalk.py (.rdata steps),
dwalk.py (.data, pointers wildcard), strdiff.py (.rdata string sets), release.sh (retail name/PDB/time/GUID link),
~/cod2/lab/tn/macshape.py (Mac demo STABS shape; sheet ~/gfx_tools/measure/macshape.txt).

Paid today: helper-call structure and data placement (GUID include order, dead retail literals, R_DX_CALL stringized text).
Did not pay: agent rounds 2-3 (0 B), Mac-shape local order (0 B). Residue = LTCG register/convention ties.

Open, highest value first:
1. Parked balanced set ~/gfx_tools/measure/init_set.patch + font_set.patch (R_Init -> RB_RegisterBackendAssets, R_InitSystems -> R_InitLightDefs):
   .text exact, fixes 2 .rdata steps, blocked by R_DrawConsoleText (477 vs 483, register tie: ours caches style/font, retail font/string).
2. .rdata steps: 10192528 portal colour (static, needs +16 partner), 101938c4 48 B basis table (no name source), 1019913c "Viewport is NULL"
   (dead literal, null test must vanish), 1019b8bc MatchToken string owned by q_parse (inlinable Com_MatchToken not yet tried), float pool.
3. .bss: 96 B before d3dxtok_vs (alignment or missing object).
4. Rich header: 121 vs 110 /GL objects (r_xsurface_optimize.cpp + ~10 non-gfx), some lib objects from compiler builds 2067/2179.
Read docs/KNOWLEDGE.md tail and docs/TRIED.md before any probe.

## 2026-11-24 additions
- Same-offset map tool: ~/gfx_tools/scripts/absdrift.py [map] (absolute drift runs of matched fns), nslots.py MAP LO HI (retail vs our slot by name).
- Biggest single lever: jpeg block 10040f30..100579f0 (92 KB) sits at +16 in base; the 40 KB after 10058220 at 0. RB_TessCylinder (ours 16 long) is the fix before it; then com_math needs retail's floorf copy at 10058200 (+32) to keep the tail at 0.
- Parked retail-size fixes (each moves .text, land in a balanced set): textinspace_set.patch (RB_DrawTextInSpace 442, +0x10), visitportals_set.patch (R_VisitPortals 922 + static portal colour = .rdata 10192528, -0x10), init_set.patch (0). vp+tis+init = .text exact but so 1,337,242 (< base): r_dpvs/r_font spans between them shift.
- gfx/skin branch (agent): indexed out + do/while blend loops, R_SkinXSurfaceBlendedDx7 = retail 330, .text +0x30; see its TRIED.
