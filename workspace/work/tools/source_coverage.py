"""Subtract authored assembly bodies from the unchanged referee's game meter."""
import hashlib
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from renderer_paths import retail_anchor
import re
import subprocess
import sys

import capstone
import pefile

work = Path(__file__).resolve().parents[1]
gfx = work.parents[1]
build = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else (work.parent / 'build/codex_boundsoutside_1016_02').resolve()
report = json.loads(subprocess.check_output(
    [sys.executable, str(work / 'tools/regression.py'), str(build / 'bind.json')], text=True))
bindings = json.loads((build / 'bind.json').read_text())
anchor = retail_anchor()
assert hashlib.sha256(anchor.read_bytes()).hexdigest() == '4553b22daff76e1f628d7ba16fda840b8ba415ae5024072b279fe8b820f634f6'

# These are the only authored assembly definitions in this source snapshot.
allowed = {
    # 2026-11-23 owner: asm as the original source has it (I_ffloor in com_math.h, fsincos SinCos,
    # Q3 Com_Memcmp/Com_Prefetch); rb_light lost its I_ffloor copy; rb_backend C-only, rdtsc unchanged
    # 2026-11-25 Vec2Lerp move (C only), asm unchanged vs 17ba242a
    # 2026-11-25 gfx/ld FloatAsInt pointer param (C only), asm unchanged
    'universal/com_math.h': '52f1a4ba7e01d1d437b7e9bea0c9a650e3499f4b40a9aa476200e8c02a0b8188',
    # w-hull: asm bodies unchanged; C-only Com_Filter group added above them, owner review pending
    'universal/com_shared.cpp': 'f1904ab9858449d4213b95b6d9ec2f537866f20b30a8584f07b59e389852ec89',
    'universal/box_on_plane_side_x86.inc': '01447f1d547da40d7d228d91157964b259f8ad8180074b6a95f0df332771328d',
    # owner-approved 2026-11-06: I_ffloor fld/fsub/fistp, same pattern as I_fround; 2026-11-14/15 C-only edits (w-light7, w-bm3), asm unchanged
    # 2026-11-25 rb_light C-only edits (RB_InsertGridVisLog refs, LightErrorIntensity inline), no asm in file
    'gfx_d3d/rb_light.cpp': 'dfb9faa4e708f8a2ef223cdf81e2aaaa7d888cfc8f04f1e68b1d7675ee050bf1',
    # w-backend5/6/8/9, w-scan12, w-rdata21, w-rdata22 RB_DrawText: asm bodies unchanged (diffed vs gfx/main); C-only edits, owner approved 2026-11-14
    # 2026-11-25 lane merges + FrameColorDebug/DrawLines2D/TestTransformDynamic C-only, rdtsc function identical to f521c63b
    # 2026-11-25 gfx/ld RB_DrawLines3D C-only rewrite, asm unchanged
    'gfx_d3d/rb_backend.cpp': 'ddf0f38576f10f2d1c97ee376ab595a5989fd6c5404790b7de3ad6d3131552f7',
    'compat/msvc71.h': '8b793ebbd41492a4289a9d26c7f39543022351c2e847273bfd68ec96f3598dab',
}
sources = {}
for path in (work / 'src').rglob('*'):
    if not path.is_file():
        continue
    relative = path.relative_to(work / 'src').as_posix()
    sources[relative] = hashlib.sha256(path.read_bytes()).hexdigest()
    if relative in allowed:
        assert sources[relative] == allowed[relative], ('assembly source changed; re-review required', relative)
    if path.suffix not in ('.cpp', '.c', '.h', '.inc', '.inl'):
        continue
    source = path.read_text()
    source = re.sub(r'/\*.*?\*/|//[^\n]*', '', source, flags=re.S)
    if re.search(r'\b(?:__asm|__asm__|_asm|_emit)\b', source):
        assert relative in allowed, ('unreviewed assembly source', relative)
    assert path.stat().st_mtime <= (build / 'gfx.dll').stat().st_mtime, ('source newer than build', relative)

memory = (work / 'src/universal/com_shared.cpp').read_text()
assert not (work / 'src/cltus.txt').exists(), 'Review any newly added external engine TUs before accounting'
for entry in (work / 'src/tus.txt').read_text().splitlines():
    entry = entry.split('#', 1)[0].split()
    if entry:
        assert (work / 'src' / entry[0]).resolve().is_relative_to((work / 'src').resolve()), entry
for function in ('_copyDWord', 'Com_Memcpy', 'Com_Memset'):
    assert re.search(r'__declspec\(noinline\) void ' + function + r'\s*\(', memory), function
box = (work / 'src/universal/box_on_plane_side_x86.inc').read_text()
assert '__declspec( naked ) int BoxOnPlaneSide' in box
math = (work / 'src/universal/com_math.h').read_text()
assert '__asm fistp result' in math and '\n\t\tfsincos\n' in math
backend = (work / 'src/gfx_d3d/rb_backend.cpp').read_text()
assert '__asm rdtsc' in backend

