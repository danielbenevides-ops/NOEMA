#pragma once
#include "clock_model.hpp"

namespace hybrid {
using namespace clockwork;
constexpr int methods=4;
constexpr int burn=24;
using Times=std::array<long long,methods>;
using Scores=std::array<Counts,methods>;

// Histories are causal. No target delay is supplied to this function.
void features(const Model& net,int mode,const Symbols& x,Trace& out) {
    if(mode==1) { net.run(0,x,out); return; }
    if(mode==2) net.run(35,x,out); // first recurrent block, then replace the two copies
    int depth=mode==0?96:(mode==2?16:24);
    State h{};
    for(size_t t=0;t<x.size();++t){
        std::copy_backward(h.begin(),h.begin()+depth-1,h.begin()+depth);
        h[0]=x[t]?1.f:-1.f;
        float* y=out[t].data()+(mode==2?32:0);
        std::copy_n(h.data(),depth,y);
        if(mode==0) continue;
        for(int j=0;j<depth;j++){
            y[depth+j]=h[0]*h[j];
            y[2*depth+j]=h[1]*h[j];
            y[3*depth+j]=h[0]*h[1]*h[j];
        }
    }
}

int target(const Symbols& x,size_t t,int d,int task,int shift){
    int a=x[t-shift], b=x[t-1-shift], c=x[t-d];
    switch(task){
        case 0: return c;
        case 1: return a^c;
        case 2: return a^b^c;
        default: return a?b:c;
    }
}

struct Cohort {
    RNG rng;
    Model net;
    Symbols train, test;
    Cohort(int seed):rng(seed),net(rng,6),train(sample(rng,1024+burn)),test(sample(rng,1536+burn)){
        for(auto v:{&train,&test}) for(auto& a:*v) a%=2;
    }
    Times benchmark(int seed){
        std::array<Trace,methods> ref;
        for(int m=0;m<methods;m++){
            ref[m].resize(test.size());
            features(net,m,test,ref[m]);
        }
        Trace out(test.size());
        std::array<int,methods> order{0,1,2,3};
        std::array<std::array<long long,5>,methods> ns{};
        for(int r=0;r<5;r++){
            std::shuffle(order.begin(),order.end(),rng);
            for(int m:order){
                auto start=std::chrono::steady_clock::now();
                features(net,m,test,out);
                ns[m][r]=std::chrono::duration_cast<std::chrono::nanoseconds>(
                    std::chrono::steady_clock::now()-start).count();
                if(out!=ref[m]) throw std::runtime_error("nonrepeatable state");
            }
            std::cout<<"B,"<<seed<<","<<r;
            for(auto& v:ns) std::cout<<","<<v[r];
            std::cout<<"\n";
        }
        Times med{};
        for(int m=0;m<methods;m++){
            std::sort(ns[m].begin(),ns[m].end());
            med[m]=ns[m][2];
        }
        return med;
    }

    Scores measure(int seed,int d,int shift=0) const {
        Scores scores{};
        Symbols a(train.size()-burn), b(test.size()-burn);
        auto labels=[&](const Symbols& x,Symbols& packed){
            for(size_t t=burn;t<x.size();t++)
                for(int j=0;j<4;j++) packed[t-burn]|=target(x,t,d,j,shift)<<j;
        };
        labels(train,a); labels(test,b);
        for(int m=0;m<methods;m++){
            Trace u(train.size()),v(test.size());
            features(net,m,train,u); features(net,m,test,v);
            u.erase(u.begin(),u.begin()+burn); v.erase(v.begin(),v.begin()+burn);
            scores[m]=recall::evaluate(u,a,v,b,{0,0,0,0},
                [](const Symbols& z,size_t t,int j){ return (z[t]>>j)&1; },2);
        }
        std::cout<<(shift?"X,":"A,")<<seed<<","<<d;
        for(auto& row:scores) for(int v:row) std::cout<<","<<v;
        std::cout<<"\n";
        return scores;
    }
};

void trial(int seed){
    Cohort validation(seed);
    auto time=validation.benchmark(seed);
    auto a=validation.measure(seed,3), b=validation.measure(seed,7);
    std::cout<<"S,"<<seed;
    for(int j=0;j<4;j++){
        int top=0, winner=-1;
        for(int m=0;m<methods;m++) top=std::max(top,a[m][j]+b[m][j]);
        for(int m=0;m<methods;m++)
            if((top-a[m][j]-b[m][j])*100<=3072 && (winner<0 || time[m]<time[winner]))
                winner=m;
        std::cout<<","<<winner;
    }
    std::cout<<"\n";
    Cohort held(seed+100);
    held.benchmark(seed+100);
    for(int d:{5,11,19}) held.measure(seed+100,d);
    Cohort shifted(seed+200);
    for(int d:{5,11,19}) shifted.measure(seed+200,d,2);
}
}
