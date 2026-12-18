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

template<bool cached> bool perfect(const Case& c) {
    using Word = uint32_t;
    struct Instruction { Byte op, dst, src; };
    array<Instruction,8> table{};
    if constexpr (cached) {
        for (int i=0; i<8; ++i)
            table[i]={Byte(c.code[3*i]%6),Byte(c.code[3*i+1]%8),Byte(c.code[3*i+2]%8)};
    }
    unsigned errors = 0;
    for (unsigned x=0; x<256; ++x) for (unsigned y=0; y<256; ++y) {
        Word r[8] = {Byte(x),Byte(y),0,1,0,0,0,0};
        for (int i=0; i<24; i+=3) {
            Word& a = r[cached ? table[i/3].dst : c.code[i+1]%8];
            Word b = r[cached ? table[i/3].src : c.code[i+2]%8];
            switch (cached ? table[i/3].op : c.code[i]%6) {
                case 0: a+=b; break;
                case 1: a^=b; break;
                case 2: a*=b; break;
                case 3: a=b; break;
                case 4: a-=b; break;
                case 5: a&=b; break;
            }
        }
        unsigned v = c.task==0 ? (x+1)*(y+1)-1 :
                     c.task==1 ? x*x+2*x*y+y*y : ((x*y)^(x+y));
        errors += Byte(r[0])!=Byte(v);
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
    for (int seed=80; seed<92; ++seed) {
        auto trials=rows;
        shuffle(trials.begin(),trials.end(),mt19937(seed));
        for (int j=0; j<2; ++j) {
            bool useCache=(seed+j)%2;
            int hits[3]={}, mismatches=0;
            auto cpu=std::clock();
            auto start=chrono::steady_clock::now();
            for (auto& t:trials) {
                bool ok=useCache ? perfect<true>(t) : perfect<false>(t);
                hits[t.task]+=ok;
                mismatches+=ok!=t.expected;
            }
            auto ns=chrono::duration_cast<chrono::nanoseconds>(chrono::steady_clock::now()-start);
            cout<<(useCache?"cached":"inline")<<" "<<seed<<" "<<hits[0]<<" "<<hits[1]<<" "<<hits[2]<<" "<<mismatches<<" "<<ns.count()<<" "<<(std::clock()-cpu)<<endl;
            if (mismatches) return 4;
        }
    }
}
