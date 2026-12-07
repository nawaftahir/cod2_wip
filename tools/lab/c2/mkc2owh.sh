#!/bin/bash
# mkc2owh.sh = mkc2ow.sh + H-ref tuple log (gfx-m1, 2026-12-04). Use via gfxowh.sh with SLOTS=1 CHAIN=1.
#  H sym id w ret [tuple op tbyte kind def]   ret 1078863a = walker kinds 2/3, 1072ebda = kinds 5/6; def 0 = use list, 1 = def list
#  ZS=1: Z lines = tuples the H walk skips ([t+9] bit0 clear) instead of S lines; ZS=2: Y lines = skipped operand kinds
#  ORD=1 with GAIN=1 CHAIN=1: only I/P/H lines (shows colouring runs before the H walk). O/M lines are dropped (cave room).
# c2opwalk13.sh NAME: log c2's colour-candidate operand walk (0x107825e5..0x10782720) for the function whose mangled name starts with NAME (a prefix keeps the cave small) -> build/ra/ow.txt.
# Needs a finished release build + one tools/ra13.sh run (build/ra/run.sh, c2.dll). Link output build/ra/ow.exe (== ox.exe but timestamp).
# Lines (all hex): T tuple op [t+9] class          = tuple visit (operands walked only when [t+9] bit0 set)
#                  U|D op kind type cls sym node   U = use list [t+0x28], D = def list [t+0x2c]
#                  OWF name = FMARK=1: marker at each armed function's compile start (lets a short prefix cover many fns)
# kind = [op+8] byte, type = [op+0xa] word, cls = dword 0x10869140[type>>12]; the operand passes when kind==1 && cls == the
# T line class (then the node checks at 0x10782626 run).
#                  K|E sym node [n+4]b [n+5]b [n+0x10] [n+0x18] 0   = use|def operand that passed; node = [[op+0x1c]+8]
#                  G   freebits node ... n16 = (freebits = first free-set word, bit r = c2 reg id r) GAIN=1 mode (no T/U/D): worklist insertion 0x10784b8f, rejected when n16 <= 0
#                  I|P n3 node ... n16 = GAIN mode: linked into the sorted worklist (0x10784bf4) | popped (0x10782a5e)
#                  X   sym node ... reg = GAIN mode: neighbour whose free set the chosen reg emptied (0x107832c9 -> mark 0x107a90e6)
#                  A|B edx node ... n3 = GAIN=2 mode (only I/P/X/A/B): n3 accumulation, A = referenced (+= [n+0x18]*edx), B = live only (-= edx), C = live only on the esi==2 path (-= weight ebp), Q = def point (+= [n+0x18]*edx); WGT=1 adds W weight block .. depth per block (drops C and X)
#                  N   sym node ... res   = 0x1078006c result for a use whose node passed kind 2 / [n+0x10]==0 / [n+5] bit0
W=$HOME/gfx_tools/g13/ow; T=x
cd "$W"; mkdir -p build/ra
[ -f build/ra/c2.dll ] || docker run --rm -v $W/build/ra:/o cod2-msvc71-vs2003 cp /opt/msvc710/Vc7/bin/c2.dll /o/c2.dll

cat > build/ra/cave_ow.s <<EOF
.intel_syntax noprefix
.globl _start
.equ FWRITE, 0x10866108
.equ IOB, 0x1086610c
.equ CUR, 0x108b1f00
.equ TABLE, 0x10869140
.equ GAIN, ${GAIN:-0}
.equ WGT, ${WGT:-0}
.equ NAMES, ${NAMES:-0}
.equ SLOTS, ${SLOTS:-0}
.equ CODEGEN, ${CODEGEN:-0}
.equ FMARK, ${FMARK:-0}
.equ ALIGNLOG, ${ALIGNLOG:-0}
.equ CHAIN, ${CHAIN:-0}
.equ HOP, 1
.equ ZS, ${ZS:-0}
.equ ZOPS, ${ZOPS:-0}
.equ ORD, ${ORD:-0}
.equ NMK, 0x7f*NAMES
_start:
# F 0x107724f6: compile start, arm when [sym+4] == name
caveF:
  pushad
  pushfd
  mov dword ptr ds:CUR,0
  mov edx,[ebx]
  mov esi,[edx+4]
  test esi,esi
  je 9f
.if CODEGEN
# CODEGEN=1: log every compile start: OWF name
  push offset strF
  call wstr
  pop eax
  push esi
  call wstr
  pop eax
  push offset sNL
  call wstr
  pop eax
