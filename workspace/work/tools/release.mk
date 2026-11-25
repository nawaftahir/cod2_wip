# Release link: same objects, retail PDB path and DLL name, pinned timestamp and PDB GUID.
# Run in the build image after a normal build; needs /rel/timepin.so and /rel/guidpin.so mounted.
include $(SRCDIR)/profile.mk
REL := $(B)/release/gfx_d3d_mp_x86_s.dll
PSDK := $(if $(wildcard /psdk),/LIBPATH:Z:\\psdk)
PDB_GUID := c27429146c5af548b39a25c1649e5e89
release: $(REL)
$(REL): $(OBJS)
	@mkdir -p $(B)/release "$$(winepath -u 'c:\builds\crc6_v1\pc\cod2\pc')"
	wineserver -k 2>/dev/null; export WINESERVER=/usr/lib/wine/wineserver32 TIMEPIN=1128651481 TZ=UTC GUIDPIN=$(PDB_GUID) LD_PRELOAD="/rel/timepin.so /rel/guidpin.so"; \
	printf 'LIBRARY gfx_d3d_mp_x86_s.dll\nEXPORTS\n%s\n' $(subst /EXPORT:,,$(ROOTS)) > $(B)/release/gfx.def; \
	TIMEPIN=1128651473 $(LINK) /lib /nologo /DEF:$(subst /,\\,$(B))\\release\\gfx.def /MACHINE:X86 /OUT:$(subst /,\\,$(B))\\release\\gfx_d3d_mp_x86_s.lib > $(B)/release/lib.log 2>&1 || { cat $(B)/release/lib.log; exit 1; }; \
	$(LINK) /nologo /DLL /LTCG /DEBUG '/PDB:c:\builds\crc6_v1\pc\cod2\pc\gfx_d3d_mp_x86_s.pdb' /OPT:NOREF /OPT:NOICF /BASE:0x10000000 \
	/MAP:$(subst /,\\,$(B))\\release\\gfx_d3d_mp_x86_s.map $(XL) $(PSDK) /LIBPATH:Z:\\dxsdk\\Lib /LIBPATH:Z:\\dxsdk\\Lib\\x86 \
	/OUT:$(subst /,\\,$(REL)) $(subst /,\\,$(OBJS)) $(subst /,\\,$(B))\\release\\gfx_d3d_mp_x86_s.exp d3d9.lib d3dx9.lib DxErr9.lib ddraw.lib kernel32.lib user32.lib gdi32.lib advapi32.lib uuid.lib > $(B)/release/link.log 2>&1 || { tail -10 $(B)/release/link.log; exit 1; }
