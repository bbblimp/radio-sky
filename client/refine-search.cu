// F32–F33. Keep phase tables, signs, peak selection and second pass on the GPU.
#include "drift-kernels.cuh"
#include <random>

constexpr int fine = 32;
struct Winner { Peak coarse, refined; int initial, final_tick; };

__host__ __device__ int offset(int i) { return i < 16 ? i-16 : i-15; }
__host__ __device__ Winner initial(const Peak* peaks) {
    int i = 0;
    for (int j=1; j<trials; ++j) if (peaks[j].power > peaks[i].power) i=j;
    return {peaks[i], peaks[i], i, (i-10)*16};
}
__host__ __device__ void refine(Winner& w, const Peak* peaks) {
    for (int j=0; j<fine; ++j) {
        int tick = (w.initial-10)*16 + offset(j);
        if (tick < -160 || tick > 160 || peaks[j].power <= w.refined.power) continue;
        w.refined = peaks[j];
        w.final_tick = tick;
    }
}

__global__ void select_initial(const Peak* peaks, Winner* w) { *w = initial(peaks); }
__global__ void select_final(const Peak* peaks, Winner* w) { refine(*w, peaks); }

#include "track-mask.cuh"
#include "track-fit.cuh"

__global__ void correct_local(const char2* x, const float2* common, const float2* local,
                              const Winner* w, float2* output) {
    int i = blockIdx.x*blockDim.x + threadIdx.x;
    float2 z = rotate(x[i%N], local[i]);
    output[i] = multiply(z, common[w->initial*N+i%N]);
}

struct TwoPass {
    Device coarse;
    cufftHandle plan;
    float2 *coeff, *values;
    Peak *partial, *peaks;
    Winner* win;
    TwoPass(const std::vector<float2>& base, const std::vector<float2>& rotations): coarse(base) {
        size_t bytes = rotations.size()*sizeof(float2);
        check(cudaMalloc(&coeff, bytes));
        check(cudaMalloc(&values, bytes));
        check(cudaMalloc(&partial, fine*tiles*sizeof(Peak)));
        check(cudaMalloc(&peaks, fine*sizeof(Peak)));
        check(cudaMalloc(&win, sizeof(Winner)));
        check(cudaMemcpy(coeff, rotations.data(), bytes, cudaMemcpyHostToDevice));
        check(cufftPlan1d(&plan, L, CUFFT_C2C, segments*fine));
    }
    ~TwoPass() {
        cufftDestroy(plan);
        cudaFree(coeff); cudaFree(values); cudaFree(partial); cudaFree(peaks); cudaFree(win);
    }
    void run(const char2* x, Winner& result, int exclude = -1) {
        coarse.launch(x, exclude);
        finish(result, {Mask::fixed, exclude, 0, {}, {}});
    }
    void nearby(const Winner& first, int radius, Peak (&peaks_out)[segments]) {
        if (radius < 0 || 2*radius+1 > threads) throw std::invalid_argument("Peak window");
        const int delta = first.final_tick-(first.initial-10)*16;
        const float2* spectrum = delta ? values+(delta+(delta < 0 ? 16 : 15))*N
                                       : coarse.data+first.initial*N;
        nearby_peaks<<<segments,threads>>>(spectrum,first.refined.bin,radius,partial);
        check(cudaGetLastError());
        check(cudaMemcpy(peaks_out, partial, sizeof(peaks_out), cudaMemcpyDeviceToHost));
    }
    // The primary's coarse spectra survive refinement. Re-score them for
    // each guard, then recompute fine spectra around that guard's own winner.
    void secondary(const Winner& first, Mask mode, Winner& result, Curve curve = {},
                   Positions positions = {}, const Winner* other = nullptr) {
        Guard guard{mode, first.refined.bin, first.final_tick, curve, positions};
        if (other) {
            guard.other_bin = other->refined.bin;
            guard.other_tick = other->final_tick;
        }
        masked_max<<<dim3(tiles,trials),threads>>>(coarse.data,coarse.partial,guard,nullptr);
        check(cudaGetLastError());
        best<<<trials,threads>>>(coarse.partial,coarse.peaks);
        check(cudaGetLastError());
        finish(result, guard);
    }
    void finish(Winner& result, Guard guard) {
        select_initial<<<1,1>>>(coarse.peaks,win);
        check(cudaGetLastError());
        correct_local<<<N*fine/threads,threads>>>(coarse.signs,coarse.coeff,coeff,win,values);
        check(cudaGetLastError());
        check(cufftExecC2C(plan, values, values, CUFFT_FORWARD));
        if (guard.mode == Mask::fixed)
            tiles_max<<<dim3(tiles,fine),threads>>>(values,partial,guard.bin);
        else
            masked_max<<<dim3(tiles,fine),threads>>>(values,partial,guard,win);
        check(cudaGetLastError());
        best<<<fine,threads>>>(partial,peaks);
        check(cudaGetLastError());
        select_final<<<1,1>>>(peaks,win);
        check(cudaGetLastError());
        check(cudaMemcpy(&result, win, sizeof(Winner), cudaMemcpyDeviceToHost));
    }
};

