
Name sources for every CoD2 target (client, server, gfx), all under `dev/refrences/`:
- `cod2-mp-macho` + `cod2_wip/client-1.3/data/mac_stabs.json`: Mac 1.3 MP STABS, the main naming oracle.
- `Call of Duty 2 Mac Demo/.../MacOS/Call of Duty 2`: SP demo, fat Mach-O, STABS + source file names (17,994 syms; mostly SP AI, but shared engine too).
- `Call of Duty 2.app` (Steam, added by owner 11-20, i386): SP `Contents/MacOS/Call of Duty 2` and MP `Contents/Call of Duty 2 Multiplayer.app/Contents/MacOS/...`. MP has 224 names the old MP lacks, many renderer `R_*`/`RB_*`: use for gfx_d3d_mp_x86_s.dll.
- `Call of Duty 2.app/.../Call of Duty 2 Data/pb/pb{cl,sv,ag}.mac`: PunkBuster's own downloaded modules, no debug syms. Exports are PB cvar/command names only, NOT the game-side PB glue (glue names come from the Steam MP binary).

Tools in `~/cod2/lab/tn/`: `machofiles.py <bin>` (SO/FN listing; demangle with `c++filt -_`, Mach-O has an extra underscore), `gapmatch.py`/`gappair.py <listing> <src> <ids>` (unnamed fns between named neighbours vs ref file order), `rename_tsv.py <map.tsv> <dirs>` (whole-word rename incl. referee names_*.tsv), applied maps in `refnames*.tsv`.

**How to apply:** always confirm with a body/role check; SP-only names on empty MP stubs stay unnamed. Comment the source: "Name from the Mac 1.3 / Mac demo / Mac Steam symbols." Naming done 11-20 using all of these: 21 names that round, rest of client address-named fns have no reference match. Related [[project-client-state-1120]].
