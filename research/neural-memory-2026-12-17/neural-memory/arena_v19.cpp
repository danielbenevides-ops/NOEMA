#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <random>
#include <chrono>
using namespace std;
struct Arena {
 array<array<uint8_t,128>,16> pages{};
 array<int8_t,16> owner{};
 array<int8_t,8> extra{};
 Arena(){owner.fill(-1);extra.fill(-1);for(int i=0;i<8;i++)owner[i]=i;}
 int get(int m,int i)const{int p=extra[m];if(p>=0)return pages[i<128?m:p][i%128];return (pages[m][i/2]>>((i%2)*4))&15;}
 void put(int m,int i,int x){assert(x>=0&&x<16);int p=extra[m];if(p>=0)pages[i<128?m:p][i%128]=x;else{auto &v=pages[m][i/2];int k=(i%2)*4;v=(v&~(15<<k))|(x<<k);}}
 bool expand(int m,int cap){if(extra[m]>=0)return true;int used=0,p=-1;for(int j=8;j<16;j++){if(owner[j]>=0)used++;else if(p<0)p=j;}if(used>=cap||p<0)return false;
 for(int i=127;i>=64;i--){auto v=pages[m][i];pages[p][2*i-128]=v&15;pages[p][2*i-127]=v>>4;}
 for(int i=63;i>=0;i--){auto v=pages[m][i];pages[m][2*i]=v&15;pages[m][2*i+1]=v>>4;}owner[p]=m;extra[m]=p;return true;}
 void compact(int m){int p=extra[m];if(p<0)return;for(int i=0;i<64;i++)pages[m][i]=pages[m][2*i]|(pages[m][2*i+1]<<4);for(int i=0;i<64;i++)pages[m][i+64]=pages[p][2*i]|(pages[p][2*i+1]<<4);owner[p]=-1;extra[m]=-1;}
};
int main(){long denied=0,moves=0,reuses=0;auto t=chrono::steady_clock::now();
for(int seed=0;seed<20;seed++){mt19937 g(seed);Arena a;array<array<int,256>,8> ref{};int cap=4;
for(int i=0;i<100000;i++){int m=g()%8,j=g()%256,x=g()%16;a.put(m,j,x);ref[m][j]=x;
if(i%13==0){cap=g()%9;int n=0;for(int k=0;k<8;k++)n+=a.extra[k]>=0;for(int k=0;k<8&&n>cap;k++)if(a.extra[k]>=0){a.compact(k);n--;moves++;}}
if(i%3==0){if(a.extra[m]>=0){a.compact(m);moves++;}else if(a.expand(m,cap)){moves++;reuses++;}else denied++;}
int n=0;for(int k=0;k<8;k++){if(a.extra[k]>=0){n++;assert(a.owner[a.extra[k]]==k);}assert(a.get(k,j)==ref[k][j]);}assert(n<=cap);
if(i%101==0)for(int k=0;k<8;k++)for(int z=0;z<256;z++)assert(a.get(k,z)==ref[k][z]);
}}
cout<<"bytes "<<sizeof(Arena)<<" updates 2000000 migrations "<<moves<<" grants "<<reuses<<" denied "<<denied<<" elapsed_ms "<<chrono::duration<double,milli>(chrono::steady_clock::now()-t).count()<<"\n";}
