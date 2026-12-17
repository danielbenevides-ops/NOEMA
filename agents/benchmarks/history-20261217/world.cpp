#include <array>
#include <random>
#include <iostream>
#include <algorithm>
using namespace std;
struct Brain{
 int w[6][4][6]{};
 int predict(int s,int a){return max_element(w[s][a],w[s][a]+6)-w[s][a];}
 void learn(int s,int a,int t){for(auto &v:w[s][a])v/=2;w[s][a][t]+=8;}
 int plan(int s,int goal){int dist[6],first[6],q[6],h=0,n=0;fill(dist,dist+6,-1);dist[s]=0;q[n++]=s;first[s]=0;
 while(h<n){int x=q[h++];for(int a=0;a<4;a++){int y=predict(x,a);if(dist[y]>=0)continue;dist[y]=dist[x]+1;first[y]=x==s?a:first[x];q[n++]=y;}}
 return dist[goal]<0?0:first[goal];}
};
int main(){long good=0,random=0,total=0;for(int seed=0;seed<1000;seed++){mt19937 g(seed);Brain b;int env[6][4];for(int s=0;s<6;s++){int k=0;for(int t=0;t<6;t++)if(t!=s&&t!=(s^1))env[s][k++]=t;shuffle(env[s],env[s]+4,g);}
 for(int i=0;i<240;i++){int s=g()%6,a=g()%4;b.learn(s,a,env[s][a]);}
 for(int s=0;s<6;s++)for(int goal=0;goal<6;goal++)if(s!=goal){int x=s,y=s;for(int t=0;t<2;t++){if(x!=goal)x=env[x][b.plan(x,goal)];if(y!=goal)y=env[y][g()%4];}good+=x==goal;random+=y==goal;total++;}}
 cout<<good<<" "<<random<<" "<<total<<endl;}
