# Radiant: resume here (Claude is the only worker; web and Gemini lanes are closed, 2026-11-10)

After /clear: read this file, then `workspace/OFFSET_PLAN.md`. Update this file before ending a session.
Worktree `cod2_wip/.worktrees/claude`, branch `radiant/claude`. Native Linux shell since 2026-11-13
(no more `wsl.exe`/PowerShell): `make -C cod2_wip/.worktrees/claude gate` directly; the docker socket is
only reachable outside the agent sandbox. Logs in /tmp. Before a clean gate, clear `build/obj` and
`build/src` (chown first with the alpine docker one-liner if a container left them root-owned).

## State (clean gate, radiant/main 39d9c8a4, 2026-11-16)
1112/1112 rows, 1112/3582 = 31.04% game functions, 18.95% game bytes (132,573 B), same-offset 1.766%,
emit-order warnings 18. FILE LEDGER 7 VERIFIED / 102 (audited set; other src/ files have no audit yet).
- 2026-11-16 merge: lanes front/editor-*/engine-* + the 11-15 uncommitted batch (cmdlib, q_shared,
  com_shared, win_qe3, Pmesh, CommandsDlg, EntityListDlg, ZWnd, win_common -> src/universal).
- Deferred tie: Face_WriteMaya 0x00454250 matched on 40463185, 99% after the 11-15 batch (first diff
  +0x358, sizes equal). Re-test when brush.cpp is worked.
- test_dialog_batch.py: CDlgEvent passes allow_generated_elsewhere (its dtor now sits in dlgcamera, as retail).

## Done 2026-11-11
- drift.py pairs `??_G` AUTO rows with the class's `??_G` (4b2b0af3). With it, the five files above
  show one constant offset per file (retail spacing), all rows matched; moved to `src/`.
- FindTextureDlg: spacing equal too, but its file audit cannot bind callee 0x00473940 (FindReplaceTextures,
  not written yet). Stays in workspace until that callee exists.
- PINNED (retail call scan + EH stubs): for NameDlg, DlgEvent, NewProjDlg, ScaleDialog, TextureLayout the
  `??_G` calls a class destructor that retail placed right after its FIRST USER in an earlier file, not in
  the class's own file: ~CNameDlg 0x40a890 after dlgcamera 0x40a790; ~CDlgEvent 0x409cb0 after dlgcamera
  0x409be0; NewProjDlg dtor 0x417cc0 and ScaleDialog dtor 0x418eb0 in MainFrm (users 0x417b50, 0x418d40);
  TextureLayout dtor 0x4249b0 after PatchDialog 0x424920. Ours emits `??1` inside the class file (80 B gap
  in NameDlg) because those users do not exist yet. Fix: class in a header, write the user function in
  the earlier file. Not linker ICF: 46 duplicate groups in retail are raw-byte identical and kept apart.

## 2026-11-18 lane e r8: GfxWrapper refimport table (clean gate success)
1543/3582 = 43.08% game functions, 26.36% game bytes (184,444 B), same-offset 1.872%, emit-order 14, 0 failing.
- FUN_004105f0 (GetRefAPI loader, 1607 B) matched first try: `refimport_t { void *fn[0xa1]; }`, memset, the
  136 stores in retail order + explicit `= 0` for fn[68], fn[139..142]; `re = *ret` (0x7f dwords). Field names unknown.
- Taking the addresses fixes the stack-arg convention: Dvar_GetBool/GetInt/GetFloat/GetVariantString now match,
  Dvar_GetString 0x48e640 written (assert line 1218) and matches, and the "callee relocation" setters
  Dvar_SetInt/SetFloat/SetVec2/SetString/SetFromString/SetFromStringByName match. Not fixed: FS_ReadFile 0x47fa40
  (99%, +0xa4), Dvar_ChangeResetValue 0x48edd0 (99%, +0x8c).
