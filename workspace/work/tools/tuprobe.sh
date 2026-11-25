#!/bin/sh
# tuprobe.sh SYMBOL TU.cpp [TU.cpp...]: compile gfx_d3d TUs, LTCG-link them alone
# (callees in other TUs stay unresolved = opaque) and disassemble SYMBOL.
# Add the TUs of SYMBOL's callees: an opaque callee changes the caller.
# BASE=<build dir> links every other TU from that build's prebuilt objs
# instead (full-link context, ~1 min). Output in build/tuprobe/. See KNOWLEDGE "single-TU LTCG probe".
set -eu
here=$(CDPATH= cd -- "$(dirname "$0")/../.." && pwd)
cd "$here"
sym=$1; shift; n=$(basename "$1" .cpp)
# universal/x.cpp args build with the engine flags (cltus-style CLFLAGS)
all=$(for t; do case $t in */*) ;; *) basename "$t" .cpp;; esac; done | tr "\n" " ")
uni=$(for t; do case $t in universal/*) basename "$t" .cpp;; esac; done | tr "\n" " ")
logical=scratch/codex_boundsoutside_1016
image=${GFX_IMAGE:-sha256:093ff3cf41bff5ef6b7ef1dafce5ace185814c694066cdeef2686042d5324c7d}
sdk=${DXSDK:-/home/nawaf/cod2/test/dev/sdk/sum2004}
o=build/tuprobe; mkdir -p $o
cat > $o/run.sh <<'EOF'
W='Z:\w'; T="$W\build\tuprobe"; S="$W\scratch\codex_boundsoutside_1016"
objs=; for U in $ALL; do objs="$objs $T\\$U.obj"
wine /opt/msvc710/Vc7/bin/cl.exe /nologo /c /O2 /GL /MT /TP /DNDEBUG /DWIN32 /D_WIN32 /DWIN32_LEAN_AND_MEAN /DNOMINMAX \
 /FIstdint.h /FImsvc_c89.h /FImsvc_gcc_compat.h /FIwin32_compat.h /FIfloat.h /FIprocess.h \
 /DCOD2_PATCH_10 /D_GNU_SOURCE=1 /Disfinite=_finite /Dvsnprintf=_vsnprintf /Dsnprintf=_snprintf \
 "/I$W\src\shims" "/I$W\src\shims\msvc" "/I$W\src\shims\posix" "/I$W\src\opencod2\headers" "/I$W\src\opencod2" \
 "/I$S" /I. "/IZ:\dxsdk\Include" "/Fo$T\\$U.obj" "$S\gfx_d3d\\$U.cpp" > build/tuprobe/$U.cl.log 2>&1 || exit 1
done
for U in $UNI; do objs="$objs $T\\$U.obj"
 (cd scratch/codex_boundsoutside_1016 && wine /opt/msvc710/Vc7/bin/cl.exe /nologo /c /O2 /GL /MT /DNDEBUG /DWIN32 '/FI.\compat\msvc71.h' '/I.\compat\include' \
  '/I.\universal' /I. '/I.\qcommon' '/I.\game' '/I.\server' '/I.\bgame' '/I.\script' '/I.\xanim' \
  "/Fo$T\\$U.obj" ".\universal\\$U.cpp") > build/tuprobe/$U.cl.log 2>&1 || exit 1
done
if [ -f build/tuprobe/link.rsp ]; then
 wine /opt/msvc710/Vc7/bin/link.exe @build/tuprobe/link.rsp > build/tuprobe/$N.ln.log 2>&1
else
 wine /opt/msvc710/Vc7/bin/link.exe /nologo /LTCG /DLL /NOENTRY /FORCE:UNRESOLVED /NODEFAULTLIB /OPT:NOREF \
 "/MAP:$T\\$N.map" "/OUT:$T\\$N.dll" $objs > build/tuprobe/$N.ln.log 2>&1
fi
exit 0
EOF
rm -f $o/link.rsp; bmount=
if [ -n "${BASE-}" ]; then
  python3 work/tools/tuprobe_rsp.py "$BASE/build.log" "$n" $all $(for u in $uni; do echo universal/$u; done) > $o/link.rsp
  bmount="-v $(cd "$BASE" && pwd):/base:ro"
fi
docker run --rm --network none $bmount -v "$here:/w" -v "$here/work/src:/w/$logical" -v "$sdk:/dxsdk:ro" -w /w -e N=$n -e "ALL=$all" -e "UNI=$uni" "$image" \
  sh -c "sh $o/run.sh; r=\$?; chown -R $(id -u):$(id -g) /w/$o; exit \$r" || { cat $o/$n.cl.log; exit 1; }
a=$(grep -F "$sym" $o/$n.map | awk '$4=="f"{print $3; exit}')
nxt=$(awk '$4=="f" && $3 ~ /^10/ {print $3}' $o/$n.map | sort | awk -v a=$a '("x"$1)>("x"a){print; exit}')
objdump -d -M intel --start-address=0x$a --stop-address=0x${nxt:-$a} $o/$n.dll | tail -n +8 | cut -f3
