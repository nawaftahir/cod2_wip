# Ties (owner-approved)

A listed function may stay unmatched without rejecting a build. It is still unmatched bytes, never progress.

| Address | Function | Approved | Evidence |
|---|---|---|---|
| 0x100191a0 | Material_LoadPassVertexDecl | owner, 2026-11-23 | Matches only while Com_Parse/Com_UngetToken exist as private force-inlined copies, which cost +0x160 .text elsewhere. With retail's single Com_Parse (bound at 1005fa50), LTCG inlines the third Com_Parse call here and calls Com_UngetToken, where retail does the opposite. Six source shapes tried (TRIED.md 2026-11-22/23); the choice is LTCG-side. |
