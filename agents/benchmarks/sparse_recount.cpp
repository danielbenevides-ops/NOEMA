#include <vector>
#include <chrono>
#include <iostream>
#include <cstdint>
using namespace std;
using C=chrono::steady_clock;
int main(){
 const int N=1000000,R=2000;
 vector<int> a(N,1); vector<int> idx(R);
 for(int i=0;i<R;i++) idx[i]=(uint64_t(i)*7919)%N;
 auto full=[&](){int64_t checksum=0;for(int j:idx){a[j]^=1;int64_t sum=0;for(int x:a)sum+=x;checksum+=sum;}return checksum;};
 auto inc=[&](){int64_t checksum=0,sum=N;for(int j:idx){int old=a[j];a[j]^=1;sum+=a[j]-old;checksum+=sum;}return checksum;};
 for(int r=0;r<5;r++){fill(a.begin(),a.end(),1);auto t=C::now();auto x=full();auto u=C::now();fill(a.begin(),a.end(),1);auto v=C::now();auto y=inc();auto w=C::now();if(x!=y)return 1;double f=chrono::duration<double>(u-t).count(),g=chrono::duration<double>(w-v).count();cout<<f<<" "<<g<<" "<<f/g<<" "<<x<<endl;}
}
