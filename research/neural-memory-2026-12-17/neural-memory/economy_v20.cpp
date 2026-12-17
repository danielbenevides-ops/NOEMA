#include <algorithm>
#define main previous_main
#include "arena_v19.cpp"
#undef main
struct Result{double reward;long moves;};
Result run(int seed,int period,int policy){
 mt19937 g(seed);Arena a;array<double,8> score{};double reward=0;long moves=0;int cap=4;
 for(int i=0;i<120000;i++){
 int hot=(i/period)%8,m=g()%100<65?hot:g()%8,j=g()%256,x=g()%16;
 a.put(m,j,x);
 reward+=a.extra[m]>=0;
 score[m]+=1;
 if(i%64==63){
 cap=2+(i/4096)%5;
 array<int,8> order{0,1,2,3,4,5,6,7};
 if(policy)sort(order.begin(),order.end(),[&](int x,int y){return score[x]+(policy==2&&a.extra[x]>=0?8:0)>score[y]+(policy==2&&a.extra[y]>=0?8:0);});
 bool keep[8]={};for(int k=0;k<cap;k++)keep[order[k]]=true;
 for(int k=0;k<8;k++)if(!keep[k]&&a.extra[k]>=0){a.compact(k);moves++;}
 for(int k=0;k<8;k++)if(keep[k]&&a.extra[k]<0){assert(a.expand(k,cap));moves++;}
 for(auto &s:score)s*=.5;
 int n=0;for(int k=0;k<8;k++)n+=a.extra[k]>=0;assert(n<=cap);
 }
 assert(a.get(m,j)==x);
 }
 return {reward/120000,moves};
}
int main(){for(int period:{128,1024,8192})for(int p=0;p<3;p++){double r=0,m=0;for(int s=0;s<40;s++){auto v=run(s+90000,period,p);r+=v.reward;m+=v.moves;}cout<<period<<" "<<p<<" "<<r/40<<" "<<m/40<<"\n";}}
