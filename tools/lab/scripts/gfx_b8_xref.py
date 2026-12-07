import pefile,sys,struct
pe=pefile.PE(sys.argv[1]); base=pe.OPTIONAL_HEADER.ImageBase
s=pe.sections[0]; d=s.get_data(); va=base+s.VirtualAddress
for t in sys.argv[2:]:
    t=int(t,16); hits=[]
    for i in range(len(d)-5):
        if d[i]==0xe8 and va+i+5+struct.unpack('<i',d[i+1:i+5])[0]==t: hits.append(hex(va+i))
    print(hex(t),hits[:10])
