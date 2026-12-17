#include "common.hpp"
using Library=array<int,6>;
template<bool escape>
Rule select_rule(const Batch& b,int n,const Library& lib){
    Rule best{0,0,100000};
    for(int d=2;d<96;d++){
        int votes[8]={};
        for(int t=96;t<96+n;t++)votes[key(b.x,t,d)]+=2*b.obs[t]-1;
        for(int code:lib){
            int gain=0;
            for(int j=0;j<8;j++)gain+=votes[j]*(2*((code>>j)&1)-1);
            int loss=(n-gain)/2;
            if(loss<best.loss)best={d,code,loss};
        }
        if constexpr(escape){
            int code=0,gain=0;
            for(int j=0;j<8;j++){
                code|=int(votes[j]>0)<<j;
                gain+=abs(votes[j]);
            }
            int loss=(n-gain)/2+2;
            if(loss<best.loss)best={d,code,loss};
        }
    }
    return best;
}
int main(){
    mt19937 order(9831);
    cout<<"seed,task,shift,noise,n,d,mode,rep,hits,chosen,code,target_code,source_ns,target_ns\n";
    for(int seed=0;seed<64;seed++){
        mt19937 rng(298000+seed);
        Library lib{},truth{};
        array<Batch,6> sources;
        for(int k=0;k<6;k++){
            sources[k]=sample(rng,11,k,10);
            for(int j=0;j<8;j++)truth[k]|=task(k,j)<<j;
        }
        auto start=Clock::now();
        for(int k=0;k<6;k++)lib[k]=fit<false>(sources[k],512).code;
        auto src=chrono::duration_cast<chrono::nanoseconds>(Clock::now()-start).count();
        for(int k=0;k<6;k++)for(int novel:{0,1}){
            int target=truth[k];
            if(novel){
                do target=rng()%256;
                while(find(truth.begin(),truth.end(),target)!=truth.end()
                    || ((target^(target>>1))&85)==0);
            }
            for(int noise:{10,30}){
                int d=27+int(rng()%69);
                Batch b;
                for(int &x:b.x)x=rng()&1;
                for(int t=96;t<4096;t++)b.obs[t]=((target>>key(b.x,t,d))&1)^(int(rng()%100)<noise);
                for(int n:{32,128})for(int rep=0;rep<3;rep++){
                    array<int,3> ids={0,1,2};
                    shuffle(ids.begin(),ids.end(),order);
                    for(int m:ids){
                        auto begin=Clock::now();
                        Rule r=m==0?fit<false>(b,n):m==1?select_rule<false>(b,n,lib):select_rule<true>(b,n,lib);
                        int hits=0;
                        for(int t=112+n;t<112+n+1536;t++)
                            hits+=predict(r,b.x,t)==((target>>key(b.x,t,d))&1);
                        auto ns=chrono::duration_cast<chrono::nanoseconds>(Clock::now()-begin).count();
                        cout<<seed<<','<<k<<','<<novel<<','<<noise<<','<<n<<','<<d<<','<<m<<','<<rep<<','<<hits<<','<<r.d<<','<<r.code<<','<<target<<','<<src<<','<<ns<<'\n';
                    }
                }
            }
        }
    }
}