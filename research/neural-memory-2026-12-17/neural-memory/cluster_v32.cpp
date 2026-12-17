#include <array>
#include <cstring>
#if defined(__aarch64__)
#include <arm_neon.h>
#else
#include <immintrin.h>
#endif
#include <random>
#include <algorithm>
#include <iostream>
#include <cstdint>
#include <chrono>
using namespace std;
static inline int distance8(const uint8_t* a,const uint8_t* b){
#if defined(__aarch64__)
auto d=vsubq_s16(vreinterpretq_s16_u16(vmovl_u8(vld1_u8(a))),vreinterpretq_s16_u16(vmovl_u8(vld1_u8(b))));
return vaddvq_s32(vmull_s16(vget_low_s16(d),vget_low_s16(d)))+vaddvq_s32(vmull_s16(vget_high_s16(d),vget_high_s16(d)));
#else
auto d=_mm_sub_epi16(_mm_cvtepu8_epi16(_mm_loadl_epi64((const __m128i*)a)),_mm_cvtepu8_epi16(_mm_loadl_epi64((const __m128i*)b)));
auto p=_mm_madd_epi16(d,d);p=_mm_hadd_epi32(p,p);p=_mm_hadd_epi32(p,p);return _mm_cvtsi128_si32(p);
#endif
}
template<int Q,bool residual,bool compact=false,bool simd=false> void run(){
using T=conditional_t<(Q<=255),uint8_t,uint16_t>;
for(int noise:{10,25,40})for(int period:{128,1024,8192}){
long total=0,correct=0;
for(int seed=0;seed<40;seed++){
mt19937 g(seed+100000),rounding(seed+200000);array<array<conditional_t<compact,int16_t,int>,8>,4> rem{};array<array<T,8>,4> centers{};array<int,4> count{};array<T,8> f{};int n=0;array<array<int,3>,4> confusion{};
array<array<int,8>,3> patterns{};for(auto &p:patterns)for(auto &v:p)v=g()%2;
for(int t=0;t<120000;t++){
int c=(t/period)%3;int w=min(t+1,4);
for(int j=0;j<8;j++){int x=(patterns[c][j]^(g()%100<noise))*Q;f[j]=(int(f[j])*(w-1)+x+w/2)/w;}
int best=-1;int64_t dist=INT64_MAX;
for(int k=0;k<n;k++){int64_t d=0;if constexpr(simd)d=distance8(f.data(),centers[k].data());else for(int j=0;j<8;j++){int64_t v=int(f[j])-int(centers[k][j]);d+=v*v;}if(d<dist){dist=d;best=k;}}
if(n<4&&(best<0||dist>int64_t(.55*Q*Q))){best=n++;centers[best]=f;}
int den=min(++count[best],2000);
for(int j=0;j<8;j++){int delta=int(f[j])-int(centers[best][j]);if constexpr(residual){int v=rem[best][j]+delta;int step=v/den;rem[best][j]=v-step*den;centers[best][j]=clamp(int(centers[best][j])+step,0,Q);}else{int a=abs(delta);int step=a/den;if(a%den && rounding()%den<unsigned(a%den))step++;centers[best][j]=int(centers[best][j])+(delta<0?-step:step);}}
confusion[best][c]++;total++;
}
for(auto &r:confusion)correct+=*max_element(r.begin(),r.end());
}
cout<<residual<<" "<<Q<<" "<<noise<<" "<<period<<" "<<double(correct)/total<<"\n";
}}
int main(){mt19937 g(42);for(int i=0;i<1000000;i++){array<uint8_t,8>a,b;int d=0;for(int j=0;j<8;j++){a[j]=g();b[j]=g();int v=int(a[j])-int(b[j]);d+=v*v;}if(d!=distance8(a.data(),b.data()))return 1;}cerr<<"distance checks passed\n";for(int r=0;r<3;r++){auto t=chrono::steady_clock::now();run<255,true,true,false>();cerr<<"scalar "<<chrono::duration<double>(chrono::steady_clock::now()-t).count()<<"\n";t=chrono::steady_clock::now();run<255,true,true,true>();cerr<<"simd "<<chrono::duration<double>(chrono::steady_clock::now()-t).count()<<"\n";}}
