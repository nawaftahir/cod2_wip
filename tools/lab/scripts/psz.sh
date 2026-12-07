#!/bin/sh
# psz.sh <sym-substring>: size of a function in the last tuprobe map of gfx-sz (gap to next symbol)
M=~/cod2/test/dev/cod2_wip/.worktrees/gfx-sz/workspace/build/tuprobe/r_*.map
M=$(ls -t ~/cod2/test/dev/cod2_wip/.worktrees/gfx-sz/workspace/build/tuprobe/*.map | head -1)
awk '/0001:/{print $3, $2}' $M | sort | awk -v s="$1" '{a[NR]=$1;n[NR]=$2} END{for(i=1;i<NR;i++) if(index(n[i],s)) printf "%s %s size 0x%x\n", a[i], n[i], strtonum("0x"a[i+1])-strtonum("0x"a[i])}'