.endif
  mov edi,offset name
2:
  mov al,[edi]
  test al,al
  je 3f
  cmp al,[esi]
  jne 9f
  inc esi
  inc edi
  jmp 2b
3:
  mov dword ptr ds:CUR,1
.if FMARK
# FMARK=1: OWF name before each armed function's lines
  mov edi,[edx+4]
  push offset strF
  call wstr
  pop eax
  push edi
  call wstr
  pop eax
  push offset sNL
  call wstr
  pop eax
.endif
9:
  popfd
  popad
  mov edx,[ebx]
  movzx eax, word ptr [edx+0x6d]
  jmp 0x107724fc
.if CHAIN
# H 0x10788642 (CHAIN=1, use GAIN=1 for cave room): stack symbol edx enters the [sym+0x30] chain: H sym id refweight(ebx)
caveH:
  pushad
  pushfd
  cmp dword ptr ds:CUR,0
  je 9f
  mov esi,edx
  push offset strH
  call wstr
  pop eax
  mov eax,esi
  call hexw
  mov eax,[esi+0x1c]
  call hexw
  mov eax,[esp+0x14]
  call hexw
# HOP: return address, then for walker/block-end callers: tuple ptr, op [t+4], byte [t+8], operand kind [ebp+8]
  mov eax,[esp+0x24]
  call hexw
  mov ecx,[esp+0x24]
  cmp ecx,0x1078863a
  je 7f
  cmp ecx,0x1072ebda
  jne 8f
7:
  mov eax,[esp+4]
  call hexw
  mov eax,[esp+4]
  mov eax,[eax+4]
  call hexw
  mov eax,[esp+4]
  movzx eax,byte ptr [eax+8]
  call hexw
  mov eax,[esp+0xc]
  movzx eax,byte ptr [eax+8]
  call hexw
  mov eax,[esp+0x40]
  call hexw
8:
  push offset sNL
  call wstr
  pop eax
9:
  popfd
  popad
  mov eax,[edx]
  test eax,eax
  je 0x10788654
  jmp 0x10788648
.endif
.if ALIGNLOG
# L 0x107c4d85 (ALIGNLOG=1): label alignment check: L label align offset
caveL:
  pushad
  pushfd
  cmp dword ptr ds:CUR,0
  je 9f
  push offset strL
  call wstr
  pop ecx
  mov eax,ebp
  call hexw
  mov eax,[edi+0x1c]
  movzx eax,byte ptr [eax+0x3f]
  call hexw
  push offset sNL
  call wstr
  pop eax
9:
  popfd
  popad
  mov eax,[edi+0x1c]
  test byte ptr [eax+0x3f],4
  jmp 0x107b1048
caveW1:
  pushad
  pushfd
  push offset strW1
  call wstr
  pop eax
  popfd
  popad
  .byte 0x83,0x48,0x3f,0x04,0x8b,0x0f
  jmp 0x10718a34
caveW2:
  pushad
  pushfd
  push offset strW2
  call wstr
  pop eax
  popfd
  popad
  .byte 0x8b,0x47,0x1c,0x83,0x48,0x3f,0x04
  jmp 0x10728e8d
caveW3:
  pushad
  pushfd
  push offset strW3
  call wstr
  pop eax
  popfd
  popad
  .byte 0x8b,0x48,0x1c,0x83,0x49,0x3f,0x04
  jmp 0x1073124d
caveW4:
  pushad
  pushfd
  push offset strW4
  call wstr
  pop eax
  popfd
  popad
  .byte 0x8b,0x40,0x1c,0x83,0x48,0x3f,0x04
  jmp 0x1074dd16
.endif
.if ALIGNLOG == 0
.if SLOTS
.if ZS == 2
# Y 0x10785c8f (ZS=2): operand kinds the H walk skips (table entry 3): Y tuple op kind n sym(n+8) n2 sym2(n2+8)
caveY:
  movzx edx,byte ptr [eax+0x10785bfc]
  cmp edx,3
  jne 1f
  cmp dword ptr ds:CUR,0
  je 1f
  pushad
  pushfd
  push offset strY
  call wstr
  pop eax
  mov eax,edi
  call hexw
  mov eax,[edi+4]
  call hexw
  movzx eax,byte ptr [ebp+8]
  call hexw
  mov esi,[ebp+0x18]
  call yp
  mov esi,[ebp+0x2c]
  call yp
  push offset sNL
  call wstr
  pop eax
  popfd
  popad
