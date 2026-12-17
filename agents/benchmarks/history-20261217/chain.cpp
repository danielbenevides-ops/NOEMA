#include <array>
#include <vector>
#include <random>
#include <algorithm>
#include <chrono>
#include <iostream>
using namespace std;
struct T{array<unsigned,24> p;unsigned s;unsigned run(unsigned x)const{unsigned y=s;for(int j=0;j<24;j++)y^=((x>>p[j])&1)<<j;return y;}};
T compose(T a,T b){T c;c.s=b.run(a.s);for(int j=0;j<24;j++)c.p[j]=a.p[b.p[j]];return c;}
int main(){mt19937 g(42);vector<unsigned>x(20000);for(auto &v:x)v=g()&0xffffff;for(int depth:{16,256,8192}){vector<T> ts(depth);for(auto &t:ts){for(int j=0;j<24;j++)t.p[j]=j;shuffle(t.p.begin(),t.p.end(),g);t.s=g()&0xffffff;}auto now=chrono::steady_clock::now;auto a=now();T c=ts[0];for(int i=1;i<depth;i++)c=compose(c,ts[i]);vector<unsigned> fast;for(auto v:x)fast.push_back(c.run(v));auto b=now();int errors=0;for(int i=0;i<(int)x.size();i++){unsigned v=x[i];for(auto &t:ts)v=t.run(v);errors+=v!=fast[i];}auto d=now();cout<<depth<<" "<<chrono::duration<double>(b-a).count()<<" "<<chrono::duration<double>(d-b).count()<<" "<<errors<<endl;}}
