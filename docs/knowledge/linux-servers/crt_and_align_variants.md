
CRT pieces of `cod2_lnxded_1_0a` are reconstructible from glibc/gcc sources, built with the crt's own flags (`-O2 -fno-pic`), NOT the project `-O0`:
- `_start` @0x804a4b0 = glibc `sysdeps/i386/elf/start.S` (pre-`__libc_csu_*` form, pushes `_fini`/`_init`). Symbol must be named something other than `_start` or the real crt1.o collides at link.
- `deregister_frame_info` @0x804a4e0 / `register_frame_info` @0x804a540 = crtbegin.o (`crt_frame_info.c`).
- `sub_8139B20` @0x8139b20 = crtend.o `__do_global_ctors_aux`; its `.ctors` terminator base is 0x8185788.

PINNED addresses from ELF headers (independent of any function): entry/`.text` 0x804a4b0, `.init` 0x8049b90, `.fini` 0x8139b50, `.got` (`_GLOBAL_OFFSET_TABLE_`) 0x8185798, `.ctors` 0x8185778..0x818578c. An undefined weak symbol (`_Jv_RegisterClasses`) resolves to 0 — a legitimate fact, not a guess. `build_pinned.py` needed `R_386_GOTPC` added to the PC-relative reloc branch.

**Alignment variants:** retail TUs were not all built with the same `-falign-functions`. Building donor TUs at 2/4/8/16 into separate `build/_align*` dirs and letting `build_pinned.py` prefer, per VA, the rank-3 object with the LARGER spliced size (function + its own trailing pad) reclaims inter-function nop padding. `tools/build_align_variants.sh` + `tools/build_mk_align_variants.sh`.

Watch for stale objects: a CFLAGS change does not retrigger `make` for objects whose sources are older, and `build/obj/dbgen_*.o` are built by `tools/build_dbgen.sh`, not make — `rm -rf build/obj` silently drops them. See [[project-recon-honest-metric-site-targets]].
