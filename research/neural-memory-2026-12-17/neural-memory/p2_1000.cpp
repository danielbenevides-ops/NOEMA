#include <random>
#include <iostream>
#include <algorithm>
#include <map>
using namespace std;
int main(){for(int noise:{0,10,25}){long hits[3]={},n=0,slots[2]={};for(int seed=0;seed<200;seed++){mt19937 g(seed+10000);int label[16];for(int &v:label)v=g()%2?1:-1;int root=0,full[16]={},e[2][16]={},utility[16]={};map<int,int> m[2];for(int i=0;i<6000;i++){int s=g()%16,t=(i/1000)%2?1:label[s],o=g()%100<noise?-t:t;int r=root>=0?1:-1;if(i>=500){hits[2]+=(full[s]>=0?1:-1)==t;n++;}for(int k=0;k<2;k++){auto it=m[k].find(s);int p=it==m[k].end()?r:(it->second>=0?1:-1);if(i>=500){hits[k]+=p==t;slots[k]+=m[k].size();}if(it==m[k].end()){e[k][s]=clamp(e[k][s]+(r==o?-1:2),0,12);if(e[k][s]>=10){m[k][s]=o;e[k][s]=0;if(k)utility[s]=8;}}else{it->second=clamp(it->second+o,-8,8);if(k){utility[s]=clamp(utility[s]+(p==o)-(r==o)-2,-16,16);if(utility[s]<=-12){m[k].erase(it);e[k][s]=0;}}}}root=clamp(root+o,-8,8);full[s]=clamp(full[s]+o,-8,8);}}cout<<noise;for(auto h:hits)cout<<" "<<double(h)/n;for(auto s:slots)cout<<" "<<double(s)/n;cout<<endl;}}
