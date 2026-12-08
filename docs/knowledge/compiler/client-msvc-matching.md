
2026-09-26, measured in `dev/claude_client` (target/ = real /GL+/LTCG link of server src + speex + opencod2 draft layer):
- **gcc canonicalizations the server source inherited** (MSVC keeps the source form, so the client reveals the original):
  float literal suffix (`1.0` vs `1.0f`: gcc narrows exact double consts), comparison constants (`x < 63` became `x <= 62`),
  `(x & 0xff)` vs byte loads. `lits.py` fixes the first two automatically, verified by `make measure`.
- **LTCG context dominates**: inlining and register conventions depend on whole-program call counts and
  address-taken sets, so shared functions stay unmatched until client code is in the link. opencod2 client files are linked as a draft
  (`target/src/oc/`, own headers, `/alternatename` aliases in oc/alias.cpp, globals.cpp); replace each file with a real port.
- **Mismatched prototypes block LTCG register conventions** (PINNED 09-26): a call bound via `/alternatename`
  (draft decl mangles differently, e.g. `size_t` vs `int`) keeps the callee cdecl; fixing the decl let
  FindMatches match. `ocdecl.py` swaps draft decls for engine ones, `ocrevert.py` undoes names that break a TU
  (228→130 aliases, +18 KB). Its regex once ate `return f(x);`/`else` lines — check reference diffs after bulk edits.
- Makefile had no header deps: a header edit was silently not rebuilt. Now `/showIncludes` → `.d` files.
- Porting: edit the draft (`target/src/oc/`, now tracked) in place from Ghidra `ghidra/out` + KisakCOD
  (CoD4 Hex-Rays = original control flow); `fx.sh <mangled-prefix> <addr>` = rebuild+relink+diff, ~1 min.
  MSVC compare forms: `a < b` → `test ah,5; jp`; `a <= b` → `test ah,0x41; jp`; operand load order follows source.
- Renderer import table (1.0 CL_InitRef stores at 0x40eaec..): slot order = Mac refimport_t with extras
  (DB_EnumXAssets, FX_UpdateAndDraw, DObjGetSurfaceList, DObjGetMaxLodOutDist). `compat/imports.cpp` takes their
  addresses (+12.4 KB). taken.py "ours only" is mostly names_cg noise (misplaced names, round-address data hits).
- Plain (non-/GL) caller does NOT force a callee cdecl: LTCG emits a cdecl stub forwarding to the register body
  (tested 09-26). 1.0 Dvar_FindVar/Dvar_RegisterVariant/Dvar_Reregister are single cdecl bodies, not address-taken,
  no exports — cause still unknown.
- **Struct layout under MSVC** (09-26, +1.9%): msvc71.h `#define __attribute__(x)` silently dropped type-level
  `aligned(n)` (MemoryNode must be 8 B → `ALIGNED(n)` = `__declspec(align(n))`); gcc-era `#pragma pack(1)` for int64
  structs (animation_t is 0x68 in client) and wrapper structs that pad under 8-alignment (bgsAnim_t → flattened as Mac bgs_t).
  `layout.py build/cls.json` lists repeated displacement shifts (ours→client) = layout suspects.
