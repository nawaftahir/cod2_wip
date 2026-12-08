
Retail emits out-of-line copies of inline vector helpers (VectorCopy, DotProduct, VectorMA...) at the END of some TUs; ours land at the start, so intra-TU call offsets differ.
Fix: in the caller, declare `float sub_80DEB1C(const vec3_t);` etc. (one extern per retail call target) and call those; pin `_Z11sub_80DEB1CPKf=0x80deb1c` via integrate_at. Valid evidence because each helper body is independently placed (e.g. sa_bg_allsolid.o), not self-evidence.
Worked: BG_GetMarkDir 0x80dd452 (commit df134bf). Same class: com_math 0x80a1cfa/0x80a1dea/0x80a1f4c, RotatePoint.
Also: standalone TUs are NOT rebuilt by fastbuild — run tools/sa_one.sh first or the .o is stale.

Related: [[reference-recon-absolute-alias-unblock]]
