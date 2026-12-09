# What makes Radiant functions match (read this first)

Tools, run from the worktree root (`~/radtools/l/`):
- `rs` rescan, writes `build/t/cur.tsv` (addr, size, file, status, raw, shape, symbol, detail). `fn 4922d0` our source + retail asm. `s 4922d0 ...` build, score, diff. `lost` broken ledger rows.
- `par GEN.py "ADDR ..." a b c` builds variants side by side in private copies; `SUM=1` for scores only. Use it for every guess: 3 variants cost the same time as 1.
- `~/radtools/inl.sh FN` inliner decisions, `~/radtools/callers.py 0xADDR`, `~/radtools/calls.py`, `python3 tools/show.py 0xADDR`.

What paid, best first:
1. **Math helpers instead of written-out lines.** `VectorClear`, `VectorCopy`, `VectorSubtract`, `VectorMA`, `DotProduct`, `VectorCompare` (com_math.h). They fix store order and scheduling, not only size. 11 vehicle path functions went from 25-97% to exact with this.
2. **Call the real sub-function** where the decompile repeats its body (node init, invert, copy). Split tiny "zero these fields" helpers out when stores come in groups.
3. **Reference source for shape**: KisakCOD / KisakBlack (`dev/refrences`), Quake III, iw3xo-radiant, finished client `dev/cod2engine/archive/mp-1.0/src`. Shape only; offsets and constants come from the retail binary.
4. **Chained assignment** `float a, b; a = b = 0.0f;` against two inits changes the operand order of `a + b` later.
5. **Re-take a pointer** (`node = &nodes[index];` again before a second loop) fixes `lea eax / lea ecx` forms and register picks.
6. **Loops**: counter `inc` at the loop top = `while (i < n) { i++; ...`. Exit code after the function end = `do { if (++n > MAX) { ...; return; } ... } while (!done);`. `int j` unrolls `for (j < 3)`, `short` does not.
7. **Parameter types**: an index param declared `int` where retail has `short` adds a second counter in the caller.
8. **Statement order** of the last few stores; reuse one float (`t = f(t); out = t;`) when retail reuses one stack slot.
9. **Globals**: one name per address, declared as the real struct member. `selected_brushes`, `active_brushes`, `g_qeglobals` members.
10. **Branches**: write the test the way retail falls through; positive condition first decides which merged tail survives.
11. **Wrong callee only** (`CALLEE`): check the class behind the vtable in the retail exe; library ties go in `data/lib_overrides.tsv` with PINNED evidence.

Not worth time: pure register swaps or one operand order after 2 rounds of `par`. Note it in `ledger/defer.tsv`, move on.

Rules: no asm, `_emit`, naked, byte arrays, forced noinline, invented names. Never edit scorer tools. A row counts only when `lost` shows no new losses.

Added 12-08 late:
- **Stack cookie / array at the top of the frame**: /GS only guards arrays that hold chars. Retail has the cookie and ours does not = a struct member is really `unsigned char color[4]`, not `unsigned`. One type fix took the z window from 17-32% to exact.
- **Reloaded chain per element** (`edi+8 -> +8 -> +0x50` four times) = four written-out assignments, not VectorCopy4. This also fixed all registers of a 2.6 KB function.
- **Stack slot order** of same-size locals: arrays follow declaration order downward in the frame when declared in one scope; two floats can swap by the order of their last plain assignments.

