# Singleplayer 1.3: research before starting (2026-12-08)

Measured with `index.py` in this folder: functions compared with all addresses masked.
"Same" means the machine code is equal to a function we already have as matched source.

## Which file to work from

- PINNED: retail `1.3/CoD2SP_s.exe` is wrapped by its copy protection (`.text` encrypted, `stxt` sections).
- PINNED: `1.2/CoD2SP_s.exe` has the same Rich header, section sizes, PDB path (`pc_1.3_1_1`) as that file.
  SUPPORTED: it is the same 1.3 link without the wrapper. It is modified (date wiped, `.chook2` added).
- PINNED: `1.0/CoD2SP_s.exe` has the same wiped date, so it is not an untouched file either.
- So the exe has no clean file to hash against. Target: `.text`, `.rdata` and `.data` equal to the unwrapped
  1.3 file, with every byte the wrapper changed listed. Owner decides this before work starts.
- `1.3/gfx_d3d_x86_s.dll` is a normal file: whole-file SHA-256 is the target.

## Toolchain

PINNED (Rich header): MSVC 7.1 build 3077, 260 `/GL` objects, same linker and SDK ids as the MP exe.
All MSVC notes in `../compiler/` apply.

## Size of the job

| Binary | Same as our MP source | Rest |
|---|---|---|
| `gfx_d3d_x86_s.dll` 1.3 | 88% of the game code | 157 pieces, 34 KB: r_rendercmds, r_dvars, r_scene, rb_backend, r_dpvs, r_model, r_init |
| `CoD2SP_s.exe` 1.3 | 34% of all code | 28% in files MP also has but compiled differently, 9% in SP-only files, 29% file not known yet |

Minimums: near-equal functions count as different. The unknown part is mostly `game/` (AI, vehicles, saves).
Whether the shared-file part differs by struct layout or by logic is not checked yet.

## Names and source shape

| Source (all in `dev/refrences/`) | Gives |
|---|---|
| Mac demo, i386 half | 6,296 functions: names, source files, sizes; parameters on 5,073, locals on 5,441 |
| Steam Mac SP (full game) | 6,732 functions: names, source files, sizes. No locals |
| KisakCOD `src/game` (CoD4) | a counterpart for 60 of the 61 `game/` files (only `scr_const` is missing) |
| cod2engine `mp-1.3/src` | the shared engine source |

Of the 1,428 `game/` functions in the full Mac game, 926 are also in the demo (by name).
There is no Windows PDB for the game; only the path string is in the exe.
`sp13_index.tsv`: every function piece with address, size, status, source file (69% of bytes) and name (37%).

## Order

1. SP renderer 1.3: start from the `mp-1.3` renderer, fix the files listed above.
2. SP exe: copy the `mp-1.3` tree, set the link order from the Mac file list, get shared files matching first.
3. `game/`: biggest files are g_scr_main, actor, g_scr_vehicle, actor_navigation, pathnode, g_save, turret.
   Draft from KisakCOD, shape from the Mac demo locals, check against the exe.

Refresh: `python3 index.py <our CoD2MP_s.map>`.
