Workspace dev/claude, started 2026-09-23 for "reconstruct the copied-from-original parts" (goal: real link + whole-file sha).

- `tu/<dir>/<name>.cpp` = clean TU in retail function order; `sh tools/tu_build.sh SRC` → build/tu/NAME.o;
  `python3 tools/tu_verify.py OBJ TEXT_VA -v` links with ld at retail addresses (solved from reloc sites + LSDA ptrs), compares .text/.rodata/.data/.gcc_except_table/.eh_frame FDEs. Prints TU VERIFIED.
- Registry: `tu/tus.txt` (sort `-b -k2,2`); `bash tools/tu_all.sh` verifies all. 17 TUs / 122,507 B .text at f085cdb (2026-09-23).
- Drafting loop: `tools/tu_reorder.py SRC LO HI -o tu/scratch/auto/X.cpp ALIAS=NAME` (sources must be inside repo for docker) → tu_build → `tu_fncmp.py OBJ LO HI` per fn → tu_verify. Byte-exact bodies often already exist in src/standalone/*.cpp; swap them in.
- tu_verify 'address conflict' on a callee = wrong callee name (e.g. retail sv_ccmds calls SV_Cmd_Argc/Argv, not Cmd_Argc/Argv).
- Codegen PINNED: `c ? -y : y` → temp slot + in-place negate; `if(!p) return;` → jne body; jmp end; fxch presence reveals compare operand order; bool fn returning int = +6 B setne/movzbl; callee `throw()` suppresses caller FDE; `&p->arr` null check → `cmp $-off,p`.
- com_math.h TU_CLEAN helper order: scalar block (I_fsel..FastSinCos) then vector block (Vector2Clear..DotProduct4); VectorCompare/LengthSquared/Inverse externs under `#ifndef TU_CLEAN`. Not yet modelled: VectorLength, Vec4LengthSq, sub_080b333c, sub_80A8F9A.
- Cross-TU decl mismatch (Mantle_IsWeaponInactive bool vs int) = define-rename around includes, before qcommon.h.
- PINNED toolchain facts:
  - gas needs `-Wa,--traditional-format` (keeps DW_CFA_advance_loc4).
  - libc decls had no throw(): overlay `src/compat/sysroot_nothrow/sys/cdefs.h` with empty `__THROW`.
  - retail gcc was configured WITHOUT HAVE_AS_LEB128 (LSDA call-site enc 0x03 udata4) → image `cod2-gcc334-period` (docker/Dockerfile.gcc334-period). Implies original box had binutils < 2.11 (fits egcs-built crt, RH6-era).
  - `-DTU_CLEAN` switches SAN header statics to `TU_STATIC`=static inline / extern tables; default build unaffected (100% re-measured).
  - gcc 3.3.4 emits file-scope globals in decl order, `static` ones after → retail used plain globals where order demands.
- Boundary evidence: tools/eh_tus.py, ref_graph.py, tu_bounds.py (data/*.json are generated, not committed).
Related: [[project-recon-runtime-boot]], [[project-recon-100-percent]]
- .bss layout: large arrays (incl. function-local statics like Cmd_Args buffer) sit on 128-byte boundaries in retail → `__attribute__((aligned(128)))`; g++ emits globals in declaration order, statics after.
- Server code calls the SV_Cmd_* twins (Argc/Argv/ArgvBuffer/TokenizeString/ExecuteString) — distinct copies in cmd TU; cmd.h TU_CLEAN declares them as real fns.
- A non-static fn placed AFTER a TU's trailing static-inline helpers (e.g. Com_SyncThreads 0x806283e after I_fround) = header `inline` → .gnu.linkonce.t; tu_build.sh folds linkonce into .text (ld -r) to verify.
- .bss static ordering: file statics + function-local statics are emitted in SOURCE ORDER after all globals (move a static's declaration to reposition it). Unreferenced gaps = filler `com_unreferencedN` (size pinned, name unknown).
- Retail common calls libc vsnprintf/strcmp directly (not Q_vsnprintf/I_strcmp). __DATE__ must be "Oct 24 2005". Hex escapes: "\x15C…" eats the C — split literals.
- IW3 field_t layout {cursor,scroll,drawWidth,widthInChars,charHeight,fixedSize,buffer[256]} matches retail 0x118 (TU_CLEAN in qcommon.h).

## scr_animtree lessons (2026-09-23, b14a72c)
- Arg passed as plain `mov` of an int temp into a narrow (bool/char) param = the caller wrote the `||`/`&&` expression INLINE as the argument (gcc folds (int)(a||b) → int temp, movl $0/$1). A named local gives movsbl/movzbl instead.
- String-literal order in .rodata follows the definition point of an initialized array: place `static const char *tbl[] = {...}` right before the function that uses it, not at file top.
- Base the clean TU on the byte-matching sources (placed.json obj → Makefile rule → src path), rename to CoD2rev names; don't start from CoD2rev bodies (19/20 diverged).
- 1.0 signatures (TU_CLEAN in script_public.h): SL_GetString_/SL_GetLowercaseString_(str,user,type=4), Scr_EmitAnimationInternal(...,sourcePos). scrParserPub @0x8283ed4 (.scriptfilename +8, .sourceBuf +0xc).
- Scratch tool: $SP/fdiff.sh OBJ SYM VA = normalized instruction diff vs retail.
- scr_compiler (2026-09-23): same inline `a && f()` arg pattern replaced the asm("EmitStatement") int-alias; `bool f(){ switch{ case: return g(); } }` (direct returns) = retail's plain `mov -4,%eax` return, a local `int result` adds setne.
- Identical-body twins get told apart by retail call targets (grep "call   VA" in text.dis): 0x806df32=EmitShort, 0x806df60=EmitUnsignedShort, 0x806df0e=EmitInteger, 0x806e004=EmitCodepos; 0x80733da=Scr_CalcLocalVarsFormalParameterListInternal; 0x8071934=Scr_CalcLocalVarsBinaryEqualsOperatorExpression; 0x806f2b2 = descriptive Scr_CalcLocalVarsLocalVariableRef.
- 1.0 parse enum: ENUM_breakpoint 0x4B, prof_begin 0x4C, prof_end 0x4D (TU_CLEAN in script_public.h); scrCompileGlob (0x8202860) is declared BEFORE scrCompilePub (0x8202a40).
- $SP/srcs.py LO HI [-v] = source file per placed fn (placed.json obj → Makefile rule); sv*_ objects are symvar clones of the adopted TU.

## parser/stringlist/variable lessons (2026-09-23, d87740a)
- Every TU starts 4-aligned; a fn at a 2-mod-4 VA continues the previous TU. A long string at a 32-aligned .rodata VA can still be the same TU.
- Retail binary is stripped: use CoD2rev names, descriptive names otherwise; identical twins are told apart by CoD2rev source order.
- scr_parser TU also holds the parse-tree node builders (node0..node8, node_pos, prepend/append/concat_list).
- scr_variable owns .data scrClassMap (0x815ab80) + var_typename (0x815abc0), strings at .rodata 0x813fb00 — define them (non-static) at TU top. 1.0 Scr_ShutdownVariables frees scrVarPub.gameId (not tempVariable).
- float fn returning `f() + 1.0f` with float callee = no return-temp rounding (fld1; faddp; leave). `+ 1.0` (double) adds fstps/flds temp. Caller `usage += floatfn()` = call; flds; faddp.
- Two identical case bodies swapped in a jump table (.rodata entries swapped, .text MATCH) → swap the case labels in source.
- fncmp "0 B differ, size -1" = trailing pad only, harmless; tu_verify is the referee. tu_reorder misses fns whose return type starts with `union` (leaves them at TU top).
- scr_vm (2026-09-23): .bss = g_EndPos (0x83d4100), g_script_error[33], g_script_error_level, then scrVmGlob/scrVmPub aligned(128). CoD2rev swaps VM_Shutdown/Scr_ShutdownVariables bodies (1.0: VM_Shutdown frees tempVariable, called first). Scr_Read*/Scr_GetLocalVar* are static inline defined at TU top → emitted after I_fround/VectorCopy in retail order (tu_reorder moves them to the end, so hoist them back: $SP/vmpost.sh). Scr_Error is NOT noreturn — retail just falls through; write if-without-else.

