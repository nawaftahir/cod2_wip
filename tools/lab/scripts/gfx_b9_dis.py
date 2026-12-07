import pefile,sys
from capstone import *
pe=pefile.PE(sys.argv[1]);img=pe.get_memory_mapped_image();base=pe.OPTIONAL_HEADER.ImageBase
a0=int(sys.argv[2],16);a1=int(sys.argv[3],16)
md=Cs(CS_ARCH_X86,CS_MODE_32)
for i in md.disasm(bytes(img[a0-base:a1-base]),a0):
    if i.mnemonic=='int3': continue
    print(hex(i.address),i.mnemonic,i.op_str)
