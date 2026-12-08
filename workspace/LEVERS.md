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
