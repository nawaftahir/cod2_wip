#!/bin/sh
# gfxpa.sh TREE (gfxpb.sh + A reg sym bN per assignment, B lines dropped; was gfxpm.sh + block ids: K lines end in bN, B N = block label N reached)
# gfxpm.sh TREE NAMEPREFIX K SHIFT: relink 1.3 with the round-robin pointer += SHIFT after local pick K of NAMEPREFIX (K=0: no shift),
# print the pick log (TREE/workspace/build/ow/pr.txt) and the fn diff of the relink vs retail. Wrap in flock /tmp/gfx_c2tool.lock.
O=$HOME/gfx_tools/g13/ow/gfx-m1; T=$1/workspace; K=${3:-0}; [ "$K" = 0 ] && K=99999; bash $O/mkc2pr.sh "$2" $K ${4:-4} >/dev/null || exit 1
mkdir -p $T/build/ow; cp $O/build/c2pr.dll $T/build/ow/c2ow.dll; rm -f $T/build/ow/ow.dll
sed 's#build\\aln\\aln#build\\ow\\ow#g' $HOME/cod2/test/dev/cod2_wip/.worktrees/gfx-b/workspace/build/aln/link.rsp > $T/build/ow/link.rsp
cd $T && docker run --rm --network none -v "$PWD:/w" -v "$PWD/work/src:/w/scratch/codex_boundsoutside_1016" -v ~/gfx_tools/psdk:/psdk:ro \
  -v ~/cod2/test/dev/sdk/sum2004:/dxsdk:ro -w /w sha256:093ff3cf41bff5ef6b7ef1dafce5ace185814c694066cdeef2686042d5324c7d \
  sh -c "cp /w/build/ow/c2ow.dll /opt/msvc710/Vc7/bin/c2.dll; wine /opt/msvc710/Vc7/bin/link.exe @build/ow/link.rsp > build/ow/link.log 2>&1; chown -R $(id -u):$(id -g) build/ow"
grep -a '^OW' build/ow/link.log | sed 's/^OW//' | awk '$1=="K"{n++; p=strtonum("0x"$2); k=int((p-0x108a9738)/4)%3; split("edx eax ecx",R," "); print "K", n, R[k+1], $3, $4, "b" strtonum("0x"$5); next} $1=="B"{next} $1=="R"{print "R", strtonum("0x"$2), $3, $4; next} $1=="A"{print "A", strtonum("0x"$2), $3, "b" strtonum("0x"$4), "op" $5, "k" strtonum("0x"$6); next} {n=0; print}' > build/ow/pr.txt
python3 - "$2" <<'PY'
import sys, re, pefile, capstone
R = '/home/nawaf/cod2/test/dev/cod2_wip/binaries/windows/1.3/gfx_d3d_mp_x86_s.dll'
syms = []
for l in open('build/ow/ow.map', errors='ignore'):
    m = re.match(r'\s*0001:[0-9a-f]{8}\s+(\S+)\s+([0-9a-f]{8})', l)
    if m: syms.append((int(m.group(2), 16), m.group(1)))
syms.sort(); i = [k for k, (a, n) in enumerate(syms) if n.startswith(sys.argv[1])][0]
a, n = syms[i][0], syms[i + 1][0] - syms[i][0]
def ins(p):
    pe = pefile.PE(p, fast_load=True); d = pe.get_memory_mapped_image()[a - 0x10000000:a - 0x10000000 + n]
    return [re.sub(r'0x[0-9a-f]{6,}', 'X', f'{x[2]} {x[3]}') if x[2] in ('call', 'jmp') or x[2].startswith('j') else f'{x[2]} {x[3]}'
            for x in capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32).disasm_lite(d, a) if x[2] != 'int3']
o, r = ins('build/ow/ow.dll'), ins(R)
import difflib
d = [l for l in difflib.unified_diff(o, r, lineterm='', n=0) if l[:1] in '+-' and l[:3] not in ('+++', '---')]
print('difflines', len(d), 'len', n)
for x, y in zip(o, r): print(f'{x:44}|{y}' + ('' if x == y else '   <<'))
PY
