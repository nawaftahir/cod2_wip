
CoD2 Linux 1.0 recon (server-fork68). When a raw-stub forwarder calls a target that is
NOT a linkable global — either a `static`/file-local function (nm shows lowercase `t`,
e.g. `_Z21Dvar_FindMalleableVarPKc` is static in dvar.cpp) OR a MID-FUNCTION entry point
(`Foo +0x6e`) — you cannot reference it by name across TUs, so the link fails. FIX:

1. In the recon .c/.cpp, declare the callee with a unique alias via `__asm__`:
   `extern void *Callee(const char *) __asm__("Callee_abs");`
2. In `cod2_lnxded_v2.lds` (alias block near `g_scrAnimTrees`), assign the ORIGINAL
   virtual address as an absolute: `Callee_abs = 0x080b0a84;`
3. The e8 emits `R_386_PC32 Callee_abs`; since the recon function's .textbits lands at
   its own original VA and the alias is the callee's original VA, the PC-relative
   displacement resolves BYTE-EXACT (no fixup_raw_calls needed). Verified: Dvar_UnpackDefaultColor
   @0x080b0ae4 -> Dvar_FindMalleableVar_abs=0x080b0a84, LINK OK + boot PASS.

This retires the "local-static callee" AND "mid-function callee" deferred blocker classes
(Dvar_SetString2 fn1, Hunk_AllocateTempMemory, LargeLocalSetPos, Dvar_PrintDomain, etc.).
Get the original callee VA from stub_addr.py's `call -> 0xADDR = Name +0xNN` line.
See [[feedback_recon_progress_and_tooling]].

**★ SESSION 6b — SYMBOL-ARITHMETIC ALIAS (better than a hardcoded VA for a
mid-function entry into a RECONSTRUCTED function):** when the callee is a mid-function
entry point inside a function that is itself reconstructed in `.text_bits` (e.g.
`sub_812AAD2` calls `sub_812AED6` = `sub_812A6B4 + 0x822` and `sub_812A882` =
`sub_812A6B4 + 0x1ce`, and `sub_812A6B4` is a `T` in `.text_bits`), DO NOT abs-alias to a
fixed `.text_bits` VA (0x11xxxxxx placement shifts whenever any bits object is added).
Instead use LD SYMBOL ARITHMETIC in the lds: `sub_812AED6_abs = sub_812A6B4 + 0x822;`
plus `extern void sub_812AED6(...) __asm__("sub_812AED6_abs");` in the .c. The e8 reloc then
resolves to (wherever sub_812A6B4 lands)+off — byte-exact and placement-robust. Verified:
sub_812AAD2 boots PASS. Requires the outer reconstructed fn to be byte-identical so the
interior offset is a valid instruction boundary.

**★ SESSION 6b — recon .bss/.data ALSO do not mirror original VAs (not just .text).**
`byte_839400A` (orig 0x0839400a) is a recon `B` at 0x0887ece0 — a recon-C-TU-defined global
gets a FRESH bss slot, NOT the original VA. So an abs-alias `Sym_abs = 0x0839400c;` to an
original bss/data VA is as wrong as a non-mirrored .text alias. Two regimes coexist:
(a) globals a recon TU defines by NAME (relocated, call by symbol); (b) globals cited by
numeric absolute `((int*)0xADDR)` in raw stubs / SIB-indexed code (stay at original VA).
Before wiring a data global, `nm | grep` it: present `T/B/D` -> call by symbol; absent ->
find its real home (which raw stub or recon TU owns that state), NEVER guess the VA.
**CompileError DEFERRED for exactly this:** its Scr_PrintSourcePos wants recon's mangled
`_Z18Scr_PrintSourcePos12conChannel_tPKcS1_j` @0x08093454 (call by mangled symbol via
`__asm__`, NOT abs-alias to orig 0x08077b96 which in recon = inside MSG_ReadDeltaObjective!),
but its data globals byte_839400C/dword_8394010/dword_8283EDC/dword_8283EE0/byte_813F960 are
absent from recon nm with no confirmed home -> deferred until their recon homes are located.

**gcc-3.3.4 codegen WALLS found this session (unfixable by source spelling):** (1) COM_BitCheck
`(bits[b>>5]>>(b&31))&1` returned uchar: original emits `and $1; movzbl al` (and-then-widen);
gcc/g++ 3.3.4 BOTH emit `movzbl al; and $1` (widen-then-and) — conversion binds to the shift.
(2) sub_80F1774 (VectorClear-style 3× `*=0`): original has NO stack frame, reloads edx base +
`add $N` per store, materializes 0 in a register (`mov eax,0; mov [edx],eax`); every plain
spelling gives a frame + `movl $0,(reg)`. Same class as the float-fold + array-slack walls.
