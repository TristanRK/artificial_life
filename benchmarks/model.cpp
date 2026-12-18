#include <algorithm>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <vector>
using namespace std;
int main(int argc,char** argv){
    int n=atoi(argv[1]), a=atoi(argv[2]), steps=atoi(argv[3]), size=n*n;
    for(int run=0;run<4;run++){
        vector<double> w(size), next(size), grass(size,1.0), energy(a,10);
        vector<int> pos(a), count(size);
        for(int i=0;i<size;i++) w[i]=i%17;
        for(int j=0;j<a;j++) pos[j]=(j*7919LL+j%13)%size;
        long long pairs=0;
        auto start=chrono::steady_clock::now();
        for(int t=0;t<steps;t++){
            for(int i=0;i<size;i++){
                int up=i<n?i+size-n:i-n, down=i>=size-n?i+n-size:i+n;
                int left=i%n?i-1:i+n-1, right=i%n==n-1?i-n+1:i+1;
                double m=.5*w[i]+.125*(w[up]+w[down]+w[left]+w[right])+(t%5==0);
                next[i]=.95*m;
                grass[i]=.97*grass[i]+.02*m;
            }
            w.swap(next);
            fill(count.begin(),count.end(),0);
            for(int j=0;j<a;j++){
                int p=pos[j], q=(p+n)%size;
                if(grass[q]>grass[p]) pos[j]=p=q;
                double bite=min(.1,grass[p]);
                grass[p]-=bite;
                energy[j]+=bite-.05;
                pairs+=count[p]++;
            }
        }
        double elapsed=chrono::duration<double>(chrono::steady_clock::now()-start).count();
        double sum=0;
        for(int i=0;i<size;i++) sum+=(1+i%31)*(w[i]+3*grass[i]);
        for(int j=0;j<a;j++) sum+=(1+j%19)*(energy[j]+pos[j]);
        printf("%.9g %.17g %lld\n",elapsed,sum,pairs);
    }
}
