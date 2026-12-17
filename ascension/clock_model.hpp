#pragma once
// Bounded offline search. No candidate code or mutable evaluator.
#include "recall.hpp"
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <iostream>
#include <map>
#include <numeric>
#include <random>
#include <string>
#include <stdexcept>
#include <vector>

namespace clockwork {
using recall::State;
using Symbols=std::vector<int>;
using Trace=std::vector<State>;
using RNG=std::mt19937;
using Counts=std::array<int,4>;
constexpr int width=32, budget=6;
constexpr int lags[]={3,5,7,9};

inline bool tick(int rule,int t,const Symbols& x) {
    if(!t) return true;
    if(rule==4) return x[t]!=x[t-1];
    return t%(1<<rule)==0;
}

struct Model {
    float w[3][width][width],embedding[4][width];
    int policies;
    explicit Model(RNG& rng,int rules):policies(rules) {
        auto draw=[&](){return (int(rng()%4097)-2048)/2048.f;};
        for(auto& block:w) for(auto& row:block) {
            float ss=0;
            for(auto& a:row){ a=draw(); ss+=a*a; }
            if(!(ss>0)) throw std::runtime_error("zero row");
            for(auto& a:row) a*=1.4f/std::sqrt(ss);
        }
        for(auto& row:embedding) for(auto& a:row) a=draw();
    }
    // 32 contiguous destination values per source. Unchanged blocks keep h.
    int run(int genome,const Symbols& x,Trace& out,bool force=false) const {
        if(genome<0 || genome>=policies*policies || out.size()!=x.size()) throw std::invalid_argument("shape");
        State h{};
        const int rules[]={0,genome/policies,genome%policies};
        int active=0;
        const float zeros[width]{};
        for(int t=0;t<int(x.size());t++){
            for(int b=0;b<3;b++){
                bool bypass=rules[b]==5;
                bool fire=!bypass && tick(rules[b],t,x);
                if(!fire && !force && !bypass) continue;
                float* prev=h.data()+width*b;
                const float* drive=b ? prev-width : embedding[x[t]];
                if(b && policies==6) {
                    int lag=1<<b;
                    drive=t<lag?zeros:out[t-lag].data()+(b-1)*width;
                }
                if(bypass && !force) {
                    std::copy_n(drive,width,prev);
                    continue;
                }
                float next[width];
                std::copy_n(drive,width,next);
                for(int j=0;j<width;j++)
                    for(int i=0;i<width;i++) next[i]+=prev[j]*w[b][j][i];
                for(float& v:next) v=std::tanh(v);
                if(bypass) std::copy_n(drive,width,prev);
                if(fire) std::copy_n(next,width,prev);
                ++active;
            }
            out[t]=h;
        }
        return active;
    }
};

inline Symbols sample(RNG& rng,int n) {
    Symbols x(n);
    for(auto& a:x) a=rng()%4;
    return x;
}

} // namespace clockwork
