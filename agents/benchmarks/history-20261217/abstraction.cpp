#include <random>
#include <iostream>
#include <vector>
#include <bit>
#include <algorithm>
using namespace std;
struct C{int w[24]={};unsigned center=0;void learn(unsigned x){for(int j=0;j<24;j++){w[j]+=((x>>j)&1)?1:-1;if(w[j]>0)center|=1u<<j;else center&=~(1u<<j);}}};
struct M{vector<C> cs;int threshold;pair<int,int> nearest(unsigned x){int b=-1,d=25;for(int j=0;j<(int)cs.size();j++){int z=popcount(x^cs[j].center);if(z<d){b=j;d=z;}}return {b,d};}void learn(unsigned x){auto [b,d]=nearest(x);if(d>threshold&&cs.size()<32){cs.emplace_back();b=cs.size()-1;}cs[b].learn(x);}};
int main(){for(int noise:{5,10,20,30}){long hits[4]={},n=0,counts[4]={},chosen[3]={};for(int seed=1000;seed<1500;seed++){mt19937 g(seed);unsigned proto[4];for(auto &p:proto)p=g()&0xffffff;auto sample=[&](int k){unsigned x=proto[k];for(int j=0;j<24;j++)if(g()%100<noise)x^=1u<<j;return x;};M m[3]={{{},7},{{},9},{{},11}};for(int i=0;i<1000;i++){auto x=sample(g()%4);for(auto &a:m)a.learn(x);}double cost[3]={};for(int i=0;i<300;i++){auto x=sample(g()%4);for(int k=0;k<3;k++)cost[k]+=m[k].nearest(x).second;}for(int k=0;k<3;k++)cost[k]+=30*m[k].cs.size();int b=min_element(cost,cost+3)-cost;chosen[b]++;for(int k=0;k<4;k++)counts[k]+=m[k==3?b:k].cs.size();for(int i=0;i<400;i++){int t=g()%4;auto x=sample(t);for(int k=0;k<4;k++){auto &a=m[k==3?b:k];unsigned c=a.cs[a.nearest(x).first].center;int p=0;for(int j=1;j<4;j++)if(popcount(c^proto[j])<popcount(c^proto[p]))p=j;hits[k]+=p==t;}n++;}}cout<<noise;for(int k=0;k<4;k++)cout<<" "<<double(hits[k])/n<<":"<<double(counts[k])/500;for(auto c:chosen)cout<<" "<<c;cout<<endl;}}
