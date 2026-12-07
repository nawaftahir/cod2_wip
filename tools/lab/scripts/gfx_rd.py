#!/usr/bin/env python3
"""gfx_rd.py <dll> <map>: .rdata mismatch spans (by RVA), local shift, owning obj."""
import sys, re, bisect, pefile
A=open(sys.argv[1],'rb').read(); B=open('/home/nawaf/cod2/test/dev/cod2_wip/binaries/windows/1.0/gfx_d3d_mp_x86_s.dll','rb').read()
pa,pb=pefile.PE(data=A),pefile.PE(data=B)
def sec(p,d):
    s=[s for s in p.sections if s.Name.startswith(b'.rdata')][0]
    return s.VirtualAddress,d[s.PointerToRawData:s.PointerToRawData+s.Misc_VirtualSize]
va,a=sec(pa,A); vb,b=sec(pb,B)
syms=[]
for l in open(sys.argv[2],errors='ignore'):
    m=re.match(r'\s*0002:([0-9a-f]{8})\s+(\S+)\s+([0-9a-f]{8})\s.*?(\S+)$',l)
    if m: syms.append((int(m.group(3),16)-0x10000000-va,m.group(2),m.group(4)))
syms.sort(); keys=[s[0] for s in syms]
def own(o):
    i=bisect.bisect_right(keys,o)-1; return syms[i][1:] if i>=0 else ('?','?')
idx={}
for i in range(0,len(b)-16,4): idx.setdefault(b[i:i+16],i)
n=min(len(a),len(b)); i=0; spans=[]
while i<n:
    if a[i]==b[i]: i+=1; continue
    j=i
    while j<n and (a[j]!=b[j] or a[j:j+8]!=b[j:j+8]): j+=1
    spans.append((i,j)); i=j
for s,e in spans:
    if e-s<16: continue
    sh=None
    for k in range(s,min(e,s+64),4):
        if a[k:k+16] in idx and len(set(a[k:k+16]))>2: sh=idx[a[k:k+16]]-k; break
    print(f'{va+s:#08x} len {e-s:6} shift {sh}  {own(s)[0]} {own(s)[1]}')
