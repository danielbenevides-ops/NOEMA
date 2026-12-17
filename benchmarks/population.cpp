#include <bits/stdc++.h>
using namespace std;
constexpr int N=1<<20,T=4096;
volatile unsigned sink;
struct E{int i,d;};
__attribute__((noinline)) unsigned dense(vector<int> a,const vector<E>& e,vector<int>& out){unsigned z=0;for(auto v:e){a[v.i]+=v.d;int c=0;for(int x:a)c+=x>=0;out.push_back(c);z+=c;}return z;}
__attribute__((noinline)) unsigned incremental(vector<int> a,const vector<E>& e,vector<int>& out){unsigned z=0;int c=0;for(int x:a)c+=x>=0;for(auto v:e){int& x=a[v.i];c-=x>=0;x+=v.d;c+=x>=0;out.push_back(c);z+=c;}return z;}
int main(){mt19937 g(71);for(int seed=0;seed<3;seed++){vector<int>a(N);for(auto&x:a)x=int(g()%21)-10;vector<E>e(T);for(auto&v:e)v={int(g()%N),int(g()%7)-3};vector<double> t[2];for(int r=0;r<5;r++){vector<int>o[2];for(int j=0;j<2;j++){int k=(r+j)%2;auto st=chrono::steady_clock::now();sink=(k?incremental:dense)(a,e,o[k]);t[k].push_back(chrono::duration<double,nano>(chrono::steady_clock::now()-st).count());}if(o[0]!=o[1])return 2;}for(auto&v:t)sort(v.begin(),v.end());cout<<seed<<" "<<t[0][2]<<" "<<t[1][2]<<" "<<t[0][2]/t[1][2]<<endl;}}
