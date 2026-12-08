# Scratch — open reconstruction problems (pass 2)

## FilterSplit 0x41d860 (442 B) — semantics DONE, layout mismatch (150/442)
Fully decoded semantics (verified against disasm):
```c
int *FilterSplit(char *filter, int *outCount);   // TWO params (confirmed via stack map)
{
    // asserts: "filter" @647 (filter==NULL), "strlen(filter) < MAX_FILTER_LEN" @649
    char buffer[MAX_FILTER_LEN];   // 1024
    int results[4096];
    int count = 0;
    strcpy(buffer, filter);
    pos = buffer;
    found = strstr(pos, ";");
    while (found) { *found=0; AddFilter(filter,"",pos,results,&count,0x1000);
                     pos += strlen(pos)+1; found=strstr(pos,";"); }
    AddFilter(filter,"",pos,results,&count,0x1000);   // final token
    results[count]=0; *outCount=count;
    if (!count) return NULL;
    copy = malloc(count*4+4); memcpy(copy,results,count*4); copy[count]=0;
    return copy;
}
```
- AddFilter = 0x41d6a0, first arg is the FILTER EXPRESSION pointer itself.
- Target frame 0x4408 = cookie(4) + buffer[1024]@E-0x404 + results[16384B] below + scalars at bottom.
- MYSTERY: our cl13.1 puts results(16KB) HIGH adjacent to cookie regardless of
  declaration order (tested 5 permutations — all identical code shape), while
  target has buffer(1KB) high. Yet _Assert (32768+260+256 arrays) matched 100%
  with ours. Next step: build a proper ESP-tracking annotator (model chkstk,
  arg-cleanup adds vs epilogue release separately) and dump BOTH layouts;
  then try `#pragma pack`/alignment nudges or nested-scope tricks.
- Tooling note: tools/match_am.py diff runs are the oracle; variants compile in
  seconds via docker cod2-msvc71.

## Prof_Push 0x41d3a0 (146 B) — scheduling mismatch (23/146)
Semantics done (see profiler_cluster.md): static ReadTSC() inlined (spill-dance
proof), value = (id<<32) + full-TSC via _allmul(id, 0x100000000).
Diverges at +0: target opens `push ecx` then hoists push esi/edi ABOVE the
latch-test branches; our compiles defer reg-spills past the assert block.
Try whole-cluster TU reconstruction (ReadTSC + Push + Pop + Assert caller in
one file, matching original q_import.c order) — inliner heuristics depend on
TU context.

## Prof_Pop 0x41d440 (226 B) — not attempted (depends on Push shape)
Accumulates rdtsc delta into per-id 64-bit accumulators at 0x4574a8/0x4574b0
and subtracts from parent id slot; same ReadTSC dance.

## Codegen law candidates (verify before promoting to WORKFLOW.md)
- Ternary caption/string select => test-eax-early scheduling (matched _Assert);
  if/else => late ecx load (mismatched).
- switch on MessageBox result reproduces sub/je chain; separate ifs give cmp/jne.
