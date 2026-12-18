#include <random>
#include <iostream>
#include <algorithm>
using namespace std;
int main(){for(int period:{30,100,600})for(int noise:{0,10,25,40}){long hit[5]={},n=0;for(int seed=0;seed<500;seed++){mt19937 g(seed);int w[4][6][6]={},e[6]={};int state[6]={};for(int i=0;i<2400;i++){int s=g()%6,shift=(i/period)%2?4:2,t=(s+shift)%6,obs=g()%100<noise?(s+6-shift)%6:t;for(int k=0;k<4;k++){int p=max_element(w[k][s],w[k][s]+6)-w[k][s];if(i>=600)hit[k]+=p==t;int d=k==0?0:k==1?14:k==2?15:(e[s]>=12?0:14);for(int &x:w[k][s])x=x*d/16;w[k][s][obs]+=8;if(k==3)e[s]=max(0,min(24,e[s]+(p==obs?-3:6)));}if(i>=600)n++;}}cout<<period<<" "<<noise;for(int k=0;k<4;k++)cout<<" "<<double(hit[k])/n;cout<<endl;}}
