# entry register params per fn: regs read on some path before any write; pushes of a reg = save, not use
import capstone,sys,re,collections
from capstone import x86
P=sys.argv[1]; D=open(P,'rb').read(); B=0x10000000
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32); md.detail=True
F={'eax':'eax','ax':'eax','al':'eax','ah':'eax','ecx':'ecx','cx':'ecx','cl':'ecx','ch':'ecx','edx':'edx','dx':'edx','dl':'edx','dh':'edx','ebx':'ebx','bx':'ebx','bl':'ebx','bh':'ebx','esi':'esi','si':'esi','edi':'edi','di':'edi','ebp':'ebp','bp':'ebp'}
cache={}
def ins(a):
  if a not in cache:
    x=next(md.disasm(D[a-B:a-B+16],a),None); cache[a]=x
  return cache[a]
def entry(a0):
  rd=set(); pushed=set(); seen=set(); st=[(a0,frozenset(),0)]
  while st and len(seen)<3000:
    a,wr,depth=st.pop()
    if (a,wr) in seen: continue
    seen.add((a,wr)); wr=set(wr)
    for _ in range(400):
      x=ins(a)
      if x is None: break
      m=x.mnemonic; ops=x.op_str
      if m=='push' and ops in F and depth<8 and a-a0<0x30:
        pushed.add(F[ops]); a+=x.size; continue
      r,w=x.regs_access()
      self_zero = m in('xor','sub') and ops.count(',')==1 and ops.split(',')[0].strip()==ops.split(',')[1].strip()
      if not self_zero:
        for i in r:
          n=F.get(x.reg_name(i))
          if n and n not in wr: rd.add(n)
      for i in w:
        n=F.get(x.reg_name(i))
        if n: wr.add(n)
      if m=='call': wr|={'eax','ecx','edx'}
      if m in('ret','int3'): break
      if m=='jmp':
        if x.operands[0].type==x86.X86_OP_IMM: a=x.operands[0].imm; continue
        break
      if m.startswith('j') or m.startswith('loop'):
        st.append((x.operands[0].imm,frozenset(wr),depth+1))
      a+=x.size
  return rd,pushed
if __name__=='__main__':
  for a in sys.argv[2:]:
    r,p=entry(int(a,16)); print(a,sorted(r),'pushed',sorted(p))
