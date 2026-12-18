#include <array>
#include <random>
#include <cmath>
#include <iostream>
#include <fstream>
#include <algorithm>
using namespace std;
constexpr int N=24,D=4,T=8;
struct Net{
 int e[N][D]; double w[N][D],u[N],v[N],b[N],o[N],bias=0;
 Net(int seed,bool oct){mt19937 g(seed),top(seed+999); normal_distribution<double> z(0,.25);
 for(int i=0;i<N;i++){int k=0;for(int j=0;j<6;j++)if(j!=i%6&&j!=(i%6^1))e[i][k++]=i/6*6+j;
 if(!oct){for(int j=0;j<D;j++){int a;bool ok;do{a=i/6*6+top()%6;ok=a!=i;for(int l=0;l<j;l++)ok &= a!=e[i][l];}while(!ok);e[i][j]=a;}}
 for(auto &a:w[i])a=z(g);u[i]=z(g);v[i]=z(g);o[i]=z(g);b[i]=0;}}
 double run(int bits,int len,bool train){double h[T+1][N]={},x[T]={};int parity=0;
 for(int t=0;t<len;t++){int bit=(bits>>t)&1;parity^=bit;x[t]=bit?1:-1;
 for(int i=0;i<N;i++){double a=b[i]+u[i]*x[t]+v[i];for(int j=0;j<D;j++)a+=w[i][j]*h[t][e[i][j]];h[t+1][i]=tanh(a);}}
 double a=bias;for(int i=0;i<N;i++)a+=o[i]*h[len][i];double p=1/(1+exp(-a));
 if(train){double dw[N][D]={},du[N]={},dv[N]={},db[N]={},dh[N],next[N];double err=p-parity,lr=.015;
 for(int i=0;i<N;i++){dh[i]=err*o[i];o[i]-=lr*err*h[len][i];}bias-=lr*err;
 for(int t=len-1;t>=0;t--){fill(next,next+N,0);for(int i=0;i<N;i++){double d=dh[i]*(1-h[t+1][i]*h[t+1][i]);du[i]+=d*x[t];dv[i]+=d;db[i]+=d;for(int j=0;j<D;j++){dw[i][j]+=d*h[t][e[i][j]];next[e[i][j]]+=d*w[i][j];}}copy(next,next+N,dh);}
 for(int i=0;i<N;i++){u[i]-=lr*du[i];v[i]-=lr*dv[i];b[i]-=lr*db[i];for(int j=0;j<D;j++)w[i][j]-=lr*dw[i][j];}}
 return (p>=.5)==parity;}
 void save(string path){ofstream f(path,ios::binary);f.write(reinterpret_cast<const char*>(this),sizeof(*this));}
};
int main(){for(int seed=1;seed<=5;seed++)for(bool oct:{true,false}){Net n(seed,oct);mt19937 g(seed+100);for(int s=0;s<50000;s++){int len=2+g()%4;n.run(g()%(1<<len),len,true);}cout<<seed<<" "<<oct;for(int len=2;len<=8;len++){double a=0;for(int x=0;x<(1<<len);x++)a+=n.run(x,len,false);cout<<" "<<a/(1<<len);}cout<<endl;n.save("oct_"+to_string(seed)+"_"+to_string(oct)+".bin");}}
