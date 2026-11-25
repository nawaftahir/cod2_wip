# mtprofile.py PROBE_DLL PROBE_MAP: Com_MatchToken calls per run of unmatched r_material_load_obj fns, retail (R) vs a noinline base build in /home/nawaf/gfx_tools/measure/gld_base (B) vs a tuprobe build (P)
import json,subprocess,re,sys
R='/home/nawaf/cod2/test/dev/cod2_wip/binaries/windows/1.0/gfx_d3d_mp_x86_s.dll'
cmp={x['name']:x for x in json.load(open('/home/nawaf/gfx_tools/measure/gld_base/cmp.json'))}
def fl(mp):
  f=[]
  for l in open(mp,errors='ignore'):
    p=l.split()
    if len(p)>=4 and p[0].startswith('0001:') and p[3]=='f': f.append((int(p[2],16),p[1],p[-1]))
  return sorted(f)
def calls(dll,mt,a,e):
  d=subprocess.run(['objdump','-d','--start-address=%#x'%a,'--stop-address=%#x'%e,dll],capture_output=True,text=True).stdout
  return len(re.findall(r'call\s+0x%x\b'%mt,d))
def mtaddr(f): return [a for a,n,o in f if 'Com_MatchToken@' in n][0]
B=fl('/home/nawaf/gfx_tools/measure/gld_base/gfx.map'); P=fl(sys.argv[2])
def ends(f):
  return {n:(a,f[i+1][0]) for i,(a,n,o) in enumerate(f[:-1]) if o=='r_material_load_obj.obj'}
EB=ends(B); EP=ends(P); mb=mtaddr(B); mp=mtaddr(P)
names=[n for a,n,o in B if o=='r_material_load_obj.obj']
grp=[];prev_end=None
for n in names:
  x=cmp.get(n,{})
  if x.get('hits'):
    h=int(x['hits'][0],16)
    if grp: 
      rc=calls(R,0x1005faf0,prev_end,h)
      bc=sum(calls('/home/nawaf/gfx_tools/measure/gld_base/gfx.dll',mb,*EB[g]) for g in grp)
      pc=sum(calls(sys.argv[1],mp,*EP[g]) for g in grp if g in EP)
      if rc or bc or pc: print('R%2d B%2d P%2d'%(rc,bc,pc),' '.join(g.split('@@')[0].lstrip('?') for g in grp))
      grp=[]
    prev_end=h+EB[n][1]-EB[n][0]
  else: grp.append(n)
