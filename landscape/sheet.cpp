// Conservative surface routing. SI units internally, mm at the Python boundary.
#include <algorithm>
#include <cmath>
#include <vector>

struct Transfer { int from, to; double rate, coefficient; };

extern "C" double sheet(int n, int outlet, double stage, double dx, double roughness,
                        double seconds, double max_dt, double safety, double relaxation,
                        const double* z, double* water, double* flow) {
    const int count = n*n;
    std::vector<double> conductance(count);
    std::vector<Transfer> edges;
    const int offset[] = {-1,1,-n,n};
    double exported = 0;
    const double duration = seconds;
    for (int i=0; i<count; ++i) water[i] *= .001;
    for (int iteration=0; seconds>0; ++iteration) {
        if (iteration >= 200000) return -1;
        edges.clear();
        std::fill(conductance.begin(),conductance.end(),0.);
        double dt = std::min(seconds,max_dt);
        for (int i=0; i<count; ++i) {
            if (water[i] == 0) continue;
            const bool inside[] = {i%n!=0,i%n!=n-1,i>=n,i<count-n};
            const double head = z[i]+water[i];
            double slope[4]={}, depth[4]={};
            for (int d=0; d<4; ++d) {
                if (!inside[d] && !(outlet && d==3)) continue;
                const int j = i+offset[d];
                const double other = inside[d] ? z[j]+water[j] : stage;
                if (head-other <= 1e-8) continue;  // Ignore head differences below 0.00001 mm.
                // The exposed part of a step in the bed cannot convey water.
                depth[d] = inside[d] ? std::min(water[i],head-z[j]) : water[i];
                slope[d] = (head-other)/(inside[d] ? dx : .5*dx);
            }
            const double sx=std::max(slope[0],slope[1]), sy=std::max(slope[2],slope[3]);
            if (sx+sy == 0) continue;
            const double norm = std::sqrt(sx*sx+sy*sy);
            const double factor = 1/(dx*roughness*std::sqrt(std::max(norm,1e-4)));
            double out = 0;
            for (int d=0; d<4; ++d) {
                if (slope[d]<=0) continue;
                const int j = inside[d] ? i+offset[d] : -1;
                const double root = std::cbrt(depth[d]);
                const double k = factor*depth[d]*root*root;
                const double rate = k*slope[d];
                edges.push_back({i,j,rate,k/(inside[d] ? dx : .5*dx)});
                out += rate;
                conductance[i] += k/(inside[d] ? dx : .5*dx);
                if (inside[d]) conductance[j] += k/dx;
            }
            if (out>0) dt = std::min(dt,safety*water[i]/out);
        }
        if (edges.empty()) break;
        // Limit the sum of coefficients incident on each free surface.
        const double largest = *std::max_element(conductance.begin(),conductance.end());
        // Nearly level pools can demand tiny steps for a full day. Allow
        // slower equilibration locally while retaining the donor water bound.
        const double floor_dt = relaxation*(duration-seconds);
        if (largest>0) dt = std::min(dt,std::max(floor_dt,safety/largest));
        if (!(dt>0) || seconds-dt==seconds) return -1;
        for (const auto& edge : edges) {
            double local = conductance[edge.from];
            if (edge.to>=0) local = std::max(local,conductance[edge.to]);
            // Do not throttle unrelated outlets of a nearly level pool.
            // At most four faces contribute at either end of this edge.
            double face_dt = dt;
            if (dt*local>safety*(1+1e-12))
                face_dt = std::min(dt,safety/(4*edge.coefficient));
            double amount = face_dt*edge.rate;
            water[edge.from] -= amount;
            flow[edge.from] += amount*1000;
            if (edge.to<0) exported += amount;
            else water[edge.to] += amount;
        }
        seconds -= dt;
    }
    for (int i=0; i<count; ++i) water[i] *= 1000;
    return exported*1000;
}
