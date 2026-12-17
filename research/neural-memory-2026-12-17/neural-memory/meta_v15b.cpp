#define main previous_main
#include "adaptive_v10.cpp"
#undef main
struct Event {int s,o,t;bool low;};
template<bool Adaptive> double bench(const vector<Event>& events,long &hits,long &changes){
 Memory m;m.migrate(true);int streak=0;hits=0;
 auto start=chrono::steady_clock::now();
 for(size_t base=0;base<events.size();base+=64){
 if constexpr(Adaptive){
 if(events[base].low){streak=0;if(!m.compact())m.migrate(true);}
 else if(m.compact() && ++streak>=16)m.migrate(false);
 }
 for(size_t i=base;i<min(base+64,events.size());i++){
 const auto &e=events[i];hits+=m.predict(e.s)==e.t;m.update(e.s,e.o,1);
 }}
 changes=m.switches-1;
 return chrono::duration<double,nano>(chrono::steady_clock::now()-start).count()/events.size();
}
int main(){
 for(int period:{128,1000,4000})for(int noise:{0,1,10}){
 vector<Event> events;mt19937 g(42);int labels[256];for(auto &x:labels)x=g()%2?1:-1;
 for(int i=0;i<1200000;i++){int s=g()%256,t=labels[s],o=g()%100<25?-t:t;bool low=(i/period)%2==0;if(g()%100<unsigned(noise))low=!low;events.push_back({s,o,t,low});}
 vector<double>a,b;long h1,h2,c1,c2;
 for(int k=0;k<9;k++){if(k%2){a.push_back(bench<true>(events,h1,c1));b.push_back(bench<false>(events,h2,c2));}else{b.push_back(bench<false>(events,h2,c2));a.push_back(bench<true>(events,h1,c1));}if(h1!=h2)return 2;}
 sort(a.begin(),a.end());sort(b.begin(),b.end());
 cout<<period<<" "<<noise<<" "<<b[4]<<" "<<a[4]<<" "<<c2<<" "<<c1<<" "<<double(h1)/events.size()<<"\n";
 }}
