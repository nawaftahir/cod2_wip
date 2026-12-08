# MSVC 7.1 back end (c2.dll, build 3077): rules that decide codegen ties

This applies to every MSVC 7.1 `/O2 /GL` + `/LTCG` target: the client (1.0/1.3), gfx and anything else built with this toolchain. Only list rules that are PINNED (read in c2 code or logged with the tools below) and that change bytes.
- Addresses are c2.dll VAs (image `cod2-msvc71-vs2003`, `/opt/msvc710/Vc7/bin/c2.dll`).
- Details and evidence live in `client-1.3/docs/KNOWLEDGE.md` (search for the address).

## Tools (client-1.3/tools; the 1.0 copies are `*10x*`, `c2sched10b.sh`; run them from the worktree after one ra13/ra10x run)
| Tool | What it logs |
|---|---|
| `c2sched13b.sh FN` | list-scheduler picks: prio, idx, op, plus [n+0x22] succ / [n+0x34] height |
| `c2owt13.sh FN` (`GAIN=1`) | colour-candidate walk with tuple ptrs; GAIN mode: worklist I(nsert)/P(op)/G/X |
| `schjoin13.py SCH OW` | joins the two above: per block, picks with operand syms |
| `c2slots13.sh FN` + `c2slotnames13.py FN` | stack-slot packer items (id, weight, name), phase-2 offsets |
| `c2dbg13.sh FN CMDS` | winedbg on the LTCG link, stopped when c2 starts FN |
| `c2rl13.sh` | reload-creation log |

## 1. List scheduler (0x107b5338; prio computed 0x107b5084..0x107b512b)
- prio = bit1(n+0x3c)<<23 + (n+0x34 height + n+0x22 succ count)<<10 + bit2(n+0x3c)<<15. The shift row is at 0x10869280 + 18*cpu.
- One unit = 0x400. 0x800000 = compare/branch.
- Ready list: prio desc, then idx ([n+0x36], IL order) asc.
- Callee-save pushes are scheduled nodes (op 0xba). A body instruction goes between them only if its in-block height beats the push chain.
- Two IV updates in one latch are chained by a flags WAW edge in creation order, so the order of the two updates is their creation order, not prio.
- Call-argument pushes are not scheduler nodes.

## 2. Stack-slot packer (0x10790ad6)
- Item list head 0x108a78a4. Insert 0x10788642: sorted by item+0x20 (size/align key), appended after equal keys. Called from the block/tuple walk 0x10785c4b.
- Each later reference adds the loop weight (0x10789a99) and moves the item ahead of strictly lighter items. So among equal final weights, the item that reached that weight FIRST leads, i.e. the order of the LAST references decides.
- Declaration order and names never matter.

## 3. ROOT of the LTCG "tie" class: c2 hashes heap pointers
- Colour nodes are recycled through the LIFO 0x108a92d8 and keep their old ids (0x1077c10f). The ids drive the initial colour worklist (0x10784b5e, node id ascending), then colours, reload order, `lea a,[b+c]` operand order and slot-packer ties.
- The free order comes from the walk at 0x1077ff53 over the 64-bucket table 0x10882050. bucket = [op+0x18] & 0x3f (0x1077e10b): constants (kind 7) hash by value, kind-3 operands hash by a HEAP POINTER.
- CORRECTION (PINNED 11-18, 1.3 Pickup_Weapon): kind-3 bucket is NOT a heap pointer. 0x1078a328: bucket = [[[[op+0x18]+8]]+0x28] & 0x3f = the global symbol's negative ordinal (one per DEFINED global/static object or fn in the IL, link order; unused prototypes/externs, casts, `static`, `extern const` spelling do not count). speex as C = 600 fewer symbols (ids +0x258 at every later fn) -> buckets +24 -> Pickup_Weapon/Scr_ParseGameTypeList flip. 24 extra unused file statics in nb_celp.c = 0 0 0 (cmp13 +2 fns). An extra upstream TU (stereo.c = 13 symbols) shifts ids too but /OPT:NOREF keeps its code (+4 KB). Tool: client-1.3 tools/c2hash13.sh (lab slot w29a, untracked).
- So when a hashed pointer's low 6 bits move (anything allocated earlier changes), the free order and every downstream choice can flip. That is why ties re-roll on unrelated edits and why an identical obj gives different code in another build (DSound_UpdateSample 1.0 vs 1.3: kind-3 buckets 4/36 vs 20/52 around a constant in bucket 6).
- Match strategy: the fn converges when the heap state at it matches retail's (everything before it identical). Otherwise steer the in-function allocation offset ahead of the hashed objects. OPEN: that allocator and its alignment.
- Pool table 0x1087f2c8 (20 B/pool, cur ptr +4) dumped at DSound start and at the first hash insert (bp 0x1077e13d): the cur ptrs differ between 1.0 and 1.3 in their low bits too, but the hashed kind-3 pointers (1.3 0x0650xxxx, 1.0 0x0628xxxx) sit in none of the 16 pools, so they come from another allocator (probably process heap, state = whole link so far). No source lever found; PADX env padding and obj path length (0-16 extra chars per obj) had no effect: the heap state depends on link content only.
- Tools: client-1.0 tools/c2vnames.py; c2rl13/c2rl10x (V = new node, Y = recycled, R = reload); dbg bp 0x1077e13d `x /8x $ebp` (kind at +8, key at +0x18); bp 0x10784da6 (freed id in edx).

