// F42. Estimate curvature from the first winner's spectra before reusing them.
#pragma once

__global__ void nearby_peaks(const float2* spectrum, int centre, int radius, Peak* output) {
    const int delta = int(threadIdx.x)-radius;
    Peak p{-1, delta};
    if (delta <= radius) {
        float2 z = spectrum[blockIdx.x*L + (centre+delta+L)%L];
        p.power = (z.x*z.x + z.y*z.y)/L;
    }
    reduce(p, output+blockIdx.x);
}

struct Estimate { Curve curve; int used; bool fitted; };

Estimate estimate_curve(const Peak* peaks) {
    // Normal equations for offsets in bins against 1, u and u^2.
    double a[3][4] = {};
    int used = 0;
    bool early = false, late = false;
    for (int s=0; s<segments; ++s) {
        if (peaks[s].power <= 12) continue;
        ++used;
        early |= s < segments/4;
        late |= s >= 3*segments/4;
        double u = (2*s+1-segments)/double(segments);
        double v[] = {1., u, u*u, double(peaks[s].bin)};
        for (int i=0; i<3; ++i)
            for (int j=0; j<4; ++j) a[i][j] += v[i]*v[j];
    }
    const Estimate fallback{{}, used, false};
    if (used < 8 || !early || !late) return fallback;
    // Distinct, well-spaced segment times make the normal matrix positive definite.
    for (int k=0; k<3; ++k) {
        double pivot = a[k][k];
        if (!(pivot > 1e-10)) return fallback;
        for (int j=k; j<4; ++j) a[k][j] /= pivot;
        for (int i=0; i<3; ++i) {
            if (i == k) continue;
            double scale = a[i][k];
            for (int j=k; j<4; ++j) a[i][j] -= scale*a[k][j];
        }
    }
    for (int i=0; i<3; ++i) if (!(std::abs(a[i][3]) <= 64)) return fallback;
    return {{a[0][3], a[1][3], a[2][3]}, used, true};
}
