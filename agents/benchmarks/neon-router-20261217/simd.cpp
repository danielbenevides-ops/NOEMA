#include "previous.hpp"
#include <arm_neon.h>
#include <vector>
#include <stdexcept>
using V=int8x8_t;
using U=uint8x8_t;
struct Frame { V x,o,y; };
using Data=array<Frame,4000>;
V pack(const Bits& a){
    return V{(int8_t)a[0],(int8_t)a[1],(int8_t)a[2],(int8_t)a[3],(int8_t)a[4],(int8_t)a[5],0,0};
}
const U live={1,1,1,1,1,1,0,0};
int errors(V x,V y){return vaddv_u8(vbic_u8(live,vceq_s8(x,y)));}
struct Bank{
    V w[6]{};
    V choose(V x,V &best,V &idx) const {
        best=w[0];idx=vdup_n_s8(0);
        for(int k=1;k<6;k++){
            idx=vbsl_s8(vcgt_s8(w[k],best),vdup_n_s8(k),idx);
            best=vmax_s8(best,w[k]);
        }
        return vtbl1_s8(x,idx);
    }
};
template<int K> V delta(Frame f){
    return vorr_s8(vdup_n_s8(1),vneg_s8(vshl_n_s8(veor_s8(vdup_lane_s8(f.x,K),f.o),1)));
}
template<bool G,int K> void change(Bank &b,Frame f,U all,V idx,bool decay){
    V d=delta<K>(f);
    if constexpr(G) d=vbsl_s8(vorr_u8(all,vceq_s8(idx,vdup_n_s8(K))),d,vdup_n_s8(0));
    V z=vmin_s8(vdup_n_s8(16),vmax_s8(vdup_n_s8(-16),vadd_s8(b.w[K],d)));
    if(!G && decay){
        V triple=vmul_s8(z,vdup_n_s8(3));
        z=vshr_n_s8(vadd_s8(triple,vreinterpret_s8_u8(vshr_n_u8(vreinterpret_u8_s8(triple),7))*3),2);
    }
    b.w[K]=z;
}
struct Snapshot {Bits idx; Node net[6];};
using Trace=vector<Snapshot>;
template<bool G,bool check=false> Stats kernel(const Data& data,const Trace* trace=nullptr){
    Bank bank{};
    Stats r;
    int age=0,alarm=0,rate=300;
    for(int t=0;t<4000;t++){
        auto f=data[t];
        V best,idx;
        V pred=bank.choose(f.x,best,idx);
        if(t>=100)r.hits+=6-errors(pred,f.y);
        U all=vdup_n_u8(255);
        if constexpr(G){
            if(age>=24){
                int e=errors(pred,f.o);
                alarm=max(0,alarm+1000*e-6*rate-480);
                rate=clamp(rate+(e*1000/6-rate)/96,100,320);
                if(alarm>=9000){
                    bank=Bank{};
                    age=alarm=0;
                    r.resets+=6;
                }
            }
            if(++age>24)all=vclt_s8(best,vdup_n_s8(8));
            r.updates+=6+5*vaddv_u8(vand_u8(all,live));
        }else{
            r.updates+=36;
            if(t%8==0)r.decays+=36;
        }
        change<G,0>(bank,f,all,idx,t%8==0);
        change<G,1>(bank,f,all,idx,t%8==0);
        change<G,2>(bank,f,all,idx,t%8==0);
        change<G,3>(bank,f,all,idx,t%8==0);
        change<G,4>(bank,f,all,idx,t%8==0);
        change<G,5>(bank,f,all,idx,t%8==0);
        if constexpr(check){
            const auto &s=trace->at(t);
            for(int i=0;i<6;i++){
                assert(idx[i]==s.idx[i]);
                for(int k=0;k<6;k++)assert(bank.w[k][i]==s.net[i].w[k]);
            }
        }
    }
    return r;
}
template<int L> struct Window:Bank {
    static_assert(L>0 && L<=126);
    template<int K> void advance(Frame f,const Data& data,int t){
        V z=vadd_s8(w[K],delta<K>(f));
        if(t>=L)z=vsub_s8(z,delta<K>(data[t-L]));
        w[K]=z;
    }
    void step(Frame f,const Data& data,int t){
        advance<0>(f,data,t);advance<1>(f,data,t);advance<2>(f,data,t);
        advance<3>(f,data,t);advance<4>(f,data,t);advance<5>(f,data,t);
    }
};
template<int L,bool dual=false> Stats memory_trial(const Data& data){
    Window<L> fast{};
    Window<112> slow{};
    Stats r;
    int advantage=0;
    for(int t=0;t<4000;t++){
        auto f=data[t];
        V top,j;
        V p=fast.choose(f.x,top,j);
        if constexpr(dual){
            V q=slow.choose(f.x,top,j);
            V chosen=advantage<0?q:p;
            advantage+=errors(q,f.o)-errors(p,f.o);
            if(t%64==63)advantage=advantage*3/4;
            p=chosen;
            slow.step(f,data,t);
        }
        if(t>=100)r.hits+=6-errors(p,f.y);
        fast.step(f,data,t);
    }
    return r;
}
// Use only observed loss, with short memory after a collective surprise.
template<int threshold> Stats surprise(const Data& d){
    Bank b{};
    Stats r;
    int alarm=0,cooldown=0;
    for(int t=0;t<4000;t++){
        Frame f=d[t];
        V best,idx;
        V pred=b.choose(f.x,best,idx);
        if(t>=100)r.hits+=6-errors(pred,f.y);
        if(cooldown>0)cooldown--;
        else alarm=max(0,alarm+10*errors(pred,f.o)-22);
        if(alarm>=threshold){
            for(auto &v:b.w)v=vshr_n_s8(v,3);
            alarm=0;cooldown=24;
        }
        for(int k=0;k<6;k++){
            V diff=veor_s8(vdup_n_s8(f.x[k]),f.o);
            V z=vadd_s8(b.w[k],vsub_s8(vdup_n_s8(1),vshl_n_s8(diff,1)));
            if(t%8==0)z=vsub_s8(z,vshr_n_s8(z,2));
            b.w[k]=z;
        }
    }
    return r;
}
// Competing outputs inhibit a popular input. Applied only to ranking.
template<int shift,bool meta=false> Stats inhibit(const Data& d){
    Bank b{};
    Window<16> shortBank{};
    int loss=0;
    Stats r;
    for(int t=0;t<4000;t++){
        Frame f=d[t];
        Bank ranking;
        for(int k=0;k<6;k++){
            V masked=vbsl_s8(vceq_u8(live,vdup_n_u8(1)),b.w[k],vdup_n_s8(-128));
            V peak=vdup_n_s8(vmaxv_s8(masked));
            ranking.w[k]=vsub_s8(b.w[k],vshr_n_s8(peak,shift));
        }
        V best,idx;
        V pred=ranking.choose(f.x,best,idx);
        if constexpr(meta){
            V q=shortBank.choose(f.x,best,idx);
            V chosen=loss>0?q:pred;
            loss+=errors(pred,f.o)-errors(q,f.o);
            if(t%64==63)loss=loss*3/4;
            pred=chosen;
            shortBank.step(f,d,t);
        }
        if(t>=100)r.hits+=6-errors(pred,f.y);
        for(int k=0;k<6;k++){
            V diff=veor_s8(vdup_n_s8(f.x[k]),f.o);
            V z=vadd_s8(b.w[k],vsub_s8(vdup_n_s8(1),vshl_n_s8(diff,1)));
            if(t%8==0)z=vsub_s8(z,vshr_n_s8(z,2));
            b.w[k]=z;
        }
    }
    return r;
}
#include "reference.hpp"
Stream independent(int seed,int noise){
    mt19937 g(seed);
    Stream s;
    Bits p{};
    for(int t=0;t<4000;t++){
        if(t%100==0)for(auto &j:p)j=g()%6;
        auto &a=s[t];
        for(auto &v:a.x)v=g()%2;
        for(int i=0;i<6;i++){
            a.clean[i]=a.x[p[i]];
            a.observed[i]=a.clean[i]^(int(g()%100)<noise);
        }
    }
    return s;
}
int main(int argc,char**argv){
    if(argc!=4)return 2;
    int first=stoi(argv[1]),count=stoi(argv[2]),reps=stoi(argv[3]);
    mt19937 order(1925);
    cout<<"period,noise,seed,rep,mode,hits,ns\n";
    for(int period:{100,1000,173,-100})for(int noise:{10,30})
    for(int seed=first;seed<first+count;seed++){
        auto s=period<0?independent(seed,noise):generate(seed,period,noise);
        Data d;
        auto a=chrono::steady_clock::now();
        for(int t=0;t<4000;t++)d[t]={pack(s[t].x),pack(s[t].observed),pack(s[t].clean)};
        auto packing=chrono::duration_cast<chrono::nanoseconds>(chrono::steady_clock::now()-a).count();
        Trace trace(4000);
        check_ref<guard>(s,d,trace);
        check_ref<denseLeak>(s,d,trace);
        array<int,16> ids{};
        iota(ids.begin(),ids.end(),0);
        const char* label[]={"guard","dense","vguard","vdense","w16","w32","w48","w112","dual","s60","s100","s150","s0","inhibit2","inhibit4","meta"};
        cout<<period<<','<<noise<<','<<seed<<",-1,pack,0,"<<packing<<'\n';
        for(int rep=0;rep<reps;rep++){
            shuffle(ids.begin(),ids.end(),order);
            for(int id:ids){
                auto start=chrono::steady_clock::now();
                Stats r;
                switch(id){
                    case 0:r=trial<guard>(s);break;
                    case 1:r=trial<denseLeak>(s);break;
                    case 2:r=kernel<true>(d);break;
                    case 3:r=kernel<false>(d);break;
                    case 4:r=memory_trial<16>(d);break;
                    case 5:r=memory_trial<32>(d);break;
                    case 6:r=memory_trial<48>(d);break;
                    case 7:r=memory_trial<112>(d);break;
                    case 8:r=memory_trial<32,true>(d);break;
                    case 9:r=surprise<60>(d);break;
                    case 10:r=surprise<100>(d);break;
                    case 11:r=surprise<150>(d);break;
                    case 12:r=surprise<999999>(d);break;
                    case 13:r=inhibit<1>(d);break;
                    case 14:r=inhibit<2>(d);break;
                    default:r=inhibit<1,true>(d);
                }
                auto ns=chrono::duration_cast<chrono::nanoseconds>(chrono::steady_clock::now()-start).count();
                cout<<period<<','<<noise<<','<<seed<<','<<rep<<','<<label[id]<<','<<r.hits<<','<<ns<<'\n';
            }
        }
    }
}