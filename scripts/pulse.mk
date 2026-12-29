# Local comparison only. Reuse the standalone guard and stock reporting.
include scripts/seti.mk

out/pulse-plan/chirpfft.cpp: scripts/prepare-pulse.py $(SRC)/client/chirpfft.cpp
	python3 scripts/prepare-pulse.py
out/pulse-plan/chirpfft.o: out/pulse-plan/chirpfft.cpp $(OBJ)/sah_config.h
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) -c $< -o $@
out/pulse-plan/radio-sky: $(filter-out $(OBJ)/main.o $(OBJ)/chirpfft.o,$(objects)) out/lab/main.o out/pulse-plan/chirpfft.o
	$(CXX) -pthread -o $@ $^ $(LIB)/libboinc_api.a $(LIB)/libboinc.a $(LIB)/libfftw3f.a -lm -ldl
-include out/pulse-plan/chirpfft.d