1:
  jmp 0x10785c96
yp:
  mov eax,esi
  call hexw
  lea eax,[esi-0x01000000]
  cmp eax,0x0f000000
  jae 2f
  mov eax,[esi+8]
  call hexw
2:
  ret
strY: .ascii "OWY\0"
.else
.if ZS
# Z 0x10785c60 (ZS=1, replaces S): tuple skipped by the H walk ([t+9] bit0 clear): Z tuple op {kind sym-id}..
caveZ:
  test byte ptr [edi+9],bl
  jne 0x10785c65
  cmp dword ptr ds:CUR,0
  je 1f
  pushad
  pushfd
  push offset strZ
  call wstr
  pop eax
  mov eax,edi
  call hexw
  mov eax,[edi+4]
  call hexw
  movzx eax,byte ptr [edi+8]
  call hexw
.if ZOPS
  mov esi,[edi+0x28]
  call zops
  mov esi,[edi+0x2c]
  call zops
.endif
  push offset sNL
  call wstr
  pop eax
  popfd
  popad
1:
  jmp 0x10785c4b
zops:
  test esi,esi
  je 9f
  movzx eax,byte ptr [esi+8]
  mov ebx,eax
  call hexw
  cmp ebx,2
  je 2f
  cmp ebx,3
  je 2f
  cmp ebx,5
  je 3f
  cmp ebx,6
  jne 8f
3:
  mov eax,[esi+0x2c]
  jmp 4f
2:
  mov eax,[esi+0x18]
4:
  test eax,eax
  je 8f
  mov eax,[eax+8]
  test eax,eax
  je 8f
  mov eax,[eax+0x1c]
  call hexw
8:
  mov esi,[esi]
  jmp zops
9:
  ret
strZ: .ascii "OWZ\0"
.else
# S 0x10790cba (SLOTS=1 only): slot packer item eax: S obj id size weight name
caveS:
  pushad
  pushfd
  cmp dword ptr ds:CUR,0
  je 9f
  mov esi,eax
  push offset strS
  call wstr
  pop eax
  mov eax,esi
  call hexw
  mov eax,[esi+0x1c]
  call hexw
  mov eax,[esi+0x20]
  call hexw
  mov eax,[esi+0x38]
  call hexw
  mov ecx,[esi]
  jecxz 8f
  mov ecx,[ecx+4]
  jecxz 8f
  mov edi,ecx
  push offset sSP1
  call wstr
  pop eax
  push edi
  call wstr
  pop eax
8:
  push offset sNL
  call wstr
  pop eax
9:
  popfd
  popad
  call 0x10791426
  jmp 0x10790cbf
.endif
.endif
.if HOP == 0
# O 0x10790e62: entry esi+ebp gets frame offset ebx: O off size weight
caveO:
  mov [edi],ebx
  pushad
  pushfd
  cmp dword ptr ds:CUR,0
  je 9f
  lea esi,[esi+ebp]
  push offset strO
  call wstr
  pop eax
  mov eax,ebx
  call hexw
  mov eax,[esi+8]
  call hexw
  mov eax,[esi+0xc]
  call hexw
  movzx eax,byte ptr [esi+0x18]
  call hexw
  push offset sNL
  call wstr
  pop eax
9:
  popfd
  popad
  mov eax,[esi+ebp+8]
  jmp 0x10790e68
# M 0x10790eb5: member symbol eax placed at offset ecx: M off name
caveM:
  mov [eax+0x18],ecx
  or dword ptr [eax+0x20],0x800
  pushad
  pushfd
  cmp dword ptr ds:CUR,0
  je 9f
  mov esi,eax
  push offset strM
  call wstr
  pop eax
  mov eax,[esp+0x1c]
  call hexw
  mov edi,[esi+4]
  test edi,edi
  je 8f
  push offset sSP1
  call wstr
  pop eax
  push edi
  call wstr
  pop eax
8:
  push offset sNL
  call wstr
  pop eax
9:
  popfd
  popad
  jmp 0x10790ebf
.endif
strO: .ascii "OWO\0"
strM: .ascii "OWM\0"
sSP1: .ascii " \0"
strS: .ascii "OWS\0"
.else
.if GAIN == 0
# T 0x107825e5: tuple visit
caveT:
  pushad
  pushfd
  cmp dword ptr ds:CUR,0
  je 9f
  mov ebx,[esp+0x64]
  push offset strT
  call wstr
  add esp,4
  mov eax,[ebx+4]
  call hexw
  movzx eax,byte ptr [ebx+9]
  call hexw
  mov eax,[esp+0x68]
  call hexw
  push offset sNL
  call wstr
  add esp,4
