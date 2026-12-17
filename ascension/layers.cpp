// Qwen2.5-Coder 3B only. GGML K-quant ABI from the pinned Oracle runtime.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <stdexcept>
#include <vector>
using namespace std;
extern "C" {
void dequantize_row_q6_K(const void*,float*,int64_t);
void quantize_row_q8_K(const float*,void*,int64_t);
#define DOT_ARGS int,float*,size_t,const void*,size_t,const void*,size_t,int
void ggml_vec_dot_q4_K_q8_K(DOT_ARGS);
void ggml_vec_dot_q6_K_q8_K(DOT_ARGS);
}
using V=vector<float>;
using Batch=vector<V>;
struct Tensor { int type; long long offset; int width,rows; };
map<string,Tensor> tensors;
ifstream model;
void require(bool ok) { if (!ok) throw runtime_error("invalid tensor, input or value"); }
void load(long long offset,void* p,size_t n) {
    model.seekg(offset);
    require(bool(model.read(static_cast<char*>(p),n)));
}
V weights(string name,int width) {
    auto t=tensors.at(name);
    require(t.type==0 && t.width==width && t.rows==1);
    V v(width);
    load(t.offset,v.data(),4*width);
    return v;
}
Batch norm(Batch x,string name) {
    V w=weights(name+".weight",2048);
    for(auto& v:x) {
        double ss=0;
        for(float f:v) ss+=f*f;
        float inv=1/sqrtf(float(ss/2048)+1e-6f);
        for(int i=0;i<2048;i++) v[i]=v[i]*inv*w[i];
    }
    return x;
}
Batch project(const Batch& x,string name,int out,bool bias=false) {
    auto t=tensors.at(name+".weight");
    int n=t.width;
    require((t.type==12 || t.type==14) && n==int(x[0].size()) && n%256==0 && t.rows==out);
    auto dot=t.type==12 ? ggml_vec_dot_q4_K_q8_K : ggml_vec_dot_q6_K_q8_K;
    int stride=(t.type==12?144:210)*(n/256);
    vector<unsigned char> data(size_t(stride)*out);
    load(t.offset,data.data(),data.size());
    V b=bias ? weights(name+".bias",out):V(out);
    Batch y(x.size(),V(out));
    vector<unsigned char> q(292*(n/256));
    for(size_t s=0;s<x.size();s++) {
        quantize_row_q8_K(x[s].data(),q.data(),n);
        for(int i=0;i<out;i++) {
            float f=0;
            dot(n,&f,0,data.data()+i*stride,0,q.data(),0,1);
            y[s][i]=f+b[i];
        }
    }
    return y;
}
void rotate_heads(Batch& x) {
    for(size_t s=0;s<x.size();s++)
        for(size_t h=0;h<x[s].size();h+=128)
            for(int j=0;j<64;j++) {
                float angle=s*powf(1e6f,-j/64.f);
                float& a=x[s][h+j]; float& b=x[s][h+j+64];
                float old=a;
                a=old*cosf(angle)-b*sinf(angle);
                b=old*sinf(angle)+b*cosf(angle);
            }
}
Batch attention(const Batch& x,string p) {
    auto q=project(x,p+"attn_q",2048,true);
    auto k=project(x,p+"attn_k",256,true);
    auto v=project(x,p+"attn_v",256,true);
    rotate_heads(q); rotate_heads(k);
    Batch result(x.size(),V(2048));
    for(int s=0;s<int(x.size());s++) for(int h=0;h<16;h++) {
        int a=h*128,b=h/8*128;
        V logits(s+1);
        for(int t=0;t<=s;t++) {
            for(int j=0;j<128;j++) logits[t]+=q[s][a+j]*float((_Float16)k[t][b+j]);
            logits[t]/=sqrtf(128);
        }
        float maxval=*max_element(logits.begin(),logits.end()),sum=0;
        for(float& f:logits) { f=expf(f-maxval); sum+=f; }
        for(int t=0;t<=s;t++) for(int j=0;j<128;j++)
            result[s][a+j]+=logits[t]/sum*float((_Float16)v[t][b+j]);
    }
    return project(result,p+"attn_output",2048);
}
void add(Batch& x,const Batch& y) {
    for(size_t s=0;s<x.size();s++) for(int j=0;j<2048;j++) x[s][j]+=y[s][j];
}
// Same packed operand plus fixed layer weights permits exact gate/up reuse.
vector<int> repeats(const Batch& z) {
    vector<int> result(z.size());
    vector<unsigned char> prev(8*292), cur(8*292);
    for(size_t s=0;s<z.size();s++) {
        quantize_row_q8_K(z[s].data(),cur.data(),2048);
        result[s]=s && cur==prev;
        prev.swap(cur);
    }
    return result;
}

