#include <bits/stdc++.h>
using namespace std;
volatile int sink;
int main(){
 const int N=1<<20,R=256;
 vector<int> x(N); mt19937 g(42);
 for(auto &v:x)v=int(g()%3)-1;
 for(int margin:{0,1024,65536,N}){
 long long a=0,b=0,steps=0;
 for(int rep=0;rep<5;rep++){
 auto t=chrono::steady_clock::now();
 int z=0;
 for(int r=0;r<R;r++){int p=margin+(r&1); for(int i=0;i<N;i++)p+=x[i]; z+=p>=0;}
 sink=z; auto u=chrono::steady_clock::now();
 int q=0;
 for(int r=0;r<R;r++){int p=margin+(r&1),i=0; while(i<N && p<N-i && p>=-(N-i)){p+=x[i++];} q+=p>=0;steps+=i;}
 sink=q;auto v=chrono::steady_clock::now();
 if(z!=q)return 2;
 a+=chrono::duration_cast<chrono::nanoseconds>(u-t).count();b+=chrono::duration_cast<chrono::nanoseconds>(v-u).count();
 }
 cout<<margin<<" "<<a<<" "<<b<<" "<<double(a)/b<<" "<<steps/1280<<endl;
 }
}
