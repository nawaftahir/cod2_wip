# maclines.py <macho> [fn ...]: per fn, STABS source lines (N_SLINE, Apple order: lines precede N_FUN)
# prints address-order lines and the sorted distinct own-file lines; '*' marks lines from another file (inlined)
import struct,sys,re
d=open(sys.argv[1],'rb').read() if len(sys.argv)>1 and sys.argv[1] else b''; want=set(sys.argv[2:])
def slices():
  if struct.unpack_from('>I',d,0)[0]==0xcafebabe:
    for i in range(struct.unpack_from('>I',d,4)[0]):
      ct,cs,o,sz,al=struct.unpack_from('>IIIII',d,8+20*i)
      yield ct,o
  else: yield struct.unpack_from('<I',d,4)[0],0
def entries(off):
  n=struct.unpack_from('<I',d,off+16)[0]; p=off+28
  for _ in range(n):
    c,s=struct.unpack_from('<II',d,p)
    if c==2:
      so,ns,st,ss=struct.unpack_from('<IIII',d,p+8)
      for i in range(ns):
        sx,ty,sec,desc,val=struct.unpack_from('<IBBhI',d,off+so+12*i)
        yield ty,desc&0xffff,val,d[off+st+sx:d.index(b'\0',off+st+sx)].decode('latin1')
    p+=s
def base(nm):
  b=nm.split(':')[0]
  if b.startswith('_Z'):
    k=re.match(r'_Z(?:L)?(\d+)',b); b=b[k.end():k.end()+int(k.group(1))] if k else b
  return b
def funcs(path=None):
  """yield (name, startline, file, [(addr, line, file)])"""
  off=[o for ct,o in slices() if ct==7] or [0]
  so=''; sol=''; buf=[]
  for ty,desc,val,nm in entries(off[0]):
    if ty==0x64 and nm: so=nm if nm.endswith(('.c','.cpp','.h')) else so; sol=so
    elif ty==0x84: sol=nm
    elif ty==0x2e: buf=[]; sol=so
    elif ty==0x44: buf.append((val,desc,sol))
    elif ty==0x24 and nm:
      yield base(nm),desc,so,buf; buf=[]
if __name__=='__main__':
  for b,line,f,ls in funcs():
    if want and b not in want: continue
    a0=ls[0][0] if ls else 0
    print('## %s L%d %s'%(b,line,f.split('/')[-1]))
    print('  addr order:',' '.join(('%d'%l if s==f else '*%d'%l) for a,l,s in ls))
    own=sorted(set(l for a,l,s in ls if s==f))
    print('  own lines (%d):'%len(own),' '.join('%d'%(l-line) for l in own))