Batch reuse(const Batch& z,string name,const vector<int>& hit) {
    Batch unique;
    for(size_t s=0;s<z.size();s++) if(!hit[s]) unique.push_back(z[s]);
    auto projected=project(unique,name,11008);
    Batch out;
    int i=-1;
    for(int skip:hit) {
        if(!skip) ++i;
        out.push_back(projected.at(i));
    }
    return out;
}

#include "blocks.hpp"
#include "adaptive.hpp"
#ifdef NOEMA_NATIVE
#include "native.hpp"
#endif

int main(int argc,char** argv) {
    bool adaptiveMode=argc==4 && string(argv[3])=="adaptive";
    bool nativeMode=false,holdout=false;
#ifdef NOEMA_NATIVE
    holdout=argc==4 && string(argv[3])=="holdout";
    nativeMode=holdout || (argc==4 && string(argv[3])=="native");
#endif
    bool benchmark=nativeMode || adaptiveMode || (argc==4 && string(argv[3])=="blocks");
    require(argc==3 || benchmark);
    blocks::Stats stats;
    model.open(argv[1],ios::binary);
    int count=0; cin>>count;
    require(count>0 && count<1000);
    while(count--) {
        string name; Tensor t{};
        require(bool(cin>>name>>t.type>>t.offset>>t.width>>t.rows));
        tensors[name]=t;
    }
    int n=0; cin>>n; require(n>=2 && n<=16);
    Batch x(n,V(2048)),ref=x;
    auto emb=tensors.at("token_embd.weight");
    require(emb.type==14 && emb.width==2048);
    vector<int> ids;
    for(auto& v:x) {
        int id; require(bool(cin>>id) && id>=0 && id<emb.rows);
        ids.push_back(id);
        alignas(16) unsigned char data[1680];
        load(emb.offset+1680LL*id,data,sizeof data);
        dequantize_row_q6_K(data,v.data(),2048);
    }
    for(auto& v:ref) for(float& f:v) require(bool(cin>>f));
    if(!benchmark) cout<<argv[2]<<","<<n<<",";
    for(int l=0;l<36;l++) {
        string p="blk."+to_string(l)+".";
        add(x,attention(norm(x,p+"attn_norm"),p));
        auto z=norm(x,p+"ffn_norm");
        int lo=2048,hits=0;
        for(int s=1;s<n;s++) {
            int changes=0;
            for(int j=0;j<2048;j++) changes+=z[s][j]!=z[s-1][j];
            lo=min(lo,changes); hits+=changes<=128;
        }
        auto hit=repeats(z);
        if(benchmark) {
            stats.observe(z);
            if(holdout ? (l==12 || l==35) : (l==4 || l==24)) {
#ifdef NOEMA_NATIVE
                if(holdout) native::bench<4>(argv[2],l,p,z,ids);
                else if(nativeMode) native::bench<3>(argv[2],l,p,z,ids);
                else
#endif
                if(adaptiveMode) adaptive::bench(argv[2],l,p,z,ids);
                else blocks::bench(argv[2],l,p,z);
            }
        } else cout<<lo<<":"<<hits<<":"<<count_if(hit.begin(),hit.end(),[](int a){return a;})<<";";
        auto g=project(z,p+"ffn_gate",11008),u=project(z,p+"ffn_up",11008);
        if(find(hit.begin(),hit.end(),1)!=hit.end()) {
            require(reuse(z,p+"ffn_gate",hit)==g);
            require(reuse(z,p+"ffn_up",hit)==u);
        }
        for(int s=0;s<n;s++) for(int j=0;j<11008;j++)
            g[s][j]=g[s][j]/(1+expf(-g[s][j]))*u[s][j];
        add(x,project(g,p+"ffn_down",2048));
    }
    if(nativeMode || adaptiveMode) return 0;
    if(benchmark) {
        cout<<"S,"<<argv[2]<<","<<n<<","<<stats.whole<<","<<stats.partial<<","<<stats.matched<<endl;
        return 0;
    }
    x=norm(x,"output_norm");
    for(int s=0;s<n;s++) {
        double aa=0,bb=0,ab=0,d=0;
        for(int j=0;j<2048;j++) {
            double a=x[s][j],b=ref[s][j];
            aa+=a*a; bb+=b*b; ab+=a*b; d+=(a-b)*(a-b);
        }
        require(isfinite(d) && aa>0 && bb>0);
        cout<<","<<ab/sqrt(aa*bb)<<":"<<sqrt(d/bb);
    }
    cout<<endl;
}
