#include <random>
#include <iostream>
#include <algorithm>
using namespace std;
int main(){for(int global:{0,1})for(int period:{30,100,600})for(int noise:{10,25,40}){long hits[4]={},n=0;for(int seed=0;seed<500;seed++){mt19937 g(seed);int local[6]={},fast[6]={},shared=0;for(int i=0;i<2400;i++){int s=g()%6;int truth=((i+(global?0:s*period/6))/period)%2?1:-1;int obs=g()%100<noise?-truth:truth;int p[]={fast[s]>=0?1:-1,local[s]>=0?1:-1,shared>=0?1:-1, (local[s]+shared/3)>=0?1:-1};if(i>=600){for(int k=0;k<4;k++)hits[k]+=p[k]==truth;n++;}fast[s]=obs;local[s]=clamp(local[s]+obs,-5,5);shared=clamp(shared+obs,-5,5);}}cout<<global<<" "<<period<<" "<<noise;for(auto h:hits)cout<<" "<<double(h)/n;cout<<endl;}}
