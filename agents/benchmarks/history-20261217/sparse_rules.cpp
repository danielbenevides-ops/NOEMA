#include <array>
#include <vector>
#include <random>
#include <chrono>
#include <iostream>
#include <cstdint>
using namespace std;
struct R{unsigned block,test,a,b;};
int main(){mt19937 g(51);for(int depth:{64,1024,8192}){vector<R> rs;for(int i=0;i<depth;i++)rs.push_back({unsigned(g()%8),1u<<(g()%8),unsigned(g()%256),unsigned(g()%256)});vector<uint64_t> xs(20000);for(auto &x:xs)x=(uint64_t(g())<<32)|g();for(int rep=0;rep<3;rep++){auto now=chrono::steady_clock::now;auto a=now();array<array<unsigned,256>,8> tab;for(auto &t:tab)for(unsigned j=0;j<256;j++)t[j]=j;for(auto r:rs)for(auto &v:tab[r.block])v^=(v&r.test)?r.a:r.b;vector<uint64_t> ys;ys.reserve(xs.size());for(auto x:xs){uint64_t y=0;for(int k=0;k<8;k++)y|=uint64_t(tab[k][(x>>(8*k))&255])<<(8*k);ys.push_back(y);}auto b=now();int err=0;for(unsigned i=0;i<xs.size();i++){auto x=xs[i];for(auto r:rs){unsigned v=(x>>(8*r.block))&255;x^=uint64_t((v&r.test)?r.a:r.b)<<(8*r.block);}err+=x!=ys[i];}auto c=now();cout<<depth<<" "<<chrono::duration<double>(b-a).count()<<" "<<chrono::duration<double>(c-b).count()<<" "<<err<<endl;}}}
