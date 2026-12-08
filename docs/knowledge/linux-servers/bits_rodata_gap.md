
Some reconstructed functions are **codegen byte-exact (nrd=0 in build_pinned)** yet
never splice because their isolated `build/obj/bits_*.o` object resolves `.rodata`
string-constant relocations to the WRONG virtual address. Example: `FS_SV_FOpenFileWrite`
(0x8063f90, 368B) — after de-static'ing its callees `FS_HandleForFile`/`FS_CreatePath`
(so the intra-TU calls become resolvable relocs instead of baked displacements), all 12
residual diff bytes are `R_386_32 .rodata` string refs: ours resolves 0x08159123, original
wants 0x0813c8a0-ish. build_pinned uses `rodata_sym_va.json[objname]` to remap a bits
object's local rodata offsets to real VAs; bits objects lacking a correct entry get the raw
`.rodata` section base + addend, which is wrong.

**Lever:** fixing the bits-object rodata offset map would splice these nrd=0 functions
(likely several `bits_*` at once) — far higher yield than per-function codegen grinding.
This is the main path past ~70.4% that ISN'T frame-size/FPU hard-tier or unnamed-sub_ RE.

**De-static trick (works):** a divergent fn whose only diffs are baked intra-TU call
displacements to `static` callees → remove `static` from the callee (it's in all_sym_va by
demangled name) so gcc emits R_386_PC32 relocs that build_pinned resolves. Dropped
FS_SV_FOpenFileWrite nrd 8→0. Related: [[reference_recon_layout_shift_hazard]],
[[project_checksum_pivot]].

**Dead-ends (do NOT re-explore):** skipped-bucket fns are genuinely divergent (callee VAs
from original displacements come out garbage/mid-function); DB named-function VA matching
yields ~1 real hit (not-placed 243KB is almost all unnamed sub_*).
