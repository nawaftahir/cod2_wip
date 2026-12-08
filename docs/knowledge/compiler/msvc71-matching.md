
# Client recon (CoD2MP_s.exe 1.0 and 1.3)

Goal: every function in real C/C++, the whole exe SHA-256 identical to retail, and it runs like retail.
The % is only the meter. Never trade correctness or a working binary for bytes.

## Where things are
| | 1.0 | 1.3 |
|---|---|---|
| Worktree / branch | `dev/cod2_wip/client-1.0` / `client/1.0/main` | `dev/cod2_wip/client-1.3` / `client/1.3/main` |
| Anchor | `cod2_wip/binaries/windows/1.0/CoD2MP_s.exe` | `.../windows/1.3/CoD2MP_s.exe` |
| Gate | `tools/ratchet10.sh` | `tools/ratchet13.sh` |
| Ties | `data/ties.txt` | `data/ties13.txt` |
| Docs | `docs/{STATUS,KNOWLEDGE,TRIED}.md` | same |

- Work only in `cod2_wip/.worktrees/<work>` on `client/<ver>/<work>` (setup recipe in `cod2_wip/CLAUDE.md`).
- Read the target's STATUS, KNOWLEDGE and TRIED before any experiment. The compiler rules in
  `client-1.0/docs/KNOWLEDGE.md` hold for 1.3 (same toolchain).
- `src/` = TUs whose every fn the referee matched; everything else in `workspace/`. The build merges both.
- Evidence order: retail binary > `cod2engine/archive/lnxded-<ver>/src` (SHA-identical server) > Mac 1.3
  STABS (`refrences/cod2-mp-macho`, `data/mac_stabs.json`) > Quake III / KisakCOD > CoD2rev/opencod.
- Old trees (`dev/claude_client*`, `lab*`, `deepseek`, `codex`) are archived history; never work there.

## Gate and accept
- `tools/ratchetNN.sh "tag"`: builds, runs the referee, prints matched-fn bytes and same-offset bytes.
  `RATCHET OK` -> commit -> `tools/ratchetNN.sh accept` (baseline + meter). `REJECT` -> revert your edit.
- The 1.0 gate refuses links with unresolved externals (`/FORCE` would hide them as `call 0x400000`).
- **Clean builds only** for an accept: move `build/obj` aside first. Never copy `build/` between trees.
- Builds run in their own docker container: parallel worktrees are fine, CPU is the limit.
- A function diff that shrinks while the whole-file number drops = the function changed SIZE: direction only.
- Commit as Nawaf, short message, no Co-Authored-By; push only on "push it".

## Structure first
Under LTCG the function set, link order and helper copies change how OTHER functions compile. Fix them
before (or alongside) code, never at the end:
- Function set per TU = retail's (inventory: our fns vs retail fns in that TU's range; tiny unreferenced
  retail fns are real).
- Link order (`workspace/tus.txt`) = retail address order. Measure whole-file after each change: it moves
  .rdata/.data.
- One body per helper: every inline/forceinline/static helper used in a TU leaves a body in the first TU in
  link order (/OPT:NOREF). Use the genuine shared helper; per-site copies become macros or real calls.
- Data ownership: each table/string in the TU retail puts it; `.bss` name order, `= 0` end group, ALIGNED(128)
  on definition and every extern.

## Ties
Some fns flip on unrelated edits because their register/slot choice depends on how many functions precede
them (count-of-fns-before, link position). They go in the tie list with a `# reason` line naming the
unrelated change that flipped them. Losing a listed tie does not reject; never count a tie flip as gain.
They settle once the function set before them is retail's. When a real gain re-rolls the pool to a net
loss, keep it on its branch and bundle it with the next gain until net >= 0.

## Working method (what paid per token)
- Find one shared CAUSE, then apply it to every function with that diff signature. One agent per cause beats
  one agent per function.
- 2-3 builds per function, then record it in TRIED.md and move on unless new binary evidence appears.
- Agents: own worktree, 25-45 min box, 3-5 fresh fns, brief names the TRIED rows to skip and the levers.
  1.0 is parked (max 2 agents, new evidence only); up to 6 agents on 1.3. Sonnet for mechanical work.
