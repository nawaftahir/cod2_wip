cp /c2/c2w.dll /opt/msvc710/Vc7/bin/c2.dll
wine /opt/msvc710/Vc7/bin/link.exe @build/tuprobe/link.rsp > build/tuprobe/hl.log 2> build/tuprobe/hl_raw.txt
grep -a '^[FIVW]' build/tuprobe/hl_raw.txt > build/tuprobe/hl.txt
chown -R $(stat -c %u:%g /w/work) build/tuprobe