Added 12-09 (lane-c, Pmesh):
- **Repeat the expression instead of a temp**: `p->ctrl[x + dx][y + dy]` or `(a - b) * (a - b)` written twice gives retail's reloads and base/index order (0x42a4b0, 0x42a440, 0x42c790, 0x439620). Same for `max(0.0f, min(1.0f, delta * weight))` with the windef macros and no local (0x42b6e0, 0x42b790).
- **Two vec3 locals that retail keeps apart and ours shares** = members of one struct. `orientation_t orient` (origin + axis) instead of `vec3_t mat[3], out` fixed 0x42efb0 and 0x42f2c0.
- **Inline limit**: a call is inlined when cost <= 70, cost = u * (2/3 + 1/(3f)) for f >= 1, u * (6 + 1/f) / 7 below; f = block frequency (an `if` halves it, a loop is x5), u = callee size minus 3 per constant or address argument. `color = &colorSelected` in a variable instead of the argument keeps one call out of line in 0x42d720; `VecNCompareCustomEpsilon(a, b, 0.001f, 3)` in Vec3CompareEpsilon lets 0x42d720 inline it.
- **Loop form fixes registers**: `while (i) { ...; --i; ++p; }` instead of `for (; i; --i)` (DObjCalcSkel, 6.7 KB, raw 91 to 100). `do {} while (i < 3)` stops the unroll. `while (1)` with breaks = countdown loop. `i * 3 < count` with one counter = two-counter loop without an early init.
- **File order** of root functions decides which member of a call cycle compiles first: move them to their retail position (5 functions at once).
- **Cold sites**: c2 will not inline a small callee with a loop there; write the loop out by hand.
- **Callee first**: fix its argument order and registers before its caller.
- **Append and flush when full** repeated in several loops = an inlined helper returning the new count, with one return at the end.
- **String-argument switch cases** that push and jump to one tail = each case assigns, then `goto apply`.
- **Parameter order**: the order in which a call site sets its register arguments shows the prototype's parameter order.
- **Loop step in the header** (`for (...; b = next)`) against `while` changes what gets inlined after the loop (Undo_Redo 55 to 97%).
- **Const pointer alias per operand or per line** flips a multiply's operand order (466d80, 457270). `Dot2Product` does the same.
- Keep a `head` pointer in list loops when retail holds the list head in a register.
- `lost` and the row count in `s`/`par` now take under a second. Never edit data/tu_map.tsv, data/functions_cod2radiant.json or tools/: write a PROPOSAL line in defer.tsv.
- **Accessors**: `g_pParentWnd->GetCamera()->Camera().origin[0]` (inline getters, as in Q3) against direct members changes every register around it (476110: raw 82 to 99).
- **`or [mem], imm` in ours, load / or / store in retail**: the statement starts a new block in retail, so it sits outside the `if` before it (476110).
- **Write the expression twice instead of using a temp** (42a4b0, 42a440, 42c790, 439620). `max(0.0f, min(1.0f, x * w))` with the macros and no local (42b6e0, 42b790).
- **Two vec3 locals that ours overlaps and retail keeps apart** belong to one struct, e.g. `orientation_t orient` (42efb0, 42f2c0).
- **Inliner**: a call is inlined when cost <= 70 in `inl.sh` (9658 sites, no exception within the size budget).
- `refrences/KisakCOD/src/radiant/` (pmesh.cpp and others) is a good shape reference for editor files.
- A constant kept in a register = one more use of it in the source. Two ternaries on one test = out-of-line else block. `if (i > 0) do { } while (i > 0)` stops unrolling.
- **Real arrays plus vector helpers** (`dir[2]` + VectorMA2, Vec3Avg) instead of scalars: 405bb0 42% to 83%, 4061f0 53% to exact. Holes in the frame = a small local index array (`ring[4]`, `quad[2][2]`).
- `map->SetAt(k, v)` instead of `(*map)[k] = v` (41f910). Declare the pointer inside each branch, not before the `if` (418ec0). `memset` on int arrays instead of `= {0}` (41fb20 33% to 99%).
- **Name every point**: `const float *a = ..., *b = ..., *c = ...;` then subtract (421500: 33% to 98%); naming only one of them gave 45%.
- Small fixed loops: `do { } while (i < N)` stays rolled where a counted `for` unrolls (0x470d80). Closing brush lines (45a220, SetupVertexSelection, Sys_MarkMapModified, version++) are one inlined `FUN_004559f0(def, snap, markMap)`; with it the plain `for` in 0x426480 stays rolled too (32% to exact).
- Inliner budget: each source loop in the caller makes later call sites hotter, loops inside an inlined callee do not. Call the real helper instead of writing its loop (0x4683e0, Texture_ClearInUse).
- A caller that sets two register arguments in the wrong order: swap the callee's parameters (0x4379f0, 0x46e520).
- Name the float: `float d = DotProduct(a, n); VectorMA(a, -d, n, a);` gives retail's store and reload (0x467be0).
- Do not cache `b->owner->def` in a local, repeat the expression (0x4699b0).
- **Exception frame in ours, none in retail** (or an extra `mov [ebp-4], -1`): a callee is non-throwing in retail because it has C linkage. `extern "C"` on the assert function 47d980, Com_Error and Com_Printf fixed 49ce70 and 49bed0. Look for more of these before fighting registers.
- **Scratch register rotation** eax/ecx/edx follows source order: a shifted rotation = a statement in the wrong place (451230, 450d90).
- **Vector pairs as arrays** (`vec3_t pts[2]`, `axis[2]`) fix swapped stack slots (44e4b0, 47b180, 450d90, 451230). `Vector4Set(out, p[0], p[1], p[2], 1)` instead of VectorCopy plus `[3] = 1` (44eb10 26% to 99%).
- `push eax` after a call can be the out pointer still in eax, not a return value. `static_cast<qboolean>(a || b)` gives `mov eax, 1` (40c210).
- **Globals as members of one `g_qeglobals` struct** fix load order (Drag_Begin). `unsigned char colors[4][4]` + Byte4Copy sits beside the /GS cookie (45bfc0). `winding_t` is `points[8]`.
- Take the element into a local once (`const winding_t *w = f->w`), but re-read `b->def`, `e->eclass`, `radMat` each time (45afc0, 45d450, 45c420). VectorSet plus local mins/maxs copies (45b840 29% to exact).
- `~/radtools/l/free.py` after a build lists unclaimed functions whose bytes already sit in our exe; confirm each with `sc`.
- One flat `while (1)` with `continue` instead of nested loops (4a2250 46% to exact); `if (n) { p = obj->arr; for (...) }` with local array pointers (DObjCreate); flat index `lu[i*3+j]` for unrolled-by-4 loops (494000); `CRect part = rc;` edited per call (446f50).
- **vec3_t and trace locals at function top, not inside the loop body**: no value is kept across the copies and `b->owner` is read again (4168c0, 82% to exact).
- **Two doubles on swapped stack slots** follow first use in the expressions, not the declarations: `-(y * s) + x * c` instead of `x * c - y * s` (489260).
- Call the existing small function or method instead of writing its body out: FUN_0046e4a0 (4168c0), drawSelection (406610, 71% to 98%). Its globals as `g_qeglobals` members fix late stores in the inlined copies (409e10, 40a3d0).
- Two scalars as `int x[2], y[2]` fix slot order (406610). Q3 text verbatim works for message handlers (OnSize, OnDestroy). Inline class members declared without a body in a local class view let LTCG inline them (41bde0).
- Shared engine code: take the text from the finished client first, `dev/cod2engine/archive/mp-1.0/src` (read only). Keep line counts, asserts carry line numbers (DB_EnumXAssets).
- Globals next to a table belong to the table: the clean gate checks the AdvCurveDlg bindings (4015a0 = `g_curveControls[i].maximum`).
- `sqrtf(x)` instead of `(float)sqrt(x)` fixes a load that sits after the call (4992b0); `fabs(float)` from math.h gives `call _fabs` with a float store on each side (499890).
- **Per-loop or shared loop variable** (`for (int n` against one function-scope `int n`) flips SIB base/index and x87 operand order (4354b0 to exact, 4348e0 88% to 97%).
- Nest a call used once as an argument instead of naming its result: one local less flips fadd orders and stack slots (4348e0 88% to 99%).
- A flag byte in the g_qeglobals range as a `bool` member, not an extern: 42a890 54% to exact, 434690 78% to 99%.
- **FUN_004559f0(b, snap, markMap) is the rebuild wrapper**: call it, never write 45a220 + SetupVertexSelection + Sys_MarkMapModified + version++ out. Stack alignment levels count source call sites, so written-out bodies raise them (4884a0).
- `bool found` set in the search loop, then `if (found)` after it (46f6b0). One `const float *normal = f->plane.normal` for both the call and the dot product frees a register (460470).
- "+4/+8 frame" and "early push" leftovers are stack alignment levels, not registers: look at call sites in the source, also in callees.
- **Explicit `(float)` cast around a finished float expression** (`pos[i] = (float)(a + b - c);`, `(int)((float)(w / 6.0f) + 0.5)`) moves stores and loads around it with no other change: 44d7e0 (two store/fld swaps), 44eea0, 446c20 (a push/store swap 60 instructions later).
- **Body inside the `case`** (locals in `case X: { ... break; }`, not after the switch) stops temporaries sharing one stack slot: frame 0x2c to 0x44, 446e00. Use when only `sub esp` and slots differ and ours is smaller.
- **Stack slots as pairs**: a scalar with an unused dword beside it was an 8-byte array in the source (`int x[2], y[2];`, all slots of 4520d0).
- **Global that a pointer store may not cross**: make it a member of the real struct whose address is taken (`g_qeglobals.d_texturewin.width`, 4417f0).
- **Loop head reloads a field just stored**: `for (int i = it->n + 1; it->n = i, it->n != count; i = it->n + 1)` (4417f0).
- **Operand order of `a ^ b`, `a + b` follows first reference of the variable**: `unsigned int prev = 0;` (dead init) flipped it in SL_FreeString; `const float *b = NULL;` fixed the fld order in 40c210. `const float *normal = planes[i].normal;` taken after the cross fixed the dot order in 44c620.
- **`push imm` instead of a kept zero register after an inlined-helper call**: the helper is plain `inline`, not `static inline` (Vector4Compare, 44d7e0).
- **Fast tries**: compile one file from `build/src` with plain `cl /O2 /Oy- /Op /GS /DV=n` (no /GL) and 20 `#if V==n` bodies, read the /Fa listing. 2 to 30 s for the lot. Confirm in a real build: spills and x87 order can differ under /LTCG.

