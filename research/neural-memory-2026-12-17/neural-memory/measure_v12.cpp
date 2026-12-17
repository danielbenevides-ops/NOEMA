#define main old_main
#include "adaptive_v10.cpp"
#undef main
int main(){
 for(int trial=0;trial<9;trial++){
 Memory m; for(int j=0;j<256;j++)m.put(j,j%10);
 volatile unsigned checksum=0;
 for(bool packed:{false,true}){
 m.migrate(!packed);auto start=chrono::steady_clock::now();
 for(int i=0;i<20000;i++){m.migrate(packed);checksum+=m.get(i%256);m.migrate(!packed);}
 auto end=chrono::steady_clock::now();
 cout<<"roundtrip "<<trial<<" "<<packed<<" "<<chrono::duration<double,nano>(end-start).count()/20000<<" "<<checksum<<"\n";
 }
 }
}
