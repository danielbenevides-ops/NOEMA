#include <random>
#include <iostream>
using namespace std;
int main(){long good=0, fixed=0, recent=0,n=0;for(int seed=0;seed<1000;seed++){mt19937 g(seed);int score[2]={0,0};int last=0;for(int t=0;t<1000;t++){int regime=(t/100)%2;int a=g()%2,b=g()%2;int target=regime?b:a;int pred[2]={a,b};int choice=score[1]>score[0];if(t>=100){good+=pred[choice]==target;fixed+=a==target;recent+=pred[last]==target;n++;}for(int k=0;k<2;k++)score[k]=score[k]*7/8+8*(pred[k]==target);if(a!=b)last=b==target;}}cout<<good<<" "<<fixed<<" "<<recent<<" "<<n<<endl;}
