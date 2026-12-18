#include <random>
#include <iostream>
#include <algorithm>
#include <bit>
using namespace std;
int main(){for(int noise:{0,5,10,20}){long hit[3]={},n=0;for(int seed=4000;seed<4500;seed++){mt19937 g(seed);int p[24],flip[24];for(int j=0;j<24;j++){p[j]=j;flip[j]=g()%2;}shuffle(p,p+24,g);auto f=[&](unsigned x){unsigned y=0;for(int j=0;j<24;j++)y|=(((x>>p[j])&1)^flip[j])<<j;return y;};auto noisy=[&](unsigned x){for(int j=0;j<24;j++)if(g()%100<noise)x^=1u<<j;return x;};int corr[24][24]={},delta[24]={};for(int i=0;i<128;i++){unsigned x=g()&0xffffff,y=noisy(f(x));for(int j=0;j<24;j++){delta[j]+=((x>>j^y>>j)&1)?1:-1;for(int k=0;k<24;k++)corr[j][k]+=((x>>k^y>>j)&1)?-1:1;}}int src[24],sign[24];for(int j=0;j<24;j++){src[j]=0;for(int k=1;k<24;k++)if(abs(corr[j][k])>abs(corr[j][src[j]]))src[j]=k;sign[j]=corr[j][src[j]]<0;}for(int i=0;i<200;i++){unsigned x=g()&0xffffff,y=f(x),a=0,b=x;for(int j=0;j<24;j++){a|=(((x>>src[j])&1)^sign[j])<<j;if(delta[j]>0)b^=1u<<j;}hit[0]+=24-popcount(a^y);hit[1]+=24-popcount(b^y);hit[2]+=24-popcount(x^y);n+=24;}}cout<<noise;for(auto h:hit)cout<<" "<<double(h)/n;cout<<endl;}}
