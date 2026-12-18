#include "common.hpp"
int main(){
    mt19937 order(17481);
    cout<<"seed,task,shift,noise,n,d,mode,rep,hits,chosen,code,source_code,source_ns,target_ns\n";
    for(int seed=0;seed<64;seed++)for(int k=0;k<6;k++){
        mt19937 rng(148000+seed*6+k);
        auto source=sample(rng,11,k,10);
        auto start=Clock::now();
        Rule old=fit<false>(source,512);
        auto src=chrono::duration_cast<chrono::nanoseconds>(Clock::now()-start).count();
        for(int change:{0,1})for(int noise:{10,30}){
            int d=27+int(rng()%69),target=change?(k+1)%6:k;
            auto stream=sample(rng,d,target,noise);
            for(int n:{32,128}){
                // Delay 16. Labels through t=95+n are visible before t=112+n.
                for(int rep=0;rep<3;rep++){
                    array<int,4> ids={0,1,2,3};
                    shuffle(ids.begin(),ids.end(),order);
                    for(int m:ids){
                        auto begin=Clock::now();
                        Rule r=m==0?old:m==1?fit<false>(stream,n):
                            fit<true>(stream,n,old.code,m==2?n+1:2);
                        int hits=0;
                        for(int t=112+n;t<112+n+1536;t++)
                            hits+=predict(r,stream.x,t)==task(target,key(stream.x,t,d));
                        auto ns=chrono::duration_cast<chrono::nanoseconds>(Clock::now()-begin).count();
                        if(m==2)assert(old.code==r.code);
                        cout<<seed<<','<<k<<','<<change<<','<<noise<<','<<n<<','<<d<<','<<m<<','<<rep<<','<<hits<<','<<r.d<<','<<r.code<<','<<old.code<<','<<src<<','<<ns<<'\n';
                    }
                }
            }
        }
    }
}