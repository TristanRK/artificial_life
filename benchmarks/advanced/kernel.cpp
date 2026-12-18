#include <algorithm>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <thread>
#include <vector>
using namespace std;
using I = long long;

I evaluate(I i, I n, const vector<I>& water, bool animals, I t) {
    I up = (i+n*n-n)%(n*n), down = (i+n)%(n*n);
    I soil = i%3+1;
    I wet = (6*water[i]+water[up]+water[down])/8 + min(soil*3,t%13);
    I available = max(0LL,wet-3);
    I nutrient = i%23+1;
    I growth = min(available/4,nutrient);
    I value = available-growth+17*growth+31*(nutrient-growth);
    if (!animals) return value;
    I species = i%5, age = (i+t)%120, radius = species%3+1;
    I target = (i+radius*n)%(n*n);
    I velocity = water[target]>water[i] ? 1 : -1;
    I position = (i+velocity*n+n*n)%(n*n);
    I energy = i%80+min(growth,species+2)-species-1;
    if (energy<=0 || age>=115) return 0;
    I fertile = age>20 && energy>55;
    return position+energy*13+fertile*97+value;
}

int main(int argc,char** argv) {
    I n=atoll(argv[1]), threads=atoll(argv[2]), animals=atoll(argv[3]);
    I size=n*n, steps=max(4LL,4000000/size);
    vector<I> w(size), out(size);
    for(I i=0;i<size;i++) w[i]=(i*7919+i%13)%101;
    for(int run=0;run<6;run++){
        auto start=chrono::steady_clock::now();
        auto work=[&](I k){
            for(I i=k*size/threads;i<(k+1)*size/threads;i++){
                I total=0;
                for(I t=0;t<steps;t++) total+=evaluate(i,n,w,animals,t);
                out[i]=total;
            }
        };
        vector<thread> pool;
        for(I k=1;k<threads;k++) pool.emplace_back(work,k);
        work(0);
        for(auto& th:pool) th.join();
        double seconds=chrono::duration<double>(chrono::steady_clock::now()-start).count();
        I sum=0;
        for(I i=0;i<size;i++) sum+=(i%29+1)*out[i];
        printf("%.10g %lld\n",seconds,sum);
    }
}
