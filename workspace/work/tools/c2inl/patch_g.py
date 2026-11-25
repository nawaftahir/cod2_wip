# patch_g.py: c2.dll + cave_g.elf -> c2w.dll (F, I/V per site, W = scaled cost esi-u at the final inline test)
import struct, subprocess
b = bytearray(open('c2.dll','rb').read())
sym = {l.split()[2]: int(l.split()[0], 16) for l in subprocess.check_output(['nm','cave_g.elf'], text=True).splitlines()}
cave = subprocess.run(['objcopy','-O','binary','-j','.text','cave_g.elf','/dev/stdout'], capture_output=True).stdout
assert len(cave) < 688; b[0x165d50:0x165d50+len(cave)] = cave
def jmp(off, dst, n):
    b[off] = 0xe9; struct.pack_into('<i', b, off+1, dst-(0x10700000+off+5)); b[off+5:off+n] = b'\x90'*(n-5)
jmp(0x724f6, sym['cave1'], 6); jmp(0x8d026, sym['cave6'], 7); jmp(0x8d354, sym['cave7'], 6)
open('c2w.dll','wb').write(b)
