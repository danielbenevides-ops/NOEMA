#include <random>
#include <iostream>
#include <algorithm>
#include <map>
using namespace std;
int main(){for(int noise:{0,10,25}){long hits[5]={},n=0,slots[4]={};for(int seed=0;seed<200;seed++){mt19937 g(seed+10000);int label[16];for(int &v:label)v=g()%2?1:-1;double fast=0,slow=0; int root=0,full[16]={},e[4][16]={},utility[4][16]={};map<int,int> m[4];for(int i=0;i<6000;i++){int period=i<2000?250:i<4000?1000:3000; int s=g()%16,t=(i/period)%2?1:label[s],o=g()%100<noise?-t:t;int r=root>=0?1:-1; fast=.98*fast+.02*(r!=o); slow=.998*slow+.002*(r!=o);if(i>=500){hits[4]+=(full[s]>=0?1:-1)==t;n++;}for(int k=0;k<4;k++){auto it=m[k].find(s);int p=it==m[k].end()?r:(it->second>=0?1:-1);if(i>=500){hits[k]+=p==t;slots[k]+=m[k].size();}if(it==m[k].end()){e[k][s]=clamp(e[k][s]+(r==o?-1:2),0,12);if(e[k][s]>=10){m[k][s]=o;e[k][s]=0;utility[k][s]=8;}}else{it->second=clamp(it->second+o,-8,8);{utility[k][s]=clamp(utility[k][s]+(p==o)-(r==o)-(k==3?(fast>slow+.06?2:fast<slow-.06?0:1):k),-16,16);if(utility[k][s]<=-12){m[k].erase(it);e[k][s]=0;}}}}root=clamp(root+o,-8,8);full[s]=clamp(full[s]+o,-8,8);}}cout<<noise;for(auto h:hits)cout<<" "<<double(h)/n;for(auto s:slots)cout<<" "<<double(s)/n;cout<<endl;}}
