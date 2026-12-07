#!/usr/bin/env python3
"""Copy the renderer source into a cod2engine mp-<ver> tree: export_cod2engine.py <mp dir> [used-header list]
src/gfx_d3d + src/jpeg-6b, the DLL's variants of the shared engine files in src/gfx_d3d/engine,
the opencod2 headers it needs in src/gfx_d3d/oc. Comments are reworded for the public repo, line for line."""
import os, re, shutil, sys
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'workspace')
S, OC, SH = (os.path.join(W, p) for p in ('work/src', 'src/opencod2', 'src/shims'))
dst = os.path.join(sys.argv[1], 'src')
used = {l.strip().lower() for l in open(sys.argv[2])} if len(sys.argv) > 2 else None

WORDS = [(r' Exact FP(?=\n)', ''), (r'instruction spelling remains unaccepted and its assembly is not C\+\+ credit\.', 'The exact original spelling is not known.'),
    (r';? ?(its|and its) assembly is not C\+\+ credit', ''), (r' No code-byte credit\.', ''), (r', see TRIED[^)]*', ''),
    (r' \(see KNOWLEDGE\)', ''), (r"only sets this function's LTCG compile slot", 'only sets where this function falls in the compile order'),
    (r'a Pass-1 leaf in r_xsurface puts this fn in Pass 2', 'a small r_xsurface function moves this one later in the compile order'),
    (r'break ebx/edi Round-2 tie \(n3=0x10\) so', 'register choice:'),
    (r"sets c2's label align bit .* before latch fold", 'makes the compiler align the label like retail'),
    (r'\bPINNED in\b', 'Retail, in'), (r'\bPINNED\b', 'Retail'), (r'\bSUPPORTED (KisakCOD|Kisak|Mac)\b', r'\1'), (r'\(SUPPORTED\)', '(likely)'),
    (r'\bSUPPORTED\b', 'Likely'), (r'\bHYPOTHESIS\b', 'unproven'), (r"\bc2's\b", "the compiler's"), (r'\bc2\b', 'the compiler'),
    (r'\bsym_id\b', 'symbol number'), (r'\bMac draft\b', 'Mac decompile'), (r"Mac's monolithic draft", 'the Mac decompile'),
    (r'\bSTABS draft\b', 'debug info'), (r'\bSTABS\b', 'debug info')]

def words(m):
    t = m.group(0)
    if t[0] in '"\'': return t
    for a, b in WORDS: t = re.sub(a, b, t)
    assert t.count('\n') == m.group(0).count('\n'), m.group(0)
    return t

def put(src, rel):
    out = os.path.join(dst, rel); os.makedirs(os.path.dirname(out), exist_ok=True)
    s = open(src, encoding='latin1', newline='').read()
    if not rel.startswith('jpeg-6b'):
        s = re.sub(r'"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'|//[^\n]*|/\*.*?\*/', words, s, flags=re.S)
    s = s.replace('"../xanim/xanim_quat.h"', '"xanim/xanim_quat.h"') if rel.startswith('gfx_d3d/r') else s
    s = s.replace('"../gfx_d3d/r_local.h"', '"../../r_local.h"')
    open(out, 'w', encoding='latin1', newline='').write(s)

for d in ('gfx_d3d', 'jpeg-6b'): shutil.rmtree(os.path.join(dst, d), ignore_errors=True)
for base, pre in ((S, None), (os.path.join(OC, 'headers'), 'headers'), (os.path.join(OC, 'PC'), 'PC'), (os.path.join(OC, 'imports'), 'imports'), (SH, 'shims')):
    for p, _, fs in os.walk(base):
        for f in fs:
            if not f.endswith(('.c', '.cpp', '.h', '.inc')): continue
            rel = os.path.relpath(os.path.join(p, f), base).replace(os.sep, '/')
            if pre: rel = 'gfx_d3d/oc/%s/%s' % (pre, rel)
            elif not rel.startswith(('gfx_d3d/', 'jpeg-6b/')): rel = 'gfx_d3d/engine/' + rel
            if used is not None and not f.endswith(('.c', '.cpp')) and rel.lower() not in used: continue
            if pre and f.endswith(('.c', '.cpp')): continue
            put(os.path.join(p, f), rel)
