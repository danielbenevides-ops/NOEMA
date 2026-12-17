#include <array>
#include <iostream>
#include <random>
using namespace std;
// Six vertices, opposite pairs (0,1),(2,3),(4,5).
// Local reward-modulated transition counts, no gradients.
struct Cell {
 array<array<unsigned,6>,6> w{};
 unsigned predict(unsigned s) const {
 unsigned best=6;
 for(unsigned j=0;j<6;j++)if(j!=s && j!=(s^1) && (best==6 || w[s][j]>w[s][best]))best=j;
 return best;
 }
 void learn(unsigned s,unsigned t){
 if(s==t || (s^1)==t)return;
 for(auto &v:w[s])v/=2;
 w[s][t]+=8;
 }
};
int main(){
 unsigned total=0,adapt=0,base=0;
 for(unsigned seed=0;seed<100;seed++){
 mt19937 g(seed);Cell c;unsigned prev=0;
 for(unsigned i=0;i<1200;i++){
 unsigned s=g()%6;unsigned t=(s+(i<600?2:4))%6;
 unsigned p=c.predict(s);
 if(i>=600){total++;adapt+=p==t;base+=((s+2)%6)==t;}
 c.learn(s,t);prev=t;
 }
 }
 cout<<"adaptation "<<adapt<<"/"<<total<<" frozen "<<base<<"/"<<total<<"\n";
}
