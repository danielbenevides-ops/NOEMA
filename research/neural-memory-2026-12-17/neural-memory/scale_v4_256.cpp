#include <random>
#include <iostream>
#include <algorithm>
#include <array>
#include <vector>
#include <chrono>
using namespace std;
struct Memory {
 struct Entry {uint8_t key; int8_t value,utility;};
 array<int8_t,256> evidence{};
 vector<Entry> active;
 int root=0;
 int slots() const {return active.size();}
 size_t bytes() const {return sizeof(Memory)+active.capacity()*sizeof(Entry);}
 int predict(int s) const {for(auto &e:active)if(e.key==s)return e.value>=0?1:-1;return root>=0?1:-1;}
 void update(int s,int o,int penalty){
 int r=root>=0?1:-1;
 auto it=find_if(active.begin(),active.end(),[&](auto &e){return e.key==s;});
 if(it==active.end()){
 evidence[s]=clamp(evidence[s]+(r==o?-1:2),0,12);
 if(evidence[s]>=10){active.push_back({uint8_t(s),int8_t(o),8});evidence[s]=0;}
 }else{
 int p=it->value>=0?1:-1;
 it->value=clamp(it->value+o,-8,8);
 it->utility=clamp(it->utility+(p==o)-(r==o)-penalty,-16,16);
 if(it->utility<=-12){*it=active.back();active.pop_back();evidence[s]=0;
 if(active.size()*4<=active.capacity())vector<Entry>(active).swap(active);}
 }
 root=clamp(root+o,-8,8);
 }
};
struct Controller {
 float score[3]={}; uint8_t count[3]={}; uint8_t arm=0;
 float reward=0; uint8_t steps=0;
 void observe(double r,mt19937 &g){
 reward+=r;steps++;
 if(steps==128){
 score[arm]=count[arm]? .7*score[arm]+.3*reward/steps:reward/steps;
 if(count[arm]<255)count[arm]++;
 if(g()%5==0)arm=g()%3;
 else {arm=0;for(int k=1;k<3;k++)if(!count[k]||(count[arm]&&score[k]>score[arm]))arm=k;}
 reward=0;steps=0;
 }
 }
};
int main(){
 cout<<"bytes_memory "<<sizeof(Memory)<<" bytes_controller "<<sizeof(Controller)<<"\n";
 for(int noise:{0,10,25})for(int mode=0;mode<4;mode++){
 long hits=0,n=0,slots=0,bytes=0;
 auto start=chrono::steady_clock::now();
 for(int seed=0;seed<100;seed++){
 mt19937 g(seed+30000),policy(seed+90000);
 Memory m;Controller c;int label[256];for(int &v:label)v=g()%2?1:-1;
 for(int i=0;i<6000;i++){
 int period=i<2000?250:i<4000?1000:3000;
 int s=g()%256,t=(i/period)%2?1:label[s],o=g()%100<static_cast<unsigned>(noise)?-t:t;
 int p=m.predict(s),size=m.slots();
 if(i>=500){hits+=p==t;slots+=size;bytes+=m.bytes();n++;}
 m.update(s,o,mode==3?c.arm:mode);
 if(mode==3)c.observe((p==o)-.015*size,policy);
 }}
 double ns=chrono::duration<double,nano>(chrono::steady_clock::now()-start).count()/(100*6000);
 cout<<noise<<" "<<mode<<" "<<double(hits)/n<<" "<<double(slots)/n<<" "<<ns<<" "<<double(bytes)/n<<"\n";
 }}
