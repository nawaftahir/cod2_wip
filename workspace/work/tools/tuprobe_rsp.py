"""tuprobe_rsp.py BUILD_LOG OUTNAME TU...: link response file for tuprobe.sh BASE mode."""
import re
import sys

line = open(sys.argv[1]).readline().split(' ', 1)[1].replace('\\\\', '\\')
line = re.sub(r'/DEBUG |/PDB:\S+ ', '', line)
line = line.replace('build\\codex_boundsoutside_1016_02\\', 'Z:\\base\\')
t = 'Z:\\w\\build\\tuprobe\\'
line = re.sub(r'/MAP:\S+', lambda m: '/MAP:' + t + sys.argv[2] + '.map', line)
line = re.sub(r'/OUT:\S+', lambda m: '/OUT:' + t + sys.argv[2] + '.dll', line)
for u in sys.argv[3:]:
    old = 'Z:\\base\\obj\\gfx_d3d\\' + u + '.obj'
    assert old in line, u
    line = line.replace(old, t + u + '.obj')
print(line.strip())
