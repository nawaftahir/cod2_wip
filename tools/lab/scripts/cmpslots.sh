# usage: cmpslots.sh retail_lo retail_hi ours_lo ours_hi
python3 /home/nawaf/gfx_tools/scripts/rstarts.py $1 $2 > /home/nawaf/gfx_tools/scripts/../r.txt
awk -v lo=$3 -v hi=$4 '$3>=lo && $3<hi{print $3,$2}' /home/nawaf/cod2/test/dev/cod2_wip/.worktrees/gfx-one/workspace/build/codex_boundsoutside_1016_02/gfx.map | sort | awk 'NR>1{printf "%x %s\n", strtonum("0x"$1)-strtonum("0x"p), n} {p=$1;n=$2}' | sed 's/@@.*//' > /home/nawaf/gfx_tools/scripts/../o.txt
paste /home/nawaf/gfx_tools/scripts/../r.txt /home/nawaf/gfx_tools/scripts/../o.txt | column -t