std::vector<float2> coefficients(bool local) {
    std::vector<float2> data((local ? fine : trials)*N);
    for (int i=0; i<int(data.size()); ++i) {
        double t = (i%N-N/2)/rate;
        double hz = local ? offset(i/N)*.00125 : (i/N-10)*.02;
        double phase = -std::acos(-1.)*hz*t*t;
        double scale = local ? 1. : 1./std::sqrt(2.);
        data[i] = make_float2(std::cos(phase)*scale, std::sin(phase)*scale);
    }
    return data;
}

void save(std::ostream& log, int i, const char* method, const Winner& w, double ms) {
    log << i << ',' << method << ',' << (w.initial-10)*16 << ',' << w.coarse.bin << ','
        << w.coarse.power << ',' << w.final_tick << ',' << w.refined.bin << ','
        << w.refined.power << ',' << ms << '\n';
}

void noise(std::mt19937& gen, std::vector<char2>& x) {
    // Consume two independent pseudorandom bits per complex sample.
    for (int i=0; i<N; i+=16) {
        unsigned word=gen();
        for (int k=0; k<16; ++k, word>>=2)
            x[i+k]=make_char2((word&1) ? 1 : -1, (word&2) ? 1 : -1);
    }
}

void backup(TwoPass& device, std::vector<char2>& x, std::ostream& log, const std::string& root) {
    double cut = 0;
    std::ifstream fcut(root+"cut.txt");
    if (!(fcut >> cut) || !std::isfinite(cut) || cut <= 0) throw std::runtime_error("Bad threshold");
    std::mt19937 gen(260331);
    for (int i=52; i<802+4096; ++i) {
        if (i<802) {
            auto path = root+std::to_string(i)+".bin";
            std::ifstream f(path,std::ios::binary);
            if (!f.read(reinterpret_cast<char*>(x.data()),N*sizeof(char2)) || f.peek()!=EOF)
                throw std::runtime_error("Invalid backup input " + path);
        } else {
            noise(gen,x);
        }
        Winner first, next;
        device.run(x.data(), first);
        save(log,i,"primary",first,0);
        if (first.refined.power > cut) {
            device.run(x.data(), next, first.refined.bin);
            save(log,i,"backup",next,0);
        }
    }
}

struct SharedCuts { double first, second; };

