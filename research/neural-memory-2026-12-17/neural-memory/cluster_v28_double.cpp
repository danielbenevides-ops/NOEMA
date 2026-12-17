#include <array>
#include <random>
#include <cmath>
#include <iostream>
#include <algorithm>
using namespace std;
int main(){
for(int window:{4,16})for(int noise:{10,25,40})for(int period:{128,1024,8192}){
long total=0,correct=0,created=0,miss=0;
for(int seed=0;seed<40;seed++){
mt19937 g(seed+98000);array<array<double,8>,4> centers{};array<int,4> count{};int n=0;array<double,8> filtered{};int seen=0;array<array<int,3>,4> confusion{};
array<array<int,8>,3> patterns{};for(auto &p:patterns)for(auto &v:p)v=g()%2;
for(int t=0;t<120000;t++){
int c=(t/period)%3;array<double,8> x{};for(int j=0;j<8;j++)x[j]=patterns[c][j]^(g()%100<noise);
seen++;for(int j=0;j<8;j++){filtered[j]+=(x[j]-filtered[j])/min(seen,window);x[j]=filtered[j];}int best=-1;double dist=1e9;
for(int k=0;k<n;k++){double d=0;for(int j=0;j<8;j++)d+=(x[j]-centers[k][j])*(x[j]-centers[k][j]);if(d<dist){dist=d;best=k;}}
if(n<4&&(best<0||dist>0.55)){best=n++;centers[best]=x;created++;}
else if(dist>0.55)miss++;
count[best]++;for(int j=0;j<8;j++)centers[best][j]+=max(.0005,1.0/count[best])*(x[j]-centers[best][j]);
confusion[best][c]++;total++;
}
for(auto &r:confusion)correct+=*max_element(r.begin(),r.end());
}
cout<<window<<" "<<noise<<" "<<period<<" "<<double(correct)/total<<" "<<created/40.<<" "<<double(miss)/total<<"\n";
}}
