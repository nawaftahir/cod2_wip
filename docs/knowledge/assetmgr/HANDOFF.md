# Asset Manager Reconstruction — Agent Handoff

## Goal
Byte-accurate source reconstruction of `bin/asset_manager.exe` (CoD2 ModTools, PE32, MSVC 7.1 build 13.10.3077, MFC app). Write C/C++ that recompiles via docker image `cod2-msvc71` to relocation-normalized byte-identical machine code.

## Current State
- **790/1013** functions matched (denominator = non-thunk, non-`Unwind@` functions)
- **230 remaining**, totaling ~88K bytes
- Regress gate: `python3 tools/regress.py` — must be green before every commit
- Ledger: `data/matches.json`

## The Loop (per function)

1. **Disassemble**: `python3 scratch/tools/da.py 0x00XXXXXX`
2. **Identify strings/imports**: Read `.rdata` strings pushed before calls. Key IAT addresses:
   - `0x4385b4` = `std::string::string()` (default ctor)
   - `0x438538` = `std::string::string(const char*)` 
   - `0x43853c` = `std::string::string(const string&)` (copy ctor)
   - `0x438544` = `std::string::~string()`
   - `0x401580` = `_Assert(condition, file, line, flags)` — 4 args, __cdecl
3. **Write source** in `src/f/<addr>.c` or `src/f/<addr>.cpp`. First line = `// FLAGS: /MD /O2 /GS` (or whatever flags needed). Add `/EHsc` if C++ exceptions are used.
4. **Compile**: `docker run --rm -v /home/nawaf/cod2/test/dev/cod2_wip/assetmgr:/work -w /work cod2-msvc71 sh -c "cl /nologo /c <FLAGS> src/f/<file> /Fosrc/f/<file>.obj"`
5. **Diff**: `python3 tools/match_am.py diff 0x00XXXXXX src/f/<file>.obj [--symbol NAME] [--size N]`
   - 100% = MATCH → register in `data/matches.json`, commit
   - 95-99% = near-miss → bank in `scratch/nearmiss/`, delete from `src/f/`
   - <95% = iterate on source or abandon
6. **Register** in `data/matches.json`: append `{"name":"...", "addr":"0x00XXXXXX", "size":N, "obj":"src/f/<file>.obj", "source":"src/f/<file>.cpp", "symbol":"?mangled@name", "tu":"OriginalFile.cpp", "flags":"/MD /O2 /GS", "notes":"..."}`
7. **Verify**: `python3 tools/regress.py` must show all green
8. **Commit**: `git -c user.name='Nawaf' -c user.email='nawaf@local' commit -am "match: <name> <addr>"` — **NO Co-Authored-By**, short human messages, **do NOT push**

## Reading Strings from the Binary

```python
import struct
data = open('bin/asset_manager.exe','rb').read()
pe_off = struct.unpack_from('<I', data, 0x3c)[0]
for i in range(struct.unpack_from('<H', data, pe_off + 6)[0]):
    s = pe_off + 0xf8 + i*40
    if data[s:s+8].rstrip(b'\x00') == b'.rdata':
        vsize, rva, rawsz, rawoff = struct.unpack_from('<IIII', data, s+8)
        break
# Then for any VA: off = rawoff + (va - 0x400000 - rva); read until \x00
```

## Remaining Function Categories

| Category | Count | Difficulty | Notes |
|----------|-------|-----------|-------|
| Assert-pattern (`call 0x401580`) | ~93 | Medium-Hard | Branch polarity (je vs jne) is the #1 blocker. Some DO match — try them all. |
| SEH funclets (0x433xxx range) | ~37 | Hard | Exception handler fragments sharing parent's ebp frame. Must match with parent. |
| LTCG-convention | ~25 | Hard | Compiler-invented register calling conventions. Use `/GL` + `/LTCG` pipeline. |
| Constructors/destructors | ~20 | Medium | Need exact struct layout (vtable offsets, field sizes). |
| Misc (parsers, MFC handlers) | ~55 | Varies | Need per-function RE. |

## Key Patterns

### Assert pattern
```c
extern int _Assert(const char *, const char *, int, int);
static int g_once;
// ...
if (!g_once && <condition_fails>) {
    int r = _Assert("condition", ".\\File.cpp", LINE, 0);
    if (r < 0) g_once = 1;
    else if (r > 0) __debugbreak();
}
```
The branch polarity issue: compiler may lay out branches differently than the target. Some match, some don't — just try and move on.

### __thiscall member functions
- `this` in ECX, `push esi; mov esi, ecx` saves it
- `ret 4` = 1 stack parameter (callee-cleanup)
- `call dword ptr [eax+0xNN]` = virtual call at vtable offset NN
- Struct field offsets MUST match exactly (e.g., `[esi+8]` means field at offset 8)

### Ghidra size caveat
Some function sizes in `data/functions_asset.json` are off by 1-4 bytes. If a function's last instruction seems incomplete, check the actual bytes and use `--size` override in the diff.

## LTCG Pipeline (for the 25 LTCG functions)
Functions compiled with `/GL` and linked with `/LTCG` have non-standard calling conventions (args in registers like EAX/EDI instead of stack). See `scratch/ltcg/` for the working pipeline:
1. Compile source with `/GL`
2. Link with `wine /opt/msvc710/Vc7/bin/link.exe /nologo /LTCG /DLL /NOENTRY /FIXED /BASE:0x10000000 ...`
3. Build at two bases for relocation mask
4. Compare with `match_am.diff_ltcg()`

## Rules (binding)
- **Never fabricate addresses/callees** — verify or defer
- **Never leave stray non-matching files in `src/f/`** — bank near-misses in `scratch/nearmiss/`, delete failed attempts
- **Do NOT upload the proprietary binary to external services**
- `.obj` files are gitignored — never commit them
- Keep `tools/regress.py` green before every commit

## Available Tools
- `python3 scratch/tools/da.py <addr>` — disassemble
- `python3 tools/match_am.py diff <addr> <obj> [--symbol NAME] [--size N]` — compare
- `python3 tools/match_am.py carve <addr>` — dump target bytes
- `python3 tools/regress.py` — regression gate
- `python3 tools/solve.py try <addr>` — automated attempt (requires source in `src/f/`)

## Unmatched Function List
```bash
python3 -c "
import json
matches = json.load(open('data/matches.json'))
fns = json.load(open('data/functions_asset.json'))['functions']
matched = {e['addr'] for e in matches}
for f in sorted(fns, key=lambda x: x['size']):
    if not f.get('thunk') and f['addr'] not in matched and 'Unwind@' not in f.get('name',''):
        print(f'{f[\"addr\"]}  {f[\"size\"]:4d}B  {f[\"name\"]}')
"
```

## Strategy
1. Start with smallest functions — faster to analyze and match
2. Skip known-impossible ones (0x00427f50 — needs `movzx edx, ah` which MSVC won't emit)
3. For Assert functions: write the source, compile, test. If branch polarity blocks it, bank and move on
4. Group functions by source file (same `.cpp` TU) — similar struct layouts
5. Commit after each match or small batch