- PINNED (1.3, 11-17): a slot/order residue that ignores every source edit can be a per-file FLAG: libwww HTCache.c is /Op in retail (HTCache_isFresh matched by `/Op` alone in tus.txt). Probe /Op per TU on stuck float/double residues before more source labs.

## Not worth trying (measured)
- Source operand order of commutative ops, declaration order, local names, unused locals/externs: no effect on these ties.
- An identical obj gives different code in a different build: the residue is not in the source when this holds. Test it by linking the other tree's .obj before any source lab.
- x87 dot term order (pair emit order) = object-number order, and a dead read that the optimiser drops still numbers its object: dead reads of the axis elements reorder the pairs (CG_CalcCrosshairPosition 1.3, KNOWLEDGE w29 11-16).
- Colour priority n3 (0x107828c2..): per block, referenced node += (its refs in the block) x (distinct nodes referenced in the block) x weight; live-unreferenced node -= distinct x weight. [n+0x18] = per-block ref counter, zeroed after use.
- PINNED (1.3 AddLine, 11-16): a local's signedness changes regalloc scores even where the code is identical (unsigned vs int
  `letter`). Before hunting c2 score mechanics on a flip, try the local types from a sibling function using the same idiom
  (casts restore any jbe/shr that the new type changes).

## LTCG compile order (PINNED 11-17/18, 1.3 + 1.0)
- Call-graph edges = direct calls, inlined calls, address-taken fn refs, AND calls in dead code (`if (0) f();`).
- A fn compiles in pass 1 + max(callee pass); inside a pass, symbol-list (link) order. A callee that compiles earlier in the SAME
  pass adds no pass: check every move with the dfs13 oracle, not the model.
- __real pool entries and function-local statics are emitted in F (compile) order of their first user.
- Owner-approved fix: labelled dead-call stand-ins pick the compile slot (1000.0 pool, 720.0f, ErrorCleanup statics).

## Value numbering and the local-pick round robin (PINNED 11-18, 1.3)
- Load CSE (`p->x`) is per DEFINITION of the user pointer var and ignores the load type. A same-value re-def
  (`ent = &cent->nextState;` again) starts a new family: the next `ent->x` reloads. CG_FireWeapon matched (+7).
- Scratch regs: per-class round robin (dword ptr 0x108a7d0c, table eax/ecx/edx = c2 regs 1/2/3 at 0x108a9738, the stored
  pointer is past the picked reg; reset per fn at 0x10775844 and on tuple op 0x2d3; byte picks share it). Busy = occupant
  slot `[reg*4+0x108a74f0]` set (fixed/globally coloured) or temp id in the reg's conflict bitset `[reg*4+0x108a73c8]`
  (interference with temps already given that reg); tools/c2occ13.sh logs both. A pick takes the next FREE reg after the pointer, so a rotated residue (XAnimCalc,
  Menu_SetNextCursorItem, FX_AddFxToScene) means a reg was busy (or free) at a pick in retail, not a missing dead pick:
  CG_BuildSolidList for vs do/while = same 5 picks, different busy set. tools/c2rr13.sh logs it; shifting the pointer
  after pick K (c2pickmap13) reproduces retail XAnimCalc at K=12. Lever = change which webs are live at that pick (open).

