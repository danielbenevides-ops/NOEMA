#include <cstdint>
#include "hybrid_model.hpp"

namespace learned {
using namespace hybrid;
constexpr int rows=1024, historySize=24, warm=32;
using Bits=std::array<uint64_t,rows/64>;
struct Term { int a,b,c,score; };

// Only training symbols and labels enter this operation. No lag or shift input.
std::vector<Term> fit(const Symbols& train,const Symbols& labels) {
    if(train.size()!=warm+rows || labels.size()!=rows) throw std::invalid_argument("training size");
    std::array<Bits,historySize+1> x{};
    std::array<Bits,4> y{};
    for(int t=0;t<rows;t++){
        uint64_t mask=uint64_t(1)<<(t%64);
        for(int j=0;j<historySize;j++) if(train[t+warm-j]) x[j][t/64]|=mask;
        for(int j=0;j<4;j++) if((labels[t]>>j)&1) y[j][t/64]|=mask;
    }
    std::vector<Term> terms;
    // Index 24 is a zero bit, so the last choice is a pair.
    for(int a=0;a<24;a++) for(int b=a+1;b<24;b++) for(int c=b+1;c<=24;c++){
        int score=0;
        for(int j=0;j<4;j++){
            int errors=0;
            for(int k=0;k<rows/64;k++)
                errors+=__builtin_popcountll(x[a][k]^x[b][k]^x[c][k]^y[j][k]);
            score=std::max(score,std::abs(rows-2*errors));
        }
        terms.push_back({a,b,c,score});
    }
    std::stable_sort(terms.begin(),terms.end(),[](Term a,Term b){return a.score>b.score;});
    terms.resize(71);
    return terms;
}

void encode(const Symbols& x,const std::vector<Term>& terms,Trace& out){
    for(size_t t=warm;t<x.size();t++) {
        auto& v=out[t-warm];
        for(int j=0;j<24;j++) v[j]=x[t-j]?-1.f:1.f;
        v[24]=1;
        int col=25;
        for(auto k:terms) v[col++]=v[k.a]*v[k.b]*v[k.c];
    }
}

Symbols labels(const Symbols& x,int d,int shift){
    Symbols y(x.size()-warm);
    for(size_t i=warm;i<x.size();i++)
        for(int j=0;j<4;j++) y[i-warm]|=target(x,i,d,j,shift)<<j;
    return y;
}

void trial(int seed) {
    RNG rng(seed);
    auto a=sample(rng,warm+rows), b=sample(rng,warm+1536);
    for(auto v:{&a,&b}) for(auto& bit:*v) bit%=2;
    for(int shift:{4,6}) for(int d:{11,19,27}) {
        auto y=labels(a,d,shift);
        auto start=std::chrono::steady_clock::now();
        auto terms=fit(a,y);
        auto fitTime=std::chrono::duration_cast<std::chrono::nanoseconds>(
            std::chrono::steady_clock::now()-start).count();
        auto z=labels(b,d,shift);
        Trace u(rows),v(1536),check(1536);
        encode(a,terms,u); encode(b,terms,check);
        std::cout<<seed<<","<<shift<<","<<d<<","<<fitTime;
        for(int r=0;r<5;r++){
            start=std::chrono::steady_clock::now();
            encode(b,terms,v);
            auto ns=std::chrono::duration_cast<std::chrono::nanoseconds>(
                std::chrono::steady_clock::now()-start).count();
            if(v!=check) throw std::runtime_error("replay");
            std::cout<<","<<ns;
        }
        auto decode=[](const Symbols& q,size_t i,int j){return (q[i]>>j)&1;};
        for(int h:recall::evaluate(u,y,v,z,{0,0,0,0},decode,2)) std::cout<<","<<h;
        Model net(rng,6);
        for(int mode:{0,2,3}){
            Trace p(a.size()),q(b.size());
            features(net,mode,a,p); features(net,mode,b,q);
            p.erase(p.begin(),p.begin()+warm); q.erase(q.begin(),q.begin()+warm);
            for(int h:recall::evaluate(p,y,q,z,{0,0,0,0},decode,2)) std::cout<<","<<h;
        }
        std::cout<<"\n";
    }
}
}
int main(){for(int s=1700;s<1712;s++) learned::trial(s);}
