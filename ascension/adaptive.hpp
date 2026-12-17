// Prefill only: all inputs of one layer are available together.
namespace adaptive {
using namespace blocks;
struct Plan {
    vector<int> rows;
    vector<Bytes> packed;
    Plan(const Batch& x,const vector<int>& ids,bool detect) {
        for(size_t i=0;i<x.size();i++) {
            packed.emplace_back(B*Q);
            quantize_row_q8_K(x[i].data(),packed.back().data(),2048);
            // Token equality permits a check, never a cache hit by itself.
            if(detect && i && ids[i]==ids[i-1] && packed.back()==packed[i-1])
                continue;
            rows.push_back(i);
        }
    }
};

Batch prefill(const Batch& x,const Pair& weights,const vector<int>& ids,bool detect) {
    Plan plan(x,ids,detect);
    Batch y(x.size(),V(2*M));
    for(int m=0;m<2;m++) for(int i=0;i<M;i++) {
        auto w=weights[m].data()+i*B*W;
        for(int t:plan.rows)
            ggml_vec_dot_q4_K_q8_K(2048,&y[t][m*M+i],0,w,0,plan.packed[t].data(),0,1);
    }
    size_t next=0;
    for(size_t i=0;i<x.size();i++) {
        if(next<plan.rows.size() && int(i)==plan.rows[next]) ++next;
        else y[i]=y[i-1];
    }
    return y;
}

void bench(string label,int layer,string prefix,const Batch& x,const vector<int>& ids) {
    Pair matrices;
    for(int m=0;m<2;m++) {
        auto t=tensors.at(prefix+(m?"ffn_up.weight":"ffn_gate.weight"));
        require(t.type==12 && t.width==2048 && t.rows==M);
        matrices[m].resize(M*B*W);
        load(t.offset,matrices[m].data(),matrices[m].size());
    }
    auto baseline=run(0,x,matrices);
    Stats st;
    st.observe(x);
    size_t skips=x.size()-Plan(x,ids,true).rows.size();
    mt19937 rng(812+layer);
    array<int,4> order{0,1,2,3};
    for(int r=-1;r<5;r++) {
        shuffle(order.begin(),order.end(),rng);
        array<long long,4> us{};
        for(int mode:order) {
            auto start=Clock::now();
            auto y=mode<2 ? run(mode,x,matrices) : prefill(x,matrices,ids,mode==3);
            us[mode]=chrono::duration_cast<chrono::microseconds>(Clock::now()-start).count();
            require(y==baseline);
        }
        if(r<0) continue;
        cout<<label<<","<<layer<<","<<x.size()<<","<<st.whole<<","<<skips<<","<<r<<",";
        for(int i:order) cout<<i;
        for(auto t:us) cout<<","<<t;
        cout<<endl;
    }
}
}
