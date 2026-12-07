# Compiler lab scripts
Copies of the working scripts from `~/gfx_tools` (paths inside still point there). Scripts only: they patch your own c2.dll at run time.
- `cb13.sh TREE`: clean build of both DLLs, same-offset result.
- `c2/gfxow.sh`, `c2/gfxsch*.sh`: register allocation and scheduler logs, `CODEGEN=1` = compile order.
- `c2/const/gfxrc.sh`: creation log of float constants; `probes/emit.py` checks their layout against the map.
- `c2/const/gfxpx.sh`, `gfxpy.sh`, `gfxpz.sh`: split-pass pick log and forced variants.
