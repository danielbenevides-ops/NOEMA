#include <algorithm>
#include <cmath>
#define main previous_main
#include "arena_v19.cpp"
#undef main
int main(){
for(int period:{128,1024,8192})for(int policy=0;policy<9;policy++){
 double acc=0,base=0;long moves=0;
 for(int seed=0;seed<40;seed++){
 mt19937 g(seed+95000);Arena a;array<double,8> score{},gain{},count{},freq{},fast{},slow{};array<array<double,8>,2> contextGain{},contextCount{};double belief=0;int inferred=0;long correct=0;
 for(int i=0;i<120000;i++){
 int hot=(i/period)%8,m=g()%100<65?hot:g()%8,j=g()%256;
 int truth=g()%2;int coarse=truth^(g()%100<35);int fine=coarse;
 if(g()%100<((m+(i/30000))%2?10:80))fine=truth;
 int expanded=a.extra[m]>=0;int context=policy==8?inferred:(i/30000)%2;correct+=context==(i/30000)%2;
 acc+=(expanded?fine:coarse)==truth;base+=coarse==truth;
 score[m]+=policy==3?(expanded?double((fine==truth)-(coarse==truth)):0.05):policy==2?double((fine==truth)-(coarse==truth)):1.;
 freq[m]+=1;if(expanded){double d=(fine==truth)-(coarse==truth);if(policy==8){belief=.98*belief+.02*(m%2?-1:1)*(d-.1575);if(belief>.04)inferred=0;else if(belief<-.04)inferred=1;}gain[m]+=d;count[m]++;contextGain[context][m]+=d;contextCount[context][m]++;fast[m]=.9*fast[m]+.1*d;slow[m]=.99*slow[m]+.01*d;}a.put(m,j,truth);
 if(i%64==63){
 int cap=2+(i/4096)%5;array<int,8> order{0,1,2,3,4,5,6,7};
 if(policy>=4)stable_sort(order.begin(),order.end(),[&](int x,int y){auto v=[&](int k){return freq[k]*(policy>=7?(contextGain[context][k]/(contextCount[context][k]+1)+0.35/sqrt(contextCount[context][k]+1)):(gain[k]/(count[k]+1)+0.35/sqrt(count[k]+1)))+(a.extra[k]>=0?2:0);};return v(x)>v(y);});else if(policy==3 && (i/64)%16==0)rotate(order.begin(),order.begin()+(i/1024)%8,order.end());else if(policy)stable_sort(order.begin(),order.end(),[&](int x,int y){return score[x]+(a.extra[x]>=0?2:0)>score[y]+(a.extra[y]>=0?2:0);});
 bool keep[8]={};for(int k=0;k<cap;k++)keep[order[k]]=true;
 for(int k=0;k<8;k++)if(!keep[k]&&a.extra[k]>=0){a.compact(k);moves++;}
 for(int k=0;k<8;k++)if(keep[k]&&a.extra[k]<0){assert(a.expand(k,cap));moves++;}
 for(auto &s:score)s*=.5;for(int k=0;k<8;k++){double decay=policy==5?(abs(fast[k]-slow[k])>.12?.70:.99):policy==6?.70:.95;gain[k]*=decay;count[k]*=decay;freq[k]*=.5;}
 int n=0;for(int k=0;k<8;k++)n+=a.extra[k]>=0;assert(n<=cap);
 }
 }}
 cout<<period<<" "<<policy<<" "<<acc/4800000<<" "<<base/4800000<<" "<<moves/40.<<"\n";
}}