// F50/F54. Measure once before either secondary pass overwrites the refined spectra.
// Each device call ends in a synchronous host copy. Keep I/O outside the timers.
void transfer(TwoPass& device, std::vector<char2>& x, std::ostream& log,
              std::ostream& estimates, int i, double cut, const SharedCuts* shared,
              bool anchor, const SharedCuts* third) {
    using Clock = std::chrono::steady_clock;
    auto elapsed = [](Clock::time_point start) {
        return std::chrono::duration<double,std::milli>(Clock::now()-start).count();
    };
    Winner first, a, b;
    auto start = Clock::now();
    device.run(x.data(), first);
    save(log, i, "primary", first, elapsed(start));
    if (first.refined.power <= cut) return;
    Peak nearby[segments];
    Positions loose{}, strict{};
    start = Clock::now();
    device.nearby(first, 96, nearby);
    // F67. A persistent line can be silent while another peak takes over.
    int aligned = 0;
    if (anchor) {
        for (const auto& p: nearby)
            if (p.power > 12 && std::abs(p.bin) <= 1) ++aligned;
    }
    for (int s=0; s<segments; ++s) {
        if (aligned >= 10 && std::abs(nearby[s].bin) > 2) continue;
        loose.add(s, nearby[s], 8);
        strict.add(s, nearby[s], 12);
    }
    const double measure = elapsed(start);
    start = Clock::now();
    device.secondary(first, loose.count < 4 ? Mask::track : Mask::reach8, a, {}, loose);
    const double time8 = elapsed(start);
    if (shared) {
        // The peak in each common segment is the same. If both guards
        // coincide, the higher cut cannot accept a rejected winner.
        const bool same = loose.active == strict.active || loose.count < 4;
        if (a.refined.power > shared->first || same) {
            const bool accepted = a.refined.power > shared->first;
            estimates << i << ',' << (accepted ? "accepted8" : "redundant")
                      << ',' << measure+time8 << '\n';
            if (accepted) save(log, i, "reach8", a, time8);
            return;
        }
    }
    start = Clock::now();
    device.secondary(first, strict.count < 4 ? Mask::track : Mask::reach12, b, {}, strict);
    const double time12 = elapsed(start);
    if (shared) {
        const bool accepted = b.refined.power > shared->second;
        estimates << i << ',' << (accepted ? "accepted12" : "declined")
                  << ',' << measure+time8+time12 << '\n';
        if (accepted) save(log, i, "reach12", b, time12);
        return;
    }
    estimates << i << ',' << loose.active << ',' << strict.active << ',' << measure << '\n';
    save(log, i, "reach8", a, time8);
    save(log, i, "reach12", b, time12);
    if (third && first.refined.power > 200) {
        const Winner& second = a.refined.power > third->first ? a : b;
        if (second.refined.power > 200 && (a.refined.power > third->first ||
                                            b.refined.power > third->second)) {
            Winner next;
            start = Clock::now();
            device.secondary(first, Mask::pair, next, {}, {}, &second);
            save(log, i, "third", next, elapsed(start));
        }
    }
}

bool uses_transfer_search(const std::string& mode) {
    return mode == "transfer" || mode == "shared" || mode == "mixture" ||
           mode == "nearby" || mode == "spacing" || mode == "gap" || mode == "switch" ||
           mode == "blind";
}

