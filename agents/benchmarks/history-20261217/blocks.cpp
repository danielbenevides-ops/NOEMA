#include <bits/stdc++.h>
using namespace std;
constexpr int N=1<<20;
volatile int sink;
__attribute__((noinline)) int dense(const int* x,int p){for(int i=0;i<N;i++)p+=x[i];return p>=0;}
template<int B> __attribute__((noinline)) int block(const int* x,int p){for(int i=0;i<N;i+=B){if(p>=N-i)return 1;if(p<-(N-i))return 0;for(int j=i;j<i+B;j++)p+=x[j];}return p>=0;}
int main(){mt19937 g(73);vector<int>x(N);for(auto&v:x)v=int(g()%3)-1;
using F=int(*)(const int*,int);F f[]={dense,block<64>,block<256>,block<1024>,block<4096>};
for(int m:{0,N/2,N-4096,N,N+1,-N-1}){vector<int>p(128);for(auto&v:p)v=m+int(g()%127)-63;for(int v:p)for(auto a:f)if(a(x.data(),v)!=dense(x.data(),v))return 2;
vector<vector<double>> times(5);for(int r=0;r<7;r++){int order[]={0,1,2,3,4};shuffle(begin(order),end(order),g);for(int k:order){auto t=chrono::steady_clock::now();int z=0;for(int v:p)z+=f[k](x.data(),v);sink=z;times[k].push_back(chrono::duration<double,nano>(chrono::steady_clock::now()-t).count());}}
for(auto&v:times)sort(v.begin(),v.end());cout<<m;for(auto&v:times)cout<<" "<<times[0][3]/v[3];cout<<endl;}}
