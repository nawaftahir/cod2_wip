# gfx 1.3: plan to 100% (written 2026-12-02)

Start: gfx/13 clean 1.3 = 1843070 (99.331%), 134 functions differ, 12049 B.
Size buckets: 48 fns <=10 B, 42 fns 11-60 B, 26 fns 61-200 B, 18 fns >200 B.

## Why the 12-02 night was slow
- The night used 5 lanes that guessed and built one function at a time.
- New levers paid 100-450 B each, the first time they were swept across files.
- Re-running exhausted levers paid ~0.
- Most of the residue is c2 register, slot or schedule choices. Source guessing does not reach them.

## Method (the one that got both CoD2MP_s.exe clients to SHA-identical)
Classify by mechanism. Reverse that mechanism in c2.dll once. Build a predictor. Apply it to every function in the class.
Never hand-probe a function before its class is known.

### Phase 0: classify (first 1-2 h, no source edits)
- For each of the 134 fns, record one mechanism tag in `docs/CLASSES.md`. Use the side diff (left = ours, right = retail) plus the walk tools.
- Tags:
  - POOL: a float constant slot is off (0.125 at be34, the 1/1024-vs-10 swap at bf58)
  - SLOT: stack slot order or frame size; frame >0x80 uses the weight sort, else chain order
  - PRIO: register priority (gfxow GAIN walk gives the numbers)
  - ARGREG: the registers a function receives its args in, under LTCG (e.g. Skinned, TransformRigidVertex)
  - SCHED: instruction schedule or x87 order
  - LAYOUT: block order or alignment pad
  - SIZE: the function size differs (fix these first: offsets)
- Sum bytes per tag. Work the biggest tag first.

### Phase 1: one mechanism at a time (compiler study allowed)
For the top tag:
1. Find the c2 routine that decides it. Known addresses are in KNOWLEDGE.md (slot sort, chain insert, align flags).
2. Write the exact rule into KNOWLEDGE.md as PINNED.
3. Extend the predictor in ~/gfx_tools/g13/slotpred or chainsim. It must say which source change produces retail's choice, without a build.
4. Apply the rule to every function with that tag. One build per function, to confirm only.
Stop a mechanism when the predictor can't explain a case after 2 h. Log it and take the next tag.

### Phase 2: remove the leftovers
- POOL 0.125: in retail, the first user of 0.125 was compiled and then dropped from the DLL (TRIED 12-02 lane B).
  - Look in the Mac STABS function lists for r_xsurface / r_water for an IW function we lack.
  - If none, a labelled dead-code stand-in is allowed (owner 11-18 rule) and is listed in STANDINS.md.
  - This closes ~7 fns.
- The 48 fns of <=10 B are usually POOL, SCHED or one tie. Batch them once their class rule exists.

### Phase 3: finish
1. Whole-file SHA == anchor.
2. Audit STANDINS.md (if (0), pragma, volatile, noinline).
3. Boot test.
4. Port the same edits to 1.0.

## Rules that save time
- Agents only with a written lead from Phase 0/1. At most 3 parallel builds. Each lane owns one tag, not a set of files.
- Every new lever goes to all lanes at once.
- Keep rule: the function's own diff drops and the total does not drop. A score of ~40-55% means a size change: revert it.
- Read TRIED.md before any try. Every try gets a row there.
- Tools:
  - `~/gfx_tools/cb13.sh <tree>`: clean build
  - `fnrank13.py`: list of differing functions
  - `gfxow.sh` (NAMES / GAIN / SLOTS / CHAIN / FMARK / CODEGEN): build first, it only relinks; keep the prefix short (688 B patch area)
  - `fnd.sh side`: side diff, left = ours, right = retail
