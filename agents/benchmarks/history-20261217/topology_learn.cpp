#include <random>
#include <iostream>
#include <algorithm>
#include <array>
using namespace std;
int main(){for(int period:{100,1000})for(int noise:{10,30}){long hit[3]={},n=0;for(int seed=0;seed<500;seed++){mt19937 g(seed);int w[6][6]={},last[6]={};int p[6]={1,0,3,2,5,4};for(int t=0;t<4000;t++){if(t%period==0)shuffle(p,p+6,g);int x[6],y[6];for(auto &v:x)v=g()%2;for(int i=0;i<6;i++)y[i]=x[p[i]];for(int i=0;i<6;i++){int b=0;for(int j=1;j<6;j++)if(w[i][j]>w[i][b])b=j;int oct=(i+2)%6;for(int j=0;j<6;j++)if(j!=i&&j!=(i^1)&&w[i][j]>w[i][oct])oct=j;if(t>=100){hit[0]+=x[b]==y[i];hit[1]+=x[oct]==y[i];hit[2]+=x[last[i]]==y[i];n++;}int o=y[i]^(g()%100<noise);for(int j=0;j<6;j++)w[i][j]=clamp(w[i][j]+(x[j]==o?1:-1),-16,16);if(x[last[i]]!=o){for(int j=0;j<6;j++)if(x[j]==o){last[i]=j;break;}}}}}cout<<period<<" "<<noise;for(auto h:hit)cout<<" "<<double(h)/n;cout<<endl;}}
