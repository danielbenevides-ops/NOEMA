#include <bits/stdc++.h>
using namespace std;
int main(){constexpr uint64_t N=20000000;uint64_t rng=42,accepted=0,checksum=0;auto t=chrono::steady_clock::now();for(uint64_t i=0;i<N;i++){rng^=rng<<13;rng^=rng>>7;rng^=rng<<17;uint64_t a=rng&255,b=(rng>>8)&255,c=(rng>>16)&255; // candidate: merge two additions, valid under unsigned modular arithmetic
uint64_t old=(a+b)+c,newv=a+(b+c);if(old==newv){accepted++;checksum+=newv;}}
double sec=chrono::duration<double>(chrono::steady_clock::now()-t).count();cout<<N<<" "<<accepted<<" "<<checksum<<" "<<sec<<" "<<N/sec*60<<endl;}