## Call-argument load placement (PINNED radiant 0x42b810, 2026-11-19)
- An array/global read written inline as a call argument (`f(x, y, z, tbl[i])`) is loaded early, before the
  x87 work for the other args. Naming it last (`float w = tbl[i];` after the x/y/z locals) loads it just before
  the pushes, as retail does. 65% -> MATCH (FUN_0042b810, radiant commit 4a935f05). Check retail's load point first.

## Unused 4-byte slot = stack-alignment padding (PINNED radiant, 2026-11-19)
- `push ecx` right after `mov ebp,esp` with `pop ecx; pop ebp` in the epilogue and no `[ebp-4]` use is NOT a
  local: it is the frame padding the LTCG alignment pass (c2 0x1070cd11, client-1.0 KNOWLEDGE 1.7) gives a fn
  whose entry is 8-aligned (0x800 subtree of an `and esp,-8` root). Real 4-byte frames end `mov esp,ebp; pop ebp`
  (all 84 matched radiant fns with that prologue). A +4 shifted frame with an 8-byte item at an 8-aligned
  offset (radiant 0x42b0f0, I_fround bias at ebp-16) is the same class.
- Proof in our own build: Dvar_Reregister (and esp,-8 in ours and retail) -> callee Dvar_ReinterpretDvar gets
  exactly retail's `push ecx` / `pop ebx; pop ecx; pop ebp`.
- Radiant chain: XY_MouseMoved 0x44d320 / Cam_MouseMoved 0x404dc0 / 0x47b040 (all `and esp,-8` in retail) ->
  Drag_MouseMoved 0x4623e0 -> 0x42b870 -> 0x42b680 (push ecx) -> 0x42b640 -> 0x42b0f0. Entry-to-entry stack
  distance is 32 B at each step, so alignment is kept down the chain.
- Fix = write the chain up to the aligning root (callers, not source shape in the fn). Source edits inside
  the fn (extra params, float copies, inline wrappers with float formals) do nothing. A caller-less probe root
  calling 0x42b870 + 0x42b680 did NOT align (level/first-visit rule not met), so a stand-in root is no shortcut.
- Tool: radiant port of c2slots13 (c2dbg + slot packer dump) works unchanged on c2 build 3077; the
  radiant copy lives untracked in claude-b build/c2s/ (c2dbg.sh relinks build/link.rsp under winedbg).
- r38 follow-up: writing Drag_MouseMoved 0x4623e0 + Z_MouseMoved 0x47b040 (retail and-esp root) as drafts gave
  NO and-esp anywhere in our link. c2 node dump at compile start (sym = [ebx] at the F hook, node = [sym+0x99]):
  0x42b0f0/0x42b640/0x42b680/0x42b870 all have node+0x1c = 1, so the chain level is far from 7. The level sum
  still misses callees that retail has (MoveSelection subtree: Select_RotateAxis -> Brush_Rotate -> linearmapping
  doubles). Tool: claude-b build/c2s/node.sh MANGLED (3 winedbg runs; heap addresses are stable between runs).
  It failed (no int3) for Drag_MouseMoved / Z_MouseMoved / Dvar_Reregister: cause not checked.

## Alignment pass, exact rule (PINNED from c2 disassembly 0x1070cd11..0x1070cfd0, 2026-11-19 radiant lane b)
Node: sym+0x99 -> node; node+4 sym, +0xc callee edge list [next, callee node, site list], +0x1c LEVEL, +0x50 flags.
1. Levels (0x1070ce22, DFS bottom-up over all nodes 0x1087f4c8):
   L(f) = clamp( SUM over callee edges whose callee sym+0x20 has neither 0x2000 nor 0x40 of
          (number of call sites on that edge) * L(callee)  +  (sym+0x69 & 0x4000 ? +2 : -1), 0, 7).
   So a leaf is 0 unless it has the 0x4000 flag (then 2). Level only grows from 0x4000 fns, multiplied by
   call-site counts; every plain call level drops by 1. Cycle members still on the stack count their old value.
