# scopescan.py RANK.txt SRCDIR [VERSION] : local declaration scopes of each non-exact fn vs the Mac demo STABS blocks
# RANK = fnrank13.py output. Mac vars inside an inlined-helper block are skipped (line outside the fn's own range).
import re, struct, sys, os

MACHO = os.path.expanduser('~/cod2/test/dev/refrences/Call of Duty 2 Mac Demo/Call of Duty 2 Demo/'
                           'Call of Duty 2 Demo.app/Contents/MacOS/Call of Duty 2')

def mac_entries(d):
    off = 0
    if struct.unpack_from('>I', d, 0)[0] == 0xcafebabe:
        for i in range(struct.unpack_from('>I', d, 4)[0]):
            ct, cs, o, sz, al = struct.unpack_from('>IIIII', d, 8 + 20 * i)
            if ct == 7: off = o
    n = struct.unpack_from('<I', d, off + 16)[0]; p = off + 28
    for _ in range(n):
        c, s = struct.unpack_from('<II', d, p)
        if c == 2:
            so, ns, st, ss = struct.unpack_from('<IIII', d, p + 8)
            for i in range(ns):
                sx, ty, sec, desc, val = struct.unpack_from('<IBBhI', d, off + so + 12 * i)
                yield ty, desc, d[off + st + sx:d.index(b'\0', off + st + sx)].decode('latin1')
        p += s

def mac_funcs(want):
    """name -> (fnline, events) for the first STABS copy with any vars; event = ('v', kind, line, name) / '{' / '}'"""
    out = {}; cur = None
    for ty, desc, nm in mac_entries(open(MACHO, 'rb').read()):
        if ty == 0x24:
            cur = None
            base = nm.split(':')[0]
            k = re.match(r'_Z(?:L)?(\d+)', base)
            if k: base = base[k.end():k.end() + int(k.group(1))]
            if base in want and nm and base not in out:
                cur = base; out[base] = (desc, [])
            continue
        if not cur: continue
        ev = out[cur][1]
        if ty == 0xc0: ev.append('{')
        elif ty == 0xe0: ev.append('}')
        elif ty in (0xa0, 0x80, 0x40, 0x26, 0x28):
            name, _, rest = nm.partition(':')
            letter = rest[:1] if rest[:1].isalpha() else ''
            if letter in ('t', 'T') or not name or name.startswith('$'): continue
            kind = 'param' if (ty == 0xa0 or letter in ('p', 'P')) else 'static' if ty in (0x26, 0x28) else 'local'
            ev.append(('v', kind, desc, name))
    return out

def mac_scopes(fnline, ev, span):
    """own locals -> list of (depth, blockid, line, kind). gcc dbx order: a block's vars come BEFORE its N_LBRAC
    (every '{' in the gfx fns is preceded by a var), so pending vars belong to the next '{'. The first level is the
    fn body (depth 0); depth counts only enclosing blocks that hold own (non-inline) vars."""
    params = {e[3] for e in ev if e != '{' and e != '}' and e[1] == 'param'}
    own = lambda ln: fnline <= ln <= fnline + span
    stack = [0]; blocks = {0: {'own': False, 'parent': None}}; nb = 0; pend = []; seq = []
    for e in ev:
        if e == '{':
            nb += 1; blocks[nb] = {'own': False, 'parent': stack[-1]}; stack.append(nb)
            for v in pend:
                if v[1] != 'param' and own(v[2]) and v[3] not in params:
                    blocks[nb]['own'] = True; seq.append((v[3], nb, v[2], v[1]))
            pend = []
        elif e == '}':
            if len(stack) > 1: stack.pop()
        else:
            pend.append(e)
    res = {}
    for name, b, ln, kind in seq:
        depth = -1; x = b
        while x:
            if blocks[x]['own']: depth += 1
            x = blocks[x]['parent']
        res.setdefault(name.lower(), (name, []))[1].append((max(depth, 0), b, ln, kind))
    return res, blocks

# ---- our source ----
TOK = re.compile(r'[A-Za-z_]\w*|\d[\w.]*|->|\+\+|--|<<=|>>=|::|[-+*/%&|^!=<>]=|&&|\|\||<<|>>|\S')
QUAL = {'const', 'volatile', 'static', 'register', 'struct', 'union', 'enum', 'class', 'extern', '__declspec'}
BUILTIN = {'int', 'float', 'char', 'short', 'long', 'double', 'void', 'bool', '__int64', 'unsigned', 'signed'}
NOTTYPE = {'return', 'goto', 'case', 'default', 'else', 'do', 'if', 'for', 'while', 'switch', 'break', 'continue',
           'delete', 'new', 'throw', 'sizeof', 'typedef', 'using', '__asm', '_asm', 'asm'}

