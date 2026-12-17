#include <random>
#include <iostream>
#include <algorithm>
using namespace std;
int main(){for(int groups:{1,2,3,6})for(int noise:{10,25,40}){long hit[4]={},n=0;for(int seed=0;seed<500;seed++){mt19937 g(seed);int labels[6]={0,1,2,3,4,5};shuffle(labels,labels+6,g);int m[6]={},w[6][6]={};for(int i=0;i<2400;i++){int s=g()%6,truth=((i+labels[s]%groups*100/groups)/100)%2?1:-1,obs=g()%100<noise?-truth:truth;int p[4]={m[s],0,m[s]*4,m[s]*4};for(int j=0;j<6;j++){p[1]+=m[j];if(j!=s){p[3]+=max(0,w[s][j])*m[j]/4;if(j!=(s^1))p[2]+=max(0,w[s][j])*m[j]/4;}}if(i>=600){for(int k=0;k<4;k++)hit[k]+=(p[k]>=0?1:-1)==truth;n++;}for(int j=0;j<6;j++)if(j!=s)w[s][j]=clamp(w[s][j]+(m[j]>=0?1:-1)*obs,-16,16);m[s]=clamp(m[s]+obs,-3,3);}}cout<<groups<<" "<<noise;for(auto h:hit)cout<<" "<<double(h)/n;cout<<endl;}}
