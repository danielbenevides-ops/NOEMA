#include <array>
#include <arm_neon.h>
#include <vector>
#include <random>
#include <algorithm>
#include <chrono>
#include <iostream>
using namespace std;
using W=vector<unsigned char>;
using P=array<unsigned char,8>;
volatile unsigned sink;
constexpr unsigned op(unsigned i,unsigned s){switch(i){case 0:return (s+1)&7;case 1:return s^3;case 2:return 0;case 3:return s&6;case 4:return (s*3)&7;case 5:return s==2?7:s;default:return 7-s;}}
unsigned direct(const W&w,unsigned s){static constexpr auto t=[](){array<array<unsigned char,8>,8> a{};for(unsigned i=0;i<8;i++)for(unsigned j=0;j<8;j++)a[i][j]=op(i,j);return a;}();for(unsigned i:w)s=t[i][s];return s;}
unsigned reverseReset(const W&w,unsigned s){size_t j=w.size();while(j>=16){auto v=vld1q_u8(w.data()+j-16);auto m=vceqq_u8(v,vdupq_n_u8(2));if(vmaxvq_u8(m)){while(w[j-1]!=2)--j;break;}j-=16;}if(j<16)while(j&&w[j-1]!=2)--j;if(j)s=0;for(;j<w.size();j++)s=op(w[j],s);return s;}

#include <cstdint>
#include <tuple>
constexpr auto tables=[] {
  array<P,4096> t{};
  for(unsigned k=0;k<4096;k++) for(unsigned s=0;s<8;s++){
    unsigned v=s;
    for(unsigned i=0;i<4;i++) v=op((k>>(3*i))&7,v);
    t[k][s]=v;
  }
  return t;
}();
unsigned forward4(const W& w,unsigned s){
  size_t j=0;
  for(;j+4<=w.size();j+=4){
    unsigned k=w[j]|(w[j+1]<<3)|(w[j+2]<<6)|(w[j+3]<<9);
    s=tables[k][s];
  }
  for(;j<w.size();j++)s=op(w[j],s);
  return s;
}
unsigned suffix(const W& w,unsigned s){
  // q maps the input of the already visited suffix to its final state.
  auto q=vcreate_u8(0x0706050403020100ULL);
  size_t j=w.size();
  while(j>=4 && w.size()-j < 128){
    j-=4;
    unsigned k=w[j]|(w[j+1]<<3)|(w[j+2]<<6)|(w[j+3]<<9);
    q=vtbl1_u8(q,vld1_u8(tables[k].data()));
    if(vmaxv_u8(q)==vminv_u8(q)) return vget_lane_u8(q,0);
  }
  size_t i=0;
  for(;i+4<=j;i+=4){
    unsigned k=w[i]|(w[i+1]<<3)|(w[i+2]<<6)|(w[i+3]<<9);
    s=tables[k][s];
  }
  for(;i<j;i++) s=op(w[i],s);
  unsigned char p[8]; vst1_u8(p,q); return p[s];
}
int main(){
  for(unsigned n=0,count=1;n<=6;n++,count*=7){
    W w(n);
    for(unsigned k=0;k<count;k++){
      unsigned x=k; for(auto &i:w){i=x%7;x/=7;}
      for(unsigned s=0;s<8;s++)
        if(direct(w,s)!=forward4(w,s)||direct(w,s)!=suffix(w,s)||direct(w,s)!=reverseReset(w,s)) return 1;
    }
  }
  cout<<"length,distribution,trial,batch,table_ns,reset_ns,bounded_ns,forward_ns,checksum\n";
  for(unsigned n:{160,4096,262144}) for(unsigned mode:{0,1,2,3})
    for(unsigned r=0;r<15;r++){
      mt19937 g(81001+100*mode+r+n);
      unsigned batch=max(16u,1048576u/n);
      vector<W> ws(batch,W(n)); vector<unsigned> st(batch);
      for(unsigned a=0;a<batch;a++){
        st[a]=g()%8;
        for(auto &i:ws[a]){
          constexpr unsigned perm[]={0,1,4,6};
          i=mode==0 ? g()%7 : mode==1 ? (g()%1024==0 ? 2 : perm[g()%4]) :
            mode==2 ? perm[g()%4] : (g()%6+1)%7;
          if(mode==3 && i==2) i=0;
        }
      }
      using Fn=unsigned(*)(const W&,unsigned);
      Fn fs[]={direct,reverseReset,suffix,forward4};
      uint64_t ns[4]; vector<vector<unsigned>> out(4,vector<unsigned>(batch));
      for(int j=0;j<4;j++){
        int m=(j+r)%4;
        auto f=fs[m]; auto &v=out[m];
        auto start=chrono::steady_clock::now();
        for(unsigned a=0;a<batch;a++) v[a]=f(ws[a],st[a]);
        ns[m]=chrono::duration_cast<chrono::nanoseconds>(chrono::steady_clock::now()-start).count();
      }
      if(out[0]!=out[1]||out[1]!=out[2]||out[2]!=out[3]) return 2;
      unsigned sum=0;for(auto x:out[0])sum+=x;
      cout<<n<<','<<mode<<','<<r<<','<<batch<<','<<ns[0]<<','<<ns[1]<<','<<ns[2]<<','<<ns[3]<<','<<sum<<'\n';
    }
}
