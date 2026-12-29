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

# Optional standalone experiment. The stock executable and source stay intact.
lab_units := main analyzeReport analyzeFuncs
lab_objects := $(addprefix out/lab/,$(addsuffix .o,$(lab_units)))
lab_original := $(addprefix $(OBJ)/,$(addsuffix .o,$(lab_units)))
out/lab/ready: scripts/prepare-lab.py $(addprefix $(SRC)/client/,$(addsuffix .cpp,$(lab_units)))
	python3 scripts/prepare-lab.py
	touch $@
$(lab_objects): out/lab/%.o: out/lab/ready client/retention.hpp $(OBJ)/sah_config.h
	$(CXX) $(CPPFLAGS) -Iclient $(CXXFLAGS) -c out/lab/$*.cpp -o $@
out/lab/radio-sky: $(filter-out $(lab_original),$(objects)) $(lab_objects)
	$(CXX) -pthread -o $@ $^ $(LIB)/libboinc_api.a $(LIB)/libboinc.a $(LIB)/libfftw3f.a -lm -ldl
-include $(lab_objects:.o=.d)

# Optional standalone microbenchmark. Requires the CUDA toolkit even for --cpu-only.
# Prefer a complete local toolkit over older distribution libraries.
CUDA_HOME ?= $(if $(wildcard /usr/local/cuda/lib64/libcufft.so),/usr/local/cuda)
ifneq ($(strip $(CUDA_HOME)),)
probe_cuda := -I$(CUDA_HOME)/include -L$(CUDA_HOME)/lib64 -Wl,-rpath,$(CUDA_HOME)/lib64
endif
out/fft-probe: scripts/fft-probe.cpp scripts/seti.mk
	mkdir -p out
	$(CXX) -std=c++11 -O2 -Wall -I$(SYS)/include $(probe_cuda) $< $(LIB)/libfftw3f.a -lcufft -lcudart -lm -o $@
