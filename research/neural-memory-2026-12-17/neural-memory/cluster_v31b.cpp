#include <array>
#include <random>
#include <algorithm>
#include <iostream>
#include <cstdint>
#include <chrono>
using namespace std;
template<int Q,bool residual,bool compact=false> void run(){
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
for(int k=0;k<n;k++){int64_t d=0;for(int j=0;j<8;j++){int64_t v=int(f[j])-int(centers[k][j]);d+=v*v;}if(d<dist){dist=d;best=k;}}
if(n<4&&(best<0||dist>int64_t(.55*Q*Q))){best=n++;centers[best]=f;}
int den=min(++count[best],2000);
for(int j=0;j<8;j++){int delta=int(f[j])-int(centers[best][j]);if constexpr(residual){int v=rem[best][j]+delta;int step=v/den;rem[best][j]=v-step*den;centers[best][j]=clamp(int(centers[best][j])+step,0,Q);}else{int a=abs(delta);int step=a/den;if(a%den && rounding()%den<unsigned(a%den))step++;centers[best][j]=int(centers[best][j])+(delta<0?-step:step);}}
confusion[best][c]++;total++;
}
for(auto &r:confusion)correct+=*max_element(r.begin(),r.end());
}
cout<<residual<<" "<<Q<<" "<<noise<<" "<<period<<" "<<double(correct)/total<<"\n";
}}
int main(){for(int r=0;r<3;r++){auto t=chrono::steady_clock::now();run<255,true,true>();cerr<<"compact "<<chrono::duration<double>(chrono::steady_clock::now()-t).count()<<"\n";t=chrono::steady_clock::now();run<255,true,false>();cerr<<"wide "<<chrono::duration<double>(chrono::steady_clock::now()-t).count()<<"\n";}}