def clean(text, version):
    text = re.sub(r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'',
                  lambda m: re.sub(r'[^\n]', ' ', m.group(0)) if m.group(0)[0] == '/' else '0', text, flags=re.S)
    out = []; keep = [True]
    for ln in text.split('\n'):
        s = ln.strip()
        if s.startswith('#'):
            m = re.match(r'#\s*(if|ifdef|ifndef|elif|else|endif)\b(.*)', s)
            if m:
                k, cond = m.group(1), m.group(2)
                v = re.match(r'\s*GFX_VERSION\s*(>=|<|>|<=|==)\s*(\d+)', cond)
                val = eval('%d %s %s' % (version, v.group(1), v.group(2))) if v else True
                if k in ('if', 'ifdef', 'ifndef'): keep.append(keep[-1] and val)
                elif k == 'else': keep[-1] = all(keep[:-1]) and not keep[-1]
                elif k == 'endif' and len(keep) > 1: keep.pop()
            out.append(''); continue
        out.append(ln if all(keep) else '')
    return '\n'.join(out)

def find_fn(srcdir, name, version):
    for root, _, files in os.walk(srcdir):
        for f in files:
            if not f.endswith(('.c', '.cpp', '.h')): continue
            p = os.path.join(root, f); raw = open(p, errors='ignore').read()
            if name not in raw: continue
            t = clean(raw, version)
            for m in re.finditer(r'\b%s\s*\(' % re.escape(name), t):
                i = m.end(); dep = 1
                while i < len(t) and dep:
                    dep += {'(': 1, ')': -1}.get(t[i], 0); i += 1
                j = i
                while j < len(t) and t[j] in ' \t\r\nconst': j += 1
                pre = re.sub(r'__declspec\s*\([^)]*\)', '', t[t.rfind('\n', 0, m.start()) + 1:m.start()])
                if j < len(t) and t[j] == '{' and not re.search(r'[=;(,]', pre):
                    dep = 0; k = j
                    while True:
                        dep += {'{': 1, '}': -1}.get(t[k], 0); k += 1
                        if not dep: break
                    return p, t.count('\n', 0, j) + 1, t[j:k], t.count('\n', 0, k) - t.count('\n', 0, j)
    return None

def decl_names(toks):
    i = 0; n = len(toks)
    while i < n and toks[i] in QUAL:
        if toks[i] in ('struct', 'union', 'enum', 'class') and i + 1 < n: i += 1
        if toks[i] == '__declspec' and i + 1 < n and toks[i + 1] == '(':
            while i < n and toks[i] != ')': i += 1
        i += 1
    if i >= n: return []
    if toks[i] in BUILTIN:
        while i < n and (toks[i] in BUILTIN or toks[i] in QUAL): i += 1
    elif re.match(r'[A-Za-z_]\w*$', toks[i]) and toks[i] not in NOTTYPE:
        i += 1
        while i + 1 < n and toks[i] == '::': i += 2
    else:
        return []
    while i < n and toks[i] in QUAL: i += 1
    rest = toks[i:]
    if not rest: return []
    # first declarator must start with a name, pointer or (*name)
    j = 0
    while j < len(rest) and rest[j] in ('*', '&', 'const', '__restrict'): j += 1
    if j < len(rest) and rest[j] == '(' and j + 2 < len(rest) and rest[j + 1] == '*': j += 2
    if j >= len(rest) or not re.match(r'[A-Za-z_]\w*$', rest[j]) or rest[j] in NOTTYPE: return []
    nxt = rest[j + 1] if j + 1 < len(rest) else ';'
    if nxt not in ('=', ';', '[', ',', ')', '('): return []
    if nxt == '(' and j == 0: return []  # call-like "a b(" is rare as a local; skip
    names = []; dep = 0; cur = []
    for t in rest + [',']:
        if t in '([{': dep += 1
        elif t in ')]}': dep -= 1
        if t == ',' and dep == 0:
            for x in cur:
                if re.match(r'[A-Za-z_]\w*$', x) and x not in QUAL and x != '__restrict':
                    names.append(x); break
            cur = []
        else:
            cur.append(t)
    return names

