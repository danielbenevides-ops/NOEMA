#include <random>
#include <iostream>
#include <algorithm>
using namespace std;
int main(){for(int period:{30,100,600})for(int noise:{0,10,25,40}){long hit[5]={},n=0;for(int seed=0;seed<500;seed++){mt19937 g(seed);int w[4][6][6]={},score[6][4]={};int decay[]={0,4,7,15},den[]={1,8,8,16};for(int i=0;i<2400;i++){int s=g()%6,shift=(i/period)%2?4:2,t=(s+shift)%6,obs=g()%100<noise?(s+6-shift)%6:t;int p[4];int best=max_element(score[s],score[s]+4)-score[s];for(int k=0;k<4;k++){p[k]=max_element(w[k][s],w[k][s]+6)-w[k][s];if(i>=600)hit[k]+=p[k]==t;score[s][k]=score[s][k]*15/16+8*(p[k]==obs);for(int &x:w[k][s])x=x*decay[k]/den[k];w[k][s][obs]+=8;}if(i>=600){hit[4]+=p[best]==t;n++;}}}cout<<period<<" "<<noise;for(auto x:hit)cout<<" "<<double(x)/n;cout<<endl;}}
