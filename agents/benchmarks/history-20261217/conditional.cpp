#include <vector>
#include <array>
#include <random>
#include <chrono>
#include <iostream>
using namespace std;
struct Rule{unsigned test,mask,yes,no;unsigned run(unsigned x)const{return x^((x&test)?yes:no);}};
int main(){mt19937 g(42);for(int depth:{64,1024,16384}){vector<Rule> r(depth);for(auto &a:r)a={1u<<(g()%8),255,g()%256,g()%256};vector<unsigned>x(100000);for(auto &v:x)v=g()%256;auto now=chrono::steady_clock::now;for(int rep=0;rep<3;rep++){auto a=now();array<unsigned,256> table;for(unsigned i=0;i<256;i++){unsigned v=i;for(auto &t:r)v=t.run(v);table[i]=v;}vector<unsigned> y; y.reserve(x.size());for(auto v:x)y.push_back(table[v]);auto b=now();unsigned errors=0;for(unsigned i=0;i<x.size();i++){unsigned v=x[i];for(auto &t:r)v=t.run(v);errors+=v!=y[i];}auto c=now();cout<<depth<<" "<<chrono::duration<double>(b-a).count()<<" "<<chrono::duration<double>(c-b).count()<<" "<<errors<<endl;}}}