## scr_yacc lessons (C TU, VERIFIED 0x8085274, 2026-09-23)
- C TU flags: `-falign-functions=1` (odd-VA fns). Leave COMMON on (no -fno-common): byacc/flex uninit globals (yytext, yyleng, yychar, yylval, yyval, yyss, yyvs, yyssp, yyvsp, yyerrflag, yynerrs) are COMMON, placed far away by the final link. tu_verify now solves SHN_COMMON like undefined.
- gcc-3.3.4 C data order: non-static zero-init globals emit immediately (.bss); statics (init or not) are DEFERRED to TU end in decl order; static with non-zero init (yy_init=1) emits immediately in .data -> place its decl where retail has it.
- Decompiler table over-reads: yy_ec 564->256, yytable/yycheck 2064->2052 (yycheck[2052] was yy_init's 1). Table size = next retail symbol VA - this VA.
- `if (!b) return;` = cmp; jne body; jmp end (vs `if (b) {…}` = je end).
- Phase-4: yacc C TU calls C++-mangled node*/SL_*/CompileError — needs extern "C" at real link. node1_ declared (int) here, (sval_u) in parsetree; same ABI.

## com_files lessons (45c4539)
- Function-static locals: first-declared static is laid out FIRST in .bss (Array64 before flip).
- A missing FDE = the fn looks nothrow to g++. A `throw()` redeclaration of a libc fn (strstr) makes a fn whose only call is that fn nothrow → FDE dropped. Retail had the FDE, so don't redeclare with throw().
- Fns called cross-TU must be extern in BOTH TUs (com_files_mp had them static → header clash).

## g_scr_main lessons
- TU start: trailing inlines (Vector*, DotProduct) END the previous TU; the next TU starts right after them, not at the tu_map range start.
- Global tables with string initializers emit their strings where the table is defined; move the table next to its first user to match .rodata order.
- Hex escape trap: "\x15Could" parses as \x15C; write "\x15" "Could".
- tu_verify now solves externals referenced only from .data/.rodata (function tables) from the slot bytes.
- After draft.sh fixes function order, edit tu/scratch/auto/NAME.cpp directly and rebuild with $SP/rb.sh NAME LO HI; $SP/rodiff.py OBJ RODATA_VA shows the first string diff.

## bg_pmove lessons
- Trailing inline emission order = DEFINITION order (header order, then .cpp-defined ones), then inlines only referenced by other inlines. A needed inline position between header fns => it lives in the header (added I_square, Vec2Length under TU_CLEAN).
- I_clamp (TU_CLEAN) = I_sel(min - val, min, I_sel(val - max, max, val)).
- Variant objects `svNN_*` are symvar clones of the base object (same source); `sa_*` are standalone sources with ad-hoc types — swap bodies in and retype.
- RECON_* ifdef: the placed object tells which branch matched (base object = #else when a donor script sets -D).
- Unreferenced .rodata floats between the last function's constants and a const table = unreferenced file-scope consts; a >=32-byte array would be 32-aligned, so split by observed alignment.
- Non-static .data globals emit in declaration order; retail order read off the solved per-site bases.
- (09-23, bg_weapons 9ba0954) Header `inline` (non-static) fns = .gnu.linkonce.t; retail keeps FIRST copy in link order, appended after that TU's trailing statics (Com_BitCheck/Set @0x80d9e84, Com_BitClear @0x80f0400). tu_build renames them .lo.*; tu_verify places at solved call-site VA, else folds after .text if retail bytes match.
- A fn with NO FDE in retail = calls only nothrow fns (defined earlier in TU or header inline). Extra FDEs in ours => a callee should be inline/defined-earlier.
- Function-local `static const int k = 40;` (unused) is emitted at the START of that function's .rodata; file-scope int/char consts go to TU end.
- .bss globals emitted in declaration order (retail bg_weapons: count var before its array).
- tu_verify now rejects an external solved onto a function defined in the same TU => found misnamed calls (Com_SetCinematic=COM_PlayIntroMovies, NetProf_*, GetVarType=GetObjectType(int ret), node_lowercase=LowerCase, Scr_EntityForRef=GetEntity).
- Cleanup TODO: decompiler locals vN remain in cm_trace, bg_mantle, g_scr_main_mp (rename-only, no codegen change).

## .bss order rule (g++ 3.3.4, proven with -S 2026-09-23)
- Non-static uninitialized globals go straight into .bss FIRST (all of them, before any static), whatever their position.
- Statics (file-scope and function-local) are `.local/.comm`, emitted at their declaration point in text order; a function's local statics are emitted just before its body. So .bss order of statics = source order.
- Retail putting a big array AFTER a function's "local" statics means those statics were file-scope, declared before the array (bg_animation_mp: ScriptFileBuffer/bScriptFileLoaded, weaponStrings).
- A retail string with `\x15` prefix = ERR_DROP message; diff the TU's rodata as a string sequence vs retail to find wrong literals/misplaced tables fast.
- Callers' external resolving onto our own first function ("lands on") = our function has the wrong name (BG_StringHashValue_Lwr was really BG_StringHashValue).
- `mov 0x4(%eax),%eax; cmp $1,%eax; je A; jmp B` = one-case `switch`, not if/else (if/else gives `cmpl $1,0x4(%eax); jne`).
- Chained `a = b = 1.0f - x` spills to a separate temp slot (padded 16) + stores both from eax; `1.0 - x` reads back b instead.
- Retail function with NO FDE that calls an external => that callee is a header `inline` (Vec3Lerp): kept copy sits after the static inlines of the first TU in link order that uses it (bg_misc tail @0x80deb7a).
- centity_t (server leftover, cg_predict_mp): nextState @0xf0, byte nextValid..bTrailMade, lerpOrigin @0x1ec, lerpAngles @0x1f8.
- Early returns: `cmp a; jne END` + `cmp b; jne END` (no je/jmp pair) = ONE `if ( a || b ) return;` (gcc jump-threads DROP->return). Separate `if (a) return;` gives `je skip; jmp END`. `(x!=0 && x!=1) || f` gives `cmp0 je L; cmp1 jne END; L: test f; jne END`. Plain `if (a||b) {body}` always gives `je/je/jmp` in g++3.3 -O0.
- Sibling block-scope vars share a stack slot; block vars are laid out after ALL function-scope vars (move arrays to function scope to shift a block ptr below them).
- A const global table with pointers goes in .rodata (not .data); a table's name strings are emitted where the table is defined -> define it after the functions (extern-declare first) when retail has the names last.
- Scr_AllocString takes (const char *, int user) in retail (2nd ignored); san header has it under TU_CLEAN.

## g_combat_mp DEFERRED (2026-09-23)
- Draft tu/scratch/auto/gcb.cpp (0x80feec0-0x81005e0): rodata/data/bss MATCH; every fn exact except G_Damage.
- G_Damage: retail `je` (die==NULL) lands on the `jmp END` after `call *die` (not forwarded, 2-byte je). g++3.3 -O0 forwards it in ~30 tested forms.
- Only thing that blocks forwarding: a `while(0)` loop in the join block (loop notes). But it also emits a `nop` (emit_nop when last insn is a CODE_LABEL) -> still wrong. A block-scoped `{int i; while(0);}` doesn't block at all.
- 2026-09-24 retry: clean draft tu/scratch/g_combat_mp.cpp matches every fn but G_Damage (player_die needs the `if (pm_type != PM_NORMAL) { if (== PM_NORMAL_LINKED) goto alive; return; }` shape). Also forwarded (do not retry): `(die = x) != 0`, `if(!die){}else`, ternary call, else-if pain, goto out, trailing return, do{}while(0) around die/pain/call, block-scoped die/pain decls.
- Data facts found: bulletPriorityMap@0x816778c, riflePriorityMap@0x816779f are defined in g_combat_mp .data (after g_HitLocNames); modNames defined after G_ParseHitLocDmgTable; bss order g_fHitLocDamageMult then g_HitLocConstNames; empty fn @0x80ff174 (named TossClientItems, inferred).
- Deferred emission (g++3.3): `static const` file-scope tables are output at TU END, after trailing inlines, in definition order; their name strings follow the inline helpers' float consts. Non-const statics and external-linkage tables emit at their definition point. Use `static const` when retail's table strings sit after the helper consts (g_hudelem_mp).
- Q_rint is a per-TU header inline (TU_STATIC in com_math.h after I_fmin, TU_CLEAN only).
- Vec3Avg (0.5f) sits between VectorSubtract and VectorScale in header order (TU_CLEAN copy in com_math.h).
- libc math decls had no `__const__` attribute: with it, g++ swaps ebx/esi for addresses live across floor/ceil calls. Overlay cdefs.h does `#define __const__ __unused__` (commit f49b037).
- Linkage decides .rodata position: `static const`/plain namespace `const` tables are deferred to TU end; a const table emitted at its definition point needs external linkage (`extern const T x[];` before the definition).
- A 20-byte `G_FreeEntity(self)` stub with no name: read the retail spawn table (.data `spawns[]` at 0x8168560, {char*,fn} pairs) to pin SP_* names.
- `if (!x) continue;` / `if (!x) return;` gives `jne body; jmp out`; `if (x) {body}` gives `je out`.
- g++ -O0: an `unsigned char` param gets copied into a local slot (extra bytes); retail `int` params don't.
- 2026-09-24 deferred-inline passes: g++3.3 emits `static inline` fns at TU end in PASSES — pass 1 = those called from normal code (definition order), pass 2 = those first needed by pass-1 fns, etc. So helpers can sit mid-"TU": cm_mesh has capsule traces as `static inline` fns emitted after the first helper block (I_fsel lands last because only I_fmax needs it). If a later block calls an earlier block's static helpers directly, it's the same TU with deferred fns, not a new TU.
- Unreferenced .bss words between known globals: define a plain `int x_unused;` (cm_unused before cme). Unused locals that fill a stack slot are fine (CM_SwapHeader's `count`).
- cm TUs done 09-24: cm_mesh(+capsule), cm_polylib, cm_load_obj, cm_load, com_bsp_load_obj, buildnumber.c (C, no FDE). FloatFromBits/FloatAsInt helpers in q_shared.h TU_CLEAN; memcpy vs Com_Memcpy both used in cm_load_obj (check conflicts list for which).

**Session 09-24 facts:** `while(1)` right after an if-statement emits a `nop` at -O0; `for (;;)` doesn't (PS_ReadNumber). g++ 3.3 omits FDEs for functions that make no calls. glibc's `extern __inline stat` is emitted link-once (`.lo.stat`) by the first TU calling `stat()` — com_files owns it; never wrap it as FS_stat. tu_verify now binds libc imports reached only from link-once code to their PLT slot. botlib (l_memory/l_precomp/l_script) = Q3 source unifdef'd (BOTLIB,NUMBERVALUE,DOLLAR,BINARYNUMBERS,DEFINEHASHING,PUNCTABLE) + answer-key diffs. CRT 0x804a4b0 (244 B) deferred to final link: needs .eh_frame/.dtors/.jcr/GOTPC link-level placement. Never `git add tu/` blindly — it stages tu/scratch. G_Damage (g_combat) blocker: retail 0x80ff9ae is the ONLY je-to-jmp in the whole binary (gcc 3.3 always threads these; if/else, return, goto, do-while(0), -g all still thread) — unusual source construct, unresolved.

**FX TUs 09-24 (FxTemplate e319aaf, Fxexport ceabb81, GenericParser2 41d3aa2):** No STL in the gcc image — local `template<class T> inline void Swap` (emits .lo, lands right). Mac `Refrences/cod2-mp-macho/PC/EffectsCore/*.c` + common_types.h = layout/name oracle. GenericParser2 = Raven's public JK2/JKA GenericParser2.cpp near-verbatim (classes TextPool/GPObject/GPValue/GPGroup/GenericParser2, per-class op new/delete via Z_MallocInternal/Z_FreeInternal, I_strncpyz for lastToken, AddGroup passes no parent, Parse returns directly). `if (val) {...} else {print; return false;}` vs inverted changes size — match polarity. `return f();` vs `bool r = f(); return r;` changes slots. Fxexport's FX_GetBoneIndex calls 0x806c8c0 (net_chan_mp's trailing `return 0` helper, ours `static inline Net_LocalClientNum`) — must become an external symbol before the real link.

**09-25 G_Damage root cause:** the je stays un-forwarded only if the jmp block holds a flow-active non-code insn. A CLOBBER of the hard return reg (REG_FUNCTION_VALUE_P, from `return;` in a NON-void fn, g++ -fpermissive) does it: whole G_Damage then matches except g++'s trailing ret-slot load `mov eax,[ebp-0x24]`. Void C++ fns never emit that clobber. Still DEFERRED; don't retry control-flow forms.
**09-25 STL TUs:** gcc image lacks the C++ include path: tus.txt flags `-I/usr/include/c++/3.3 -I/usr/include/c++/3.3/i486-linux`. stringed_ingame's se_alloc = malloc/free allocator with ONLY default + template-converting ctors (an explicit copy ctor or dtor changes map() frame). tu_verify now places .lo copies transitively from placed copies' call sites. g++ omits FDEs for fns whose callees are all known-nothrow (defined earlier, or throw()). Unreferenced `const int` at namespace scope is emitted at TU end of .rodata. Mac `cod2-mp-macho/PC/stringed/*.c` gave SEH_* names.
**09-25 loc_* dvars:** refs pin loc_language..loc_warningsAsErrors at 0x8523140..0x8523150 (5 ptrs, also ref'd from 0x810e4bd). Sit between dvar.cpp .bss end 0x8523118 and q_shared .bss 0x8523160; memfile/q_parse have no .bss; no refs into 0x8523118-0x852313f. Owner = a 64-aligned (or preceded by 0x20 unref'd) bss block in link order dvar..q_shared — resolve at real link. G_Damage: full g_combat_mp TU VERIFIED with one `__asm__ __volatile__("")` before the die-branch `return;` (tu/scratch/gd2/), pending user approval; `register` dead-store alternative fails (deleted pre-cfg).
**09-25 G_Damage SOLVED (pure C++):** pre-reload *any* INSN blocks try_forward_edges, and delete_trivially_dead_insns (runs before cleanup_cfg) deletes dead SETs but keeps CLOBBERs. A dead `register long long x = ~(long long)v;` (DImode bitwise op, no 32-bit DI pattern -> emit_no_conflict_block CLOBBER + word ops) leaves a lone CLOBBER: je stays on the jmp, zero code emitted. Needs `register` (else MEM + code). Binary .comment = plain FSF "GCC: (GNU) 3.3.4" (no vendor patch). e09f825: 138 TUs, tools/tu_cov.py = 100% .text (371 B nop/zero link fill excluded). Only asm left: tu/crt (glibc start.S, gcc crtstuff CRT_GET_RFIB_DATA) = upstream runtime source.
**09-25 data-attribution rules (gcc 3.3.4):** unused file-scope `static const` still emitted at -O0 (TU .rodata end); unused initialized static at file end lands at .data end; `= 0` goes to .bss; arrays/aggregates >= 32 B get 32-byte alignment (a tail array raises the TU's .bss alignment — only safe if the TU starts 32-aligned); C file-scope uninit = COMMON (placed by ld hash order at .bss tail). A code-less TU uses `-` in tus.txt; unreferenced storage can't be placed by tu_verify (placeholder VA, claims suppressed) — the link checks it. Link-phase facts: [[project-recon-sha-identical-link]].
