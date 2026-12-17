#include <cstring>
#include <cstdint>
#if __BYTE_ORDER__ != __ORDER_LITTLE_ENDIAN__
#error "Requires little-endian words"
#endif
// Join pairs of 3-bit operations, then combine the two 6-bit groups.
unsigned index4(const unsigned char* p) {
  uint32_t word;
  std::memcpy(&word,p,sizeof word);
  uint32_t pairs=(word | (word >> 5)) & 0x003f003fu;
  return (pairs | (pairs >> 10)) & 4095u;
}
#include <array>
#include <vector>
#include <random>
#include <algorithm>
#include <chrono>
#include <iostream>
using namespace std;
using W=vector<unsigned char>;
using P=array<unsigned char,8>;
volatile unsigned sink;
unsigned direct(const W&w,unsigned s){for(unsigned i:w){if(s==i)++s;else if(s==i+1)--s;}return s;}
P compile(const W&w){P p{0,1,2,3,4,5,6,7};for(auto it=w.rbegin();it!=w.rend();++it)swap(p[*it],p[*it+1]);return p;}
unsigned fused(const W&w,unsigned s){static constexpr auto tab=[](){array<array<unsigned char,8>,4096> t{};for(unsigned k=0;k<t.size();k++)for(unsigned s=0;s<8;s++){unsigned v=s;for(int j=0;j<4;j++){unsigned i=(k>>(3*j))&7;if(i<7){if(v==i)++v;else if(v==i+1)--v;}}t[k][s]=v;}return t;}();size_t j=0;for(;j+4<=w.size();j+=4)s=tab[index4(w.data()+j)][s];for(;j<w.size();j++){unsigned i=w[j];if(s==i)++s;else if(s==i+1)--s;}return s;}

unsigned baseline(const W& w, unsigned s) {
  static constexpr auto t=[] {
    array<P,7> a{};
    for(unsigned i=0;i<7;i++) for(unsigned j=0;j<8;j++)
      a[i][j]=j==i ? j+1 : j==i+1 ? j-1 : j;
    return a;
  }();
  for(unsigned i:w) s=t[i][s];
  return s;
}
int main(){
  unsigned checks=0;
  for(unsigned len=0,n=1;len<=7;len++,n*=7){
    W w(len);
    for(unsigned k=0;k<n;k++){
      unsigned code=k;
      for(auto& i:w){i=code%7;code/=7;}
      for(unsigned s=0;s<8;s++){
        auto expected=direct(w,s);
        if(fused(w,s)!=expected || baseline(w,s)!=expected) return 2;
        ++checks;
      }
    }
  }
  cout<<"checks "<<checks<<"\n";
  for(unsigned seed:{41001,41011,41017,41023,41039}){mt19937 g(seed);vector<W> ws(2000);vector<unsigned> states;for(auto&w:ws){w.resize(64+g()%193);for(auto&i:w)i=g()%7;states.push_back(g()%8);}for(auto&w:ws)for(unsigned s=0;s<8;s++)if(direct(w,s)!=fused(w,s)||baseline(w,s)!=direct(w,s))return 1;vector<double> ratios;for(int r=0;r<21;r++){double t[2];for(int k=0;k<2;k++){int mode=(k+r)%2;auto a=chrono::steady_clock::now();unsigned z=0;for(int rep=0;rep<1;rep++)for(unsigned j=0;j<ws.size();j++)z+=mode?fused(ws[j],states[j]):baseline(ws[j],states[j]);sink=z;t[mode]=chrono::duration<double>(chrono::steady_clock::now()-a).count();}ratios.push_back(t[0]/t[1]);}sort(ratios.begin(),ratios.end());cout<<seed<<" "<<ratios[10]<<" "<<ratios.front()<<"\n";}}
