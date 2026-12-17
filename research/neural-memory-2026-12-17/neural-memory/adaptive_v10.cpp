#include <random>
#include <cassert>
#include <iostream>
#include <algorithm>
#include <array>
#include <memory>
#include <vector>
#include <chrono>
using namespace std;
struct Memory {
 vector<uint8_t> evidence=vector<uint8_t>(256);
 array<uint16_t,256> state{};
 int root=0,occupied=0,switches=0;
 bool compact() const{return evidence.size()==128;}
 int get(int s) const{return compact()?(evidence[s/2]>>((s&1)*4))&15:evidence[s];}
 void put(int s,int x){if(compact()){int shift=(s&1)*4;auto &e=evidence[s/2];e=(e&~(15<<shift))|(x<<shift);}else evidence[s]=x;}
 void migrate(bool packed){if(packed==compact())return;vector<uint8_t> next(packed?128:256);for(int i=0;i<256;i++){int x=get(i);if(packed)next[i/2]|=x<<((i&1)*4);else next[i]=x;}evidence.swap(next);switches++;}
 int slots() const{return occupied;}
 size_t bytes() const{return sizeof(Memory)+evidence.capacity();}
 int predict(int s) const{return (state[s]?int(state[s]&31)-8:root)>=0?1:-1;}
 void update(int s,int o,int penalty){
 int r=root>=0?1:-1;auto &w=state[s];
 if(!w){int x=clamp(get(s)+(r==o?-1:2),0,12);if(x>=10){w=2048|(24<<5)|(o+8);occupied++;x=0;}put(s,x);}
 else{int v=int(w&31)-8,u=int((w>>5)&63)-16;int p=v>=0?1:-1;v=clamp(v+o,-8,8);u=clamp(u+(p==o)-(r==o)-penalty,-16,16);if(u<=-12){w=0;occupied--;put(s,0);}else w=2048|((u+16)<<5)|(v+8);}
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
 long hits=0,n=0,slots=0,bytes=0,changes=0;
 auto start=chrono::steady_clock::now();
 for(int seed=0;seed<100;seed++){
 mt19937 g(seed+30000),policy(seed+90000);
 Memory m,reference;Controller c;int label[256];for(int &v:label)v=g()%2?1:-1;
 for(int i=0;i<6000;i++){
 int period=i<2000?250:i<4000?1000:3000;
 int s=g()%256,t=(i/period)%2?1:label[s],o=g()%100<static_cast<unsigned>(noise)?-t:t;
 if(i%128==0)m.migrate((i/128)%2);
 int p=m.predict(s),size=m.slots();assert(p==reference.predict(s));
 if(i>=500){hits+=p==t;slots+=size;bytes+=m.bytes();n++;}
 m.update(s,o,mode==3?c.arm:mode);reference.update(s,o,mode==3?c.arm:mode);assert(m.state==reference.state && m.root==reference.root && m.occupied==reference.occupied);if(i%128==0)for(int j=0;j<256;j++)assert(m.get(j)==reference.get(j));
 if(mode==3)c.observe((p==o)-.015*size,policy);
 }changes+=m.switches;}
 double ns=chrono::duration<double,nano>(chrono::steady_clock::now()-start).count()/(100*6000);
 cout<<noise<<" "<<mode<<" "<<double(hits)/n<<" "<<double(slots)/n<<" "<<ns<<" "<<double(bytes)/n<<" "<<changes<<"\n";
 }}
