import pefile,sys,json
pe=pefile.PE(sys.argv[1]); a0=int(sys.argv[2],16); a1=int(sys.argv[3],16)
img=pe.get_memory_mapped_image(); base=pe.OPTIONAL_HEADER.ImageBase
d=img[a0-base:a1-base]
bind=json.load(open(sys.argv[4])); rev={int(v['t'],16):n for n,v in bind.items() if v.get('t') and not v['why']}
starts=[0]
for o in range(16,len(d),16):
    if d[o-1]==0xcc and d[o]!=0xcc: starts.append(o)
starts.append(len(d))
for i in range(len(starts)-1):
    a=a0+starts[i]; print(hex(a),starts[i+1]-starts[i],rev.get(a,'')[:60])
