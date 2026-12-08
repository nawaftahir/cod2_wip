
Retail gcc emits the header helpers it uses (I_fround, I_fmax, Vector2Add…) at the END of each TU. Their float consts land right after the TU's last string (for example `"%.*f\0"` + 0.5f). Our san `com_math.h` statics emit at the TOP instead, with their consts at `.rodata` offset 0.

Fix per TU (used for common/locfloat, sv_world, dvar_loadbuf):
1. `#define I_fround I_fround_header` before the include, `#undef` after.
2. Append a `static int I_fround` at the end of the file.
3. Add a `sect_off_va` fact for the new float offset, backed by the unique retail window "last string + pad + const".

A float at the start of a neighbour TU's `.rodata` means the helper goes first in that TU instead (wb_math8: 0x80a83ea).

The proper global fix is to make the com_math helpers inline so they're emitted only where used, at the end of the TU. Not done yet; it needs a full lost-check. Also: the `fclose` fact was wrong (0x809cc52 is FS_FCloseFile); the libc PLT entry is 0x804a1c0. See [[project-recon-honest-metric-site-targets]].
