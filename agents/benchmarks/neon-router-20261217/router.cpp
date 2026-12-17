#include "kernels.hpp"
// All candidates predict before the current observation is scored.
template<int decay> Stats route(const Data& d,array<int,4>& usage){
    Window<16> shortTerm{};
    Window<112> longTerm{};
    Bank dense{},b{};
    int loss[4]={};
    Stats r;
    for(int t=0;t<4000;t++){
        Frame f=d[t];
        Bank rank;
        for(int k=0;k<6;k++){
            auto mask=vceq_u8(live,vdup_n_u8(1));
            V active=vbsl_s8(mask,b.w[k],vdup_n_s8(-128));
            V peak=vdup_n_s8(vmaxv_s8(active));
            rank.w[k]=vsub_s8(b.w[k],vshr_n_s8(peak,1));
        }
        V best,idx;
        V pred[]={dense.choose(f.x,best,idx),rank.choose(f.x,best,idx),
                  shortTerm.choose(f.x,best,idx),longTerm.choose(f.x,best,idx)};
        int winner=min_element(loss,loss+4)-loss;
        if(t>=100){
            usage[winner]++;
            r.hits+=6-errors(pred[winner],f.y);
        }
        for(int i=0;i<4;i++)loss[i]+=errors(pred[i],f.o);
        if constexpr(decay>0){
            if(t%decay==decay-1){
                int base=*min_element(loss,loss+4);
                for(auto &l:loss)l=(l-base)/2;
            }
        }
        for(int k=0;k<6;k++){
            V diff=veor_s8(vdup_n_s8(f.x[k]),f.o);
            V add=vsub_s8(vdup_n_s8(1),vshl_n_s8(diff,1));
            V z=vadd_s8(b.w[k],add);
            V v=vmin_s8(vdup_n_s8(16),vmax_s8(vdup_n_s8(-16),vadd_s8(dense.w[k],add)));
            if(t%8==0){
                z=vsub_s8(z,vshr_n_s8(z,2));
                V triple=vmul_s8(v,vdup_n_s8(3));
                V bias=vbsl_s8(vclt_s8(v,vdup_n_s8(0)),vdup_n_s8(3),vdup_n_s8(0));
                v=vshr_n_s8(vadd_s8(triple,bias),2);
            }
            b.w[k]=z;dense.w[k]=v;
        }
        shortTerm.step(f,d,t);
        longTerm.step(f,d,t);
    }
    return r;
}
int main(){
    mt19937 order(3321);
    cout<<"scenario,seed,rep,mode,hits,ns,dense,inhibit,short,long\n";
    for(int seed=10500;seed<10628;seed++){
        auto unique=generate(seed,100,30),shared=independent(seed+90000,30);
        auto low=generate(seed+60000,100,10),stable=generate(seed+30000,1000,30);
        for(int scenario=0;scenario<6;scenario++){
            Data d;
            for(int t=0;t<4000;t++){
                const auto& a=scenario==0?unique[t]:scenario==1?shared[t]:
                    scenario==2?low[t]:scenario==3?stable[t]:
                    scenario==4?(t<2000?unique[t]:shared[t]):(t<2000?shared[t]:unique[t]);
                d[t]={pack(a.x),pack(a.observed),pack(a.clean)};
            }
            array<int,7> modes={0,1,2,3,4,5,6};
            for(int rep=0;rep<3;rep++){
                shuffle(modes.begin(),modes.end(),order);
                for(int m:modes){
                    array<int,4> use{};
                    auto start=chrono::steady_clock::now();
                    Stats r;
                    switch(m){
                        case 0:r=kernel<false>(d);break;
                        case 1:r=inhibit<1>(d);break;
                        case 2:r=memory_trial<16>(d);break;
                        case 3:r=memory_trial<112>(d);break;
                        case 4:r=route<0>(d,use);break;
                        case 5:r=route<256>(d,use);break;
                        default:r=route<64>(d,use);
                    }
                    auto ns=chrono::duration_cast<chrono::nanoseconds>(chrono::steady_clock::now()-start).count();
                    if(m>=4)assert(accumulate(use.begin(),use.end(),0)==3900);
                    cout<<scenario<<','<<seed<<','<<rep<<','<<m<<','<<r.hits<<','<<ns;
                    for(int u:use)cout<<','<<u;
                    cout<<'\n';
                }
            }
        }
    }
}