import pefile,capstone,sys
pe=pefile.PE(sys.argv[1]); a=int(sys.argv[2],16); n=int(sys.argv[3],16)
d=pe.get_memory_mapped_image()[a-pe.OPTIONAL_HEADER.ImageBase:][:n]
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
for i in md.disasm(d,a): print(hex(i.address),i.mnemonic,i.op_str)