9:
  popfd
  popad
  mov eax,[esp+0x40]
  test byte ptr [eax+9],1
  jmp 0x107825ed
# U 0x10782600: use-list operand (ebp)
caveU:
  pushad
  pushfd
  push offset strU
  call oplog
  add esp,4
  popfd
  popad
  cmp byte ptr [ebp+8],1
  mov ebx,[esp+0x10]
  jmp 0x10782608
# D 0x107826e4: def-list operand (ebp)
caveD:
  pushad
  pushfd
  push offset strD
  call oplog
  add esp,4
  popfd
  popad
  mov al,[ebp+8]
  cmp al,1
  mov esi,[esp+0x18]
  jmp 0x107826ed
.else
  .if GAIN < 2 && ORD == 0
# G 0x10784b8f: worklist insertion gate (needs n16 > 0); edi = colour node
caveG:
  pushad
  pushfd
  mov ebx,[edi+0x20]
  mov ebx,[ebx]
  test ebx,ebx
  je 1f
  mov ebx,[ebx+8]
1:
  mov esi,[edi+8]
  push dword ptr [edi+0x40]
  push offset strG
  call nlog
  add esp,8
  popfd
  popad
  mov eax,[edi+0x40]
  test eax,eax
  jmp 0x10784b94
  .endif
# I 0x10784bf4: node eax linked into the sorted worklist
caveI:
  mov [ecx+0x18],eax
  pushad
  pushfd
  mov esi,eax
  mov ebx,[eax+0xc]
  push dword ptr [eax+0x40]
  push offset strI
  call nlog
  add esp,8
  popfd
  popad
  mov eax,edi
  jmp 0x10784bf9
# P 0x10782a5e: node ebp popped (rejected when n16 <= 0)
caveP:
  pushad
  pushfd
  mov esi,ebp
  mov ebx,[ebp+0xc]
  push dword ptr [ebp+0x40]
  push offset strP
  call nlog
  add esp,8
  popfd
  popad
  mov eax,[ebp+0x40]
  cmp eax,edi
  jmp 0x10782a63
.if WGT == 0 && FMARK == 0 && ORD == 0
# X 0x107832c9 (off with FMARK: cave room): neighbour esi lost its last free reg ([esp+0x28] = chosen reg); it goes to the mark path 0x107a90e6
caveX:
  cmp dword ptr [eax],0
  jne 1f
  pushad
  pushfd
  mov ebx,[esi+0xc]
  push dword ptr [esp+0x4c]
  push offset strX
  call nlog
  add esp,8
  popfd
  popad
  jmp 0x107a90e6
1:
  jmp 0x107832d2
.endif
.endif
# oplog(tag): caller frame = pushad+pushfd; walker's [esp+0x40] is at [esp+0x6c] here
oplog:
  cmp dword ptr ds:CUR,0
  je 9f
  push dword ptr [esp+4]
  call wstr
  add esp,4
  mov eax,[ebp+4]
  call hexw
  movzx eax,byte ptr [ebp+8]
  call hexw
  movzx eax,word ptr [ebp+0xa]
  call hexw
  movzx eax,word ptr [ebp+0xa]
  shr eax,12
  mov eax,[TABLE+eax*4]
  call hexw
  mov eax,[ebp+0x18]
  call hexw
  mov eax,[ebp+0x1c]
  call hexw
5:
  push offset sNL
  call wstr
  add esp,4
9:
  ret
.if GAIN == 2
# A 0x10783a45: referenced live node eax gets n3 += [n+0x18]*edx; B 0x10783a7b: unreferenced live node gets n3 -= edx
caveA:
  pushad
  pushfd
  mov ebx,edx
  mov esi,eax
  push dword ptr [eax+0xc]
  push offset strA
  call nlog
  add esp,8
  popfd
  popad
  mov ebx,[eax+0xc]
  and cl,0xef
  mov [eax+6],cl
  jmp 0x10783a4e
caveB:
  pushad
  pushfd
  mov ebx,edx
  mov esi,eax
  push dword ptr [eax+0xc]
  push offset strB
  call nlog
  add esp,8
  popfd
  popad
  sub ecx,edx
  mov [eax+0xc],ecx
  jmp 0x10783a5c
