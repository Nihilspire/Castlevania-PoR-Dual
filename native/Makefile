# Portrait of Ruin Dual native build.
#
#   cd ~/.cache/por-dual-build
#   make -f native/Makefile TARGET=host host        desktop driver (aarch64 Linux, run under qemu-aarch64)
#   make -f native/Makefile TARGET=android android  libpordual.so for the APK
#   make -f native/Makefile TARGET=android DEV=1 android   the dev APK's library (out/android-dev):
#       -DPOR_DEV adds GOD and PHASE (cheats/engine.c); the release library never has it.
#       The desktop driver always has it (its god/phase/hold/warp commands).
#
# Run from the cache tree, where native/ is a symlink back to Windows, and
# not with -C (make would follow the link to a path with spaces).
# CORE is the patched SeedlessDS core checkout.

CORE   ?= $(HOME)/src/seedless-core-por
ZLIB   ?= $(HOME)/src/zlib
ROOT   ?= $(HOME)/.cache/por-dual-build
OUT    ?= $(ROOT)/out
TARGET ?= host
NATIVE := $(ROOT)/native/

LUA := $(CORE)/third_party/lua
LUA_SRCS := $(filter-out lua.c luac.c onelua.c,$(notdir $(wildcard $(LUA)/*.c)))

# Core sources, from the core's own CMake lists, minus the parts this app
# doesn't use (archives, Wi-Fi) and the Android JNI file layer.
CORE_SRCS := $(shell cd $(CORE)/src && find . \( -name '*.c' -o -name '*.S' \) \
    | grep -v -e '^./platform/android/' -e '^./wifi/' -e '^./frontend/archive/' \
    | sed 's|^\./||' | sort)

# rcheevos 12.3.0 (0.28, RetroAchievements; MIT): native/rcheevos/src, the parts rc_client needs. Hashing only
# for cartridges (ra.c hashes the ROM itself): no disc, zip or encrypted formats, so no zlib for it.
RC := $(NATIVE)rcheevos
RC_SRCS := $(shell cd $(RC)/src && find . -name '*.c' | sed 's|^\./||' | sort)
RC_DEFS := -DRC_DISABLE_LUA=1 -DRC_HASH_NO_DISC -DRC_HASH_NO_ENCRYPTED -DRC_HASH_NO_ZIP
# a release build of it: no assert() (which would also put the build machine's paths in the library)
RC_DEFS += -DNDEBUG -ffile-prefix-map=$(RC)/=rcheevos/

CFLAGS_COMMON := -O2 -fno-strict-aliasing -fPIC -w -D_GNU_SOURCE \
    -I$(CORE)/include -I$(CORE)/src -I$(LUA) -I$(ZLIB) -I$(NATIVE) -I$(RC)/include

ifeq ($(TARGET),host)
CC := python3 -m ziglang cc -target aarch64-linux-gnu.2.36
CFLAGS := $(CFLAGS_COMMON) -DPOR_HOST -DPOR_DEV
ZLIB_SRCS := adler32 crc32 deflate inflate inftrees inffast trees zutil compress uncompr
EXTRA_OBJS := $(addprefix $(OUT)/host/zlib/,$(addsuffix .o,$(ZLIB_SRCS)))
APP_SRCS := rom_plain.c nowifi.c host_stubs.c ra.c
else
SYS ?= $(ROOT)/out/sysroot
CC := clang --target=aarch64-linux-android23 --sysroot=$(SYS)
CFLAGS := $(CFLAGS_COMMON) -DANDROID -ffunction-sections -fdata-sections -fvisibility=hidden \
    -isystem $(SYS)/usr/include
EXTRA_OBJS :=
APP_SRCS := rom_plain.c nowifi.c porjni.c ra.c rajni.c gfxjni.c gfx/por_gl.c gfx/look.c
# 0.66: Khronos's GLES3 headers (native/gfx/khr); the functions are looked up at run time
CFLAGS += -I$(NATIVE)gfx/khr
CORE_SRCS += platform/android/audio.c
endif

VARIANT :=
ifeq ($(TARGET)$(DEV),android1)
CFLAGS += -DPOR_DEV
VARIANT := -dev
endif

OBJDIR := $(OUT)/$(TARGET)$(VARIANT)
CORE_OBJS := $(addprefix $(OBJDIR)/core/,$(addsuffix .o,$(subst /,_,$(CORE_SRCS))))
LUA_OBJS := $(addprefix $(OBJDIR)/lua/,$(LUA_SRCS:.c=.o))
APP_OBJS := $(addprefix $(OBJDIR)/app/,$(APP_SRCS:.c=.o))
RC_OBJS := $(addprefix $(OBJDIR)/rc/,$(subst /,_,$(RC_SRCS:.c=.o)))

define rc_rule
$(OBJDIR)/rc/$(subst /,_,$(1:.c=.o)): $(RC)/src/$(1)
	@mkdir -p $$(dir $$@)
	$$(CC) $$(CFLAGS) $$(RC_DEFS) -I$$(RC)/src -c -o $$@ $$<
endef
$(foreach s,$(RC_SRCS),$(eval $(call rc_rule,$(s))))

# Map flattened object names back to their sources.
define core_rule
$(OBJDIR)/core/$(subst /,_,$(1)).o: $(CORE)/src/$(1)
	@mkdir -p $$(dir $$@)
	$$(CC) $$(CFLAGS) -c -o $$@ $$<
endef
$(foreach s,$(CORE_SRCS),$(eval $(call core_rule,$(s))))

$(OBJDIR)/lua/%.o: $(LUA)/%.c
	@mkdir -p $(dir $@)
	$(CC) -O2 -fPIC -w -DLUA_32BITS -DLUA_COMPAT_5_2 $(if $(filter lauxlib.c,$(notdir $<)),-Dfopen=recon_lua_fopen) -c -o $@ $<

$(OBJDIR)/zlib/%.o: $(ZLIB)/%.c
	@mkdir -p $(dir $@)
	$(CC) -O2 -fPIC -w -I$(ZLIB) -c -o $@ $<

# 0.66: what the graphics are made of besides their own .c (a changed shader or frame layout must not leave an old object)
$(NATIVE)/gfx/glsl.h $(NATIVE)/gfx/look_glsl.h &: $(NATIVE)/gfx/shaders.glsl $(NATIVE)/../app/assets/link/screen.js
	python3 $(ROOT)/tools/mkglsl.py
	touch $(NATIVE)/gfx/glsl.h $(NATIVE)/gfx/look_glsl.h
$(OBJDIR)/app/gfx/look.o: $(NATIVE)/gfx/look.h $(NATIVE)/gfx/look_glsl.h
$(OBJDIR)/app/gfx/por_gl.o: $(NATIVE)/gfx/por_gl.h $(NATIVE)/gfx/glsl.h $(NATIVE)/porcap.h
$(OBJDIR)/app/gfxjni.o: $(NATIVE)/gfx/look.h $(NATIVE)/gfx/por_gl.h $(NATIVE)/porcap.h
$(OBJDIR)/app/drive.o: $(NATIVE)/porcap.h

$(OBJDIR)/app/%.o: $(NATIVE)/%.c
	@mkdir -p $(dir $@)
	$(CC) $(CFLAGS) -c -o $@ $<

host: $(OUT)/host/drive $(OUT)/host/lib/libandroid.so

$(OUT)/host/drive: $(CORE_OBJS) $(LUA_OBJS) $(EXTRA_OBJS) $(APP_OBJS) $(RC_OBJS) $(OBJDIR)/app/drive.o
	$(CC) -o $@ $^ -lpthread -lm -ldl

$(OUT)/host/lib/libandroid.so: $(NATIVE)/host_libandroid.c
	@mkdir -p $(dir $@)
	$(CC) -shared -fPIC -O2 -o $@ $<

android: $(OBJDIR)/libpordual.so

$(OBJDIR)/libpordual.so: $(CORE_OBJS) $(LUA_OBJS) $(APP_OBJS) $(RC_OBJS)
	$(CC) -shared -nostdlib -fuse-ld=lld -o $@ $(SYS)/usr/lib/crtbegin_so.o $^ \
	    -L$(SYS)/usr/lib -Wl,--gc-sections -Wl,-z,max-page-size=16384 -Wl,-soname,libpordual.so \
	    -Wl,--version-script=$(NATIVE)/jni.map -Wl,-z,defs \
	    -lbuiltins -lz -lOpenSLES -lGLESv2 -llog -ldl -lm -lc

clean:
	rm -rf $(OBJDIR)

.PHONY: host android clean