void tracks(TwoPass& device, std::vector<char2>& x, std::ostream& log,
            const std::string& root, const std::string& mode, bool anchor, bool third) {
    const bool transfer_run = uses_transfer_search(mode);
    const int noise_checks = (mode == "curves" || mode == "reserve" || transfer_run) ? 0 : 4096;
    const bool reach = mode == "reach" || mode == "reserve";
    const bool local = mode == "interruptions" || reach;
    const bool fit = local || mode == "fit";
    std::ifstream config(root+"settings.txt"), data(root+"inputs.bin",std::ios::binary);
    int count;
    double cut;
    if (!(config >> count >> cut) || count <= 0 || !std::isfinite(cut) || cut <= 0)
        throw std::runtime_error("Bad track settings");
    std::vector<unsigned char> packed(N/4);
    std::ofstream estimates;
    SharedCuts cuts{};
    if (mode == "shared" || third) {
        std::ifstream settings(root+"cuts.txt");
        if (!(settings >> cuts.first >> cuts.second) || !(cuts.first > 0 && cuts.second >= cuts.first)
            || !std::isfinite(cuts.second)) throw std::runtime_error("Invalid shared cuts");
    }
    if (mode == "shared") {
        estimates.exceptions(std::ios::badbit | std::ios::failbit);
        estimates.open(root+"branches.csv");
        estimates.precision(10);
        estimates << "id,branch,secondary_ms\n";
    } else if (transfer_run) {
        estimates.exceptions(std::ios::badbit | std::ios::failbit);
        const std::string prefix = third ? (anchor ? "third-" : "plain-third-") : anchor ? "anchor-" : "";
        estimates.open(root+prefix+"estimates.csv");
        estimates.precision(10);
        estimates << "id,active8,active12,ms\n";
    }
    std::vector<Mask> masks{Mask::fixed, Mask::narrow, Mask::sweep, Mask::track};
    if (fit) {
        masks = {Mask::track, Mask::wide, Mask::fit};
        if (local) masks = {Mask::track, Mask::fit, Mask::local3, Mask::local5};
        if (reach) masks = {Mask::track, Mask::fit, Mask::local5, Mask::reach12, Mask::reach8};
        estimates.exceptions(std::ios::badbit | std::ios::failbit);
        estimates.open(root+"estimates.csv");
        estimates.precision(16);
        estimates << "id,used,fitted,a,b,c";
        if (local) for (int s=0; s<segments; ++s) estimates << ",offset" << s;
        if (reach) {
            estimates << ",active12,active8";
            for (int s=0; s<segments; ++s) estimates << ",far" << s;
        }
        estimates << '\n';
    }
    std::mt19937 gen(260331);
    for (int i=0; i<count+noise_checks; ++i) {
        if (i<count) {
            if (!data.read(reinterpret_cast<char*>(packed.data()),packed.size()))
                throw std::runtime_error("Short input");
            for (int k=0; k<N; ++k) {
                unsigned v = packed[k/4] >> (2*(k%4));
                x[k] = make_char2((v&1) ? 1 : -1, (v&2) ? 1 : -1);
            }
        } else {
            noise(gen,x);
        }
        if (transfer_run) {
            transfer(device, x, log, estimates, i, cut, mode == "shared" ? &cuts : nullptr,
                     anchor, third ? &cuts : nullptr);
            continue;
        }
        Winner first, next;
        device.run(x.data(), first);
        save(log,i,"primary",first,0);
        if (first.refined.power > cut) {
            Curve curve{};
            Positions positions{}, far12{}, far8{};
            if (fit) {
                Peak nearby[segments];
                device.nearby(first,32,nearby);
                Estimate est = estimate_curve(nearby);
                for (int s=0; s<segments; ++s) positions.add(s,nearby[s],12);
                curve = est.curve;
                estimates << i << ',' << est.used << ',' << est.fitted << ',' << curve.a
                          << ',' << curve.b << ',' << curve.c;
                if (local) for (int s=0; s<segments; ++s) {
                    estimates << ',';
                    if (positions.active & (1u<<s)) estimates << positions.delta[s];
                }
                if (reach) {
                    device.nearby(first,96,nearby);
                    for (int s=0; s<segments; ++s) {
                        far12.add(s,nearby[s],12);
                        far8.add(s,nearby[s],8);
                    }
                    estimates << ',' << far12.active << ',' << far8.active;
                    for (int s=0; s<segments; ++s) {
                        estimates << ',';
                        if (far8.active & (1u<<s)) estimates << far8.delta[s];
                    }
                }
                estimates << '\n';
            }
            for (auto m : masks) {
                const Positions& p = m == Mask::reach12 ? far12 : m == Mask::reach8 ? far8 : positions;
                const bool fallback = (m == Mask::local3 || m == Mask::local5 ||
                                       m == Mask::reach12 || m == Mask::reach8) && p.count < 4;
                device.secondary(first,fallback ? Mask::track : m,next,
                                 m == Mask::fit ? curve : Curve{},p);
                save(log,i,mask_name(m),next,0);
            }
        }
        if (i%128 == 127) log.flush();
    }
    if (data.peek()!=EOF) throw std::runtime_error("Extra track inputs");
    if (estimates.is_open()) estimates.close();
}

