#define main previous_main
#include "adaptive_v10.cpp"
#undef main
struct Event{int s,o,t;bool low;};
struct Result{double ns,excess;int changes;uint64_t hash;};
template<int B> Result run(const vector<Event>& e){
 Memory m;m.migrate(true);int block=B>0?B:64,stable=0,age=0;bool last=true;long excess=0;uint64_t hash=0;
 auto start=chrono::steady_clock::now();
 for(size_t base=0;base<e.size();){
 bool low=e[base].low;
 if(low!=last){stable=0;age=0;}else stable++;
 if constexpr(B<=0){if(low!=last)block=16;else if(stable>=8)block=min(1024,block*2),stable=0;}
 if(low){age=0;if(!m.compact())m.migrate(true);}
 else if(m.compact() && age>=(B==-2?2048:1024))m.migrate(false);
 last=low;size_t end=min(base+block,e.size());
 for(size_t i=base;i<end;i++){auto &v=e[i];if constexpr(B<0){if(v.low){if(!m.compact())m.migrate(true);if constexpr(B==-2)age=-int(end-base);else age=0;}}hash=hash*31+m.predict(v.s)+2;m.update(v.s,v.o,1);excess+=v.low&&!m.compact();}
 age+=end-base;base=end;
 }
 return {chrono::duration<double,nano>(chrono::steady_clock::now()-start).count()/e.size(),double(excess)/e.size(),m.switches-1,hash};
}
int main(){
 for(int period:{128,1000,4000})for(int noise:{0,1,10}){
 vector<double> times[6];double ex[6]={};long sw[6]={};
 for(int seed=0;seed<12;seed++){
 mt19937 g(seed+40000);vector<Event> e;int labels[256];for(auto &x:labels)x=g()%2?1:-1;
 for(int i=0;i<240000;i++){int s=g()%256,t=labels[s],o=g()%100<25?-t:t;bool low=(i/period)%2==0;if(g()%100<unsigned(noise))low=!low;e.push_back({s,o,t,low});}
 Result r[6];for(int k=0;k<6;k++){int j=(k+seed)%6;switch(j){case 0:r[j]=run<16>(e);break;case 1:r[j]=run<64>(e);break;case 2:r[j]=run<256>(e);break;case 3:r[j]=run<1024>(e);break;case 4:r[j]=run<0>(e);break;case 5:r[j]=run<-2>(e);break;}}
 for(int j=0;j<6;j++){if(r[j].hash!=r[0].hash)return 2;times[j].push_back(r[j].ns);ex[j]+=r[j].excess;sw[j]+=r[j].changes;}
 }
 for(int j=0;j<6;j++){sort(times[j].begin(),times[j].end());cout<<period<<" "<<noise<<" "<<j<<" "<<(times[j][5]+times[j][6])/2<<" "<<ex[j]/12<<" "<<sw[j]/12.<<"\n";}
 }}
