#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <iostream>
#include <numeric>
#include <random>
using namespace std;
using Clock=chrono::steady_clock;
using Bits=array<int,4096>;
struct Batch { Bits x{},obs{}; };
int key(const Bits& x,int t,int d){return 4*x[t]+2*x[t-1]+x[t-d];}
int task(int k,int j){
    int a=j>>2,b=(j>>1)&1,c=j&1;
    switch(k){
        case 0:return c;
        case 1:return a^c;
        case 2:return a^b^c;
        case 3:return a?b:c;
        case 4:return a+b+c>=2;
        default:return c^(a&b);
    }
}
Batch sample(mt19937& rng,int d,int k,int noise){
    Batch b;
    for(auto &x:b.x)x=rng()&1;
    for(int t=96;t<4096;t++)b.obs[t]=task(k,key(b.x,t,d))^(int(rng()%100)<noise);
    return b;
}
struct Rule{int d,code,loss;};
int predict(Rule r,const Bits& x,int t){return (r.code>>key(x,t,r.d))&1;}
template<bool reuse> Rule fit(const Batch& b,int n,int prior=0,int penalty=0){
    Rule best{0,0,100000};
    for(int d=2;d<96;d++){
        int votes[8]={};
        for(int t=96;t<96+n;t++)votes[key(b.x,t,d)]+=2*b.obs[t]-1;
        int code=0,gain=0;
        for(int j=0;j<8;j++){
            int v=votes[j];
            if constexpr(reuse)v+=penalty*(2*((prior>>j)&1)-1);
            code|=int(v>0)<<j;
            gain+=abs(v);
        }
        int loss=(n+(reuse?8*penalty:0)-gain)/2;
        if(loss<best.loss)best={d,code,loss};
    }
    return best;
}
