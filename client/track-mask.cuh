// F37–38. Predict the residual path of a reported peak in a trial spectrum.
#pragma once

enum class Mask { fixed, narrow, sweep, track, wide, fit, local3, local5, reach12, reach8, pair };
struct Curve { double a, b, c; };
struct Positions {
    unsigned active;
    int delta[segments];
    int count;
    void add(int s, Peak p, float minimum) {
        if (p.power <= minimum) return;
        active |= 1u<<s;
        delta[s] = p.bin;
        ++count;
    }
};
struct Guard { Mask mode; int bin, tick; Curve curve; Positions positions; int other_bin = 0, other_tick = 0; };

const char* mask_name(Mask mode) {
    switch (mode) {
        case Mask::fixed: return "fixed";
        case Mask::narrow: return "narrow";
        case Mask::sweep: return "sweep";
        case Mask::track: return "track";
        case Mask::wide: return "wide";
        case Mask::fit: return "fit";
        case Mask::local3: return "local3";
        case Mask::local5: return "local5";
        case Mask::reach12: return "reach12";
        case Mask::reach8: return "reach8";
        case Mask::pair: return "pair";
    }
    throw std::invalid_argument("Unknown mask");
}

__device__ Peak masked_sum(const float2* data, int bin, Guard guard, int trial) {
    const int delta = (bin-guard.bin+L+L/2)%L-L/2;
    const Peak empty{-1,bin};
    if (guard.mode == Mask::fixed || guard.mode == Mask::narrow)
        return abs(delta) <= (guard.mode == Mask::fixed ? 160 : 3) ? empty : sum_bin(data,bin);
    // A tick is 0.00125 Hz/s. Express travel in FFT bins per half segment.
    const double step = (guard.tick-trial)*.00125*(L/rate)*(L/rate)/2;
    if (guard.mode == Mask::pair) {
        // F72. Keep only segments clear of both measured straight tracks.
        const int other = (bin-guard.other_bin+L+L/2)%L-L/2;
        const double step2 = (guard.other_tick-trial)*.00125*(L/rate)*(L/rate)/2;
        if (abs(delta) > 3+segments*fabs(step) && abs(other) > 3+segments*fabs(step2))
            return sum_bin(data, bin);
        float total = 0;
        int used = 0;
        for (int s=0; s<segments; ++s) {
            const double u = 2*s+1-segments;
            if (fabs(delta-u*step) <= 3+fabs(step) || fabs(other-u*step2) <= 3+fabs(step2))
                continue;
            float2 z = data[s*L+bin];
            total += z.x*z.x+z.y*z.y;
            ++used;
        }
        return used ? Peak{total/L,bin} : empty;
    }
    const Curve p = guard.curve;
    const bool reach = guard.mode == Mask::reach12 || guard.mode == Mask::reach8;
    const bool local = guard.mode == Mask::local3 || guard.mode == Mask::local5 || reach;
    const double margin = guard.mode == Mask::wide ? 20 : (guard.mode == Mask::local5 || reach) ? 5 : 3;
    const double range = margin + segments*fabs(step) + fabs(p.a) + fabs(p.b)
                         + fabs(p.c)*(1.+1./(segments*segments)) + (reach ? 96 : local ? 32 : 0);
    if (abs(delta) > range) return sum_bin(data,bin);
    if (guard.mode == Mask::sweep) return empty;
    float sum = 0;
    int used = 0;
    for (int s=0; s<segments; ++s) {
        // Normalised midpoint u, half-width h. The chord joining the
        // quadratic's endpoints deviates by at most |c| h^2 inside.
        const double h = 1./segments;
        const double u = (2*s+1-segments)*h;
        const double mid = (2*s+1-segments)*step + p.a + p.b*u + p.c*(u*u+h*h);
        const double half = fabs(step + (p.b+2*p.c*u)*h);
        // For a local guard the measured offset is relative to the primary
        // drift correction. A segment without evidence keeps all its power.
        if (local) {
            if ((guard.positions.active & (1u<<s)) &&
                fabs(delta-mid-guard.positions.delta[s]) <= margin+half) continue;
        } else if (fabs(delta-mid) <= margin+half+fabs(p.c)*h*h) continue;
        float2 z = data[s*L+bin];
        sum += z.x*z.x + z.y*z.y;
        ++used;
    }
    return used ? Peak{sum/L,bin} : empty;
}

__global__ void masked_max(const float2* data, Peak* output, Guard guard, const Winner* base) {
    int bin = blockIdx.x*threads+threadIdx.x;
    int i = int(blockIdx.y);
    int tick = base ? (base->initial-10)*16 + offset(i) : (i-10)*16;
    reduce(masked_sum(data+i*N,bin,guard,tick),output+i*tiles+blockIdx.x);
}
