#include <array>
#include <random>
#include <iostream>
using namespace std;
struct Cell{int w[6][6]{};void learn(int a,int b){for(auto &x:w[a])x/=2;w[a][b]+=8;}int predict(int a){int b=-1;for(int j=0;j<6;j++)if(j!=a&&j!=(a^1)&&(b<0||w[a][j]>w[a][b]))b=j;return b;}};
int main(){int good=0,base=0,n=0;for(int seed=0;seed<1000;seed++){mt19937 g(seed);Cell a,b;int shift1=g()%2?2:4,shift2=g()%2?2:4;for(int i=0;i<100;i++){int x=g()%6;a.learn(x,(x+shift1)%6);x=g()%6;b.learn(x,(x+shift2)%6);}for(int x=0;x<6;x++){int y=(x+shift1+shift2)%6;good+=b.predict(a.predict(x))==y;base+=x==y;n++;}}cout<<good<<" "<<base<<" "<<n<<endl;}