2. Placement (0x1070cd82, top-down from the root list 0x1087f4b4, first visit only): a node with L<=6 recurses
   into its callees. A node with L==7 aligns (flags |= 0x600 -> `and esp,-8`) if (own 0x4000 OR >= 2 callee
   EDGES with L>0) AND NOT sym+0x20 & 0x1100 AND NOT sym+0x69 & 0x200; otherwise it recurses too.
3. Aligned subtree (0x1070cf03, called on each callee of an aligning node): node already 0x800 -> stop.
   L>=1: flags |= 0x800 (entry aligned, no and-esp, 8-byte items 8-aligned), recurse into callees; if any callee
   ended with 0x800 and without 0x200, flags |= 0x400 = FRAME PADDING (the unused push ecx / +4 frame) so that
   callee is entered aligned. L==0: back to top-down placement (0x1070cd82) for its callees.
- Self-align without the pass (PINNED 11-30 gfx 1.3, c2 0x10774e46 / 0x10747587 / 0x108277b8): a fn that the pass did
  NOT mark 0x800/0x200 can still emit its own `push ebp; mov ebp,esp; and esp,-8` at codegen when the per-fn option
  bit 11 (global 0x108a91e8) is set and predicate 0x10747587 passes. 0x800 or 0x200 instead sets fn+0x3c = 8
  (entry assumed 8-aligned, 0x107734b8). So "leaf self-aligns" = no L7 root above it reaches it with an L>=1 chain.
- sym+0x20 0x2000 = address taken (all table-dispatched RB_*Cmd have it); 0x40 = varargs. Callees with either do not
  add to the caller's level. 0x8000 seen on header inline helpers (I_fround, SinCos).
- PINNED gfx 1.3 (levels dump, tool ~/gfx_tools/g13/aln/alndbg13.sh + levels.py): the water/backend chain level comes
  from I_fround as a separate node (own 0x4000, L2, inlined later): NormalMap 3 sites -> L5, UploadWaterTexture L6,
  RB_EndSurface/cmds L7. Taking I_fround's address (diag) drops our aligners 36 -> 15 and R_WaterHkt + RB_TestTransform
  self-align exactly like retail 1.3.
Consequences: padding in fn X needs (a) every node on the path root->X with L>=1, (b) a level-7 root above with
two nonzero-level edges, reached first top-down. Writing callers with L=0 breaks the 0x800 walk.

## Colour score and register choice (PINNED 11-20, 1.3 VM_Notify)
- Score per block: N = referenced colour nodes in the block; referenced node += refs*N*weight, live-only -= N*weight.
  Named locals get colour nodes (raise N); kind-3 compiler temps do not.
- Chooser 0x107833f2: cost[reg] += pending neighbours' preferences and [n+0x40]*100 for a neighbour with one free
  reg; -= own preferences; first strictly-lowest cost in class order 0x1086917c (class 0: eax ecx edx esi edi ebx ebp).
- Front end folds `x->f != C` into `cmp [mem],C` unless the base reg is redefined between the read and the compare
  (post-decrement in the test). A folded cmp counts the constant (it gets a register).
- x86 cmp only from IL compare 0x288; peephole 0x107b8254 only rewrites `mov r,[m]; test r,r` -> `cmp [m],0`.
- A `c ? (a, true) : (a, false)` test puts its arm work after the test's tuples (latch order follows arm order).

## LTCG inliner (PINNED 11-25 gfx, decompiled c2 + logged with the client-1.0 oracle cave6 extended to print site counts)
- Driver 0x107724b7 per caller: budget B = clamp(2 * caller instrs [sym+0x6d], 1000, 35000) (exactly 1000 if <1000); global
  growth counter 0x10882b5c starts at caller instrs, hard stop above 35000.
