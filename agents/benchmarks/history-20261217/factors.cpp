#include <random>
#include <iostream>
#include <algorithm>
#include <bit>
#include <vector>
using namespace std;
int main(){for(int noise:{0,5,10,20}){long hit=0,base=0,n=0;for(int seed=2000;seed<2500;seed++){mt19937 g(seed);int perm[24];for(int j=0;j<24;j++)perm[j]=j;shuffle(perm,perm+24,g);unsigned a[4],b[4];for(auto &x:a)x=g()%4096;for(auto &x:b)x=g()%4096;auto sample=[&](int u,int v){unsigned x=a[u]|(b[v]<<12),y=0;for(int j=0;j<24;j++)if(((x>>j)&1)^(g()%100<noise))y|=1u<<perm[j];return y;};int sums[24]={},pair[24][24]={};vector<unsigned> train;for(int i=0;i<2000;i++){int u=g()%4,v=g()%4;if(u==v)continue;unsigned x=sample(u,v);train.push_back(x);for(int j=0;j<24;j++){int z=(x>>j&1)?1:-1;sums[j]+=z;for(int k=0;k<24;k++)pair[j][k]+=z*((x>>k&1)?1:-1);}}
 // Discover two groups using strongest centered correlation to a seed feature.
 int pivot=0;for(int j=1;j<24;j++)if(abs(sums[j])<abs(sums[pivot]))pivot=j;
 vector<int> ids;for(int j=0;j<24;j++)if(j!=pivot)ids.push_back(j);long N=train.size();sort(ids.begin(),ids.end(),[&](int j,int k){return abs(N*pair[pivot][j]-long(sums[pivot])*sums[j])>abs(N*pair[pivot][k]-long(sums[pivot])*sums[k]);});unsigned mask=1u<<pivot;for(int j=0;j<11;j++)mask|=1u<<ids[j];
 // Learn factor dictionaries by frequency of projected patterns.
 int freq[2][4096]={};auto pack=[](unsigned x,unsigned m){unsigned y=0;int k=0;for(int j=0;j<24;j++)if(m>>j&1)y|=((x>>j)&1)<<k++;return y;};unsigned masks[]={mask,mask^0xffffff};for(auto x:train)for(int k=0;k<2;k++)freq[k][pack(x,masks[k])]++;
 vector<unsigned> dict[2];for(int k=0;k<2;k++){vector<int> ix(4096);for(int j=0;j<4096;j++)ix[j]=j;partial_sort(ix.begin(),ix.begin()+4,ix.end(),[&](int x,int y){return freq[k][x]>freq[k][y];});for(int j=0;j<4;j++)dict[k].push_back(ix[j]);}
 for(int i=0;i<100;i++){int u=g()%4;unsigned clean=0,raw=a[u]|(b[u]<<12);for(int j=0;j<24;j++)if(raw>>j&1)clean|=1u<<perm[j];unsigned x=sample(u,u);int err=0;for(int k=0;k<2;k++){unsigned z=pack(x,masks[k]),p=dict[k][0];for(auto q:dict[k])if(popcount(q^z)<popcount(p^z))p=q;err+=popcount(p^pack(clean,masks[k]));}hit+=24-err;base+=24-popcount(x^clean);n+=24;}}
cout<<noise<<" "<<double(hit)/n<<" "<<double(base)/n<<endl;}}