- GraphGetValueFromFraction 0x4832c0 flipped (79%) with the loader alone; adding the four GfxWrapper "not handled"
  stubs 0x410290/0x4102e0/0x410330/0x4103a0 (assertFailMsg, #line 119..139) restored it.
- Still unwritten table targets (FUN_ externs, unresolved): 0x410110 import thunk, 0x410400..0x410580, dvar Register*
  and *ByName, ClearModified etc. Their bodies now get retail stack conventions once their rows exist: next wave.

## 2026-11-17 round 4 (clean gate 63404c52)
1453/3582 = 40.56% game functions, 23.45% game bytes (164,096 B), same-offset 1.809%, 0 failing.
- Merged: filtersettings +43 (assert forwarders), VertEditDlg +9, entity/map/qe3 +12 (copystring), TexWnd +7 /
  SurfaceDlg +1, InitCull/AreaSelectOK/0x45ebc0, Winding BaseForPlane + Clip (operand order rule).
- GraphGetValueFromFraction 0x4832c0 flips with the function SET; merging more lanes has restored it every
  time. Workflow: on a flip, merge the next ready lane and re-gate before bisecting. Owner did not take a tie list.
- Next clusters: MainFrm filter callees 0x41c440..0x41d400 (callers now exist), Brush_BuildWindings 0x45a220,
  Eclass_ForName 0x464770, Cam_MouseMoved 0x404dc0 (drag 0x4623e0), PrefsDlg as a whole class.

## 2026-11-17 round 3 (clean gate, 68936968)
1374/3582 = 38.36% game functions, 22.08% game bytes (154,516 B), same-offset 1.751%, emit-order 12, 0 failing.
- Merged: dobj +6, Winding +5 / brush +2, dvar +2, CamWnd +10, entity +29 (new file), map +5 (new file).
  SL_IsLowercaseString named from the retail dobj assert text.
- Lesson (lane C): self-contained bodies get retail register conventions without callers; the real blocker
  is an UNWRITTEN CALLEE with a register/stdcall convention. Land callee clusters first.
- GraphGetValueFromFraction 0x4832c0 flips (79%) when some bodies are added; blocks InitCull 0x405220,
  0x45ebc0, 0x4532a0, others. Radiant has no tie list (tools change = owner review). Opus lane on root cause.
- Proposals for owner: tu_map moves for com_files tail 0x482440..0x482970 and CamWnd tail 0x4075c0..0x407f60
  (helpers, not that file's code); 0x4a1170 -> dobj; 0x449760 size 159 -> 160; DVAR_CHANGEABLE_RESET value.
- p4api (110 KB, VC6 code at 0x4b3d00..0x4d0b00): Perforce 2005.1 static /MT libs (Wayback, libclient/librpc/libsupp) match 903 of
  1170 retail functions exactly (63,790 B; 688 fns / 62,078 B >= 16 B are in data/lib_funcs.tsv). 2005.1 /MD 800, 2003.2 25, 2003.1 4.
  Misses are the same functions with other struct offsets (Client 0x16c vs 0x178) = retail is an older patchlevel (2004.2 likely);
  2004.x/2005.2 p4api not on Wayback. Libs live untracked in toolchain/p4api/ (gitignored); link.py adds them when present.

## 2026-11-17 round 2 (clean gate cbafb09d)
1315/3582 = 36.71% game functions, 21.23% game bytes (148,586 B), same-offset 1.745%, emit-order 12, 0 failing.
- Lanes: Pmesh +5, brush +6, XYWnd +27 (CXYWnd layout 0x120), select +12 / drag +1, g_vehicle_path +8.
- Recurring LTCG tie: GraphGetValueFromFraction 0x4832c0 (com_math) flips when new bodies are added
  (0x42b810, 0x45ebc0, 0x4532a0 all deferred for that). Candidate for data/ties.
- Main limit now: callees with LTCG register args whose callers are unwritten (Winding 0x447f60, Pmesh
  0x439620, ExpandBounds 0x487d50 callers, FUN_004267d0). Write callee+callers as clusters.
- AngleNormalize180: full g_vehicle_path draft gives 3 out-of-line calls, com_math callers still inline it.
- g_vehicle_path: 0x492130 matched only with params declared (src, dst): order is HYPOTHESIS.
- XYWnd 0x449760: masked bytes equal but tu_map says 159 B, built is 160 B -> check the inventory row.

## 2026-11-17 late state (clean gate after lanes A-D, radiant/main)
1256/3582 = 35.06% game functions, 20.74% game bytes (145,141 B), same-offset 1.722% (down from 1.776%:
new bodies shift later code; report-only), emit-order 13, 0 failing.
- Lanes merged: A scr_memorytree +14 (3,627 B), B assertive +16 (702 B), C q_parse +3 (486 B, uses the real
  I_strncat), D com_shared/q_shared +4 (1,070 B).
- Review debt: assertive.cpp has invented names (SymNode, HashNode, StrTable, HashString, MapParseError,
  ReadMapLine, SkipMapLines; rows tagged UNNAMED) -> rename to FUN_/UNKNOWN_ before src/. Lane B added
  `/GX` for assertive.cpp in data/flags.tsv (evidence: retail Intern has an SEH frame) -> owner review.
  MemoryNode tail field is HYPOTHESIS. scr_memorytree uses 30 `#line` directives for retail assert lines.
- Blockers, root cause = missing callers (both PINNED by retail call counts):
  1. Hunk_SetDataForFile 0x48a170: LTCG inlines Hunk_FindDataForFileInternal into its assert. With the 4 xmodel
     callers enabled it still inlines, and 5 xmodel rows flip -> reverted. Next: com_memory TU flags/order.
  2. AngleNormalize180 0x487300: 6 retail call sites, 3 in g_vehicle_path VP_UpdatePathFollower 0x4939a0;
     g_vehicle_path.cpp is a stub. Next lane: g_vehicle_path (generated_src has the whole file).
- D's asm defers: Com_Memcpy/Com_Memset/Com_Prefetch/fill helper are Q3 inline asm; outside the x87
  exception -> needs an owner ruling.
- Next lanes: g_vehicle_path, assertive rest (ParseMapFile 0x47ca40), Com_ParseExt 0x495060, MT_NodeInfoString
  inlining (blocks 4 scr_memorytree rows).

## 2026-11-17 state (clean gate after lane rounds 1+2)
1219/3582 = 34.03% game functions, 19.90% game bytes (139,256 B), same-offset 1.776%, emit-order 14, 0 failing.
- Round 1 merged: MainFrm +52 (bodies now in retail order), scr_stringlist +26, com_files +2.
- Round 2 merged: I_strncpyz + 5 FS callers + Dvar_SetBool row fix (a2), com_math +13 via x87 asm helpers
  in com_math.h (b3), xmodel_load_obj +6 (d2). 21 stale defer rows dropped.
- REFEREE CHANGE (announce): tools/verify.py banned_sources() now skips com_math.h, the one file allowed to
  hold the owner-approved x87 asm helpers (CLAUDE.md exception 2026-11-16).
- Not merged: radiant/claude-a (dvar, evidence-free defers), radiant/claude-b (defer-only), claude-c splines
  draft (unverified).
- Lane brief for workers: workspace/drafts/LANE_BRIEF.md.
- Next blockers, by payoff:
  1. Hunk_SetDataForFile 0x48a170: retail takes type in eax and name in esi. Blocks 6 xmodel rows.
  2. AngleNormalize180 0x487300: inlined in ours, called in retail. Blocks AngleDelta, LinearTrackAngle,
     DiffTrackAngle.
  3. CopyStringInternal 0x489dd0: inlined only into FS_AddFileToList. Link order is untested.
  4. splines idList/idStr register helpers: do them together with their callers.
- Untouched engine TUs with a CoD2rev source: scr_memorytree (16), assertive (~26), q_parse, com_shared.
  Also the q_shared DEFERRED blocks (Com_DefaultExtension, I_strncat, ParseConfigStringToStruct), now
  unblocked by I_strncpyz.

## Hint source: dev/generated_src.zip (from the opencod2 author, 2026-11-17)
Machine-generated pseudo-C of CoD2Radiant 1.0 itself: 4,720 functions, every one tagged `// @ 0x<addr>`.
4,271 of them are on addresses in our tu_map, including 523 of our unmatched game functions.
- Names are HYPOTHESIS: 3,737 come from agents, and only 219 of 366 agree with our matched names.
- Better names come from rtti (667), mfc-msgmap (122) and eh-tables (161).
- Most useful: `__usercall arg@<reg>` annotations, which map the LTCG register conventions (e.g. CXYWnd::Paste
  takes arg_0 in edi), plus struct layouts in include/recovered_types.h.
- Use it as a hint like Ghidra: never ship a name or type on it alone, and confirm against retail via show.py.
  Unpack it to dev/refrences/opencod2_radiant_generated/ (read-only), never into the worktree.

## x87 helpers (PINNED 2026-11-16, ~/cltest/t.c compiled in cod2-radiant-msvc71)
MSVC 7.1 never emits `fsincos` from C: `/O2 /Oy- /Op` gives `_sin`/`_cos` + `_ftol2`; without /Op it gives
separate `fsin` + `fcos`; `/QIfist` turns `_ftol2` into `fistp`. Retail com_math/dvar have single
`fsincos` and bare `fistp`, so the original used inline asm helpers (opencod1 g_debug_mp.c documents the same
for `fistp`). Blocks ~20 com_math + 3 dvar rows. Needs the owner to amend the CLAUDE.md "no asm" rule for
these helpers only (proposed text in the 11-16 session report); agents may not edit CLAUDE.md.

## Operand order rule (lane e, 2026-11-17)
PINNED. MSVC 7.1 /O2 sorts the operands of commutative fadd/fmul/add into a canonical order, so source term
order does not matter. Every permutation of `a[0]*n[0]+a[1]*n[1]+a[2]*n[2]` gives the same code (scratch tests
in `~/cltest/e/*.c`, run with `~/cltest/e/cc.sh`, /O2 /Oy- /Op, no /GL). The order follows the identity and
first-reference order of the memory leaves, not the text:
- `g=n[0]; g=n[1]; g=n[2];` then the dot gives z,x,y. `g=n[2]; g=n[0];` gives x,z,y. An extra read of
  `n[3]` between them also flips it. Writes to unrelated globals change nothing (o.c, n.c, k.c).
- Spelling the same address another way makes a new leaf: `const float *n = p->normal;` versus
  `p->normal[k]` flips the order (p.c c2/c3).
- The /GL build hashes it differently from the scratch build, so test the real function with make try.
  The lever is the same: use a local pointer alias for a member array in one place, or drop it.
Results:
- Pmesh 0x430c40/0x430e20/0x430ff0/0x4311a0 MATCH (11-22, lane e7): first `step[0] = inv * d[0]` came out `fld d0; fmul inv`,
  retail `fld inv; fmul d0`. Fix: a named copy `float d0 = d[0];` BEFORE `float inv = 1.0f / ...`, then `inv * d0`
  (an earlier read of the leaf numbers it lower). 0x430e20 also needed `int w;` at function scope.
- Winding_BaseForPlane 0x447c60 MATCH: `normal = p->normal` alias for fabs/VectorMA/scale/cross, but
  `DotProduct(vup, p->normal)` for the dot.
- Winding_Clip 0x448280 MATCH (the integer `add ecx,eax` swap had the same cause):
  `const float *normal = split->normal;` before the j loop.
- Winding_PlanesConcave 0x4481e0 still 95%: aliasing did not fix it (defer row). Retail reloads normal2
  inside loop 2.
- Not tried yet, same lever: brush 0x45f860 `[ecx+esi]`.
- Round 5 (all MATCH, same lever, first try each):
  - Base/index swap: Patch_GetAxisFace 0x427290 `[eax+ebx]` needs `face_t *faces = b->faces;` in the
    loop, then `faces[i].w`. `(b->faces + i)->w` does not change it.
  - fmul operand order in an inlined cross: Patch_MeshNormals 0x425910 needs the index named once,
    `int k1 = (k + 1) & 7; Vec3Cross(around[k1], around[k], normal);`. Pointer aliases for the rows
    made it worse (96-97%).
  - Load order of integer leaves: ConsumeQuat 0x4aae50 copies to locals first, `iQ[0..2] = out[0..2];`
    then `temp = 1073676289 - iQ[2]*iQ[2] - iQ[1]*iQ[1] - iQ[0]*iQ[0];` (the unused-looking iQ[4]
    is the hint). Stepwise `temp -=` on iQ gives 99%.
  - Register choice: DObjSetLocalTagInternal 0x4a6ff0 builds the child pointer in the same variable,
    `rotTrans += boneIndex;`, not a second `childRotTrans = &rotTrans[boneIndex]`.
  - Rule of thumb: when retail reuses one register for a value, use one variable; when it loads a
    leaf through a different base, give that base its own local.
- Still open: Winding_PlanesConcave 0x4481e0 (loop 2 x,z,y, 8 forms, 92-95%), Dvar_StringToValue
  0x48ca50 (epilogue order, `return value;` in the BOOL case no change).

## Order of work
1. **NameDlg + DlgEvent via dlgcamera:** **DONE** (`CDlgCamera` in `workspace/src/radiant/dlgcamera.{h,cpp}`,
   `0x409be0` / `0x40a790` / `0x40a8e0` matched; `NameDlg.cpp` + `DlgEvent.cpp` + headers verified with
   `drift.py --tu` and promoted to `src/radiant/`).
2. **Finish the small files:** TextureLayout DONE 11-16 (PatchDialog OnBtnPatchreset 0x424920 + ~CTextureLayout
   0x4249b0 matched first try; callee 0x432f60 named Patch_ResetTexturing(float,float,int), SUPPORTED by Q3).
   Gate: 1114 rows, 31.10% fns, 18.98% bytes, same-offset 1.766%. NewProjDlg/ScaleDialog next: MainFrm users
   0x417b50 (366 B, '.prj', Com_GetExtensionSubString eax-CC) and 0x418d40 (364 B, 'scale', OnlyPatchesSelected;
   CScaleDialog built inline: CDialog(0x91) + three 1.0f). file_ledger audits DlgEvent/TextureLayout only once
   NewProjDlg is in src/ too (test_dialog_batch groups them). Then mru (done -> `src/`), KeyValueSelectDlg (done -> `src/`), points (done -> `src/`),
   texturevecs (blocked on `com_math.cpp` `Snap` `0x489940`), UNKNOWN_00408f20 (blocked on `qe3` `0x46d3d0`
   / `dvar` `0x48f7c0`, `0x4910d0` / `FS_InitFilesystem` `0x4820a0`), TexEdit (blocked on `TexWnd::UpdateFilter`
   `0x442d60`), PatchDensityDlg, TerrainDensityDlg, DialogInfo. Check each with `drift.py --tu`
   (blocked-file details in `workspace/drafts/front_blocked_small_files.md`).
3. **First file:** AdvCurveDlg 0x004015a0 (blocked after 3 tries + `/Ob1` diagnostic; see
   `workspace/drafts/AdvCurveDlg_004015a0.cpp`: `/Ob2` `/LTCG` inlines `FUN_00401cd0` -> 511/453 B;
   `noinline`/`/Ob1` switches `0x4015a0` to custom `esi` CC and breaks `OnOK` / `0x401b80..0x401c20`).
4. **Big files front to back:** CamWnd, MainFrm, Pmesh, XYWnd, ... one file per session, size first.
5. Re-test `/OPT:REF /OPT:NOICF` once a region's callers exist.

## src/ rule (owner, 2026-11-10)
A file enters `src/` when all its functions match and their spacing inside the file equals retail.
Absolute placement is reported separately.

## Cost rules
One file per session, then update this file and /clear. Batch functions per build (about 2 min each).
Max 3 attempts per function, then draft and move on. Never retry what OFFSET_PLAN lists as tried.
Unmerged lane leftovers are in `workspace/drafts/` and `workspace/lanes/reports/`.

## Operand order rule: edx register args (lane c r7 probe, 2026-11-17, scan of the built exe vs matched rows)
PINNED (matched rows, plain C source, no annotation): LTCG does give edx args to our own functions.
- `FUN_0045f830(a, b, out, t)` and `FUN_004668b0(a, b, out)` (leaf vector math, all pointer params used in the
  hot path): a=eax, b=edx, out=ecx, a 4th float stays on the stack. `DObjSkelExists(DObj*, int)`: eax, edx.
  `AddPointToBounds(v, mins, maxs)`: ecx, edx, esi. `ExpandBounds`: ecx, edx, esi, edi (a 4th reg param comes from the
  callee-saved set). Callers set edx right before the call (`lea edx,[ebp-0x18]`).
- So the retail 0x454f70 shape (xyz eax, verts edx, count ecx, faceIndex/limit on stack) is the ordinary result for a
  3+-pointer-param function; the register picks follow how heavily each PARAM is used, not its position: ours put
  count in eax and verts in ecx and left xyz on the stack (xyz is touched once per j). SUPPORTED, not pinned: raise
  xyz's use weight (read xyz[] directly in the inner loop instead of through a hoisted pointer).
- Probe: /tmp-style script = objdump of build/CoD2Radiant.exe, first-read registers of every matched symbol
  (about 40 patterns; ('eax','ecx','edx') FS_BuildOSPath/ReadMapLine, ('edx','eax','ecx') BoxDistSqrdExceeds).

## 2026-11-24 lane e12: select/undo shapes, win_main (branch radiant/bulk-e12)
- Selection name + early return (PINNED, 0x4702d0 and 0x470690 MATCH after the change): retail tests
  the face count, then the brush list, then picks the undo name. Write it as
  `if (selCount == 0 && selected_brushes.next == &selected_brushes) return; name = selCount ? "face" : "brush";`.
  The nested if/else form lays the blocks out differently (inline jmp, 97%). 0x46ff10 has the same shape
  (97%, left: ebx saved in the prologue for a hoisted index*12).
- Hoisted count: `int selCount = g_SelectedFaces.GetSize();` at the top, loop `i < selCount` (0x4702d0,
  0x470690, 0x46ff10, 0x474230). Same selCount slot position as retail ([ebp-0x10]/[ebp-0xc]).
- Local def pointer: `brushdef_t *d = selFace.brush->def; FUN_0045a220(d, true); ...; d->version++;` keeps def
  in esi across Sys_MarkMapModified like retail (0x4702d0, 0x470690). 0x46ff10 passes `false` (push 0 at 0x4700d7).
- Count+array pair as a struct: DAT_01129898 {field_00, field_04[]} (0x46f0b0 uses it as one object); the
  Select_Brush body is still 92% and blocked on the unwritten 0x452b00.
- Straight-line stores for default tables (PINNED, 0x479d30 MFCCreate MATCH): the colour defaults are explicit
  `colors[k][c] = v;` statements in retail order (k 9 after k 12), not a loop. A loop makes MSVC interleave
  the stores by register (diff at +0x104). Same file: MFCCreate takes a local CMainFrame; the saved-info
  struct is 0x294 bytes (MainFrm.cpp has d_exclude2 at +0x28c; the retail MFCCreate view uses +0x290:
  reconcile when MainFrm is written).
- MainFrm.cpp leftovers (not touched, out of scope): `void FUN_00479c00(int a);` is wrong (retail passes the
  id in ecx and the window on the stack, DoMru 0x479c00 blocked on unwritten 0x4683e0); FUN_00415210 body is wrong.
- MATCH this lane: 0x479d30 MFCCreate 1034 B, 0x47a330 Sys_UpdateStatusBar 106 B, 0x47a4d0 Sys_SetCursorPos 9 B,
  0x44a210 OriginalButtonDown 136 B, 0x4702d0 957 B, 0x470690 960 B, 0x4209a0 385 B, 0x420b70/0x420b90 20 B each
  (UNKNOWN_00420930.cpp). 0x420930/0x420b30/0x420b50 wait for the stream-in-ebx convention.
- Near misses with defer evidence: 0x46ff10 97%, 0x470c00 97% (fadd operand order), 0x4718b0 87%, 0x474230 78%.

## 2026-11-25 lane e13: XYWnd/dlgcamera (branch radiant/bulk-e13)
- 0x452b00 CXYWnd::PositionView MATCH (294 B, protected: mangling IAEXXZ). Form that paid: the point-list block
  first (`if ((mode == 1||4||5||6||9) && count != 0) {...} else {...}`), count and point array as two separate
  externs `int dword_010c4d84[]` + `float *dword_010c4d88[]` (a struct view hoists the count into ebx, 33%;
  plain int/pointer externs unroll the loop, 463 B). select.cpp calls it as a real member through a friend
  decl: Select_Brush 0x46f0b0 92 -> 95% (left: scheduling at +0x86 and +0x175).
- DrawLight_Color 95 -> 97% by `float rgb[4], center[3], c[3]` and `sscanf(.., &c[0], &c[1], &c[2])` (an array
  local changes the slot packer grouping); tail-only diff left.
- Retail CDlgCamera message map is readable from the binary (AFX_MSGMAP table) and gives handler addresses and
  ids; dlgcamera.cpp now carries the full map and member stubs (7 one-byte members renamed in matches.tsv).
- 0x409f90 (99%) is the idStr::EnsureAlloced 0x4a0380 inline-vs-call: the fix is
  `#pragma auto_inline(off)` on the blank line before `void idStr::EnsureAlloced` in util_str.cpp and `(on)` after
  its closing brace. NOT applied: the edit was refused by the permission layer in this session; owner to allow it.
- Same class, 98%: 0x40af90, 0x40bb00, 0x40bb70, 0x40aef0 getActiveTarget and 0x40a3d0: retail pushes two
  immediate `push 0` for addTarget(NULL, FIXED) (0x49eae0), we emit `xor eax,eax; push eax; push eax`.
- Tried (1 build, inconclusive: compile hit a C1083 temp-file collision with a parallel build): getActiveTarget
  `addTarget(0, (positionType)0)` to turn xor/push/push into push 0 x2. Not retried; no source change kept.

## 2026-12-04 l34f: levers that paid (radiant/m52)
- First R_Add3DLine call with a literal 0 vertCount gets inlined by LTCG (retail keeps it a call): pass it through
  the count variable (`n = 0; n = R_Add3DLine(..., n, max);`). Paid 0x491de0 (99% then MATCH), 0x47b6c0, 0x45b840.
- Alt key test is the shared `AltDown()` helper (`(unsigned)GetAsyncKeyState(VK_MENU) >> 15 & 1`, forceinline
  as in drag.cpp); retail shape `shr eax,0xf; test al,1`. XY_MouseDown 46% -> 77%.
- /Op: a value that retail stores to a temp and copies through an int register is a named float local
  (0x426e20 `scaleY`, 0x4922d0 `frac`/`result`). Per-op statements (`x -= c; x *= s; x += c;`) for 0x42f840.
- g_vehicle_path.cpp: KisakCOD game/g_vehicle_path.cpp (CoD4) is the shape oracle except rows marked aislop.
  MATCH 0x491c80, 0x491de0 (origin, angles order), 0x4921b0, 0x492af0, 0x492c50, 0x493390. AngleNormalize180
  must stay inlinable (retail inlines it in 0x492af0's loop): the auto_inline(off) around it was removed.
- Unnamed compare paid: `if (!(dot < 0.9999f || force))` matched where a `float dot` local did not.
- Store-order edits on the inlined node init (0x4920d0 copies in 0x493720/0x493850) only lose: leave.
- Free matches: ~/radtools/freematch.py (run in the image) pairs every unledgered retail fn with an unledgered
  linked symbol of the same size and runs the referee. 12-04: 24 rows (NewBrushDrag 607 B, FS_AddIwdFilesFor
  GameDirectory 963 B, FS_AddGameDirectoryInternal 773 B, Winding_RemovePoint, dialog ??_E/??_G, ATL). Skip
  3-5 B generic getters and second retail copies of one COMDAT (one symbol, one address). Rerun after big edits.

## 2026-12-08 l34f: assert macro is a plain block (PINNED)
- `do { ... } while (0)` counts as a loop for the inliner (x10 site count). Retail assert macros are plain `{ ... }` blocks:
  with them MT_NodeInfoString / SL_DebugConvertToString are called or inlined per site exactly as retail, with no
  pragma, and no matched row is lost. Do not wrap macros in do/while(0) in this target.
- Cost 74 gives a call here (SL_TransferRefToUser, `~/radtools/inl.sh`).
- 13 `auto_inline(off)` pragmas were not needed any more; with them gone TestStringClass 0x4a0550 (2967 B) matches.
  Still needed: the ones in dvar.cpp, csg.cpp, XYWnd.cpp, splines.cpp.
- 0x41e850 matches only while unclaimed. SL_FreeString 0x4a9ba0 is 99%, left: one xor operand order (5 forms tried).

### 12-08 late: what paid in Pmesh.cpp (67.74% to 69.18%)
- Write `p->ctrl[x][y].field` at every use. A cached `PatchControl *c` / `face *` pointer is the usual reason for a 60-85% shape.
- Use the com_math.h helpers (VectorCopy, VectorAdd, Vec3Avg, DotProduct, AnglesToAxis, Vec2Length) instead of written-out components.
- Read the retail branch order and write the fall-through case first. `a > b` then `continue` is not the same as `a <= b`.
- Parameter order picks registers: for register params in order the compiler hands out ecx, edx, eax; the first param tends to go on the stack.
- A slot swap between two loop counters: declare `int i, j;` at the top of the function.
- `strcmp(x, "literal")` is the `repe cmpsb` form; never memcmp with a length.
- math.h is included inside the frame-omitted block of stdafx.h, so cosf/sinf/fabs have no frame.
- brush.cpp and Pmesh.cpp must declare shared functions with the same signature; compare build/unresolved.txt with the map names.
- Q3Radiant pmesh.cpp bodies still fit: Patch_DragScale = 0x42fb50 (all but the 0x439620 SIB order).
- Parked: 0x42efb0 / 0x42f2c0 (retail gives `out` its own slot), 0x439620 `[ecx+esi]` (header inline and I_square forms tried too).

### 12-08 night: stack alignment solved for the patch mesh chain (69.18% to 70.05%)
- `and esp,-8` level rule used in practice: an inline helper with a double parameter counts 2, each plain function around it takes 1 off. mesh.cpp VectorLength now wraps one more inline (Length), so SubdivideMesh & co. count 0. 0x4267d0 and 0x426f20 link the real mesh.cpp functions and no extra function aligns. Check with `~/radtools/andesp.py` against `~/radtools/ourandesp.py`.
- Our aligned game functions now equal retail's except 0x4168c0 (not written) and 0x47b040 (Z_MouseMoved).
- 0x46ff10 lost its row: retail pads its frame (entered aligned through 0x44c8a0 / 0x403fa0 -> 0x460fe0 -> 0x441a40). Needs those callers right, not a source change. 97%, frame 0x1c vs 0x18.
- A global that is really a g_qeglobals member (0x10bcd18 base) must be read through the struct: the compiler then reloads it after member stores. Plain `extern int DAT_x` gets hoisted.
- `if (A || B) { ...; return; }` first, then the rest, decides which copy of a merged tail stays (0x44d320).
- Do not cache g_pParentWnd or `CameraState &`; take `CCamWnd *cam` at the use.
- Parked: 0x404dc0 (51%, shape 92: this/y in esi/edi swapped), 0x4267d0 (99%, order of two loop adds).
