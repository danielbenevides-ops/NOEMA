#include <numeric>
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <iostream>
#include <random>
using namespace std;
using Bits = array<int,6>;
struct Sample { Bits x, observed, clean; };
using Stream = array<Sample,4000>;
Stream generate(int seed,int period,int noise) {
    mt19937 g(seed);
    Bits p{0,1,2,3,4,5};
    Stream s;
    for(int t=0;t<4000;t++){
        if(t%period==0) shuffle(p.begin(),p.end(),g);
        auto &a=s[t];
        for(auto &v:a.x) v=g()%2;
        for(int i=0;i<6;i++){
            a.clean[i]=a.x[p[i]];
            a.observed[i]=a.clean[i]^(int(g()%100)<noise);
        }
    }
    return s;
}
enum Mode {full,sparse,rotating,leak,denseLeak,reset,adaptive,local,guard,guardDense,matched,COUNT};
const char* names[]={"full","sparse","rotating","leak","denseLeak","reset","adaptive","local","guard","guardDense","matched"};
struct Node {
    Bits w{};
    int debt=0;
    int best() const { return max_element(w.begin(),w.end())-w.begin(); }
};
struct Stats {int hits=0,updates=0,decays=0,resets=0;};
template<Mode M> Stats trial(const Stream& s){
    Node net[6]{};
    Stats r;
    int alarm=0, age=0, rate=300;
    for(int t=0;t<4000;t++){
        const auto &a=s[t];
        Bits b;
        int errors=0;
        for(int i=0;i<6;i++){
            b[i]=net[i].best();
            errors+=a.x[b[i]]!=a.observed[i];
            if(t>=100) r.hits+=a.x[b[i]]==a.clean[i];
        }
        bool shift=false;
        if constexpr(M==reset || M==adaptive){
            // Rate in thousandths. Ignore early errors while learning a mapping.
            if(age>=24){
                alarm=max(0,alarm+1000*errors-6*rate-420);
                shift=alarm>=9000;
                if(!alarm) rate+=(errors*1000/6-rate)/128;
                rate=clamp(rate,100,300);
            }
            if(shift) age=alarm=0;
            age++;
        }
        if constexpr(M==guard || M==guardDense || M==matched){
            if(age>=24){
                alarm=max(0,alarm+1000*errors-6*rate-480);
                shift=alarm>=9000;
                // Include high-error samples; updating only at zero biased v1.
                rate=clamp(rate+(errors*1000/6-rate)/96,100,320);
            }
            if(shift) age=alarm=0;
            age++;
        }
        for(int i=0;i<6;i++){
            auto &n=net[i];
            int j=b[i], probe=(t+i)%6;
            bool miss=a.x[j]!=a.observed[i];
            if constexpr(M==local || M==adaptive){
                n.debt=max(0,n.debt+(miss?2:-1));
                if constexpr(M==local) shift=n.debt>=12;
            }
            if(shift){
                n=Node{};
                r.resets++;
            }
            auto update=[&](int k){
                n.w[k]=clamp(n.w[k]+(a.x[k]==a.observed[i]?1:-1),-16,16);
                r.updates++;
            };
            if constexpr(M==rotating){update(probe);update((probe+3)%6);}
            else if(M==matched || M==guardDense || (M==guard && (age<=24 || n.w[j]<8)) || M==full || M==denseLeak || M==reset ||
                    ((M==adaptive || M==local) && (shift || n.w[j]<8 || n.debt>=5))){
                for(int k=0;k<6;k++) update(k);
            } else {
                update(j);
                if(probe!=j && (M==sparse || M==leak || n.debt>=2)) update(probe);
            }
            if((M==denseLeak || M==leak || M==guardDense) && t%8==0){
                for(int &v:n.w) v=v*3/4;
                r.decays+=6;
            }
        }
    }
    return r;
}
int main(int argc,char**argv){
    if(argc!=4) return 2;
    int first=stoi(argv[1]), count=stoi(argv[2]), reps=stoi(argv[3]);
    Stats (*fn[])(const Stream&)={trial<full>,trial<sparse>,trial<rotating>,trial<leak>,
        trial<denseLeak>,trial<reset>,trial<adaptive>,trial<local>,trial<guard>,trial<guardDense>,trial<matched>};
    mt19937 order(7331);
    cout<<"period,noise,seed,rep,mode,hits,updates,decays,resets,ns\n";
    for(int period:{100,1000}) for(int noise:{10,30})
    for(int seed=first;seed<first+count;seed++){
        auto s=generate(seed,period,noise);
        array<int,COUNT> ids{};
        iota(ids.begin(),ids.end(),0);
        for(int rep=0;rep<reps;rep++){
            shuffle(ids.begin(),ids.end(),order);
            for(int m:ids){
                auto start=chrono::steady_clock::now();
                auto r=fn[m](s);
                auto ns=chrono::duration_cast<chrono::nanoseconds>(chrono::steady_clock::now()-start).count();
                assert(r.updates>=24000 && r.updates<=144000);
                cout<<period<<','<<noise<<','<<seed<<','<<rep<<','<<names[m]<<','<<r.hits
                    <<','<<r.updates<<','<<r.decays<<','<<r.resets<<','<<ns<<'\n';
            }
        }
    }
}