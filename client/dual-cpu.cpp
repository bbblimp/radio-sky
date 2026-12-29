// F21 native CPU comparator. Same 256-sample search and result format as dual-search.cu.
#include <fftw3.h>
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <stdexcept>
#include <string>
#include <vector>

constexpr int N=256, blocks=4096;
struct Result { float plain, expanded; int plain_bin, expanded_bin, flags; };
static_assert(sizeof(Result)==20, "Unexpected result layout");
using Signs = std::array<int8_t, 2*N>;
struct Search {
    fftwf_plan plan;
    fftwf_complex coeff[5][N];
    double cut, split, extra;
    Search() {
        std::ifstream thresholds("out/dual/cuts.txt");
        if (!(thresholds >> cut >> split >> extra) || !(cut>0 && split>=cut && extra>0))
            throw std::runtime_error("Missing or invalid thresholds");
        const double pi = std::acos(-1.);
        for (int j=0; j<5; ++j)
            for (int k=0; k<N; ++k) {
                double phase = j ? -2*std::sin(6*pi*k/N+(j-1)*pi/2) : 0.;
                coeff[j][k][0] = std::cos(phase)/std::sqrt(2.);
                coeff[j][k][1] = std::sin(phase)/std::sqrt(2.);
            }
        alignas(64) fftwf_complex x[N];
        plan = fftwf_plan_dft_1d(N, x, x, FFTW_FORWARD, FFTW_ESTIMATE);
        if (!plan) throw std::runtime_error("FFTW plan failed");
    }
    ~Search() { fftwf_destroy_plan(plan); }

    Result operator()(const Signs& signs) const {
        alignas(64) fftwf_complex x[N];
        float p[N];
        Result r = {0,-1,0,0,0};
        for (int j=0; j<5; ++j) {
            for (int k=0; k<N; ++k) {
                const auto& a = coeff[j][k];
                float re=signs[2*k], im=signs[2*k+1];
                x[k][0] = re*a[0]-im*a[1];
                x[k][1] = im*a[0]+re*a[1];
            }
            fftwf_execute_dft(plan,x,x);
            for (int k=0; k<N; ++k) p[k] = (x[k][0]*x[k][0]+x[k][1]*x[k][1])/N;
            int peak = std::max_element(p,p+N)-p;
            if (!j) { r.plain = p[peak]; r.plain_bin = peak; }
            if (p[peak]>r.expanded) { r.expanded=p[peak]; r.expanded_bin=peak; }
            for (int d : {13,19}) {
                // The triple score is monotone in the sum. Only transform the maximum.
                float sum = -1;
                for (int k=d; k<N-d; ++k) {
                    float v=p[k-d]+p[k]+p[k+d];
                    if (v>sum) { sum=v; peak=k; }
                }
                float score=sum-std::log1p(sum+0.5f*sum*sum);
                if (score>r.expanded) { r.expanded=score; r.expanded_bin=peak; }
            }
        }
        r.flags = (r.plain>cut)+2*(r.plain>split)+4*(r.expanded>extra);
        return r;
    }
};

int main() try {
    Search search;
    std::vector<Signs> data(blocks);
    std::vector<Result> reference(blocks), results(blocks);
    std::puts("source,case,one_ms,six_ms");
    for (const auto& key : {"PG0009","PG0395","PG0444","PG1327"}) {
        for (const auto& label : {"original","tone","fm","triple","common","offgrid","mismatch"}) {
            std::string path=std::string("out/dual/")+key+"-"+label;
            std::ifstream file(path+".bin",std::ios::binary);
            if (!file.read(reinterpret_cast<char*>(data.data()),data.size()*sizeof(Signs)) || file.peek()!=EOF)
                throw std::runtime_error("Invalid input " + path);
            std::printf("%s,%s",key,label);
            for (int nt : {1,6}) {
                std::vector<double> times;
                for (int i=-1; i<5; ++i) {
                    auto start = std::chrono::steady_clock::now();
                    #pragma omp parallel for schedule(static) num_threads(nt)
                    for (int j=0; j<blocks; ++j) results[j]=search(data[j]);
                    auto duration=std::chrono::steady_clock::now()-start;
                    if (i>=0) times.push_back(std::chrono::duration<double,std::milli>(duration).count());
                }
                std::sort(times.begin(),times.end());
                std::printf(",%.6f",times[2]);
                if (nt==1) reference=results;
            }
            for (int j=0; j<blocks; ++j) {
                const auto& a=reference[j];
                const auto& b=results[j];
                if (a.plain!=b.plain || a.expanded!=b.expanded || a.plain_bin!=b.plain_bin ||
                    a.expanded_bin!=b.expanded_bin || a.flags!=b.flags)
                    throw std::runtime_error("Thread-count mismatch");
            }
            std::puts("");
            std::ofstream dest(path+".native",std::ios::binary);
            dest.write(reinterpret_cast<char*>(results.data()),results.size()*sizeof(Result));
            dest.close();
            if (!dest) throw std::runtime_error("Output error");
        }
    }
} catch (const std::exception& e) {
    std::fprintf(stderr, "CPU search failed: %s\n", e.what());
    return 1;
}
