# sw.sh TREE LIST OUTDIR: param sweep every fn in LIST inside TREE/workspace
cd $1/workspace; mkdir -p $3
for fn in $(cat $2); do GFXW=$PWD python3 ~/gfx_tools/scripts/psweep.py $fn work/src/gfx_d3d/*.cpp > $3/$fn.out 2>&1; done
