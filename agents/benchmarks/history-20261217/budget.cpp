#include <random>
#include <iostream>
#include <vector>
#include <algorithm>
#include <bit>
using namespace std;
int main(){for(int mode=0;mode<4;mode++){long reach=0,full=0;for(int seed=0;seed<10000;seed++){mt19937 g(seed);vector<pair<int,int>> e;for(int i=0;i<6;i++)for(int j=i+1;j<6;j++)if(mode==0?j!=(i^1):mode==1?(j==i+1||(i==0&&j==5)):true)e.emplace_back(i,j);if(mode==3){shuffle(e.begin(),e.end(),g);e.resize(12);}unsigned s=1u<<(g()%6);for(int t=0;t<12;t++){vector<pair<int,int>> frontier;for(auto [a,b]:e)if(bool(s>>a&1)!=bool(s>>b&1))frontier.emplace_back(a,b);if(frontier.empty())break;auto [a,b]=frontier[g()%frontier.size()];if(g()%2)s|=(1u<<a)|(1u<<b);}reach+=popcount(s);full+=s==63;}cout<<mode<<" "<<double(reach)/60000<<" "<<double(full)/10000<<endl;}}
