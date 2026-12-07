import pefile,capstone,sys
p=pefile.PE('/home/nawaf/cod2/test/dev/cod2_wip/binaries/windows/1.0/gfx_d3d_mp_x86_s.dll')
lo,hi=int(sys.argv[1],16),int(sys.argv[2],16)
d=p.get_memory_mapped_image()[lo-p.OPTIONAL_HEADER.ImageBase:hi-p.OPTIONAL_HEADER.ImageBase]
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
for i in md.disasm(d,lo):print(f'{i.address:08x} {i.bytes.hex():20s} {i.mnemonic} {i.op_str}')
