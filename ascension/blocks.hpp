// Include after layers.cpp definitions. Only statistics leave this process.
#include <array>
#include <chrono>
#include <random>
#include <cstring>
namespace blocks {
constexpr int B=8, Q=292, W=144, M=11008;
using Bytes=vector<unsigned char>;
using Pair=array<Bytes,2>;
using Clock=chrono::steady_clock;

struct Stats {
    int whole=0, partial=0, matched=0;
    void observe(const Batch& x) {
        Bytes last(B*Q), q(B*Q);
        for(size_t s=0;s<x.size();s++) {
            quantize_row_q8_K(x[s].data(),q.data(),2048);
            if(s) {
                int same=0;
                for(int k=0;k<B;k++)
                    same+=!memcmp(&last[k*Q],&q[k*Q],Q);
                whole+=same==B;
                partial+=same>0 && same<B;
                matched+=same;
            }
            last.swap(q);
        }
    }
};

// 0 full, 1 full with identical input reuse, 2 tiled baseline, 3 tiled cache.
Batch run(int mode,const Batch& x,const Pair& matrices) {
    Batch out(x.size(),V(2*M));
    Bytes last(B*Q), q(B*Q);
    V cache(mode==3?2*M*B:0);
    for(size_t s=0;s<x.size();s++) {
        quantize_row_q8_K(x[s].data(),q.data(),2048);
        if(mode==1 && s && last==q) {
            out[s]=out[s-1];
            continue;
        }
        array<bool,B> hit{};
        if(mode==3 && s)
            for(int k=0;k<B;k++) hit[k]=!memcmp(&last[k*Q],&q[k*Q],Q);
        for(int m=0;m<2;m++) for(int i=0;i<M;i++) {
            int r=m*M+i;
            auto w=matrices[m].data()+i*B*W;
            if(mode<2) {
                ggml_vec_dot_q4_K_q8_K(2048,&out[s][r],0,w,0,q.data(),0,1);
            } else {
                float sum=0;
                for(int k=0;k<B;k++) {
                    float v;
                    if(hit[k]) v=cache[r*B+k];
                    else {
                        ggml_vec_dot_q4_K_q8_K(256,&v,0,w+k*W,0,q.data()+k*Q,0,1);
                        if(mode==3) cache[r*B+k]=v;
                    }
                    sum+=v;
                }
                out[s][r]=sum;
            }
        }
        if(mode==1 || mode==3) last.swap(q);
    }
    return out;
}

void bench(string label,int layer,string prefix,const Batch& x) {
    Pair matrices;
    for(int m=0;m<2;m++) {
        auto t=tensors.at(prefix+(m?"ffn_up.weight":"ffn_gate.weight"));
        require(t.type==12 && t.width==2048 && t.rows==M);
        matrices[m].resize(M*B*W);
        load(t.offset,matrices[m].data(),matrices[m].size());
    }
    auto full=run(0,x,matrices), tiled=run(2,x,matrices);
    double worst=0;
    for(size_t s=0;s<x.size();s++) for(int i=0;i<2*M;i++)
        worst=max(worst,abs(double(full[s][i])-tiled[s][i]));
    mt19937 rng(711+layer);
    array<int,4> order{0,1,2,3};
    Stats st;
    st.observe(x);
    for(int r=-1;r<5;r++) {
        shuffle(order.begin(),order.end(),rng);
        array<long long,4> us{};
        for(int mode:order) {
            auto start=Clock::now();
            auto y=run(mode,x,matrices);
            us[mode]=chrono::duration_cast<chrono::microseconds>(Clock::now()-start).count();
            require(y==(mode<2?full:tiled));
        }
        if(r<0) continue;
        cout<<"B,"<<label<<","<<layer<<","<<r<<","<<st.whole<<","<<st.partial<<","<<worst<<",";
        for(int i:order) cout<<i;
        for(auto t:us) cout<<","<<t;
        cout<<endl;
    }
}
}
