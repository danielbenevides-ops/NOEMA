#include <random>
#include <iostream>
#include <algorithm>
using namespace std;
int main(){for(int noise:{0,10,25,40}){long a=0,b=0,c=0,n=0;for(int seed=0;seed<1000;seed++){mt19937 g(seed);int w[6][6]={},last[6]={},count[6][6]={};for(int i=0;i<1200;i++){int s=g()%6,t=(s+(i<600?2:4))%6;int obs=g()%100<noise?(s+(i<600?4:2))%6:t;
if(i>=600){a+=max_element(w[s],w[s]+6)-w[s]==t;b+=last[s]==t;c+=max_element(count[s],count[s]+6)-count[s]==t;n++;}
for(int &x:w[s])x=x*7/8;w[s][obs]+=8;last[s]=obs;count[s][obs]++;}}
cout<<noise<<" "<<a<<" "<<b<<" "<<c<<" "<<n<<endl;}}
