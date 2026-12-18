#include <random>
#include <iostream>
#include <vector>
#include <algorithm>
#include <bit>
using namespace std;
struct C{int w[24]={};unsigned center=0;int n=0;void learn(unsigned x){n++;for(int j=0;j<24;j++){w[j]+=((x>>j)&1)?1:-1;if(w[j]>0)center|=1u<<j;else center&=~(1u<<j);}}};
int main(){for(int noise:{5,10,20}){long hit=0,base=0,total=0,nc=0;for(int seed=0;seed<500;seed++){mt19937 g(seed);unsigned proto[4];for(auto &p:proto)p=g()&0xffffff;vector<C> cs;auto sample=[&](int k){unsigned x=proto[k];for(int j=0;j<24;j++)if(g()%100<noise)x^=1u<<j;return x;};auto nearest=[&](unsigned x){int b=-1,d=25;for(int j=0;j<(int)cs.size();j++){int z=popcount(x^cs[j].center);if(z<d){b=j;d=z;}}return pair(b,d);};for(int i=0;i<1000;i++){auto x=sample(g()%4);auto [b,d]=nearest(x);if(d>7&&cs.size()<32){cs.emplace_back();b=cs.size()-1;}cs[b].learn(x);}vector<int> labels;for(auto &c:cs){int b=0;for(int j=1;j<4;j++)if(popcount(c.center^proto[j])<popcount(c.center^proto[b]))b=j;labels.push_back(b);}nc+=cs.size();for(int i=0;i<400;i++){int k=g()%4;auto x=sample(k);hit+=labels[nearest(x).first]==k;int b=0;for(int j=1;j<4;j++)if(popcount(x^proto[j])<popcount(x^proto[b]))b=j;base+=b==k;total++;}}cout<<noise<<" "<<double(hit)/total<<" "<<double(base)/total<<" "<<double(nc)/500<<endl;}}
