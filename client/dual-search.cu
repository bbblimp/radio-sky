// F21. One CUDA batch processes 4096 sign blocks and five phase hypotheses.
// This executable has no BOINC interface. It consumes only local F19 fixtures.
#include <cuda_runtime.h>
#include <cufft.h>
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <fstream>
#include <stdexcept>
#include <string>
#include <vector>

constexpr int N = 256, blocks = 4096, templates = 5;
__constant__ float2 coeff[templates][N];
struct Result { float plain, expanded; int plain_bin, expanded_bin, flags; };
static_assert(sizeof(Result) == 20, "Unexpected output padding");

void check(cudaError_t r) {
    if (r != cudaSuccess) throw std::runtime_error(cudaGetErrorString(r));
}
void check(cufftResult r) {
    if (r != CUFFT_SUCCESS) throw std::runtime_error("cuFFT error " + std::to_string(r));
}

__global__ void prepare(const char2* signs, float2* x) {
    int k = threadIdx.x;
    char2 z = signs[blockIdx.x*N+k];
    float2 a = coeff[blockIdx.y][k];
    x[(blockIdx.x*templates+blockIdx.y)*N+k] =
        make_float2(z.x*a.x-z.y*a.y, z.y*a.x+z.x*a.y);
}

struct Peak {
    float value;
    int rank;
    __device__ void add(float v, int r) {
        if (v > value || (v == value && r < rank)) { value = v; rank = r; }
    }
};

__global__ void reduce_scores(const float2* x, double cut, double split, double extra, Result* out) {
    __shared__ float p[N];
    __shared__ Peak plain[N], expanded[N];
    const int k = threadIdx.x;
    Peak best = {-1.f, 0};
    for (int j=0; j<templates; ++j) {
        float2 z = x[(blockIdx.x*templates+j)*N+k];
        float v = (z.x*z.x+z.y*z.y)/N;
        if (j == 0) plain[k] = {v, k};
        best.add(v, j*3*N+k);
        p[k] = v;
        __syncthreads();
        for (int g=1; g<=2; ++g) {
            int d = g == 1 ? 13 : 19;
            if (k>=d && k<N-d) {
                float sum = p[k-d]+p[k]+p[k+d];
                best.add(sum-log1pf(sum+0.5f*sum*sum), (j*3+g)*N+k);
            }
        }
        __syncthreads();
    }
    expanded[k] = best;
    __syncthreads();
    for (int step=N/2; step>0; step/=2) {
        if (k < step) {
            Peak a = plain[k+step], b = expanded[k+step];
            plain[k].add(a.value, a.rank);
            expanded[k].add(b.value, b.rank);
        }
        __syncthreads();
    }
    if (!k) {
        Peak a = plain[0], b = expanded[0];
        out[blockIdx.x] = {a.value, b.value, a.rank, b.rank%N,
            (a.value>cut) + 2*(a.value>split) + 4*(b.value>extra)};
    }
}

int main() try {
    const std::string root = "out/dual/";
    double cut, split, extra;
    std::ifstream thresholds(root+"cuts.txt");
    if (!(thresholds >> cut >> split >> extra) || !(cut>0 && split>=cut && extra>0))
        throw std::runtime_error("Missing or invalid F19 thresholds");
    cudaDeviceProp device;
    int version;
    check(cudaGetDeviceProperties(&device, 0));
    check(cufftGetVersion(&version));
    std::fprintf(stderr, "%s, cuFFT %d\n", device.name, version);
    float2 h[templates][N];
    const double pi = std::acos(-1.);
    for (int j=0; j<templates; ++j)
        for (int k=0; k<N; ++k) {
            double phase = j ? -2*std::sin(6*pi*k/N+(j-1)*pi/2) : 0.;
            h[j][k] = make_float2(std::cos(phase)/std::sqrt(2.), std::sin(phase)/std::sqrt(2.));
        }
    check(cudaMemcpyToSymbol(coeff, h, sizeof h));
    std::vector<char2> host(blocks*N);
    std::vector<Result> results(blocks);
    const size_t nbytes = host.size()*sizeof(char2), obytes = blocks*sizeof(Result);
    char2* signs;
    float2* x;
    Result* out;
    check(cudaMalloc(&signs, nbytes));
    check(cudaMalloc(&x, blocks*templates*N*sizeof(float2)));
    check(cudaMalloc(&out, obytes));
    cufftHandle plan;
    check(cufftPlan1d(&plan, N, CUFFT_C2C, blocks*templates));
    std::puts("source,case,gpu_ms");
    for (const auto& key : {"PG0009","PG0395","PG0444","PG1327"}) {
        for (const auto& label : {"original","tone","fm","triple","common","offgrid","mismatch"}) {
            auto path = root+key+"-"+label;
            std::ifstream f(path+".bin", std::ios::binary);
            if (!f.read(reinterpret_cast<char*>(host.data()), nbytes) || f.peek() != EOF)
                throw std::runtime_error("Missing or wrong-size input " + path);
            std::vector<double> times;
            for (int i=-1; i<15; ++i) {
                auto start = std::chrono::steady_clock::now();
                check(cudaMemcpy(signs, host.data(), nbytes, cudaMemcpyHostToDevice));
                prepare<<<dim3(blocks,templates),N>>>(signs,x);
                check(cudaGetLastError());
                check(cufftExecC2C(plan, x, x, CUFFT_FORWARD));
                reduce_scores<<<blocks,N>>>(x,cut,split,extra,out);
                check(cudaGetLastError());
                check(cudaMemcpy(results.data(), out, obytes, cudaMemcpyDeviceToHost));
                auto duration = std::chrono::steady_clock::now()-start;
                if (i>=0) times.push_back(std::chrono::duration<double,std::milli>(duration).count());
            }
            std::sort(times.begin(), times.end());
            std::ofstream file(path+".gpu", std::ios::binary);
            file.write(reinterpret_cast<char*>(results.data()), obytes);
            file.close();
            if (!file) throw std::runtime_error("Error writing GPU results");
            std::printf("%s,%s,%.6f\n", key, label, times[times.size()/2]);
        }
    }
    check(cufftDestroy(plan));
    check(cudaFree(out));
    check(cudaFree(x));
    check(cudaFree(signs));
    return 0;
} catch (const std::exception& e) {
    std::fprintf(stderr, "GPU search failed: %s\n", e.what());
    return 1;
}