- Copy reference text exactly (server SHA source, Q3, upstream libraries) before inventing spellings.
- Background every build; never poll. Record every result right away (KNOWLEDGE if PINNED, TRIED if dead).

## Fix-pattern catalogue (PINNED/PAID on 1.0; compiler mechanics in client-1.0 KNOWLEDGE.md)
Inlining and call shape
- Retail calls a small helper with constant args that ours inlines: pass the constant through a local (CoD4
  shape); no constant-arg discount at decision time (CalcScreenPlacement).
- Retail inlines a callee costing >= 71 in a loop-free fn: look for a one-trip loop in CoD4/Kisak
  (`for (localClientNum = 0; localClientNum < 1; ...)`, CL_MapLoading).
- Loop shape sets site counts: Kisak do/while with N exits; `X = 0; for (;;) {...; X++;}` is natural, a `for`
  with an increment is not; `continue` after search arms zeroes later counts.
- Inlining only in loops: decompiler `while (2) {... continue;}` makes every site hot; label + goto restores calls.
- Retail calls X at some sites and inlines elsewhere: fix the site counts; noinline is only a stand-in.
- Hand-inlined helper body -> the real call (CL_DrawText, I_strlwr, VectorCopy, DotProduct).
- Small helper whose callers look like retail distrusts it: non-static `inline` (selectany) in a header.
- Two-level inline chain: both levels as real inlines, constant passed through.
- Mac `_this` param = C++ method (arg pops not deferred). Callee param order from push order (last push = arg1).
- Inline `__asm` written directly in a fn defers/merges arg pops; an inline helper containing it does not.
Register allocation
- Value into its own local before a call (SND_RestoreSoundAlias). Named local for a read before a call or
  an aliasing store (Item_ListBox_HandleKey).
- Raise a var's priority: duplicate arms that c2 cross-jumps still count (FxHelper::WarpTime, CL_MouseEvent).
  Lower it: cache a field in a local. Drop a named def where the wanted var is only live (UI_DisplayDownloadInfo).
- Pointer local to a non-zero-offset field keeps store/load source order (Item_SetFocus).
- Scratch regs and imul destination follow IL first-reference order; a dead early reference flips them.
- Repeated getter -> shared CSE lowered to lea after the cmp (CG_ConfigStringModified).
- Const 0 in a register = more zero uses before tail merging (duplicate a call per arm).
x87
- Lower-numbered (first referenced) object = memory operand; a dead `= 0.0f` init or an earlier statement
  flips it; spelling `a*b`/`b*a` never does. Block rule: same-block values are consumed.
- One cast from a DIFFERENT type renumbers the whole fn (sb_encode). Own pointer local for an array base.
- Neg-const fold: split `scaled = s * x; *x = scaled + m;` keeps `fmul [-C]; fadd`. `(-x) * C` keeps fchs.
- Redundant parens move x87 order under /Op and hoisted float exprs (PM_Footsteps, BG_CheckProneValid).
- Float vs double overloads move fpatan/scheduling; in C++ TUs fabs/acos(float) add IL depth (speex was C).
- Reference helper-call form for vector math (VectorScale/AnglesSubtract) instead of open-coded elements.
Frames, slots, alignment
- Slot packer: decl order never matters; scope and separate variables do. A bool local is a 1-byte item; an
  int ?: to a bool param gives retail's dword slot.
- Function-scope shared floats, dead-store vec copies, variable reuse reproduce retail frames (compass).
- `and esp,-8`: named double locals align, compiler temps do not; prototype declaration order feeds the
  alignment pass; a direct call to a self-aligning fn propagates alignment.