def our_scopes(body, line0):
    toks = []
    for ln, text in enumerate(body.split('\n')):
        toks += [(t, line0 + ln) for t in TOK.findall(text)]
    scopes = [{'id': 0, 'parent': None, 'line': line0}]; stack = [0]; res = {}
    pend = []; pdep = 0; forscope = []  # forscope: (scope id, paren depth at header) awaiting its body
    i = 1  # skip the body's opening brace
    def emit(stmt, scope):
        names = decl_names([t for t, _ in stmt])
        for nm in names:
            res.setdefault(nm.lower(), (nm, []))[1].append((scope, stmt[0][1]))
        return names
    while i < len(toks):
        t, ln = toks[i]
        if t == 'for' and i + 1 < len(toks) and toks[i + 1][0] == '(':
            # for-init: own scope wrapping the body
            j = i + 2; init = []
            while toks[j][0] != ';': init.append(toks[j]); j += 1
            sid = len(scopes); scopes.append({'id': sid, 'parent': stack[-1], 'line': ln})
            if init and emit(init, sid):
                stack.append(sid); forscope.append(sid)
            dep = 1; k = i + 2
            while dep:
                dep += {'(': 1, ')': -1}.get(toks[k][0], 0); k += 1
            i = k; pend = []; continue
        if t == '(': pdep += 1
        elif t == ')': pdep -= 1
        if pdep:
            pend.append((t, ln)); i += 1; continue
        if t == '{':
            if pend and pend[-1][0] == '=':  # aggregate initialiser
                dep = 0
                while True:
                    dep += {'{': 1, '}': -1}.get(toks[i][0], 0); pend.append(toks[i]); i += 1
                    if not dep: break
                continue
            sid = len(scopes); scopes.append({'id': sid, 'parent': stack[-1], 'line': ln, 'for': False})
            stack.append(sid); pend = []
        elif t == '}':
            closed = stack.pop() if len(stack) > 1 else 0
            if forscope and stack and stack[-1] == forscope[-1] and closed != forscope[-1]:
                stack.pop(); forscope.pop()
            pend = []
        elif t == ';':
            if pend: emit(pend, stack[-1])
            if forscope and stack[-1] == forscope[-1]:  # unbraced for body ended
                stack.pop(); forscope.pop()
            pend = []
        elif t == ':' and pend and (pend[0][0] in ('case', 'default') or len(pend) == 1):
            pend = []
        elif t in ('else', 'do') and not pend:
            pass
        else:
            pend.append((t, ln))
        i += 1
    # depth = number of enclosing scopes that declare something
    has = {s for _, occ in res.values() for s, _ in occ}
    out = {}
    for key, (nm, occ) in res.items():
        lst = []
        for s, ln in occ:
            depth = 0; x = s
            while x:
                if x in has: depth += 1
                x = scopes[x]['parent']
            lst.append((depth, s, ln))
        out[key] = (nm, lst)
    return out

def main():
    rank, srcdir = sys.argv[1], sys.argv[2]
    version = int(sys.argv[3]) if len(sys.argv) > 3 else 13
    fns = []
    for l in open(rank):
        p = l.split()
        if len(p) == 5 and p[0].isdigit() and p[1].startswith('0x'):
            m = re.match(r'\?([A-Za-z_]\w*)@@', p[3]) or re.match(r'_?([A-Za-z_]\w*)', p[3])
            fns.append((int(p[0]), m.group(1), p[4]))
    mac = mac_funcs({f[1] for f in fns})
    nfn = 0
    for off, name, obj in fns:
        src = find_fn(srcdir, name, version)
        if not src: print('## %s (%d B) - source not found' % (name, off)); continue
        path, line0, body, nlines = src
        ours = our_scopes(body, line0)
        if name not in mac: print('## %s (%d B) %s:%d - no Mac STABS' % (name, off, os.path.basename(path), line0)); continue
        fnline, ev = mac[name]
        ms, blocks = mac_scopes(fnline, ev, 2 * nlines + 30)
        issues = []
        common = set(ours) & set(ms)
        for k in sorted(common, key=lambda k: ours[k][1][0][2]):
            od = sorted({d for d, _, _ in ours[k][1]}); md = sorted({d for d, _, _, _ in ms[k][1]})
            if not set(od) & set(md):
                issues.append('  depth   %-16s ours %s (L%d)  mac %s (L%d)' % (ours[k][0], od, ours[k][1][0][2], md, ms[k][1][0][2]))
                continue
            # block mates among common names
            om = {x for x in common if {s for _, s, _ in ours[x][1]} & {s for _, s, _ in ours[k][1]}}
            mm = {x for x in common if {b for _, b, _, _ in ms[x][1]} & {b for _, b, _, _ in ms[k][1]}}
            if om != mm:
                issues.append('  group   %-16s ours with %s  mac with %s' % (ours[k][0], sorted(om - {k}), sorted(mm - {k})))
        for k in sorted(set(ms) - common, key=lambda k: ms[k][1][0][2]):
            d = ms[k][1][0]
            issues.append('  maconly %-16s depth %d L%d (+%d)%s' % (ms[k][0], d[0], d[2], d[2] - fnline, ' static' if d[3] == 'static' else ''))
        for k in sorted(set(ours) - common, key=lambda k: ours[k][1][0][2]):
            d = ours[k][1][0]
            issues.append('  ouronly %-16s depth %d L%d (+%d)' % (ours[k][0], d[0], d[2], d[2] - line0))
        if issues:
            nfn += 1
            print('## %s (%d B) %s:%d  Mac L%d' % (name, off, os.path.basename(path), line0, fnline))
            print('\n'.join(issues))
    print('# %d fns with scope/local mismatches' % nfn)

if __name__ == '__main__':
    main()