rows = {}
for name, row in bindings.items():
    address = int(row['t'], 16)
    if row['why'] or '@std@@' in name or Path(row['obj'].replace('\\', '/')).name in report['dependency_objects'] or not (
            0x10001000 <= address < 0x10041db0 or 0x10057990 <= address < 0x10062200):
        continue
    assert address not in rows or rows[address]['n'] == row['n']
    rows[address] = dict(row, name=name)
assert sum(row['n'] for row in rows.values()) - report['excluded_new_embedded_table_bytes'] == report['bytes']
assert len(rows) == report['functions']

direct = {0x1005da30: 567, 0x1005ea60: 138, 0x1005eaf0: 295, 0x1005ec20: 170}
pe = pefile.PE(str(anchor), fast_load=True)
decoder = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
excluded = []
code_lengths = {0x100115f0: 190}
for address, row in sorted(rows.items()):
    code_length = code_lengths.get(address, row['n'])
    instructions = list(decoder.disasm(pe.get_data(address - pe.OPTIONAL_HEADER.ImageBase, code_length), address))
    reasons = sorted({ins.mnemonic for ins in instructions
                      if ins.mnemonic in ('rdtsc', 'fsincos') or ins.mnemonic.startswith('fist')})
    if address in direct:
        assert row['n'] == direct[address]
        reasons.append('explicit out-of-line assembly')
    if reasons:
        entry = dict(target=hex(address), bytes=code_length, name=row['name'], reasons=reasons)
        if code_length != row['n']:
            assert row['n'] == 208 and instructions[-1].mnemonic == 'ret'
            assert instructions[-1].address + instructions[-1].size == address + code_length
            entry['referee_extent'] = row['n']
        excluded.append(entry)
assert set(direct) <= set(rows)
previous = work / 'proof/jpeg_commands_source_coverage.json'
assert hashlib.sha256(previous.read_bytes()).hexdigest() == '3ccd24cb59013d7cc0b77a17bfefb436ab5ecc4370ca1732e46c4b62c5fba22c'
required = {row['target']: row['bytes'] for row in json.loads(previous.read_text())['excluded_assembly_bodies']}
# Newly resolved header instance; its unchanged I_fround definition contains fistp.
required['0x10001810'] = 33
# Existing inlined rounding/trig assembly, newly matched after real API retention.
required['0x1002c7b0'] = 160
required['0x1005edb0'] = 169
# The lookup inlines the same unchanged I_fround assembly.
required['0x10029320'] = 262
# Window settings inlines the unchanged rounding helper; its table is not code.
required['0x100115f0'] = 190
# Pixel upsampling inlines the unchanged I_fround assembly.
required['0x10025b10'] = 503
# Static model quantization inlines the unchanged rounding assembly.
required['0x10029780'] = 285
# Gamma production inlines the unchanged rounding assembly.
required['0x10011f10'] = 157
# Lightmap image generation inlines the unchanged rounding assembly.
required['0x1000fe90'] = 605
# Retail's standalone floor helper (fld/fsub/fistp), owner-approved 2026-11-06.
required['0x10020530'] = 33
# Material time now uses floor(time); inlines the unchanged floor helper assembly.
required['0x1002f2a0'] = 140
# 2026-11-23 owner-approved helpers: r_outdoor inlines I_ffloor/I_fround, SinCos keeps its fsincos copy.
required['0x100208b0'] = 77
required['0x10020900'] = 78
required['0x10020950'] = 201
required['0x10058260'] = 23
# 2026-11-25 grid lighting, newly matched via RB_InsertGridVisLog; inlines the unchanged rounding assembly.
required['0x100363a0'] = 784
assert {row['target']: row['bytes'] for row in excluded} == required
assert len(excluded) == 47 and sum(row['bytes'] for row in excluded) == 11487
cpp = report['bytes'] - sum(row['bytes'] for row in excluded)
print(json.dumps(dict(
    status='authored-assembly attribution; not whole-file identity',
    policy='Entire containing bodies excluded; C/C++ intrinsics and calls to out-of-line helpers remain C/C++.',
    game_denominator=report['total'], mixed_executable_bytes=report['bytes'],
    cpp_executable_bytes=cpp, cpp_percent=100*cpp/report['total'],
    cpp_game_bodies=len(rows)-len(excluded),
    bytes_needed_for_40_percent=max(0, (report['total']*40+99)//100-cpp),
    excluded_assembly_bodies=excluded,
    memory_helpers_cannot_inline=True, naked_box_separate=True,
    scope='current authored source tree; original compiler/SDK/library internals are dependencies',
    counter_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    regression_sha256=hashlib.sha256((work / 'tools/regression.py').read_bytes()).hexdigest(),
    bind_sha256=hashlib.sha256((build / 'bind.json').read_bytes()).hexdigest(),
    source_sha256=sources), indent=2))
