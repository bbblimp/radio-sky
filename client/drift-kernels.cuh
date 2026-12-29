// Shared single-translation-unit F27 and F32 benchmark code.
#pragma once
#include <cuda_runtime.h>
#include <cufft.h>
#include <fftw3.h>
#include <omp.h>
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <fstream>
#include <stdexcept>
#include <string>
#include <vector>

constexpr int L = 65536, segments = 16, N = L*segments, trials = 21, threads = 256;
constexpr double rate = 9765.625;
constexpr int tiles = L/threads;
struct Peak {
    float power;
    int bin;
    __host__ __device__ void add(Peak x) {
        if (x.power > power || (x.power == power && x.bin < bin)) *this = x;
    }
};

void check(cudaError_t status) {
    if (status != cudaSuccess) throw std::runtime_error(cudaGetErrorString(status));
}
void check(cufftResult status) {
    if (status != CUFFT_SUCCESS) throw std::runtime_error("cuFFT error " + std::to_string(status));
}

__host__ __device__ float2 rotate(char2 x, float2 c) {
    return make_float2(x.x*c.x-x.y*c.y, x.y*c.x+x.x*c.y);
}

__host__ __device__ float2 multiply(float2 a, float2 b) {
    return make_float2(a.x*b.x-a.y*b.y, a.x*b.y+a.y*b.x);
}

__host__ __device__ Peak sum_bin(const float2* data, int bin) {
    float sum = 0;
    for (int b=0; b<segments; ++b) {
        float2 z = data[b*L+bin];
        sum += z.x*z.x + z.y*z.y;
    }
    return {sum/L, bin};
}

__global__ void dechirp(const char2* x, const float2* coeff, float2* data) {
    int i = blockIdx.x*blockDim.x + threadIdx.x;
    data[i] = rotate(x[i%N], coeff[i]);
}

__device__ void reduce(Peak x, Peak* out) {
    __shared__ Peak p[threads];
    int tid = threadIdx.x;
    p[tid] = x;
    __syncthreads();
    for (int stride=threads/2; stride; stride/=2) {
        if (tid < stride) p[tid].add(p[tid+stride]);
        __syncthreads();
    }
    if (!tid) *out = p[0];
}

__global__ void tiles_max(const float2* data, Peak* output, int exclude) {
    int bin = blockIdx.x*threads+threadIdx.x;
    int distance = abs(bin-exclude);
    bool veto = exclude >= 0 && (distance <= 160 || distance >= L-160);
    Peak value = veto ? Peak{-1,bin} : sum_bin(data+blockIdx.y*N, bin);
    reduce(value, output+blockIdx.y*tiles+blockIdx.x);
}

__global__ void best(const Peak* input, Peak* output) {
    static_assert(tiles == threads, "One thread per tile");
    reduce(input[blockIdx.x*tiles+threadIdx.x], output+blockIdx.x);
}

struct Cpu {
    float2* buffer;
    fftwf_plan plan;
    std::vector<Peak> partial;
    explicit Cpu(int capacity = trials): partial(capacity*tiles) {
        buffer = static_cast<float2*>(fftwf_malloc(sizeof(float2)*N*capacity));
        if (!buffer) throw std::bad_alloc();
        auto* p = reinterpret_cast<fftwf_complex*>(buffer);
        plan = fftwf_plan_dft_1d(L, p, p, FFTW_FORWARD, FFTW_ESTIMATE);
        if (!plan) throw std::runtime_error("FFTW plan failed");
    }
    ~Cpu() { fftwf_destroy_plan(plan); fftwf_free(buffer); }
    void run(const char2* x, const float2* coeff, Peak* result,
             int count = trials, const float2* base = nullptr) {
        if (count <= 0 || count*tiles > int(partial.size())) throw std::invalid_argument("Batch size");
        #pragma omp parallel for schedule(static) num_threads(6)
        for (int b=0; b<count*segments; ++b) {
            int start = b*L;
            for (int k=0; k<L; ++k) {
                float2 z = rotate(x[start%N+k], coeff[start+k]);
                buffer[start+k] = base ? multiply(z, base[start%N+k]) : z;
            }
            auto* p = reinterpret_cast<fftwf_complex*>(buffer+start);
            fftwf_execute_dft(plan, p, p);
        }
        #pragma omp parallel for schedule(static) num_threads(6)
        for (int t=0; t<count*tiles; ++t) {
            Peak m = {-1, 0};
            for (int k=0; k<threads; ++k) m.add(sum_bin(buffer+t/tiles*N, (t%tiles)*threads+k));
            partial[t] = m;
        }
        for (int d=0; d<count; ++d) {
            result[d] = {-1,0};
            for (int k=0; k<tiles; ++k) result[d].add(partial[d*tiles+k]);
        }
    }
};

struct Device {
    cufftHandle plan;
    char2* signs;
    float2 *coeff, *data;
    Peak *partial, *peaks;
    explicit Device(const std::vector<float2>& rotations) {
        size_t bytes = rotations.size()*sizeof(float2);
        check(cudaMalloc(&signs, N*sizeof(char2)));
        check(cudaMalloc(&coeff, bytes));
        check(cudaMalloc(&data, bytes));
        check(cudaMalloc(&partial, trials*tiles*sizeof(Peak)));
        check(cudaMalloc(&peaks, trials*sizeof(Peak)));
        check(cudaMemcpy(coeff, rotations.data(), bytes, cudaMemcpyHostToDevice));
        check(cufftPlan1d(&plan, L, CUFFT_C2C, segments*trials));
    }
    ~Device() {
        cufftDestroy(plan);
        cudaFree(signs); cudaFree(coeff); cudaFree(data); cudaFree(partial); cudaFree(peaks);
    }
    void launch(const char2* x, int exclude = -1) {
        check(cudaMemcpy(signs, x, N*sizeof(char2), cudaMemcpyHostToDevice));
        dechirp<<<trials*N/threads,threads>>>(signs, coeff, data);
        check(cudaGetLastError());
        check(cufftExecC2C(plan, data, data, CUFFT_FORWARD));
        tiles_max<<<dim3(tiles,trials),threads>>>(data, partial, exclude);
        check(cudaGetLastError());
        best<<<trials,threads>>>(partial, peaks);
        check(cudaGetLastError());
    }
    void run(const char2* x, Peak* out) {
        launch(x);
        check(cudaMemcpy(out, peaks, trials*sizeof(Peak), cudaMemcpyDeviceToHost));
    }
};

template<class F> double median_ms(int n, F run) {
    run();
    std::vector<double> times;
    for (int i=0; i<n; ++i) {
        auto start = std::chrono::steady_clock::now();
        run();
        auto elapsed = std::chrono::steady_clock::now()-start;
        times.push_back(std::chrono::duration<double,std::milli>(elapsed).count());
    }
    std::sort(times.begin(), times.end());
    return times[n/2];
}
