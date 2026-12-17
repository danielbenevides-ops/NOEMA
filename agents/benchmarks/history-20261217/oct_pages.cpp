#include <array>
#include <vector>
#include <random>
#include <iostream>
#include <chrono>
using namespace std;
struct R{int a,b;unsigned mask;};
using S=array<unsigned,6>;
void step(S& x,R r){x[r.a]^=x[r.b]&r.mask;}
int main(){mt19937 g(83);for(int depth:{64,1024,8192}){vector<R> rs;for(int i=0;i<depth;i++){int a=g()%6,b;do{b=g()%6;}while(b==a||b==(a^1));rs.push_back({a,b,unsigned(g()%256)});}array<array<unsigned,6>,6> m{};for(int i=0;i<6;i++)m[i][i]=255;for(auto r:rs)for(int k=0;k<6;k++)m[r.a][k]^=m[r.b][k]&r.mask;vector<S> xs(20000),ys;for(auto &x:xs)for(auto &v:x)v=g()%256;auto now=chrono::steady_clock::now;for(int rep=0;rep<3;rep++){auto a=now();for(int i=0;i<6;i++)for(int j=0;j<6;j++)m[i][j]=i==j?255:0;for(auto r:rs)for(int k=0;k<6;k++)m[r.a][k]^=m[r.b][k]&r.mask;ys.clear();for(auto x:xs){S y{};for(int i=0;i<6;i++)for(int j=0;j<6;j++)y[i]^=m[i][j]&x[j];ys.push_back(y);}auto b=now();int err=0;for(int i=0;i<(int)xs.size();i++){auto x=xs[i];for(auto r:rs)step(x,r);err+=x!=ys[i];}auto c=now();cout<<depth<<" "<<chrono::duration<double>(b-a).count()<<" "<<chrono::duration<double>(c-b).count()<<" "<<err<<endl;}}}
