# Reconstruction knowledge base

Everything learned while rebuilding the CoD2 binaries, copied here on 2026-12-08 from the finished
branches. Finished work: Linux servers 1.0 / 1.2c / 1.3, `CoD2MP_s.exe` 1.0 / 1.3 and
`gfx_d3d_mp_x86_s.dll` 1.0 / 1.3, all SHA-256 identical (source: cod2engine `archive/`).

Look up a function, message or compiler effect before trying anything: `grep -rn NAME docs/knowledge`.
Do not read the big TRIED / KNOWLEDGE files whole.

## Start here

| Question | File |
|---|---|
| How do I match a function with MSVC 7.1? | `compiler/msvc71-matching.md` |
| Why did the compiler pick that register, slot or order? | `compiler/msvc71-c2.md`, then `compiler/oracle-*.md` |
| Which edits actually paid off? | `gfx/LEVERS.md` (one page) |
| Where do original names and locals come from? | `compiler/mac-symbol-sources.md`, `compiler/mac-demo-stabs-shape.md` |
| How was the original source tree laid out? | `compiler/iw-source-tree-layout.md` |
| Which tricks are still in the source? | `gfx/STANDINS.md` |
| How do I start a new binary? | `../RECON_PLAYBOOK.md` |
| What do we know about singleplayer? | `sp/RESEARCH.md`, plan in `sp/PLAN.md` |

## Toolchains

| Binaries | Compiler |
|---|---|
| MP and SP exe, all renderer DLLs | MSVC 7.1 build 3077, `/O2 /GL`, `link /LTCG` (from the Rich headers) |
| Renderer libraries | DirectX SDK Summer 2004 (d3dx9, DxErr9), libjpeg 6b |
| Linux servers | period gcc 3.3.x, images in cod2engine `archive/toolchains/` |
| Radiant, asset_manager | MSVC 7.1 with MFC, see their folders |

## Folders

`client-1.0/`, `client-1.3/`, `gfx/`: facts (KNOWLEDGE), failed tries (TRIED), final state.
`linux-servers/`: gcc and link notes. `radiant/`, `assetmgr/`: snapshots, work is still open there;
the branch copy is newer once work continues. `sp/`: research and the function index.
Facts are tagged PINNED, SUPPORTED or HYPOTHESIS. Add new compiler facts to `compiler/`.
