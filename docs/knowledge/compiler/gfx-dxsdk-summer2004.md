
2026-09-27, byte-matched SDK libs vs the DLL .text (relocs masked, scratch libmatch.py):
- DxErr9.lib: Summer/Oct 2004 18/18 sections (169,373 B); Dec 2004 only 14/18 → Dec out.
- d3dx9.lib: Summer 2004 covers 431 KB of DLL, Oct 2004 388 KB, Oct-only 0 → **Summer 2004** (strict superset).
- Summer d3dx9 objs built 96/4035 + 95/4035 = same as the DLL Rich header's 4035 objects.
- Feb 2005+ moved D3DX to d3dx9_24.dll; the DLL imports no d3dx dll → static era.
- Installers: archive.org `dxsdk_<rel>` (IExpress cab → WinZip SFX; `cabextract` in alpine, then python zipfile). Extracted to `dev/sdk/<rel>/{Include,Lib}` (never commit).
- Summer 2003 (dx90updatesdk, 9.0b) ruled out: DxErr9 3/14, d3dx9 33 KB.

**How to apply:** mount `dev/sdk/sum2004` as the DXSDK for the gfx build ([[project-engine-reconstruction]]).
