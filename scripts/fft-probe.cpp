// Optional batched FFT check for a CUDA workstation. No telescope data needed.
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <stdexcept>
#include <string>
#include <vector>

#include <fftw3.h>
#include <cuda_runtime_api.h>
#include <cufft.h>

using Clock = std::chrono::steady_clock;
constexpr int samples = 1 << 20, repeats = 15;
constexpr size_t bytes = samples * sizeof(fftwf_complex);
static_assert(sizeof(cufftComplex) == sizeof(fftwf_complex), "Unexpected complex layout");

void check(cudaError_t result) {
    if (result != cudaSuccess) throw std::runtime_error(cudaGetErrorString(result));
}
void check(cufftResult result) {
    if (result != CUFFT_SUCCESS)
        throw std::runtime_error("cuFFT error " + std::to_string(result));
}

template<class Run>
double median_ms(Run run) {
    run();  // warm-up, plans already prepared
    std::vector<double> timings;
    for (int i=0; i<repeats; ++i) {
        auto start = Clock::now();
        run();
        timings.push_back(std::chrono::duration<double, std::milli>(Clock::now()-start).count());
    }
    std::sort(timings.begin(), timings.end());
    return timings[repeats/2];
}

double power(const fftwf_complex& x) {
    return double(x[0])*x[0] + double(x[1])*x[1];
}

int main(int argc, char** argv) try {
    const bool cpu = argc == 2 && std::string(argv[1]) == "--cpu-only";
    if (argc > 1 && !cpu) throw std::runtime_error("usage: fft-probe [--cpu-only]");
    cufftComplex *src = nullptr, *dest = nullptr;
    if (!cpu) {
        int count = 0;
        check(cudaGetDeviceCount(&count));
        if (!count) throw std::runtime_error("No CUDA devices visible");
        cudaDeviceProp prop;
        check(cudaGetDeviceProperties(&prop, 0));
        int version = 0;
        check(cufftGetVersion(&version));
        std::fprintf(stderr, "%s, cuFFT %d\n", prop.name, version);
        check(cudaMalloc(reinterpret_cast<void**>(&src), bytes));
        check(cudaMalloc(reinterpret_cast<void**>(&dest), bytes));
    }
    auto input = fftwf_alloc_complex(samples);
    auto ref = fftwf_alloc_complex(samples);
    auto gpu = fftwf_alloc_complex(samples);
    if (!input || !ref || !gpu) throw std::bad_alloc();
    std::puts("length,batch,fftw_ms,cufft_resident_ms,cufft_roundtrip_ms,relative_l2");
    for (int n : {2048, 8192, 65536, samples}) {
        const int batch = samples/n;
        // A distinct on-grid carrier in each segment, plus an off-grid neighbour.
        auto bin = [n](int b) { return (37 + 61*b) % n; };
        for (int i=0; i<samples; ++i) {
            double phi = 2*std::acos(-1.0)*(i%n)/n;
            int k = bin(i/n);
            input[i][0] = std::cos(phi*k) + .25*std::cos(phi*(k+4.3));
            input[i][1] = std::sin(phi*k) + .25*std::sin(phi*(k+4.3));
        }
        auto host = fftwf_plan_many_dft(1, &n, batch, input, nullptr, 1, n,
                                        ref, nullptr, 1, n, FFTW_FORWARD, FFTW_ESTIMATE);
        if (!host) throw std::runtime_error("FFTW plan failed");
        double ms = median_ms([&] { fftwf_execute(host); });
        fftwf_destroy_plan(host);
        auto verify = [&](fftwf_complex* data) {
            for (int b=0; b<batch; ++b) {
                int best = 0;
                for (int k=1; k<n; ++k)
                    if (power(data[b*n+k]) > power(data[b*n+best])) best = k;
                if (best != bin(b)) throw std::runtime_error("Wrong peak bin");
            }
        };
        verify(ref);
        if (cpu) {
            std::printf("%d,%d,%.6f,,,\n", n, batch, ms);
            continue;
        }
        cufftHandle plan;
        check(cufftPlan1d(&plan, n, CUFFT_C2C, batch));
        auto upload = [&] { check(cudaMemcpy(src, input, bytes, cudaMemcpyHostToDevice)); };
        auto transform = [&] { check(cufftExecC2C(plan, src, dest, CUFFT_FORWARD)); };
        upload();
        double resident = median_ms([&] { transform(); check(cudaDeviceSynchronize()); });
        double total = median_ms([&] {
            upload();
            transform();
            check(cudaMemcpy(gpu, dest, bytes, cudaMemcpyDeviceToHost));
        });
        check(cufftDestroy(plan));
        verify(gpu);
        double err = 0, norm = 0;
        for (int i=0; i<samples; ++i) {
            norm += power(ref[i]);
            for (int j=0; j<2; ++j) {
                double d = double(ref[i][j])-gpu[i][j];
                err += d*d;
            }
        }
        double relative = std::sqrt(err/norm);
        if (!(relative < 1e-5)) throw std::runtime_error("Relative FFT error too large");
        std::printf("%d,%d,%.6f,%.6f,%.6f,%.4g\n", n, batch, ms, resident, total, relative);
    }
    if (!cpu) { check(cudaFree(dest)); check(cudaFree(src)); }
    fftwf_free(gpu);
    fftwf_free(ref);
    fftwf_free(input);
    return 0;
} catch (const std::exception& e) {
    std::fprintf(stderr, "FFT probe failed: %s\n", e.what());
    return 1;
}
