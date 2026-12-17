#include <random>
#include <iostream>
#include <algorithm>
using namespace std;
int main(){for(int period:{100,1000})for(int noise:{10,30}){long hit[4]={},n=0;for(int seed=5000;seed<5500;seed++){mt19937 g(seed);int p[6]={0,1,2,3,4,5},w[4][6][6]={},active[6]={0,1,2,3,4,5};for(int t=0;t<4000;t++){if(t%period==0)shuffle(p,p+6,g);int x[6];for(auto &v:x)v=g()%2;for(int i=0;i<6;i++){int y=x[p[i]],o=y^(g()%100<noise);for(int m=0;m<4;m++){int b=0;for(int j=1;j<6;j++)if(w[m][i][j]>w[m][i][b])b=j;if(t>=100)hit[m]+=x[b]==y;int probe=(t+i)%6;for(int j=0;j<6;j++)if(m==0|| (m==1&&(j==b||j==probe)) || (m==2&&(j==probe||j==(probe+3)%6)) || (m==3&&(j==b||j==probe))){int d=x[j]==o?1:-1;w[m][i][j]=clamp(w[m][i][j]+d,-16,16);}if(m==3&&t%8==0)for(int j=0;j<6;j++)w[m][i][j]=w[m][i][j]*3/4;}if(t>=100)n++;}}}cout<<period<<" "<<noise;for(auto h:hit)cout<<" "<<double(h)/n;cout<<endl;}}
