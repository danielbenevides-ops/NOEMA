#include <random>
#include <iostream>
#include <algorithm>
#include <array>
#include <memory>
#include <vector>
#include <chrono>
using namespace std;
struct Memory {
 struct Entry {uint8_t key;int8_t value,utility;};
 struct Dense {array<int8_t,16> value{},utility{};uint16_t mask=0;};
 struct Page {vector<Entry> sparse;unique_ptr<Dense> dense;int n=0;};
 array<int8_t,256> evidence{};
 array<unique_ptr<Page>,16> pages{};
 int root=0,occupied=0,switches=0;
 int slots() const{return occupied;}
 size_t bytes() const{size_t b=sizeof(Memory);for(auto &p:pages)if(p)b+=sizeof(Page)+p->sparse.capacity()*sizeof(Entry)+(p->dense?sizeof(Dense):0);return b;}
 int predict(int s) const{auto &p=pages[s/16];int j=s%16;if(p){if(p->dense){if(p->dense->mask&(1u<<j))return p->dense->value[j]>=0?1:-1;}else for(auto e:p->sparse)if(e.key==j)return e.value>=0?1:-1;}return root>=0?1:-1;}
 void update(int s,int o,int penalty){
 int r=root>=0?1:-1,j=s%16;auto &p=pages[s/16];
 int8_t *v=nullptr,*u=nullptr;size_t idx=0;
 if(p){if(p->dense){if(p->dense->mask&(1u<<j)){v=&p->dense->value[j];u=&p->dense->utility[j];}}else for(;idx<p->sparse.size();idx++)if(p->sparse[idx].key==j){v=&p->sparse[idx].value;u=&p->sparse[idx].utility;break;}}
 if(!v){evidence[s]=clamp(evidence[s]+(r==o?-1:2),0,12);if(evidence[s]>=10){
 if(!p)p=make_unique<Page>();
 if(p->dense){p->dense->mask|=1u<<j;p->dense->value[j]=o;p->dense->utility[j]=8;}else p->sparse.push_back({uint8_t(j),int8_t(o),8});
 p->n++;occupied++;evidence[s]=0;
 if(!p->dense&&p->n>=6){p->dense=make_unique<Dense>();for(auto e:p->sparse){p->dense->mask|=1u<<e.key;p->dense->value[e.key]=e.value;p->dense->utility[e.key]=e.utility;}vector<Entry>().swap(p->sparse);switches++;}
 }}else{
 int pred=*v>=0?1:-1;*v=clamp(*v+o,-8,8);*u=clamp(*u+(pred==o)-(r==o)-penalty,-16,16);
 if(*u<=-12){if(p->dense)p->dense->mask&=~(1u<<j);else{p->sparse[idx]=p->sparse.back();p->sparse.pop_back();}p->n--;occupied--;evidence[s]=0;
 if(!p->n)p.reset();else if(p->dense&&p->n<=2){for(int k=0;k<16;k++)if(p->dense->mask&(1u<<k))p->sparse.push_back({uint8_t(k),p->dense->value[k],p->dense->utility[k]});p->dense.reset();switches++;}
 }}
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
 Memory m;Controller c;int label[256];for(int &v:label)v=g()%2?1:-1;
 for(int i=0;i<6000;i++){
 int period=i<2000?250:i<4000?1000:3000;
 int s=g()%256,t=(i/period)%2?1:label[s],o=g()%100<static_cast<unsigned>(noise)?-t:t;
 int p=m.predict(s),size=m.slots();
 if(i>=500){hits+=p==t;slots+=size;bytes+=m.bytes();n++;}
 m.update(s,o,mode==3?c.arm:mode);
 if(mode==3)c.observe((p==o)-.015*size,policy);
 }changes+=m.switches;}
 double ns=chrono::duration<double,nano>(chrono::steady_clock::now()-start).count()/(100*6000);
 cout<<noise<<" "<<mode<<" "<<double(hits)/n<<" "<<double(slots)/n<<" "<<ns<<" "<<double(bytes)/n<<" "<<changes<<"\n";
 }}