.if WGT == 0
# C 0x107c21ce: esi==2 path, unreferenced live node gets n3 -= ebp (weight only)
caveC:
  pushad
  pushfd
  mov ebx,ebp
  mov esi,eax
  push dword ptr [eax+0xc]
  push offset strC
  call nlog
  add esp,8
  popfd
  popad
  sub ecx,ebp
  mov [eax+0xc],ecx
  jmp 0x10783a5c
.endif
# Q 0x10782919: node on the second point list ([n+0x10]==0) gets n3 += [n+0x18]*edx
caveQ:
  pushad
  pushfd
  mov ebx,edx
  mov esi,eax
  push dword ptr [eax+0xc]
  push offset strQ
  call nlog
  add esp,8
  popfd
  popad
  mov ecx,[eax+0x18]
  mov ebx,[eax+0xc]
  jmp 0x1078291f
.if WGT
# W 0x1078245a (WGT=1, replaces C for cave room): block ebx gets point weight eax (1 << loop depth [blk+0xa6])
caveW:
  pushad
  pushfd
  mov esi,ebx
  mov ebx,eax
  movzx eax,word ptr [esi+0xa6]
  push eax
  push offset strW
  call nlog
  add esp,8
  popfd
  popad
  mov [esp+0x24],eax
  mov eax,[ebx+0x1c]
  jmp 0x10782461
.endif
.elseif ORD == 0
# K 0x10782626: use operand passed the walk; esi = its node
caveK:
  mov eax,[ebp+0x1c]
  mov esi,[eax+8]
  pushad
  pushfd
  mov ebx,[ebp+0x18]
  push NMK
  push offset strK
  call nlog
  add esp,8
  popfd
  popad
  jmp 0x1078262c
# E 0x10782713: def operand passed the walk (ebp = operand here)
caveE:
  pushad
  pushfd
  mov ebx,[ebp+0x18]
  mov esi,[ebp+0x1c]
  mov esi,[esi+8]
  push NMK
  push offset strE
  call nlog
  add esp,8
  popfd
  popad
  mov eax,[ebp+0x1c]
  mov ebp,[eax+8]
  jmp 0x10782719
# N 0x1078266b: eax = 0x1078006c(tuple, operand edi) for node esi
caveN:
  pushad
  pushfd
  mov ebx,[edi+0x18]
  push eax
  push offset strN
  call nlog
  add esp,8
  popfd
  popad
  test eax,eax
  je 1f
  jmp 0x10782673
1:
  jmp 0x107839f7
.endif
.endif
# nlog(tag, extra): ebx = sym, esi = node: tag sym node [n+4]b [n+5]b [n+0x10] [n+0x18] extra
nlog:
  cmp dword ptr ds:CUR,0
  je 9f
  push dword ptr [esp+4]
  call wstr
  add esp,4
  mov eax,ebx
  call hexw
  mov eax,esi
  call hexw
  movzx eax,byte ptr [esi+4]
  call hexw
  movzx eax,byte ptr [esi+5]
  call hexw
  mov eax,[esi+0x10]
  call hexw
  mov eax,[esi+0x18]
  call hexw
  mov eax,[esp+8]
  call hexw
.if NAMES
# source name [[sym]+4], printed right after the last field
  cmp dword ptr [esp+8],NMK
  jne 8f
  mov ecx,[ebx]
  jecxz 8f
  mov ecx,[ecx+4]
  jecxz 8f
  push ecx
  call wstr
  pop ecx
8:
.endif
  push offset sNL
  call wstr
  add esp,4
9:
  ret
.endif
wstr:
  mov edx,[esp+4]
  mov ecx,edx
4:
  cmp byte ptr [ecx],0
  je 3f
  inc ecx
  jmp 4b
3:
  sub ecx,edx
  mov eax,ds:IOB
  lea eax,[eax+0x40]
  push eax
  push ecx
  push 1
  push edx
  call dword ptr ds:FWRITE
  add esp,16
  ret
hexw:
  sub esp,12
  mov byte ptr [esp],' '
  mov ecx,8
5:
  mov edx,eax
  and edx,15
  mov dl,[hexd+edx]
  mov [esp+ecx],dl
  shr eax,4
  dec ecx
  jne 5b
  mov byte ptr [esp+9],0
  push esp
  call wstr
  add esp,16
  ret