- Sites 0x10772754: IL tuple order of the caller (canonical flow graph, NOT source text order: moving a block, break vs return,
  goto loop vs for(;;) give the same list). noinline callees never enter the list.
- Walk 0x107723e7 -> 0x1078cfe9 -> predicate 0x1078cf54(site, depth, maxdepth 16, budget):
  reject if callee instrs > budget AND > 40; else (callee has static info [sym+0x99]) benefit test 0x1078d1aa:
  cost from callee size minus arg savings (0x1078d03c), scaled by the site count [site+0x10/0x14]
  (1e8 = once): higher count = cheaper; count 0 = never. Accepted: budget -= callee instrs (if > 40), then the
  inlinee's own sites are walked recursively with budget/(remaining sites of this level) (0x1078da56 -> 0x107723e7).
- Static site counts seen (no PGO): fn entry 1e8, loop body x10 (1e9), each short-circuit `||` test x0.989,
  if-arm x0.5, the not-taken exit of an endless loop 1e9/90 (11111112). Small callees (Com_UngetToken 63 instrs)
  at an exit count of 1.1e7 are rejected while 74-instr Com_Parse in the body is taken.
- Tool: gfx-ld workspace/work/tools/inlprobe.sh (cave_f.s = oracle cave.s + site count columns; log columns:
  result instrs depth maxdepth budget size81 callers flags20 callersize count_lo count_hi callee).
- PINNED 11-25 (gfx, cave7 at 0x1078d354 logs the final compare): inline cost test, non-PGO path (0x108a9208 = 1).
  u = callee IL size [sym+0x81] minus arg/return savings (logged: Com_Parse 65, Com_UngetToken 81, Com_MatchToken 103).
  f = static site count (1e8 = once). cost = (u*1e8/f + (D-1)*u) / D, D = 7 if f <= 1e8 else 3. Inline iff cost < 79
  (0x108819a4: default 74 at 0x10708620, raised to 79 at 0x1070ca65) and the budget rule passes. Cost < 14 accepts early.
  Thresholds: Parse f > 4.0e7, Unget f > 1.08e8 (never at f <= 1e8), MatchToken f > 3.32e8.
  Runtime knobs: 0x10881954=5 0x10881958=2 (arg weights), 0x10881934=3, 0x1088195c=10, 0x10881960=7, 0x10881964=-4,
  0x108819a8=9, 0x108819a0=30, 0x10881994=7, 0x10881998=3, 0x10881980=0.
- Static counts are computed on the canonical CFG: every conditional edge that leaves a loop gets 1/90, the loop body x10.
  A block that only leads out of the loop (Unget; break or return) is on the exit edge, whatever the source spelling.
- PINNED 12-02 (gfx VertexDecl): a loop condition that later folds away (`for (n = 0; n < N; )` with a bottom `if (++n >= N) return`)
  still halves every site count in the body for the inliner, and emits no code or rotation. Use it when retail needs one more x0.5
  above a site with no matching instruction.
- Tools: gfx-ld workspace/work/tools/c2inl (cave_g.s + patch_g.py build c2w.dll; hl3.sh FN prints per site
  IN/no, cost, u, budget, count).
- Radiant inliner probe (12-03): `~/radtools/inl.sh FN-substr` in a radiant worktree after a build relinks with the logging
  c2w.dll (~10 s) and prints per call site IN/no, cost, u, budget, count. Same c2.dll md5 as gfx. Use it when retail calls a
  callee that ours inlines (or the reverse): the needed cost/count gap tells which site count (loop exit, if-arm) is missing.

## All-stack callee with few callers = retail call-graph cycle (PINNED radiant 12-03)
- A non-address-taken fn that retail calls with all-stack args (where ours gets eax/ecx args) is usually in a
  recursion cycle in retail (LTCG SCC rule, client LESSONS "Script VM cycle"). Check with `~/radtools/cycle.py 0xADDR`
  (retail call graph from data/tu_map.tsv owners): 0x45d7f0 -> 0x45bfc0 -> 0x45b660 -> 0x45d7f0, and
  addTarget 0x49eae0 -> addEvent 0x49c5c0 -> buildCamera 0x49b7a0 -> addTarget.
