# Ties (owner-approved)

A listed function may stay unmatched without rejecting a build. It is still unmatched bytes, never progress.

| Address | Function | Approved | Evidence |
|---|---|---|---|
| 0x100191a0 | Material_LoadPassVertexDecl | owner, 2026-11-23 | Matches only while Com_Parse/Com_UngetToken exist as private force-inlined copies, which cost +0x160 .text elsewhere. With retail's single Com_Parse (bound at 1005fa50), LTCG inlines the third Com_Parse call here and calls Com_UngetToken, where retail does the opposite. Six source shapes tried (TRIED.md 2026-11-22/23); the choice is LTCG-side. |
| 0x100399d0 | RB_GetObjectiveColorDx7 | owner, 2026-11-24 | Matches only while rb_shade uses the floor(float) overload, which puts the inline floor copy in rb_shade (or rb_backend). Retail's copy is in com_math at 100581e0 (first link-order user = Q_round), so retail rb_shade does not use it. Spellings without it ((float)floor((double)t), time - floor((double)t), fraction after the min/max block) all schedule the fsubr before the dvar loads (TRIED.md 2026-11-24). Gain: same-offset 1,365,247 -> 1,427,698. |
