#include <ctime>
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <random>
#include <vector>
using namespace std;
using Byte = uint8_t;
struct Case { int task, expected; array<Byte,24> code; };


struct Instruction { Byte op, dst, src; };
struct Plan { array<Instruction,8> code; int first; };

template<bool prune> Plan compilePlan(const Case& c) {
    Plan p{};
    p.first=8;
    unsigned live=1;
    for (int i=21; i>=0; i-=3) {
        Byte dst=c.code[i+1]%8, src=c.code[i+2]%8;
        if (prune && !(live & (1u<<dst))) continue;
        live |= 1u<<src;
        p.code[--p.first]={Byte(c.code[i]%6),dst,src};
    }
    return p;
}

template<bool prune> uint32_t run(const Plan& p, unsigned x, unsigned y) {
    uint32_t r[8]={x,y,0,1,0,0,0,0};
    for (int i=prune?p.first:0; i<8; ++i) {
        auto ins=p.code[i];
        auto& a=r[ins.dst];
        auto b=r[ins.src];
        switch(ins.op) {
            case 0: a+=b; break;
            case 1: a^=b; break;
            case 2: a*=b; break;
            case 3: a=b; break;
            case 4: a-=b; break;
            case 5: a&=b; break;
        }
    }
    return r[0];
}

array<pair<unsigned,unsigned>,64> inputs;
template<bool prune> unsigned score(const Case& c) {
    auto p=compilePlan<prune>(c);
    unsigned errors=0;
    for (auto [x,y]:inputs) {
        unsigned v = c.task==0 ? (x+1)*(y+1)-1 :
                     c.task==1 ? x*x+2*x*y+y*y : ((x*y)^(x+y));
        errors += __builtin_popcount((run<prune>(p,x,y)^v)&255u);
    }
    return 512-errors;
}

int main() {
    vector<Case> rows;
    Case c;
    while (cin>>c.task>>c.expected) {
        if (c.task<0 || c.task>2) return 1;
        for (auto& b:c.code) {
            unsigned v;
            if (!(cin>>v) || v>255) return 2;
            b=Byte(v);
        }
        rows.push_back(c);
    }
    if (rows.size()!=478) return 3;
    // Dropping every non-output write would miss the dependency on r2.
    Case probe{0,0,{3,2,1, 0,0,2}};
    for (int i=6;i<24;i+=3) probe.code[i+1]=7;
    if (run<true>(compilePlan<true>(probe),2,3)!=5) return 5;
    int hist[9]={};
    for (const auto& t:rows) {
        auto a=compilePlan<false>(t), b=compilePlan<true>(t);
        ++hist[8-b.first];
        for (unsigned x=0;x<256;++x) for (unsigned y=0;y<256;++y)
            if (run<false>(a,x,y)!=run<true>(b,x,y)) return 6;
    }
    cout<<"kept0to8";
    for (int n:hist) cout<<" "<<n;
    cout<<endl;
    for (int seed=104; seed<116; ++seed) {
        mt19937 gen(seed);
        for (auto& t:inputs) t={gen()%16,gen()%16};
        for (const auto& t:rows) if (score<true>(t)!=score<false>(t)) return 7;
        auto trials=rows;
        shuffle(trials.begin(),trials.end(),mt19937(seed));
        vector<Case> batch;
        for (int k=0;k<256;++k) batch.insert(batch.end(),trials.begin(),trials.end());
        for (int j=0; j<2; ++j) {
            bool pruned=(seed+j)%2;
            int hits[3]={};
            auto cpu=std::clock();
            auto start=chrono::steady_clock::now();
            for (const auto& t:batch)
                hits[t.task]+=pruned ? score<true>(t) : score<false>(t);
            auto ns=chrono::duration_cast<chrono::nanoseconds>(chrono::steady_clock::now()-start);
            cout<<(pruned?"pruned":"full")<<" "<<seed<<" "<<hits[0]<<" "<<hits[1]<<" "<<hits[2]<<" "<<ns.count()<<" "<<(std::clock()-cpu)<<endl;

        }
    }
}