- Fix = make our source close the same cycle. Radiant 0x45bfc0 called 0x45b660 through a wrong-signature extern
  (link resolved it to 0, `call 0x400000`), so the cycle was open: real call + retail's 7 params -> 0x45d7f0 went
  stack-only, XY_Draw 39% -> 60%. Grep our exe for `call 0x400000` to find more broken calls.
- Radiant 12-03 OPEN: Pmesh 0x4267d0 calls SubdivideMesh 0x421980 in retail, but linking that edge in our build
  (stand-in FUN_00421980 was unresolved) makes ~70 fns gain `and esp,-8`/padding (MainFrm, Pmesh, select, Undo:
  93 rows lost). So our level sum above 0x4267d0 is too high somewhere else; the stand-in stays until found.
  `tools/link.py` now writes build/unresolved.txt (every forced-unresolved symbol = a missing call-graph edge).

## Retail SCC stack form is an order tie (radiant 12-03)
- In an SCC (e.g. SetKeyValue 0x465bf0 <-> 0x467510) LTCG gives one member stack args and the other register args;
  which one depends on visit order. Adding a NEW caller of an SCC member (0x45f340 -> SetKeyValue) re-rolled it in our
  build: 0x467510 went from stack (retail) to esi, 8 rows lost. Keep such callers out until the rest of the graph
  above them (0x4168c0, 0x470ce0 callers) is written.
- Switch tables after a function belong to its span: the radiant inventory must include them
  (0x478b40: 2152 -> 2367 B, table refs only from that function), else the referee reports 90% "sizes" only.

## All-register callee parameter order steers the caller (gfx 12-04, PINNED)
- A static LTCG callee whose parameters all arrive in registers has no visible parameter order in its own code. The
  order still sets the caller's argument-copy order (copies are emitted in reverse parameter order).
- An earlier copy into a physical register while another value is still live makes that value interfere with the
  register, so it cannot take it. gfx R_SkinXSurfaceSkinned: R_SkinXSurfaceBlendedSse reordered to (bones, out,
  surface) puts `ecx = surface` before `edx = out`, out loses ecx, fn size = retail (+7 B, 1.3 and 1.0).
- Use when a caller's colouring is off but the code shape is right: list callees with no stack params, permute.

## Float constant layout and scheduling fence (gfx 12-07, both DLLs SHA-identical)
- SUPPORTED (one exception seen, flrand): a `__real@` constant is laid out with the first function, in LTCG compile
  order, whose FINAL code references it; inside that group by symbol id & 0x3ff ascending. Ids count down by 2 per
  constant, so a group normally looks reversed. A function that only stores it as an immediate can create it early.
- PINNED: under /Op off, float-constant stores to locals become immediate `mov`, so `#pragma optimize("p", off)` on one
  function can move constants for the whole binary (R_ResetShadowCookies closed the last 9 B).
- PINNED: `_ReadWriteBarrier()` is a scheduling fence with no code. One on each side of `*p |= 1` keeps `or byte [p],1`.
- PINNED: optimizer symbol sort key (id & 0x3ff) << 6 wraps at id 0x400; user locals use id << 5.
- PINNED: renaming 175 functions changed no byte (same signatures and order).
- All other gfx rules: cod2_wip branch gfx/13-l5 `docs/KNOWLEDGE.md`, scripts in `tools/lab/`.

## Name-dependent data order (client 1.0 + 1.3, 12-07, PINNED)
- Vtables of one TU come out in reverse order of each class's first declaration, rotated at a point set by how many
  identifiers cl saw before. One new identifier in a header (even an undefined `#ifdef X`) moves it; blank lines do not.
  Fix with forward declarations in plain reverse retail order (FxPrimitives.cpp).
- Static .bss placement depends on the variable name (q_shared value1 -> infoValue moved .bss by 8).
- Shared exe/DLL files live in cod2engine mp-1.x with `GFX_DLL`; after editing one, check all four binaries.
