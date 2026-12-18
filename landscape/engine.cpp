// State layout: three contiguous planes, surface water, soil water, plants.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <utility>

namespace {
struct Stepper {
    int n, cells;
    double inv_area, rain, alpha, bare, k2, uptake, k1, loss, conversion,
           mortality, surface, soil, spread, fixed;
    double *old, *next, *stats;
    double max_p, min_w;
    const double *pattern;

    double lap(const double *v, int i, int x, int up, int down) const {
        return v[up+x]+v[down+x]+v[x ? i-1 : i+n-1]
             + v[x+1<n ? i+1 : i+1-n]-4*v[i];
    }

    int advance(double dt, int depth=0) {
        double limit = std::max({4*surface*inv_area+(fixed<0 ? alpha : fixed),
            4*soil*inv_area+loss+uptake*max_p/(k1+min_w),
            4*spread*inv_area+mortality});
        if (dt*limit > .9) {
            if (depth>=20) return 1;
            int err=advance(dt/2,depth+1);
            return err ? err : advance(dt/2,depth+1);
        }
        const double *o=old, *w=o+cells, *p=w+cells;
        double totals[7]={};
        max_p=0;
        min_w=INFINITY;
        for (int y=0; y<n; ++y) {
            int up=((y+n-1)%n)*n, down=((y+1)%n)*n;
            double row[7]={};
            for (int x=0; x<n; ++x) {
                int i=y*n+x;
                double a=fixed<0 ? alpha*(p[i]+k2*bare)/(p[i]+k2) : fixed;
                double inf=a*o[i], use=uptake*p[i]*w[i]/(w[i]+k1);
                double drain=loss*w[i], grow=conversion*use, die=mortality*p[i];
                double input = pattern ? rain*pattern[i] : rain;
                double O=o[i]+dt*(input-inf+surface*inv_area*lap(o,i,x,up,down));
                double W=w[i]+dt*(inf-use-drain+soil*inv_area*lap(w,i,x,up,down));
                double P=p[i]+dt*(grow-die+spread*inv_area*lap(p,i,x,up,down));
                if (!(O>=0 && W>=0 && P>=0 && std::isfinite(O+W+P))) return 2;
                next[i]=O; next[i+cells]=W; next[i+2*cells]=P;
                min_w=std::min(min_w,W);
                max_p=std::max(max_p,P);
                row[0]+=inf; row[1]+=use; row[2]+=drain;
                row[3]+=grow; row[4]+=die;
                row[5]+=(O-o[i])+(W-w[i])-dt*(input-use-drain);
                row[6]+=P-p[i]-dt*(grow-die);
            }
            for(int j=0;j<7;j++) totals[j]+=row[j];
        }
        stats[0]+=dt*rain;
        for(int j=0;j<5;j++) stats[j+1]+=totals[j]*dt/cells;
        for(int j=5;j<7;j++){
            double err=std::abs(totals[j]/cells);
            if (!(err<1e-10)) return 3;
            stats[j+1]=std::max(stats[j+1],err);
        }
        stats[8]++;
        std::swap(old,next);
        return 0;
    }
};
}

// Python validates dimensions, rates and disjoint contiguous buffers.
// Return the active buffer index, or a negative error code.
extern "C" int evolve_v2(int n, int count, double dt, double *data, double *scratch,
                      const double *cfg, double *stats, const double *pattern) {
    Stepper s{n,n*n,1/(cfg[0]*cfg[0]),cfg[1],cfg[2],cfg[3],cfg[4],cfg[5],
              cfg[6],cfg[7],cfg[8],cfg[9],cfg[10],cfg[11],cfg[12],cfg[13],
              data,scratch,stats,0,INFINITY,pattern};
    for(int i=0;i<s.cells;i++){
        s.max_p=std::max(s.max_p,data[i+2*s.cells]);
        s.min_w=std::min(s.min_w,data[i+s.cells]);
    }
    for(int k=0;k<count;k++){
        int err=s.advance(dt);
        if(err) return -err;
    }
    return s.old==scratch;
}
