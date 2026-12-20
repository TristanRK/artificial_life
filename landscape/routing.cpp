// One simulated day. All fluxes and surface depth are in mm.
// The Python bridge validates arrays and bounds before entering this loop.
#include <algorithm>
#include <vector>

extern "C" double route(int n, int steps, int open_south, double stage,
                        const double* z, double* water, double* flow) {
    std::vector<double> next(n*n);
    double exported = 0;
    const int offsets[] = {-1,1,-n,n};
    for (int step=0; step<steps; ++step) {
        std::fill(next.begin(),next.end(),0.);
        for (int i=0; i<n*n; ++i) {
            if (water[i] == 0) continue;
            const double head = z[i]*1000+water[i];
            const bool inside[] = {i%n!=0,i%n!=n-1,i>=n,i<n*(n-1)};
            double drops[4], sum = 0;
            for (int d=0; d<4; ++d) {
                int j = i+offsets[d];
                double other = inside[d] ? z[j]*1000+water[j] :
                               (open_south && d==3 ? stage*1000 : head);
                drops[d] = std::max(0.,head-other);
                sum += drops[d];
            }
            // Total transfer is limited by both head differences and supply.
            double out = std::min(6*sum,12*water[i])/steps;
            next[i] += water[i]-out;
            if (sum == 0) continue;
            flow[i] += out;
            for (int d=0; d<4; ++d) {
                if (drops[d]==0) continue;
                double amount = out*(drops[d]/sum);
                if (inside[d]) next[i+offsets[d]] += amount;
                else exported += amount;
            }
        }
        std::copy(next.begin(),next.end(),water);
    }
    return exported;
}
