
The Mac CoD2 SP demo (`dev/refrences/Call of Duty 2 Mac Demo/.../MacOS/Call of Duty 2`) carries full STABS: params, locals and register locals in declaration order with source lines, block scopes, and locals of inlined helpers (shows which helpers the original source called). Steam MP Mac binary: names/TU only. Tool `~/cod2/lab/tn/macshape.py <macho> <names.txt> <out>`; gfx sheet `~/gfx_tools/measure/macshape.txt` (179/376 unmatched fns covered, 2026-11-23).

**Block order (PINNED 12-02):** gcc dbx order, a block's vars come BEFORE its `{` in macshape.txt (2001/2001 checked); the first `{` is the fn body. Scope scan: `gfx/tools/scopescan.py RANK.txt work/src 13`.

**How to apply:** for any recon target, read the Mac shape before probing a function; the helper-call structure is the lever that paid (R_Init inlined RB_RegisterBackendAssets / R_InitLightDefs fixed string placement + sizes). Local order alone did not move an LTCG register tie (R_DrawConsoleText). Related [[reference-mac-symbol-sources]].
