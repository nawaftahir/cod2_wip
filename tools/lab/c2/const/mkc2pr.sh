#!/bin/bash
# mkc2pr.sh NAMEPREFIX K SHIFT: as mkc2pa.sh plus OWR reg occupant temp at every rejected round-robin candidate (0x10776b0b; occupant 0 = free but blocked)
# was mkc2pa.sh: as mkc2pb.sh plus OWA reg sym line at every local reg assignment (0x10775bd3; an A line without a K line before it = hint path, no round robin)
# was mkc2pb.sh: as gfx-m3/mkc2pm.sh plus block id (word 0x108a9120) per pick and an OWB line per block label (0x107756e6)
# was: as mkc2pk.sh, plus round-robin pointer += SHIFT right after the K-th local pick (K>=1, SHIFT 4 = one reg).
# c2.dll that logs local-allocator picks (SET 0x1077687e) while compiling fns whose mangled name starts with NAMEPREFIX.
# Lines: OWF name (compile start of an armed fn), OWK ptr class temp (ptr = round-robin pointer after the pick; reg = [edx,eax,ecx][((ptr-0x108a9738)/4)%3]).
W=$HOME/gfx_tools/g13/ow; cd "$W/gfx-m1"; mkdir -p build
cat > build/cave_pr.s <<EOF
.intel_syntax noprefix
.globl _start
.equ FWRITE, 0x10866108
.equ IOB, 0x1086610c
.equ CUR, 0x108b1f00
.equ CNT, 0x108b1f04
_start:
caveF:
  pushad
  pushfd
  mov dword ptr ds:CUR,0
  mov dword ptr ds:CNT,0
  mov edx,[ebx]
  mov esi,[edx+4]
  test esi,esi
  je 9f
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
9:
  popfd
  popad
  mov edx,[ebx]
  movzx eax, word ptr [edx+0x6d]
  jmp 0x107724fc
caveK:
  pushad
  pushfd
  cmp dword ptr ds:CUR,0
  je 9f
  inc dword ptr ds:CNT
  mov esi,eax
  mov edi,ecx
  push offset strK
  call wstr
  pop eax
  mov eax,esi
  call hexw
  mov eax,edi
  and eax,0xffff
  call hexw
  mov eax,ebx
  call hexw
  movzx eax,word ptr ds:0x108a9120
  call hexw
  push offset sNL
  call wstr
  pop eax
9:
  popfd
  popad
  cmp dword ptr ds:CNT,$2
  jne 8f
  add eax,$3
8:
  movzx ecx,cx
  shr ecx,0xc
  jmp 0x10776884
caveB:
  pushad
  pushfd
  cmp dword ptr ds:CUR,0
  je 9f
  movzx esi,ax
  push offset strB
  call wstr
  pop eax
  mov eax,esi
  call hexw
  push offset sNL
  call wstr
  pop eax
9:
  popfd
  popad
  mov word ptr ds:0x108a9120,ax
  jmp 0x107756ec
caveA:
  pushad
  pushfd
  cmp dword ptr ds:CUR,0
  je 9f
  mov edi,edx
  push offset strA
  call wstr
  pop eax
  mov eax,esi
  call hexw
  mov eax,[edi+0x1c]
  call hexw
  movzx eax,word ptr ds:0x108a9120
  call hexw
  mov ebx,[esp+0x4c]
  mov eax,[ebx+4]
  call hexw
  mov eax,[ebx+0x28]
  test eax,eax
  je 7f
  movzx eax,byte ptr [eax+8]
7:
  call hexw
  push offset sNL
  call wstr
  pop eax
9:
  popfd
  popad
  mov dword ptr [esi*4+0x108a74f0],edx
  jmp 0x10775bda
caveR:
  pushad
  pushfd
  cmp dword ptr ds:CUR,0
  je 9f
  push offset strR
  call wstr
  pop eax
  mov eax,esi
  call hexw
  mov eax,[esi*4+0x108a74f0]
  test eax,eax
  je 7f
  mov eax,[eax+0x1c]
7:
  call hexw
  mov eax,ebx
  call hexw
  push offset sNL
  call wstr
  pop eax
9:
  popfd
  popad
  cmp eax,edi
  jne 0x10775b45
  jmp 0x10776b13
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
strF: .ascii "OWF \0"
strK: .ascii "OWK\0"
strB: .ascii "OWB\0"
strA: .ascii "OWA\0"
strR: .ascii "OWR\0"
sNL: .ascii "\n\0"
hexd: .ascii "0123456789abcdef"
name: .ascii "$1\0"
EOF
as --32 build/cave_pr.s -o build/cave_pr.o && ld -m elf_i386 -Ttext=0x10865d50 build/cave_pr.o -o build/cave_pr.elf || exit 1
python3 - <<'PY' || exit 1
import struct, subprocess
b = bytearray(open('../build/ra/c2.dll', 'rb').read())
sym = {l.split()[2]: int(l.split()[0], 16) for l in subprocess.check_output(['nm', 'build/cave_pr.elf'], text=True).splitlines()}
cave = subprocess.run(['objcopy', '-O', 'binary', '-j', '.text', 'build/cave_pr.elf', '/dev/stdout'], capture_output=True).stdout
assert len(cave) < 688, len(cave)
b[0x165d50:0x165d50 + len(cave)] = cave
for va, k, n, orig in [(0x107724f6, 'caveF', 6, '8b130fb7426d'), (0x1077687e, 'caveK', 6, '0fb7c9c1e90c'), (0x107756e6, 'caveB', 6, '66a320918a10'), (0x10775bd3, 'caveA', 7, '8914b5f0748a10'), (0x10776b0b, 'caveR', 8, '3bc70f8532f0ffff')]:
    o = va - 0x10700000
    assert b[o:o + n].hex() == orig, (hex(va), b[o:o + n].hex())
    b[o] = 0xe9; struct.pack_into('<i', b, o + 1, sym[k] - (va + 5)); b[o + 5:o + n] = b'\x90' * (n - 5)
open('build/c2pr.dll', 'wb').write(b)
PY
