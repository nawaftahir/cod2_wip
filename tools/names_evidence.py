#!/usr/bin/env python3
"""Where each renderer function name comes from: names_evidence.py <release .map> <refrences dir> <client mac_stabs.json> <out.tsv>
mac = a Mac CoD2 binary has a function of that name; cod4 / black = KisakCOD / KisakBlack; cod2rev; q3 = Quake III; own = descriptive, ours."""
import collections, json, os, re, struct, subprocess, sys
mapf, R, stabs, outf = sys.argv[1:5]

def demangle(names):
    return subprocess.run(['c++filt'], input='\n'.join(names), capture_output=True, text=True).stdout.split('\n')
def base(n):
    return re.sub(r'<.*>', '', re.sub(r'\[.*?\]', '', n).split('(')[0]).strip().split(' ')[-1].split('::')[-1]
def macho(path):
    d = open(path, 'rb').read(); off = [0]; rows = []
    if struct.unpack_from('>I', d, 0)[0] == 0xcafebabe:
        off = [struct.unpack_from('>IIIII', d, 8 + 20 * i)[2] for i in range(struct.unpack_from('>I', d, 4)[0])]
    for o in off:
        e = '<' if struct.unpack_from('<I', d, o)[0] == 0xfeedface else '>'; p = o + 28; f = ''
        for _ in range(struct.unpack_from(e + 'I', d, o + 16)[0]):
            cmd, sz = struct.unpack_from(e + 'II', d, p)
            if cmd == 2:
                so, n, st, _s = struct.unpack_from(e + 'IIII', d, p + 8)
                for i in range(n):
                    x, t = struct.unpack_from(e + 'IB', d, o + so + 12 * i); b = o + st + x; s = d[b:d.index(b'\0', b)].decode('latin1')
                    if t == 0x64 and s and not s.endswith('/'): f = s.split('/')[-1]
                    elif t == 0x24 and s: rows.append((s.split(':')[0], f))
            p += sz
        if rows: break
    return {base(n): r[1] for r, n in zip(rows, demangle([r[0] for r in rows]))}
def source(*dirs):
    s = {}
    for d in dirs:
        for p, _, fs in os.walk(os.path.join(R, d)):
            for f in fs:
                if f.endswith(('.cpp', '.c', '.h')):
                    for x in re.finditer(r'^[A-Za-z_][\w\s\*&:<>,\[\]]*?\b([A-Za-z_]\w+)\s*\([^;{}]*\)\s*(?:const\s*)?\{', open(os.path.join(p, f), errors='ignore').read(), re.M):
                        s.setdefault(x.group(1), f)
    return s

mac13 = {}
for f, l in json.load(open(stabs))['files'].items():
    for n in demangle([q[0] for q in l]) if l else []: mac13[base(n)] = f.split('/')[-1]
app = 'Call of Duty 2.app/Contents/'
MAC = [('mac-1.3-mp', mac13), ('mac-demo', macho(os.path.join(R, 'Call of Duty 2 Mac Demo/Call of Duty 2 Demo/Call of Duty 2 Demo.app/Contents/MacOS/Call of Duty 2'))),
    ('mac-steam-mp', macho(os.path.join(R, app + 'Call of Duty 2 Multiplayer.app/Contents/MacOS/Call of Duty 2 Multiplayer'))), ('mac-steam-sp', macho(os.path.join(R, app + 'MacOS/Call of Duty 2')))]
REF = [('cod4', source('KisakCOD', 'KisakCod4')), ('black', source('KisakBlack')), ('cod2rev', source('CoD2rev_Server/src')), ('q3', source('Quake-III-Arena/code'))]
rows, seen, count = [], set(), collections.Counter()
for l in open(mapf, errors='ignore'):
    x = re.match(r'\s*0001:[0-9a-f]{8}\s+(\S+)\s+([0-9a-f]{8})\s+f\s*i?\s+(\S+)\.obj\s*$', l)
    if not x or ':' in x.group(3): continue
    sym, addr, tu = x.groups()
    n = sym[1:].split('@')[0] if sym[0] == '?' else re.sub(r'^_|@.*', '', sym)
    if (n, addr) in seen: continue
    seen.add((n, addr))
    if re.match(r'j[cdefimqu]\w+$', tu): kind, where = 'jpeg-6b', tu + '.c'
    elif sym.startswith('??') or '@std@' in sym: kind, where = 'c++ library', ''
    else:
        m = [(k, d[n]) for k, d in MAC if n in d]; r = [(k, d[n]) for k, d in REF if n in d]
        if m: kind, where = 'mac', '%s (%s)' % (m[0][1], ', '.join(k for k, _ in m))
        elif r: kind, where = r[0][0], ', '.join('%s %s' % q for q in r)
        else: kind, where = 'own', ''
    count[kind] += 1; rows.append((addr, n, tu, kind, where))
with open(outf, 'w') as o:
    o.write('address\tfunction\tobject\tname source\tfound in\n')
    for r in sorted(rows): o.write('\t'.join(r) + '\n')
print(len(rows), dict(count))
