# Standalone Linux x86-64 build, using the source list from the upstream client.
SRC := $(abspath vendor/seti-boinc)
SYS := $(abspath vendor/sysroot/usr)
OBJ := out/build
LIB := $(SYS)/lib/x86_64-linux-gnu
units := $(shell sed -n '/^seti_boinc_SOURCES =/,/SAH_GRX_SOURCES/s|^ *\([^ ]*\.cpp\).*|\1|p' $(SRC)/client/Makefile.am)
objects := $(addprefix $(OBJ)/,$(notdir $(units:.cpp=.o)))
vpath %.cpp $(SRC)/client $(SRC)/client/vector $(SRC)/db
CPPFLAGS := -I$(OBJ) -I$(SRC)/db -I$(SRC)/client -I$(SYS)/include/boinc -I$(SYS)/include/boinc/lib -I$(SYS)/include/boinc/api -I$(SYS)/include -I$(SRC) \
 -DTEXT_UI -DNDEBUG -DCLIENT -DUSE_SSE -DUSE_SSE2
CXXFLAGS := -O2 -std=gnu++11 -fno-strict-aliasing -pthread -MMD -MP
$(OBJ)/seti_boinc: $(objects)
	$(CXX) -pthread -o $@ $^ $(LIB)/libboinc_api.a $(LIB)/libboinc.a $(LIB)/libfftw3f.a -lm -ldl
$(OBJ)/sah_config.h: $(SRC)/sah_config.h scripts/seti.mk
	mkdir -p $(OBJ)
	sed -e '/^#define BOINC_APP_GRAPHICS/d' -e 's|^#define COMPILER_STRING .*|#define COMPILER_STRING "$(shell $(CXX) --version | head -1)"|' $< >$@
$(OBJ)/analyzeFuncs_sse3.o: CXXFLAGS += -msse3 -DUSE_SSE3
$(OBJ)/%.o: %.cpp $(OBJ)/sah_config.h
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) -c $< -o $@
-include $(objects:.o=.d)

# Optional comparison against upstream's native XML field reader.
$(OBJ)/decoded-lengths: scripts/decoded-lengths.cpp $(OBJ)/xml_util.o
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) $^ $(LIB)/libboinc.a -o $@
