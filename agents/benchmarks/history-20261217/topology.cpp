#include <random>
#include <iostream>
#include <array>
#include <algorithm>
using namespace std;
int main(){for(int mode=0;mode<3;mode++){long reach=0,steps=0,total=0;for(int seed=0;seed<1000;seed++){mt19937 g(seed);bool edge[6][6]={};for(int i=0;i<6;i++)for(int j=0;j<6;j++)if(i!=j)edge[i][j]=mode==0?j!=(i^1):mode==1?((i+1)%6==j||(j+1)%6==i):true;for(int start=0;start<6;start++){unsigned s=1u<<start;for(int t=1;t<=3;t++){unsigned next=s;for(int i=0;i<6;i++)if(s>>i&1)for(int j=0;j<6;j++)if(edge[i][j]&&g()%100<50)next|=1u<<j;s=next;reach+=__builtin_popcount(s);total+=6;steps+=s==63;}}}cout<<mode<<" "<<double(reach)/total<<" "<<steps<<endl;}}
