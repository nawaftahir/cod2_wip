# Radiant: start here (2026-12-09)

Goal: `CoD2Radiant.exe` SHA-256 identical.

| Branch | Worktree | State |
|---|---|---|
| `radiant/m52` | `.worktrees/l34f` | clean gate green, 98.27% of game code, pushed |
| `radiant/mine` | `.worktrees/mine` | ahead of m52: precompiled header + 5 more functions; 2 ties lost, so not gated yet |

## Order of work
1. Win back 0x44ae60 and 0x4520d0 on `radiant/mine` (XYWnd.cpp, 99%, right size). Then clean gate, move m52, push.
2. Offsets, front to back: `workspace/OFFSET_PLAN.md`. Fix the first drift `tools/drift.py` reports, file by file.
3. Define the ~390 missing globals (`build/unresolved.txt`) in the file that owns them, in retail address order
   with retail initial values. This also renumbers symbols, so settle leftover ties after it.
4. Leftover functions (tries in `ledger/defer.tsv`): 42bf50, 46ff10, 462760, 4623e0, 4a8b80, 434360, 46d3d0,
   45ca10, 456ff0, 47d270, 45d7f0, 438ff0, 4120e0, 479a10, 448100, 456f30, 456ed0 and small ones; ties 47d510, 48afb0.
5. Library order, .rdata, .data, then SHA-256, then start it and load a map.

## Tools (run in the worktree)
- `~/radtools/l/sc 0xADDR=SYMBOL` build + score, `~/radtools/l/lost` lost rows, `~/radtools/l/fn ADDR` retail listing.
- `J=4 bash ~/radtools/bg.sh gen.py ADDR a b c` variants side by side; `~/radtools/add.sh '0xADDR=SYM'` add a row.
- `~/radtools/gate.sh` clean gate (run in l34f). Levers: `workspace/LEVERS.md`. Keep D: above 15 GB free.

## Owner approvals so far
Proven-wrong inventory entries, shared headers, Microsoft header code out of the game count, precompiled header in
tools/link.py + data/flags.tsv, 0x41e850 exception, eight compiler destructors (354 B) out of the game count.
Still ask: link/order.txt, data/ties.tsv, other flags and tools.
