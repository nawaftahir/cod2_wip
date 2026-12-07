#!/bin/sh
# chain.sh <map> <fn>: follow binding blockers from fn, fdiff the first one whose bytes differ
cd ~/cod2/test/dev/cod2_wip/.worktrees/gfx-one
python3 - "$1" "$2" <<'P'
import json,re,sys,subprocess
b=json.load(open('workspace/build/codex_boundsoutside_1016_02/bind.json'))
ret={f['name']:f['addr'] for f in json.load(open('workspace/work/proof/retail/functions_gfx10.json'))['functions']}
mp={}
for l in open(sys.argv[1]):
  p=l.split()
  if len(p)>3 and p[1].startswith('?'): mp[p[1]]=p[2]
k=[x for x in b if x.startswith('?'+sys.argv[2]+'@')][0]; seen=set()
while k not in seen:
  seen.add(k); r=b.get(k)
  nm=re.match(r'\?([^@]+)',k).group(1)
  if r is None or not r.get('why'):
    print('ROOT',nm,ret.get(nm),'ours',mp.get(k)); 
    if nm in ret and k in mp: subprocess.run(['python3','/home/nawaf/gfx_tools/scripts/gfx_fdiff.py','workspace/build/codex_boundsoutside_1016_02/gfx.dll',ret[nm],'0x'+mp[k]])
    break
  print(nm,r['n'],r['why'][0][:80]); k=re.search(r'(\?\S+)',r['why'][0]).group(1)
P
