# papply.py FUNC ORDER(e.g. 1203) FILE...: apply one param order
import sys,os
sys.path.insert(0,os.path.dirname(__file__))
fn,order,files=sys.argv[1],[int(c) for c in sys.argv[2]],sys.argv[3:]
sys.argv=[sys.argv[0],fn]+files
import psweep
for f in files: open(f,'w').write(psweep.rewrite(psweep.bak[f],order))
