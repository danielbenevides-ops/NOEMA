#include <random>
#include <iostream>
#include <algorithm>
#include <array>
using namespace std;
int main(){for(int noise:{0,10,25}){long hit[3]={},n=0,nodes=0;for(int seed=0;seed<1000;seed++){mt19937 g(seed);int truth[16];for(int &v:truth)v=g()%2?1:-1;int root=0,local[16]={},err[16]={},full[16]={};bool active[16]={};for(int i=0;i<3000;i++){int s=g()%16,t=truth[s],o=g()%100<noise?-t:t;int p=active[s]?local[s]:root;if(i>=500){hit[0]+=(root>=0?1:-1)==t;hit[1]+=(p>=0?1:-1)==t;hit[2]+=(full[s]>=0?1:-1)==t;n++;}if(!active[s]){err[s]=clamp(err[s]+((root>=0?1:-1)==o?-1:2),0,12);if(err[s]>=10){active[s]=true;local[s]=o;}}else local[s]=clamp(local[s]+o,-8,8);root=clamp(root+o,-8,8);full[s]=clamp(full[s]+o,-8,8);}for(bool a:active)nodes+=a;}cout<<noise;for(auto h:hit)cout<<" "<<double(h)/n;cout<<" "<<double(nodes)/1000<<endl;}}
