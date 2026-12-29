# Separate from the v8 build. Adjust CUDA_HOME and SM for the target GPU.
CUDA_HOME ?= /usr/local/cuda
SM ?= 89
out/dual-search: client/dual-search.cu scripts/dual.mk
	mkdir -p out
	$(CUDA_HOME)/bin/nvcc -O3 -std=c++14 -arch=sm_$(SM) -Xcompiler=-Wall -Xlinker=-rpath -Xlinker=$(CUDA_HOME)/lib64 $< -lcufft -o $@

SYS := vendor/sysroot/usr
out/dual-cpu: client/dual-cpu.cpp scripts/dual.mk
	mkdir -p out
	$(CXX) -std=c++14 -O3 -march=native -fopenmp -Wall -Wextra -I$(SYS)/include $< $(SYS)/lib/x86_64-linux-gnu/libfftw3f.a -lm -o $@

out/refine-search: client/track-mask.cuh client/track-fit.cuh
out/drift-search out/refine-search: out/%: client/%.cu client/drift-kernels.cuh scripts/dual.mk
	mkdir -p out
	$(CUDA_HOME)/bin/nvcc -O3 -std=c++14 -arch=sm_$(SM) -Xcompiler=-Wall,-fopenmp,-march=native \
	    -Xlinker=-rpath -Xlinker=$(CUDA_HOME)/lib64 -I$(SYS)/include $< \
	    $(SYS)/lib/x86_64-linux-gnu/libfftw3f.a -lcufft -o $@
