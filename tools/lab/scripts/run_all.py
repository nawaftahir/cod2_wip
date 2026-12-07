import re,sys,collections
P,asm=sys.argv[1],sys.argv[2]
sys.argv=['x',P]; exec(open('/tmp/c2conv/ent.py').read().split("if __name__")[0])
tg=collections.Counter()
for l in open(asm):
  m=re.search(r'call   0x([0-9a-f]{8})$',l.rstrip())
  if m: tg[int(m.group(1),16)]+=1
c=collections.Counter(); ex=collections.defaultdict(list)
for t,n in tg.items():
  if not (0x10001000<=t<0x1010c000): continue
  r,p=entry(t)
  for g in r:
    if g in('ebx','esi','edi','ebp'): k=g+('-pushed' if g in p else '-nopush')
    else: k=g
    c[k]+=1; ex[k].append(hex(t))
print(len(tg)); print(c)
for k in ('ebx-nopush','ebp-nopush'): print(k,ex[k][:20])
