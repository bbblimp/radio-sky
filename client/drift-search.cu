// F27: standalone drift trial benchmark. Input is 1,048,576 complex sign samples.
// Precompute one common phase table. Return the strongest summed bin at each drift.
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

__global__ void tiles_max(const float2* data, Peak* output) {
    int bin = blockIdx.x*threads+threadIdx.x;
    reduce(sum_bin(data+blockIdx.y*N, bin), output+blockIdx.y*tiles+blockIdx.x);
}

__global__ void best(const Peak* input, Peak* output) {
    static_assert(tiles == threads, "One thread per tile");
    reduce(input[blockIdx.x*tiles+threadIdx.x], output+blockIdx.x);
}

struct Cpu {
    float2* buffer;
    fftwf_plan plan;
    std::vector<Peak> partial;
    Cpu(): partial(trials*tiles) {
        buffer = static_cast<float2*>(fftwf_malloc(sizeof(float2)*N*trials));
        if (!buffer) throw std::bad_alloc();
        auto* p = reinterpret_cast<fftwf_complex*>(buffer);
        plan = fftwf_plan_dft_1d(L, p, p, FFTW_FORWARD, FFTW_ESTIMATE);
        if (!plan) throw std::runtime_error("FFTW plan failed");
    }
    ~Cpu() { fftwf_destroy_plan(plan); fftwf_free(buffer); }
    void run(const char2* x, const float2* coeff, Peak* result) {
        #pragma omp parallel for schedule(static) num_threads(6)
        for (int b=0; b<trials*segments; ++b) {
            int start = b*L;
            for (int k=0; k<L; ++k)
                buffer[start+k] = rotate(x[start%N+k], coeff[start+k]);
            auto* p = reinterpret_cast<fftwf_complex*>(buffer+start);
            fftwf_execute_dft(plan, p, p);
        }
        #pragma omp parallel for schedule(static) num_threads(6)
        for (int t=0; t<trials*tiles; ++t) {
            Peak m = {-1, 0};
            for (int k=0; k<threads; ++k) m.add(sum_bin(buffer+t/tiles*N, (t%tiles)*threads+k));
            partial[t] = m;
        }
        for (int d=0; d<trials; ++d) {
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
    void run(const char2* x, Peak* out) {
        check(cudaMemcpy(signs, x, N*sizeof(char2), cudaMemcpyHostToDevice));
        dechirp<<<trials*N/threads,threads>>>(signs, coeff, data);
        check(cudaGetLastError());
        check(cufftExecC2C(plan, data, data, CUFFT_FORWARD));
        tiles_max<<<dim3(tiles,trials),threads>>>(data, partial);
        check(cudaGetLastError());
        best<<<trials,threads>>>(partial, peaks);
        check(cudaGetLastError());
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

int main() try {
    omp_set_dynamic(0);
    int nt = 0;
    #pragma omp parallel num_threads(6)
    {
        #pragma omp single
        nt = omp_get_num_threads();
    }
    if (nt != 6) throw std::runtime_error("Expected six CPU threads");
    cudaDeviceProp device;
    check(cudaGetDeviceProperties(&device, 0));
    std::fprintf(stderr, "%s vs %d CPU threads\n", device.name, nt);
    std::vector<float2> coeff(N*trials);
    for (int i=0; i<trials*N; ++i) {
        double t = (i%N-N/2)/rate;
        double phase = -std::acos(-1.)*(i/N-10)*.02*t*t;
        coeff[i] = make_float2(std::cos(phase)/std::sqrt(2.), std::sin(phase)/std::sqrt(2.));
    }
    Cpu cpu;
    Device gpu(coeff);
    std::vector<char2> x(N);
    Peak a[trials], b[trials];
    std::puts("source,case,trial,cpu_bin,cpu_score,gpu_bin,gpu_score,cpu_ms,gpu_ms");
    for (const auto* key : {"PG0009","PG0395","PG0444","PG1327"}) {
        for (const auto* label : {"original","zero","slow","fast","offgrid"}) {
            auto path = std::string("out/drift/")+key+"-"+label+".bin";
            std::ifstream f(path, std::ios::binary);
            if (!f.read(reinterpret_cast<char*>(x.data()), x.size()*sizeof(char2)) || f.peek()!=EOF)
                throw std::runtime_error("Invalid input " + path);
            double tc = median_ms(5, [&]{cpu.run(x.data(), coeff.data(), a);});
            double tg = median_ms(11, [&]{gpu.run(x.data(), b);});
            for (int i=0; i<trials; ++i)
                std::printf("%s,%s,%d,%d,%.9g,%d,%.9g,%.6f,%.6f\n", key, label, i,
                            a[i].bin, a[i].power, b[i].bin, b[i].power, tc, tg);
        }
    }
} catch (const std::exception& e) {
    std::fprintf(stderr, "Drift search failed: %s\n", e.what());
    return 1;
}