## 2026-12-09 late: from lanes a and e, plus MapInfo
- Sum load order on equal shapes: the same sum through a small inline helper (`EntTotal(w)`, `EntTotal(p)`) gives the retail order (41fb20).
- Inline mode predicate, two calls instead of a `flags` local, one shared `dir` (462760). c2 walks callees in prototype order.
- Stack slots: do not guess, log the packer. From the worktree after a build: `SLOTS=1 bash ~/radtools/lane-e-ow/run.sh '?Name@Class'`, output `build/ow/ow.txt` (13 s). `NAMES=1 GAIN=1` shows the register priorities (use a short name prefix).
- Operand order: `bash ~/radtools/lane-e-ph/run.sh '?FUN_...'`, read with `~/radtools/lane-e-ph/phk.py build/ow/ph.txt 107d6ca8`.
- A reload pair in swapped order on a join (4520d0) follows colour node ids, which follow the whole link: leave it until the rest is done.
- Stack alignment levels of our own link in 20 s: run `~/radtools/aln.sh` in a built worktree, then grep `build/aln/levels.txt` (level, flags, callees with call-site counts). fl 0x600 = and esp,-8; 0x800 = entered aligned; 0x400 = frame padding. Rule in docs/knowledge/compiler/msvc71-c2.md.

