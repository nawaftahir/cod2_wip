Continue gfx 1.0 (gfx_d3d_mp_x86_s.dll) to whole-file SHA 4553b22d...f634f6 in cod2_wip/.worktrees/gfx-one on gfx/one.
Read docs/NEXT_SESSION.md (11-25 late checkpoint), docs/KNOWLEDGE.md, docs/TRIED.md first.

State (s21, merge on gfx/one):
- Release same-offset 1,772,598 / 1,851,392 (95.74%). .text 0x10a090 exact. Relocs 38357 vs 38356.
- Function match (cmp.json, game objs): 2231/2674 fns, 565,051/636,623 B = 88.76%; 71,572 B left in 443 fns.
  Biggest: r_dpvs 8.2K, r_bsp_load_obj 7.2K, rb_backend 7.1K, r_model 7.1K, r_material_load_obj 6.9K, rb_tess 3.6K, r_shadowcookie 3.1K.
- Stable probe base: ~/gfx_tools/base/s21. Brief: ~/gfx_tools/measure/sz/BRIEF.md. Pool: POOL.txt.

Order of attack:
1. Last reloc: Material_ParseCodeConstantSource_r 8 vs 7 (lead_10019a80_pccs_voldot_7reloc = 7 relocs, slot 0x240 vs 0x220; win back 0x20).
2. .rdata ~23 KB: wip_mtok_Com_MatchToken_inline (proven) blocked only by LoadPassVertexDecl 576 vs 592; first "." Com_MatchToken must stay a call in the bottom-check shape.
3. .data/.bss: walk pre-r_init bss drift front to back (/tmp/dl_deltas.txt if still there), then lead_bss_101d1af0_GetRefAPI_re_local.
4. Function bodies, per obj above, largest first. Every source lever allowed (if(0) stand-ins, volatile, pragmas, inline/noinline, placeholder names, stubs); no byte arrays, _emit or post-link patching.

Method: agents in own worktrees (tuprobe only, BASE=~/gfx_tools/base/<latest>), patches parked in ~/gfx_tools/measure/sz;
I build sets with `BR=gfx/sNN-keep W=<gfx-sz> sh ~/gfx_tools/scripts/szset.sh sNN <patches>`, land when release so rises
(tie re-rolls allowed), commit gfx/sNN-keep, merge to gfx/one, refresh the base snapshot.
Commit as Nawaf, no Co-Authored-By, never push without "push it".
