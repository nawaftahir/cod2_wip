# ownames.py OW.TXT: print the I/P/G/X lines of a NAMES=1 gfxow walk with the source name of each node (from its K/E lines).
import re,sys
L=open(sys.argv[1]).read().split('\n')
nm={}
for l in L:
    m=re.match(r'[KE] \S+ (\S+)(?: \S+){4} [0-9a-f]{8}(\S+)$',l)
    if m: nm.setdefault(m.group(1),set()).add(m.group(2))
for l in L:
    f=l.split()
    if f and f[0] in 'IPGX' and len(f)>2: print(l,'/'.join(sorted(nm.get(f[2],{'?'}))))
