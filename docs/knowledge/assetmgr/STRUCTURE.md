# asset_manager.exe structure (2026-11-07)

Reproduce: `python3 tools/structure.py`.

## Sections (PINNED, anchor header)
| Section | VA | Size |
|---|---|---|
| .text | 0x401000 | 223,641 (0x36999) |
| .rdata | 0x438000 | 49,246 (0xc05e) |
| .data | 0x445000 | 8,192 raw |
| .rsrc | 0x466000 | 7,312 (0x1c90) |

The old README said `.text = 36,999 bytes`; that was the hex size read as decimal.

## .text coverage (PINNED, measured)
- Ghidra inventory: 1,859 functions, 163,931 bytes.
- Gaps between inventory functions: 60,007 bytes = 20,096 padding (0xCC/0x90) + **39,911 bytes of
  code in 288 holes that no inventory function covers**.
- So the 1,013-function denominator used so far undercounts the work: real code is about
  223,641 - 20,096 = 203,545 bytes, of which the ledger covers ~70K.
- What the holes are: HYPOTHESIS. Likely missed functions (0x41cc30 `I_stricmp` is one; the ledger
  passes `--size` for it), SEH funclets and tail code. Next: re-run Ghidra function discovery or
  carve holes by prologue, then add them to `functions_asset.json`.

## TU / link order (PINNED for labels, not recovered for real TUs)
- Ledger `tu` fields are mostly category labels (`stl-instantiation`, `singleton`, `app-recon`, `MFC`),
  not original `.obj` names. 55 labels form 695 runs in address order; 30 labels are split.
- 39 real TUs are named by `__FILE__` strings (`data/TU_MAP.md`), but no function-to-TU-to-link-order
  map exists yet. Whole-file same-offset cannot be measured until a link scaffold exists.

## Next steps toward whole-file identity
1. Close the inventory holes (cheap, tooling only).
2. Assign every function to a real TU by xref clustering + assert strings, then derive link order
   from address runs.
3. Link scaffold (`link.exe` same version, the client's LTCG pipeline in `scratch/ltcg/`), measure
   same-offset bytes and put `same_offset_bytes` in the meter.
