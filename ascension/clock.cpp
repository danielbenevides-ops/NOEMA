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

bool tick(int rule,int t,const Symbols& x) {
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

Symbols sample(RNG& rng,int n) {
    Symbols x(n);
    for(auto& a:x) a=rng()%4;
    return x;
}

struct Result { Counts hits; int active; };

double score(Result r,Result base,int n) {
    for(int j:{0,1})
        if(100*(base.hits[j]-r.hits[j])>n-lags[j]) return -1e6;
    return 50.*(double(r.hits[2])/(n-7)+double(r.hits[3])/(n-9))
           -5.*r.active/(3*n);
}

template<class Eval>
int search(Eval eval,RNG rng,bool local,Symbols& history,int policies) {
    history={0};
    for(int step=0;step<budget;step++) {
        auto ranked=history;
        std::stable_sort(ranked.begin(),ranked.end(),[&](int a,int b){return eval(a)>eval(b);});
        Symbols choices;
        for(int p:ranked){
            for(int c=0;c<policies*policies;c++) {
                if(std::find(history.begin(),history.end(),c)!=history.end()) continue;
                if(!local || c/policies==p/policies || c%policies==p%policies) choices.push_back(c);
            }
            if(!choices.empty()) break;
        }
        int c=choices[std::uniform_int_distribution<int>(0,int(choices.size())-1)(rng)];
        eval(c);
        history.push_back(c);
    }
    return *std::max_element(history.begin(),history.end(),[&](int a,int b){return eval(a)<eval(b);});
}

// A direct finite-history control. Retain the latest 24 four-way symbols.
void history(const Symbols& x,Trace& out) {
    State h{};
    for(size_t t=0;t<x.size();t++) {
        std::copy_backward(h.begin(),h.end()-4,h.end());
        std::fill_n(h.begin(),4,0.f);
        h[x[t]]=1.f;
        out[t]=h;
    }
}

template<int N>
void trial(int seed) {
    constexpr int policies=N==5?5:6;
    RNG rng(seed);
    Model model(rng,policies);
    auto train=sample(rng,768), valid=sample(rng,768);
    std::map<int,Trace> fitted;
    std::map<int,Result> records;
    auto evaluate=[&](int c) {
        if(!records.count(c)) {
            Trace& a=fitted[c];
            a.resize(train.size());
            model.run(c,train,a);
            Trace b(valid.size());
            int work=model.run(c,valid,b);
            records[c]={recall::correct(a,train,b,valid),work};
        }
        return score(records.at(c),records.at(0),valid.size());
    };
    evaluate(0);
    Symbols local,random;
    int left=search(evaluate,RNG(seed+2000),true,local,policies);
    int right=search(evaluate,RNG(seed+3000),false,random,policies);
    std::array<int,N> selected{};
    if constexpr(N==5) selected={0,7,24,left,right};
    else selected={0,8,35,left,right,36,37};
    Model immediate=model;
    immediate.policies=5;
    for(int c:selected) {
        if(c<36) evaluate(c);
        else {
            fitted[c].resize(train.size());
            if(c==36) immediate.run(0,train,fitted[c]);
            else history(train,fitted[c]);
        }
    }
    std::cout<<"V,"<<seed;
    for(auto [c,r]:records) {
        std::cout<<","<<c<<":"<<r.active;
        for(int v:r.hits) std::cout<<":"<<v;
    }
    std::cout<<"\n";
    for(auto& log:{local,random}){
        std::cout<<"P,"<<seed;
        for(int c:log) std::cout<<","<<c;
        std::cout<<"\n";
    }
    auto test=sample(rng,1536);
    Trace out(test.size()), check(test.size());
    auto apply=[&](int c,Trace& target,bool force=false) {
        if(c==37) { history(test,target); return 0; }
        if(c==36) return immediate.run(0,test,target,force);
        return model.run(c,test,target,force);
    };
    std::array<Trace,N> expected;
    for(int k=0;k<N;k++){
        int c=selected[k];
        int active=apply(c,out);
        int full=apply(c,check,true);
        if(full!=(c==37?0:4608) || out!=check) throw std::runtime_error("hold mismatch");
        expected[k]=out;
        auto hits=recall::correct(fitted.at(c),train,out,test);
        std::cout<<"T,"<<seed<<","<<k<<","<<c<<","<<active;
        for(int v:hits) std::cout<<","<<v;
        std::cout<<"\n";
    }
    std::array<int,N> order{};
    std::iota(order.begin(),order.end(),0);
    for(int r=0;r<5;r++){
        std::shuffle(order.begin(),order.end(),rng);
        std::array<long long,N> us{};
        for(int k:order){
            auto start=std::chrono::steady_clock::now();
            apply(selected[k],out);
            us[k]=std::chrono::duration_cast<std::chrono::microseconds>(
                std::chrono::steady_clock::now()-start).count();
            if(out!=expected[k]) throw std::runtime_error("replay mismatch");
        }
        std::cout<<"B,"<<seed<<","<<r;
        for(auto v:us) std::cout<<","<<v;
        std::cout<<"\n";
    }
}
}
int main(int argc,char** argv){
    if(argc==1) for(int seed=1200;seed<1212;seed++) clockwork::trial<5>(seed);
    else if(argc==2 && std::string(argv[1])=="--delayed")
        for(int seed=1300;seed<1312;seed++) clockwork::trial<7>(seed);
    else return 2;
}