.if GAIN == 0
strT: .ascii "OWT\0"
strU: .ascii "OWU\0"
strD: .ascii "OWD\0"
.endif
strK: .ascii "OWK\0"
strE: .ascii "OWE\0"
strI: .ascii "OWI\0"
strP: .ascii "OWP\0"
strG: .ascii "OWG\0"
strX: .ascii "OWX\0"
.if GAIN == 2
strA: .ascii "OWA\0"
strB: .ascii "OWB\0"
strC: .ascii "OWC\0"
strQ: .ascii "OWQ\0"
strW: .ascii "OWW\0"
.endif
strN: .ascii "OWN\0"
sNL: .ascii "\n\0"
hexd: .ascii "0123456789abcdef"
name: .ascii "$1\0"
.if CODEGEN|FMARK
strF: .ascii "OWF \0"
.endif
.if ALIGNLOG
strL: .ascii "OWL\0"
strW1: .ascii "OWW1\n\0"
strW2: .ascii "OWW2\n\0"
strW3: .ascii "OWW3\n\0"
strW4: .ascii "OWW4\n\0"
.endif
.if CHAIN
strH: .ascii "OWH\0"
.endif
EOF
as --32 build/ra/cave_ow.s -o build/ra/cave_ow.o && ld -m elf_i386 -Ttext=0x10865d50 build/ra/cave_ow.o -o build/ra/cave_ow.elf || exit 1
python3 - <<'PY' || exit 1
import struct, subprocess
b = bytearray(open('build/ra/c2.dll', 'rb').read())
sym = {l.split()[2]: int(l.split()[0], 16) for l in subprocess.check_output(['nm', 'build/ra/cave_ow.elf'], text=True).splitlines()}
cave = subprocess.run(['objcopy', '-O', 'binary', '-j', '.text', 'build/ra/cave_ow.elf', '/dev/stdout'], capture_output=True).stdout
assert len(cave) < 688, len(cave)
b[0x165d50:0x165d50 + len(cave)] = cave
# site, hook, bytes replaced (whole instructions; checked against stock bytes)
for va, k, n, orig in [(0x107724f6, 'caveF', 6, '8b130fb7426d'), (0x107825e5, 'caveT', 8, '8b442440f6400901'),
                       (0x10782600, 'caveU', 8, '807d08018b5c2410'), (0x107826e4, 'caveD', 9, '8a45083c018b742418'),
                       (0x10782626, 'caveK', 6, '8b451c8b7008'), (0x10782713, 'caveE', 6, '8b451c8b6808'), (0x1078266b, 'caveN', 8, '85c00f8484130000'),
                       (0x10784bf4, 'caveI', 5, '8941188bc7'), (0x10782a5e, 'caveP', 5, '8b45403bc7'),
                       (0x10783a45, 'caveA', 9, '8b580c80e1ef884806'), (0x10783a7b, 'caveB', 5, '2bca89480c'), (0x107c21ce, 'caveC', 7, '2bcde9a818fcff'), (0x10782919, 'caveQ', 6, '8b48188b580c'), (0x1078245a, 'caveW', 7, '894424248b431c'),
                       (0x107832c9, 'caveX', 9, '833800 0f8414 5e0200'.replace(' ', '')),
                       (0x10784b8f, 'caveG', 5, '8b4740 85c0'.replace(' ', '')), (0x10790cba, 'caveS', 5, 'e867070000'), (0x10790e62, 'caveO', 6, '891f8b442e08'), (0x10790eb5, 'caveM', 10, '89481881482000080000'), (0x107b1041, 'caveL', 7, '8b471cf6403f04'), (0x10718a2e, 'caveW1', 6, '83483f048b0f'), (0x10728e86, 'caveW2', 7, '8b471c83483f04'), (0x10731246, 'caveW3', 7, '8b481c83493f04'), (0x1074dd0f, 'caveW4', 7, '8b401c83483f04'), (0x10788642, 'caveH', 6, '8b0285c0740c'), (0x10785c60, 'caveZ', 5, '845f0974e6'), (0x10785c8f, 'caveY', 7, '0fb690fc5b7810')]:
    if k not in sym: continue
    o = va - 0x10700000
    assert b[o:o + n].hex() == orig, (hex(va), b[o:o + n].hex())
    b[o] = 0xe9; struct.pack_into('<i', b, o + 1, sym[k] - (va + 5)); b[o + 5:o + n] = b'\x90' * (n - 5)
open('build/ra/c2ow.dll', 'wb').write(b)
PY
