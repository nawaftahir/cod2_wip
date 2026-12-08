# Singleplayer 1.3 plan

Starts when Radiant is done (owner, 2026-12-08). Only 1.3; no 1.0 or 1.2 track.
Facts and numbers behind this plan: `RESEARCH.md`. Function list: `sp13_index.tsv`.

## Goal

| Binary | Finish line |
|---|---|
| `gfx_d3d_x86_s.dll` 1.3 | whole file SHA-256 identical |
| `CoD2SP_s.exe` 1.3 | to confirm with the owner: code and data sections equal to the unwrapped 1.3 file, wrapper changes listed |

## Phase 1: SP renderer

1. Branch `sp/gfx`, start from the finished `mp-1.3` renderer source.
2. Link order and file list first. The Rich header counts 123 `/GL` objects against 121 in the MP DLL:
   find the two extra ones.
3. Fix the files that differ: r_rendercmds, r_dvars, r_scene, rb_backend, r_dpvs, r_model, r_init, then the small ones.
4. Keep one shared source: an `#ifdef` only where SP and MP really differ.

Done when the DLL is SHA-256 identical and the MP DLLs still are.

## Phase 2: SP exe, shared engine

1. Branch `sp/exe`, copy the `mp-1.3` tree, take out the `_mp` folders, libwww, PunkBuster and voice
   where the SP exe has no such code (check each one in the index).
2. Build the file list and link order from the Mac SP file list plus the index.
3. Find out why shared files differ (scr_vm, scr_compiler, bg_pmove, bg_weapons, cg_weapons): struct layout or logic.
   Fix shared structs first, one struct can fix many functions.
4. Gate and meter as in `../../RECON_PLAYBOOK.md` before any bulk work.

Done when every file shared with MP is matched or written down as a tie.

## Phase 3: game code

1. Structs first: actor, sentient, pathnode, vehicle, turret. Types from the Mac demo, sizes checked in the exe.
2. Draft whole files from KisakCOD, shape them with the Mac demo locals.
3. Order: small actor files, then pathnode, turret, g_save, actor_navigation, and last the big ones
   (actor, g_scr_vehicle, g_scr_main).
4. Sizes front to back, exact bytes last.

## Phase 4: finish

Data order, strings, final register ties, then boot a mission with our exe and our DLL together.

## Rules that saved time on MP

- Structure before bytes. Grep `docs/knowledge` before every experiment.
- One cause fixed everywhere beats one function at a time.
- At most 2 agents, each with a concrete lead. No automated spelling sweeps.
- A function that resists 2 or 3 builds goes into TRIED and waits.
