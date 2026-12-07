# relocpages.py <dll> [<dll2>]: .reloc size and per-page entry counts; with two dlls, pages whose counts differ
import pefile,sys
R='/home/nawaf/cod2/test/dev/cod2_wip/binaries/windows/1.0/gfx_d3d_mp_x86_s.dll'
def pages(p):
    pe=pefile.PE(p,fast_load=True);pe.parse_data_directories(directories=[5])
    d={b.struct.VirtualAddress:len(b.entries) for b in pe.DIRECTORY_ENTRY_BASERELOC}
    return pe.OPTIONAL_HEADER.DATA_DIRECTORY[5].Size,d
a=sys.argv[1];b=sys.argv[2] if len(sys.argv)>2 else R
sa,pa=pages(a);sb,pb=pages(b)
print('reloc',hex(sa),'vs',hex(sb))
for k in sorted(set(pa)|set(pb)):
    if pa.get(k)!=pb.get(k):print(hex(k),pa.get(k),pb.get(k))