- Address-taken vec3_t at function scope aliases: declare it in the block that uses it.
Control flow
- Separate early returns per error path; explicit `return` per arm picks which tail survives.
- goto-latch chains -> `for (...; ++i, ++p)` + `continue`; loop-top break -> `while (cond)`.
- Rolled 3-trip loop = `do {...} while (++i < 3);`. Switch case code is laid out in source order.
- Biased IV: element pointer into an indexed base (`plane = &out[i]`).
Data and compile order
- A late local static / float constant = its fn had a real callee that vanished; find it with evidence
  (Q3 Sys_DefaultCDPath, retail 0-caller stubs like CL_Zero_40b4d0). Never invent one.
- An inline wrapper delays its caller one compile sweep: call the wrapped fn directly when retail order says so.
- `.rdata` items in one object follow reverse definition order of their functions; forward class declarations
  order vtables.
Shared code in other targets (PAID gfx 1.3 2026-12-02)
- A fn or header helper that also lives in a SHA-identical target (cod2engine mp-1.x / lnxded src) takes that text
  verbatim first: 5 gfx com_math fns + I_sel went exact; earlier hand-tuned spellings were worse. Retail debug strings
  (R_DX_CALL stringized args) still win over sibling text.
Server-equal source
- Shared bg/game/server code may be re-spelled for the client as long as the Linux server stays SHA-identical
  (GCC -O0 compiles several spellings alike; check with a server rebuild). When a clone proves no single
  spelling fits both, the client takes its own spelling (different revisions; owner rule 10-31).

Commutative operand order (PINNED on radiant 2026-11-17, same MSVC 7.1 /O2)
- Source order of fadd/fmul/add operands does nothing; all permutations compile alike. The order follows
  which loads the compiler sees as the same value and their first-reference order in the function.
- Lever: name the same address another way. `const float *normal = p->normal;` vs `p->normal[k]` flips it
  (landed Winding_BaseForPlane/Winding_Clip; also fixed an `add ecx,eax` vs `add eax,ecx` swap).
  Scratch tests: ~/cltest/e. Notes: radiant workspace/NEXT.md "Operand order rule". Verify in the /GL build.

## Dead ends that are still true (details in TRIED.md)
- Automated spelling sweeps on near-misses (compare/ternary/swap generators): ~0 gains; residue is RA,
  scheduling or ties.
- Picking fns by "big bytes, tiny diff": residue is scheduling/RA ties.
- Declaration order for stack slots or x87 roles; operand swaps; `static` vs non-static on forceinline copies.
- `#pragma inline_depth`, TU-wide `/Ob1`, `/Og-`, noinline to steer split inline decisions (stand-ins only).
- Image `cod2-msvc71-build` (Wine 8 + SP1 SDK): hangs cl.exe, re-rolls ties, breaks import hints. Use
  `cod2-msvc71-vs2003`; never mix objects from two SDKs. `toolchain/vc70/c2.dll` is NOT the 7.1 back end.
- Other compiler builds (Toolkit 2003 c2 3052/3077): identical code.
- 1.2/1.3 binaries as 1.0 evidence: the hard 1.0 fns are byte-identical there.
- Global LTCG regime flip from voice-module Com_Printf calls (~90 KB): unresolved; history in
  `client-1.0/docs/archive/ltcg-flip-log.md`.
- Fake callees (`if (0) Foo();`), `__asm`, byte arrays, post-link patches: never source.

## Compiler internals
c2.dll tie rules (scheduler, slot packer, web order) for every MSVC 7.1 target: `reference/msvc71-c2.md`. Add each new PINNED c2 rule there, short.

## Tools (each target's `tools/`)
Referee `cmp.py` (1.0) / `cmp13` (1.3), `cov.py`, `ratchet.py` / `ratchet_fn.py`, `shameter.py` (same-offset
per section), `fdiff.py` (one-fn diff), `drift.py` / `drift13.py`, `layout13.py`, `inv13.py`, `classify13.py`,
`why13.py`, `rdr13.py`, `rdiff13.py`, `gsym.py`. c2 oracle (inline W lines, regalloc, slot packer):
`tools/oracle/` + notes in `client-1.0/docs/archive/`. 1.3 colour-candidate walk logger (per operand + node stage, one fn,
output identical): `client-1.3/tools/c2opwalk13.sh NAME-prefix` (KNOWLEDGE 17). Cave space ends at 0x10866000 (688 B): keep
the fn name a prefix. Operand sym `[opsym+0]` = source symbol (P-line `|` word 0); `[opsym+4]` is NOT a name.
- Deleted loop entry tests count as picks: a for loop guarded by an earlier early return still generates its entry test (removed later, rotates every later pick). do/while drops it (CG_BuildSolidList 1.3, w23 +233). Init placement (i = 0 before vs after the guard) flips ebx/ebp colour.
- lab13/lab10 leave a lab TU obj at its last variant after you restore the source: rebuild every touched TU before the next lab in another TU (LTCG makes them interact).

