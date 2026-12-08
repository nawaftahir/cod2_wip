
For the CoD2 engine reconstruction ([[project_engine_reconstruction]]), **Ghidra FID (Function ID)
is the wrong tool** and was ruled out empirically on 2026-08-30:

- FID exists to *identify* unknown functions. Our identification is already 100% done —
  `names_1.0.json` names **2,599** `.text` functions (from CoD2rev's IDA DB), ~50 with
  `sub_` unnamed entries.
- `cod2_lnxded` is **dynamically linked** and stripped, so there is no statically-linked libc/
  libstdc++ body for FID to name; those go through the PLT and are already resolved.
- FID hashes *masked instruction bodies*, so it cannot tell you the **C source shape** that makes
  gcc-3.3.4 -O0 emit those bytes — and source-shape recovery is the entire remaining bottleneck.

**What DOES work: Quake III Arena source as a shape oracle.**
Source at `dev/refrences/Quake-III-Arena/code/`. CoD2's qcommon/ and its GSC preprocessor/lexer
descend from Q3. Measured overlap: **516 CoD2 names have a same-named Q3 ancestor; 336 unmatched**
(alias `Cvar_`->`Dvar_`, `Q_`->`I_`). Pools: botlib/l_precomp.c 62, botlib/l_script.c 29,
qcommon/files.c 26, game/bg_pmove.c 17, qcommon/common.c 15, server/sv_main.c 14, cm_load.c 11,
g_active.c 11, sv_client.c 10, net_chan.c 9.

Method: **Q3 body gives algorithm + local names + struct layout; the Hex-Rays decomp gives exact
branch polarity and frame shape and WINS where they disagree** (IW edited some bodies). Where they
agree the Q3 body matches verbatim. `define_t` layout is unchanged from Q3 (next@24, hashnext@28).

**Automated by `dev/reverse/tools/q3lift.py`** (built 2026-08-30). It emits a standalone TU per
function (Q3 botlib headers embedded + the Q3 .c preamble + the Q3 body verbatim), runs match.py,
and buckets MATCH / NEAR / COMPILE_FAIL with no LLM in the loop:
    python3 tools/q3lift.py --list                      # unmatched yield per Q3 file
    python3 tools/q3lift.py --q3file botlib/l_precomp.c # sweep one file
Winning bodies are then emitted wholesale into the real TU (scratch helper `emit_tu.py`) and
re-verified in-context. Results: **botlib/l_precomp.c -> scr_precompiler.c 23/23 MATCH**,
**botlib/l_script.c -> scr_scriptlib.c 8/8 MATCH**. Branch went 894 -> 962 matched rows.

Two codegen rules found (also in DIVERGENCES.md):
- `int register x;` is load-bearing — it makes gcc-3.3.4 emit SIB (`[edx+eax*1]`); dropping
  `register` folds the index to an `add`. Never clean up Q3's register declarations.
- A missing libc prototype changes argument EVALUATION ORDER. q3lift's prelude declares
  strcmp/strcpy/strlen/etc. If a call-heavy body is NEAR at the first arg setup, suspect this.

Prefer Q3's literal branch shape over the decomp's — Hex-Rays normalizes if/else polarity. The
decomp still wins where IW genuinely edited the body.

Note botlib was copied into CoD2 nearly untouched (hence 23/23); qcommon/game were rewritten far
more by IW, so expect a much lower free-win rate there.
