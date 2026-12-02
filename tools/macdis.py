# macdis.py FN [lo-hi]: Mac disassembly of FN grouped by STABS line (address order), optional own-line filter
import sys,os
fn=sys.argv[1]; rng=sys.argv[2] if len(sys.argv)>2 else None
sys.argv=['x','']; fns=[fn]
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'linecmp.py')).read().split('def ourfn')[0]
exec(src.replace("sys.argv,fns=[sys.argv[0],''],sys.argv[1:]",""))
for path in BINS:
  segs,names,F=load(path)
  if fn in F: break
line,f,ls=F[fn]
lo,hi=map(int,rng.split('-')) if rng else (0,99999)
for i,(a,l,s) in enumerate(ls):
  e=ls[i+1][0] if i+1<len(ls) else a+64
  if not (lo<=l<=hi): continue
  print('-- L%d%s (+%d)'%(l,'' if s==f else ' '+s.split('/')[-1],l-line))
  for ins in cs.disasm(code(segs,a,max(0,e-a)),a):
    nm=''
    if ins.mnemonic=='call':
      try: nm=' ; '+names.get(int(ins.op_str,16),'')
      except ValueError: pass
    print('   %x  %s %s%s'%(ins.address,ins.mnemonic,ins.op_str,nm))
