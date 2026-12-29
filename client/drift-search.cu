// F27: standalone drift trial benchmark. Input is 1,048,576 complex sign samples.
// Precompute one common phase table. Return the strongest summed bin at each drift.
#include "drift-kernels.cuh"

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
