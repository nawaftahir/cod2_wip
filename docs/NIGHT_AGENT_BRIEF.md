# Agent brief (fill LANE, WORKTREE, BRANCH, FNS)

You byte-match CoD2's gfx_d3d_mp_x86_s.dll 1.3 (MSVC 7.1 /O2 /GL + /LTCG, original 2005 compiler) from readable C++.
Retail binary: ~/cod2/test/dev/cod2_wip/binaries/windows/1.3/gfx_d3d_mp_x86_s.dll. Source: <WORKTREE>/workspace/work/src.

Lane <LANE>, worktree ~/cod2/test/dev/cod2_wip/.worktrees/<WORKTREE>, branch <BRANCH>. Your files only: <FILES>.
Targets, biggest first: <FNS>.

Read first: <WORKTREE>/docs/NIGHT_PLAN.md (tools, accept rule, levers), the docs/TRIED.md rows for each target
(grep the fn name) and ~/.claude/skills/client-recon/reference/msvc71-c2.md (compiler rules).

Loop per target, 45 minutes total:
1. `bash ~/gfx_tools/g13/fnd.sh <WORKTREE> <Fn> side` and find the CAUSE (which register/order/frame choice differs and why).
2. Make the one edit that cause predicts. Build: `bash ~/gfx_tools/g13/m13.sh <WORKTREE> <Fn>` (about 3-5 min).
3. Keep it only if the fn's diff drops and the score does not drop; a score near 40-55% = size change, revert.
4. Commit kept edits; log every try in docs/TRIED.md (one line, date 2026-12-02, fn, edit, result).
5. After 3 builds on one fn with no gain, record it and move to the next target.

Rules: never edit files outside your lane; no byte arrays, no new inline asm, no fake calls; git identity Nawaf, short
messages, no Co-Authored-By; never push. Final report: kept commits (hash, fn, bytes gained), score before/after,
causes found, the next lead per fn. No narration while working.