## Release sync to cod2engine (both clients 100% since 2026-11-20)
- `cod2engine/archive/mp-1.{0,3}`: one Makefile, `SRCS :=` in link order + `build/obj/X.obj: TUFLAGS := ...`
  per-file flags (no tus.txt; same shape as lnxded). `make clean` after a flag edit.
- Public repo: comments in plain words, no process jargon; keep line counts when rewording (`__LINE__`).
  Clean `make check` before every commit; fold follow-ups into the target's milestone commit.
- Naming (DONE 11-20, both clients, gate clean): 19 renames in 1.3 (17 in 1.0, no PunkBuster) from the Mac 1.3 symbols, e.g. FX_GetServerVisibility (= the g_effectVisArray fn, ex FX_GetVisibility;
  the effects-loop FX_GetEffectVisibility stays unnamed),
  FX_UpdateScheduledEffects{Bolt,NonBolt}, FX_DrawScheduledEffects, FX_CalcOrigin2, CompareSorted*, Cmd_TokenizeString2,
  PS_CreatePunctuationTable, Bullet_Endpos, FS_Seek, FS_PureIgnoresExtension, FS_GetFileOsPath, CG_TraceCapsule,
  CL_GetKeyCatchers; our NET_OutOfBandVoiceData was really NET_OutOfBandPbPacket (Mac CL_SendPbPacket calls it).
  Linux servers are stripped: server-source names are NOT evidence, the Mac STABS are. Renames also need the
  referee name maps (tools/ghidra/names_*.tsv) updated, or 1.0 ratchet reports the old names LOST.
  Check a rename against the SHA server source too (it caught a wrong FX visibility mapping), and
  1.0 has no PunkBuster: its one OOB sender stays NET_OutOfBandVoiceData. Applied to cod2engine
  mp-* and lnxded-* 11-20 (lab/tn/macnames.py), all five SHA identical.
  Left unmapped (Windows build inlined them / no body): FxRange::SetRange/GetValPct (ours is a __stdcall
  free fn), CL_ClearStaticDownload, CG_TranslateHudElemMessage, SnapVectorTowards, RoQ_ExecAnySubsequentMovies,
  RegisterFontHack. Many 'Original name unknown' comments sat on Mac-confirmed names: the 326 count overstates.
- Speex vs official 1.1.9 (xiph tarball diff): IW edits = misc.c Z_MallocInternal/Z_FreeInternal alloc,
  static speex_mode_list, 2 bits.c prototypes, ltp.c `k` local; rest = C++ casts/extern const; spx_pad_N ours.

## Mac symbol sources (naming)
- `refrences/cod2-mp-macho` / `data/mac_stabs.json`: Mac 1.3 MP STABS (main oracle).
- `refrences/Call of Duty 2 Mac Demo/.../MacOS/Call of Duty 2`: SP demo, fat Mach-O, STABS + source file names.
- `refrences/Call of Duty 2.app` (Steam, i386): SP `Contents/MacOS/Call of Duty 2` + MP `Contents/Call of Duty 2 Multiplayer.app/...`; 224 names the old MP lacks (many renderer R_/RB_: use for gfx).
- Tools in `~/cod2/lab/tn`: `machofiles.py <bin>` -> SO/FN listing (demangle with `c++filt -_`); `gapmatch.py <listing> <src> <ids>` -> unnamed fns between named neighbours vs the ref file order. Accept only with a body/role check; SP-only names on empty MP stubs stay unnamed.
