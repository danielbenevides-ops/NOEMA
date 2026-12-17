#include <array>
#include <chrono>
#include <iostream>
#include <random>
#include <cassert>
#include <algorithm>
using namespace std;
struct Evidence {
 array<uint8_t,256> data{}; bool packed=false;
 int get(int i) const{return packed?(data[i/2]>>((i&1)*4))&15:data[i];}
 void put(int i,int x){assert(x>=0&&x<=15);if(packed){int k=(i&1)*4;data[i/2]=(data[i/2]&~(15<<k))|(x<<k);}else data[i]=x;}
 void migrate(bool p){if(p==packed)return;if(p){for(int i=0;i<128;i++)data[i]=data[2*i]|(data[2*i+1]<<4);}else{for(int i=127;i>=0;i--){uint8_t v=data[i];data[2*i+1]=v>>4;data[2*i]=v&15;}}packed=p;}
};
int main(){
 mt19937 g(42);Evidence e;array<int,256> ref{};
 for(int i=0;i<1000000;i++){int j=g()%256,x=g()%13;e.put(j,x);ref[j]=x;if(i%7==0){e.migrate(!e.packed);for(int k=0;k<256;k++)assert(e.get(k)==ref[k]);}}
 cout<<"verified 1000000 updates 142858 migrations sizeof "<<sizeof(Evidence)<<"\n";
 volatile unsigned checksum=0;array<double,9> ns{};
 for(auto &n:ns){auto t=chrono::steady_clock::now();for(int i=0;i<400000;i++){e.migrate(!e.packed);checksum+=e.get(i%256);}n=chrono::duration<double,nano>(chrono::steady_clock::now()-t).count()/400000;}
 sort(ns.begin(),ns.end());cout<<"median_ns "<<ns[4]<<" min "<<ns[0]<<" max "<<ns[8]<<" checksum "<<checksum<<"\n";
}
