#!/usr/bin/env python3
"""c2dis.py: flow-following x86 disassembler for c2.dll (MSVC 7.1).
  c2dis.py ADDR [ADDR..]      disassemble from ADDR, follow jmp/jcc (not calls), print chunks in address order
  c2dis.py -x TARGET          list direct callers/jumpers of TARGET (E8/E9/0F8x rel32, EB/7x rel8) with their fn start
  c2dis.py -f ADDR..          owning fn entries of ADDR (flow from every direct call target; cache c2dis.own.pkl)
  -d DLL picks another c2.dll (default ~/gfx_tools/g13/ow/build/ra/c2.dll). -n N caps instructions (default 4000).
"""
import sys, os, struct, capstone

DLL = os.path.expanduser('~/gfx_tools/g13/ow/build/ra/c2.dll')
BASE, TEXT0, TEXT1 = 0x10700000, 0x10701000, 0x10701000 + 0x164d47


def load(p):
    return open(p, 'rb').read()  # raw file offset == RVA for every section of this dll


def flow(b, starts, cap):
    md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    seen, todo, out = {}, list(starts), []
    while todo and len(seen) < cap:
        a = todo.pop()
        while a not in seen and TEXT0 <= a < TEXT1:
            i = next(md.disasm(b[a - BASE:a - BASE + 16], a), None)
            if i is None:
                break
            seen[a] = i
            m = i.mnemonic
            tgt = int(i.op_str, 16) if (m == 'jmp' or m.startswith('j') or m == 'call') and i.op_str.startswith('0x') else None
            if m.startswith('j') and tgt is not None:
                todo.append(tgt)
            if m in ('ret', 'jmp', 'int3') or m.startswith('ret'):
                break
            a += i.size
    return seen


def show(seen):
    prev = None
    for a in sorted(seen):
        i = seen[a]
        if prev is not None and prev != a:
            print('   ----')
        print(f'{a:08x}  {i.mnemonic} {i.op_str}')
        prev = a + i.size


def xrefs(b, t):
    hits = []
    for o in range(TEXT0 - BASE, TEXT1 - BASE - 5):
        op = b[o]
        if op in (0xe8, 0xe9) and o + 5 + struct.unpack_from('<i', b, o + 1)[0] + BASE == t:
            hits.append((o + BASE, 'call' if op == 0xe8 else 'jmp'))
        elif op == 0x0f and 0x80 <= b[o + 1] <= 0x8f and o + 6 + struct.unpack_from('<i', b, o + 2)[0] + BASE == t:
            hits.append((o + BASE, 'jcc'))
        elif (op == 0xeb or 0x70 <= op <= 0x7f) and o + 2 + struct.unpack_from('<b', b, o + 1)[0] + BASE == t:
            hits.append((o + BASE, 'jmp8' if op == 0xeb else 'jcc8'))
    return hits


def owners(b):
    import pickle
    cp = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'c2dis.own.pkl')
    if os.path.exists(cp):
        return pickle.load(open(cp, 'rb'))
    ents = set()
    for o in range(TEXT0 - BASE, TEXT1 - BASE - 5):
        if b[o] == 0xe8:
            t = o + 5 + struct.unpack_from('<i', b, o + 1)[0] + BASE
            if TEXT0 <= t < TEXT1:
                ents.add(t)
    own = {}
    for e in sorted(ents):
        for a in flow(b, [e], 20000):
            own.setdefault(a, []).append(e)
    pickle.dump(own, open(cp, 'wb'))
    return own


def fnstart(b, a):
    # walk back to padding (cc/90 run) or a ret, the next byte starts the fn
    o = a - BASE
    while o > TEXT0 - BASE:
        if b[o - 1] in (0xcc,) or (b[o - 1] == 0xc3 and b[o] in (0x55, 0x53, 0x56, 0x57, 0x83, 0x8b, 0x6a, 0x51)):
            return o + BASE
        o -= 1
    return None


if __name__ == '__main__':
    a = sys.argv[1:]
    cap = 4000
    if '-d' in a:
        k = a.index('-d'); DLL = a[k + 1]; del a[k:k + 2]
    if '-n' in a:
        k = a.index('-n'); cap = int(a[k + 1]); del a[k:k + 2]
    b = load(DLL)
    if a[0] == '-x':
        t = int(a[1], 16)
        own = owners(b)
        for h, k in xrefs(b, t):
            print(f'{h:08x} {k:5} fn ' + ' '.join(f'{e:08x}' for e in own.get(h, [])))
    elif a[0] == '-f':
        own = owners(b)
        for x in a[1:]:
            print(x, ' '.join(f'{e:08x}' for e in own.get(int(x, 16), [])))
    else:
        show(flow(b, [int(x, 16) for x in a], cap))
