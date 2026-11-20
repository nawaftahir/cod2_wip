#!/bin/bash
# ra_gfx.sh TAG (run in a gfx worktree after a build): relink the current objects with the logging c2
# (client-1.0/tools/oracle/cave_rd.s, armed for every function) -> workspace/build/ra/TAG.txt.
# Read: python3 $T/split_all.py TAG.txt out '?mangled' ; python3 $T/cpick.py out/f000.txt
W=$(pwd)/workspace; T=$(cd ../../client-1.0/tools/oracle && pwd); B=build/codex_boundsoutside_1016_02
IMG=${GFX_IMAGE:-$(cat toolchain/image.txt)}; SDK=$(realpath ../../../sdk/sum2004)
mkdir -p $W/build/ra
if [ ! -f $W/build/ra/c2rd.dll ]; then
  docker run --rm --entrypoint sh -v $W/build/ra:/o $IMG -c 'cp /opt/msvc710/Vc7/bin/c2.dll /o/c2.dll'
  python3 - "$T" "$W/build/ra" <<'PY'
import sys
s=open(sys.argv[1]+'/cave_rd.s').read()
a="  mov edi,ds:ENVP\n  test edi,edi\n  je 9f\n"
assert a in s
open(sys.argv[2]+'/cave_all.s','w').write(s.replace(a,a.replace('9f','3f'),1))
PY
  as --32 $W/build/ra/cave_all.s -o $W/build/ra/cave.o && ld -m elf_i386 -Ttext=0x10865d50 $W/build/ra/cave.o -o $W/build/ra/cave.elf &&
    python3 $T/patch_ra.py $W/build/ra/c2.dll $W/build/ra/cave.elf $W/build/ra/c2rd.dll || exit 1
fi
L=$(grep -m1 '^wine /opt/msvc710/Vc7/bin/link.exe' $W/$B/build.log | sed "s#/OUT:build\\\\\\\\codex_boundsoutside_1016_02\\\\\\\\gfx.dll#/OUT:build\\\\\\\\ra\\\\\\\\ox.dll#; s#/MAP:[^ ]*#/MAP:build\\\\\\\\ra\\\\\\\\ox.map#; s#/PDB:[^ ]*#/PDB:build\\\\\\\\ra\\\\\\\\ox.pdb#")
cat > $W/build/ra/run.sh <<EOS
cp /w/build/ra/c2rd.dll /opt/msvc710/Vc7/bin/c2.dll
cd /w
$L > build/ra/link.log 2>&1
grep -a '^[FNPC]' build/ra/link.log > build/ra/$1.txt
EOS
docker run --rm --entrypoint sh -v $W:/w -v $W/work/src:/w/scratch/codex_boundsoutside_1016 -v $SDK:/dxsdk:ro -w /w $IMG /w/build/ra/run.sh
sudo -n chown -R $(id -u):$(id -g) $W/build/ra 2>/dev/null; wc -l $W/build/ra/$1.txt; tail -3 $W/build/ra/link.log
