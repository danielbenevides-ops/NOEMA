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

template<bool prune> bool perfect(const Case& c) {
    auto p=compilePlan<prune>(c);
    unsigned errors=0;
    for (unsigned x=0; x<256; ++x) for (unsigned y=0; y<256; ++y) {
        unsigned v = c.task==0 ? (x+1)*(y+1)-1 :
                     c.task==1 ? x*x+2*x*y+y*y : ((x*y)^(x+y));
        errors += Byte(run<prune>(p,x,y))!=Byte(v);
    }
    return errors==0;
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
    for (int seed=92; seed<104; ++seed) {
        auto trials=rows;
        shuffle(trials.begin(),trials.end(),mt19937(seed));
        for (int j=0; j<2; ++j) {
            bool pruned=(seed+j)%2;
            int hits[3]={}, mismatches=0;
            auto cpu=std::clock();
            auto start=chrono::steady_clock::now();
            for (auto& t:trials) {
                bool ok=pruned ? perfect<true>(t) : perfect<false>(t);
                hits[t.task]+=ok;
                mismatches+=ok!=t.expected;
            }
            auto ns=chrono::duration_cast<chrono::nanoseconds>(chrono::steady_clock::now()-start);
            cout<<(pruned?"pruned":"full")<<" "<<seed<<" "<<hits[0]<<" "<<hits[1]<<" "<<hits[2]<<" "<<mismatches<<" "<<ns.count()<<" "<<(std::clock()-cpu)<<endl;
            if (mismatches) return 4;
        }
    }
}
