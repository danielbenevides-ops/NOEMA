#include <array>
#include <random>
#include <iostream>
#include <chrono>
#include <cstdint>
#include <cassert>
using namespace std;
int main(){
 constexpr int N=4096,K=8,T=100000;
 mt19937 rng(123); array<array<uint16_t,K>,T> events{};
 for(auto &e:events)for(auto &i:e)i=rng()%N;
 array<uint8_t,N> dense{},sparse{}; uint64_t checksum=0;
 for(int mode=0;mode<2;mode++){
 auto start=chrono::steady_clock::now();
 for(auto &e:events){
 if(mode==0){for(int i=0;i<N;i++){bool active=false;for(auto j:e)active|=(j==i);if(active&&dense[i]<15)dense[i]++;}}
 else{for(int k=0;k<K;k++){bool duplicate=false;for(int j=0;j<k;j++)duplicate|=e[j]==e[k];if(!duplicate&&sparse[e[k]]<15)sparse[e[k]]++;}}
 }
 cout<<mode<<" ms "<<chrono::duration<double,milli>(chrono::steady_clock::now()-start).count()<<endl;
 }
 assert(dense==sparse);for(auto x:sparse)checksum+=x;cout<<"exact_match checksum "<<checksum<<" events "<<T<<endl;
}