int main(int argc, char** argv) try {
    const std::string mode = argc >= 2 ? argv[1] : "";
    const std::string option = argc == 3 ? argv[2] : "";
    const bool anchor = option == "anchor" || option == "third";
    const bool third = option == "third" || option == "plain-third";
    if (argc > 3 || (argc == 3 && !anchor && !third) ||
        (anchor && mode != "spacing" && mode != "mixture" && mode != "gap" &&
         mode != "switch" && mode != "blind") ||
        (third && mode != "blind" && (mode != "switch" || !anchor)))
        throw std::runtime_error("Invalid search option for this mode");
    bool masked = mode == "tracks" || mode == "curves" || mode == "fit" ||
                  mode == "interruptions" || mode == "reach" || mode == "reserve" ||
                  uses_transfer_search(mode);
    if (mode != "parity" && mode != "noise" && mode != "fg" && mode != "backup" && !masked)
        throw std::runtime_error("Specify parity, noise, fg, backup, tracks, curves, fit, interruptions, reach, reserve, transfer, shared, mixture, nearby, spacing, gap, switch or blind");
    omp_set_dynamic(0);
    int nt = 0;
    #pragma omp parallel num_threads(6)
    {
        #pragma omp single
        nt = omp_get_num_threads();
    }
    if (nt != 6) throw std::runtime_error("Expected six CPU threads");
    cudaDeviceProp props;
    check(cudaGetDeviceProperties(&props, 0));
    std::fprintf(stderr, "%s, %s\n", props.name, mode.c_str());
    const auto base = coefficients(false), local = coefficients(true);
    TwoPass device(base, local);
    std::vector<char2> x(N);
    Winner a, b;
    const std::string root=mode == "shared" ? "out/transfer/" : masked ? "out/"+mode+"/" : "out/refine/";
    std::ofstream log(root+(option.empty() ? mode : option)+".csv");
    log.exceptions(std::ios::badbit | std::ios::failbit);
    log.precision(10);
    log << "id,method,coarse_tick,coarse_bin,coarse_score,fine_tick,fine_bin,fine_score,ms\n";
    if (masked) {
        tracks(device, x, log, root, mode, anchor, third);
    } else if (mode == "backup") {
        backup(device, x, log, root);
    } else if (mode == "noise") {
        for (int s=0; s<2; ++s) {
            std::mt19937 gen(260330+s);
            for (int j=0; j<4096; ++j) {
                noise(gen,x);
                device.run(x.data(), b);
                save(log, j, s ? "check" : "train", b, 0);
            }
            log.flush();
        }
    } else {
        Cpu cpu(fine);
        Peak p[fine];
        for (int i=mode=="parity" ? 0 : 52; i<(mode=="parity" ? 52 : 562); ++i) {
            auto path = root+std::to_string(i)+".bin";
            std::ifstream f(path,std::ios::binary);
            if (!f.read(reinterpret_cast<char*>(x.data()),N*sizeof(char2)) || f.peek()!=EOF)
                throw std::runtime_error("Missing or invalid input " + path);
            if (mode == "parity") {
                auto tc = median_ms(5,[&]{
                    cpu.run(x.data(),base.data(),p);
                    a=initial(p);
                    cpu.run(x.data(),local.data(),p,fine,base.data()+a.initial*N);
                    refine(a,p);
                });
                save(log,i,"cpu",a,tc);
                auto tg = median_ms(5,[&]{device.run(x.data(),b);});
                save(log,i,"gpu",b,tg);
            } else {
                device.run(x.data(), b);
                save(log,i,"gpu",b,0);
            }
        }
    }
    log.close();
} catch (const std::exception& err) {
    std::fprintf(stderr,"Refinement failed: %s\n",err.what());
    return 1;
}