- 1.0 win32 facts (09-26, PINNED on binary): NET_Sleep = `Sleep(msec)` (both sites call Sleep IAT 0x5591dc);
  Com_DedicatedModified (Mac STABS, 212 B) = the dedicated-switch fn 0x4334f0 (server tree's viewlog helper renamed Com_ViewLogModified);
  com_errorEntered 0xafd52c; Sys_NormalExit = DeleteFileA(sys_processSemaphoreFile 0xc16fb0, 32 B). oc/win32/win_net.cpp is a POSIX
  port that can't take winsock under the oc headers → real platform code goes in engine-side `src/win32/`.
- **I_fround in client 1.0 = inline asm** (PINNED 09-26, +4.9 KB): `fld x; fadd bias(double 2^-30 @0x583110, copied to a local); fistp`
  — 114 sites. Server keeps `(int)floor(x+0.5f)`; com_math.h has an `_MSC_VER` branch. Frame still 4 B smaller than 1.0 (unexplained).
  `I_fclamp` = nested I_fsel → `fld; fsub 1; fcomp 0 … fchs` pattern. Sound: 1.0 SND_Update calls 4 non-inlined static helpers
  (volumes 0x44ca10, timescale 0x44d600, env effects 0x44d500, channels 0x44cff0 → slave lerp 0x44ce20); channel-free tests have no pAlias check.
- 09-26 (PINNED, 35.21%): draft `Dvar_Register*_mac` etc. were UNRESOLVED under /FORCE (calls went nowhere) — check
  `grep unresolved build/link.log` and bind to engine decls (`ocdecl.py <names>` now takes non-aliased names; C-linkage
  engine fns need `extern "C"`). Casting a fn to a fn-pointer at a call site = address-taken → LTCG keeps cdecl
  (server's `((void(*)(…))MSG_ReadDeltaPlayerstate)(…)` hack). Speex /TP: file-scope `const` tables need `extern`.
  1.0 CG_RegisterDvars also holds CG_Init's following statements (Mac has it all inlined in CG_Init); legacyHacks =
  plain `LegacyHacks *` global → &static storage. Shared msg code has client-only `cl_shownet` prints (Q3 LOG()).
  SV_ArchiveSnapshot loop = Q3 `continue` chain, `state < CS_CONNECTED`. Speex nb/sb_encode residue (loop-align
  padding, fmul operand order) not fixed by /G5-7 or /GL- (standalone /O2 = 0.39) — deferred.
- **com_math.obj is built /Op** (PINNED 09-26, 36.18→39.98%): every float assignment is stored+reloaded (`fstp [m]; fld [m]`)
  and sqrt goes through `_CIsqrt` (0x555b60) instead of the fsqrt intrinsic. Signature = those round-trips. Per-TU flags go in `tus.txt`.
  FastSinCos = Q3 inline asm (`push eax; push ecx; fld v; fsincos; mov ecx,pCos; mov eax,pSin; fstp [ecx]; fstp [eax]; pop; pop`).
  MSVC only overlaps block-scoped locals: hoisted server-style decls inflate `sub esp` (SV_Trace/SV_TracePassed matched after scoping).
- Client 1.0 has no relocations; imports: winmm, wsock32, mss32 (76 `_AIL_*@N`), d3d9, dsound (ordinals), kernel32, user32, gdi32, advapi32, shell32.
  No PunkBuster, no libwww in 1.0. jpeg is in the renderer DLL, not the exe.
- Naming: `ghidra/names.py` (exact/located/codex) → `cgname.py` (Mac string + call-graph alignment; MSVC int3-padding starts) → `ghidra/ApplyNames.java` + `DecompileAll.java` (project `~/ghidra_projects/cod2mp10`, packets in ghidra/out). "located" (vote) names are often wrong; Mac inlining puts callee strings in callers.
- 09-26 win32 hardware-info TU (PINNED): **tus.txt flag edits don't trigger rebuilds** — `touch` the .cpp. Bool `return x == 6;`
  → `neg/sbb` int form; 1.0's `cmp; sete al` = `if (x == 6) return true; return false;`. A call inlined at one site and
  tail-jumped at another = two separate `return f();` statements. SDK structs need their `pack(4)` (D3DADAPTER_IDENTIFIER9 = 1100 B).
  C++ try/catch(...) around asm matches WITHOUT /GX (/GX drops the SEH frame). Unexplained 4-B hole at the bottom of every 1.0 frame
  holding a double/asm local (RoundUp 0x10 vs 0xc, same as I_fround): not /G5-7, /Op, /arch, /GS, /Oy-, /Ob1, decl order,
  dead asm locals. Quick codegen probe: `docker run --rm -v $PWD:/w -w /w cod2-msvc71-build wine /opt/msvc710/Vc7/bin/cl.exe /nologo /c /O2 /FAs t.cpp`
  (seconds; `__asm` single-line statements run to end of line).
- 09-26 late (PINNED, 41.5→43.7%+): 1.0 Com_Memset/Com_Memcpy/_copyDWord = Q3 win32 inline asm (0x42c1e0/0x42c0b0/0x42c020);
  stops memset dead-store elim. Win32 path sep `'\\'` (q_shared PATH_SEP, botlib PATHSEPERATOR_CHAR). Attachment bounds `< 7`/`>= 7`,
  objectives `>= MAX_OBJECTIVES`, ColorIndex `>= 10`, I_CleanStr `c <= 0x7E`, pushed events `& (MAX-1)` (not byte cast).
  fdiff: `-` = ours, `+` = client. Float literal direction varies per site (DEG2RAD sites are `0.017453292f` float; some `== 1.0` double) —
  read the client operand size, don't bulk-convert. Aliased draft decls force cdecl on the callee: FS_ListFiles/GetFileList/FreeFileList/
  ListFilteredFiles fixed (1.0 FS_ListFilteredFiles takes path in edx). `/Op` on bg_pmove = worse. `alldiff.py` (claude_client) scan
  (unmatched fn × names_1.0.tsv address → diff-line count) finds cheap targets incl. <150 B fns that classify.py skips.
- 09-26 (PINNED, 44.93%): MSVC /O2 folds `x * c1 * c2` into one constant; the client's two separate fmuls = parenthesized
  macro form `(x * c1) * c2` (CG_CalcFov DEG2RAD/RAD2DEG). Float overloads `tan/atan(float)` inline to fptan/fpatan; `acos(float)` is
  NOT inlined in our LTCG build (client inlines it, Mantle_FindMantleSurface; unresolved). Float `x * 57.29f` after a double libcall
  = the float overload (dword const); double arg → qword const. names_1.0.tsv "located" addrs can be off (CG_CalcFov = 0x4c9080, not +4).
  LAN_* bounds = Q3 `n < 0 || n >= 128`; LAN_MarkServerDirty Q3 `count = 128` before the switch.
- 09-26 (PINNED, 45.21%): MSVC also REORDERS float mul chains freely unless parenthesized — client operand order = source parens
  (PM_AdjustAimSpreadScale `(fabs * turnAdd * 0.01f) / frametime`, Voice level `(v / 32767.0f) / 6.0f`, PM_Footsteps `(speed / scale) * k`).
  **LTCG keeps a param on the stack when the body modifies it** (1.0 FS_ListFilteredFiles iterates `searchPath` itself →
  searchpath pushed, path in edx; fixed FS_Dir_f/FS_NewDir_f callers). 1.0 FS_UseSearchPath has a 2nd check
  `localized && language != loc_language->current.integer` (PINNED, 4 inlined sites) — adding it matches FS_GetOSPath/FindOSPathDir/
  SetRestrictions but flips FS_FOpenFileRead_Internal's `file` param off ebx (loses 6.8 KB of callers); left OUT for now, unresolved.
  Com_LoadDvarsFromBuffer returns qboolean (eax), CM_RayIntersectTriangle returns bool (al).
- Script timeout is rdtsc, not Sys_Milliseconds: retail 0x480c40 = Scr_ResetTimeout `starttime = (int)(rdtsc>>2)`, jumpback check `(int)(now - start) >= (int)0xFF000000`. Done via `static inline unsigned __int64 Scr_ReadTsc() { __asm rdtsc }` in scr_vm.cpp (10-03).
- LTCG call-cycle order (HYPOTHESIS): in a recursive SCC the callee compiled later can't be inlined and can't get a custom convention. Retail inlines RemoveRefToValue into FreeValue (0x476640) so FreeValue stays out-of-line in VM_ExecuteInternal (10.9 KB) and Scr_FreeGameVariable inlines into Scr_ShutdownSystem; ours does the reverse. Hand-inlining the switch flipped RemoveRefToObject to cdecl, so it's reverted. Likely explains G_Say cdecl too.
- Loop cost: link-only 25 s; full measure about 2 min. MSVC under Wine leaves `_CL_*` temps and `core.*` in src/ (gitignored).

Related: [[reference-client-rich-ltcg]] [[project-engine-reconstruction]]