Added 12-09 evening (lane-c):
- **Client text first, declarations included**: SL_FreeString needed its `const char *str` local and the store inside the search loop; DObjCreateDuplicateParts its `while` + `goto next; next: ++n; sum += ...`.
- **Loop step order**: `++i` before or after the last `sum += ...` decides the slots of equal-weight spilled variables; skipping to the step with `continue` / `goto next` instead of nesting the body in an `if` gave the outer variable its register (4a19a0 64% to exact).
- **`for (int i` in one loop of several** shifts the symbol ids behind it and flips fadd orders in a later loop (4abb70).
- **Missing `add esp` between two calls** = a block ended there: write separate tests of the same condition (`if (v < 4) A(); if (v >= 4) B(); else C();`), the compiler joins the jumps (431890).
- `sqrtf(x)` for `(float)sqrt(x)` also moves `add esp, 8` behind the store (437400). Two spilled pointers on swapped slots = two members of one local struct (47d510).
- A folded `0 < n - 1` loop entry test counts as a use of the constant 0 and can keep 0 in a register (436dc0).
- **Term order by arithmetic, not luck** (45ebf0): keys come from symbol ids in first-reference order (docs/knowledge/gfx/KNOWLEDGE.md, "TERM / OPERAND ORDER KEY"). When only one dot product is in the wrong order, change how many locals are first used before that array: `for (int i` in one loop and an outer `i` in the other shifted `vecs` by one and fixed both sums. Start from the full Q3 text.
- **`[a+b]` address order** is the same key: dropping one pointer local (`entity_t *owner`, reading `b->owner` each time) flipped `[edx+ecx+0xa4]` to `[ecx+edx+0xa4]` (457bd0).
- **Count the locals (4348e0, 2379 B, exact)**: loop address symbols are numbered after all user locals, so every extra local anywhere in the function, also behind the loops, moves all of them by one. Only fadd or `[a+b]` orders wrong = try 1, 2, 3, 4 more (or fewer) short-lived locals that cost no code: `void *old = p->cache; if (old) free(old);`, a result named instead of nested. Dump the ids with lane-e-ph/run.sh: load keys compare (id & 3), sums of two symbols compare (id & 0x3ff).
- **Vector helpers move the numbers in big steps** (406610, 3808 B, exact): one VectorMA instead of three written-out lines shifted the loop symbols by -100, each VectorCopy by +9. Parameter order of a callee decides the order of the register loads before the call (xor edi / lea ebx).
- **Ours re-reads `[ebx+8]`, retail spills the value (44f630, 2994 B, exact)**: c2 repeats a load instead of spilling it only when nothing in the live range may write that memory, and loading a global into a register counts as a write to that global's symbol (c2 0x1073f5ea, alias check 0x107b0138). A plain `extern int` never aliases a pointer; a member of `g_qeglobals` does. So a missing spill beside a global read = that global is a struct member (here d_exclude at 0x1129888).
- **Unused parameters vanish under /LTCG (474230, exact)**: c2 drops an argument the callee never reads, but the caller still shares its value. Only scratch picks around a call wrong = compare the callee with its siblings and give it the parameter they all have (0x45ebf0 takes `brushdef_t *b` first, like 0x4593c0, 0x459530, 0x4596a0). Change the symbol in ledger/matches.tsv too.
- **Register swaps: log the picks first.** `PICK=1 GAIN=1 NAMES=1 bash ~/radtools/lane-c-ow/run.sh '?Name'`, then `python3 ~/radtools/lane-c-ow/pops.py`: each variable in colouring order with priority (n3), gain (n16), free registers and the one taken. Equal n3: the later definition goes first. Gain <= 0 = memory. Free ties go esi, edi, ebx. Constants in a loop count as candidates too.
- **Corner order adds priority (436dc0, exact)**: `d = &v[n + 1]; a = &v[n];` instead of `a` first makes `&v[n]` its own register candidate in that block, with no change in code. It raised `mesh` from 136 to 144, past the variable that had its register.
- **Sum order `(height - r) + col` against `(col - r) + height` (427ef0, 3216 B, exact)**: a column symbol sorts by (id & 0x3ff) << 6, a load by (id & 3) << 14, larger first. The column had id 0x7f0; pushing the ids past 0x800 flipped it. Ids come in blocks of 32: about 16 more intermediate expressions (VectorSubtract / VectorAdd written out per component) moved all later ids by 0x20. Each extra user symbol also counts: past 0x1f a local lands in a later block and its own sums flip, so one local went away again (`(bool)(...)` in the test instead of a `bool bFlip`).
