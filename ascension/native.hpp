// Minimal GGML ABI for the pinned Oracle build. Only linked with -DNOEMA_NATIVE.
extern "C" {
struct ggml_context;
struct ggml_tensor;
struct ggml_cgraph;
struct ggml_init_params { size_t size; void *buffer; bool no_alloc; };
ggml_context* ggml_init(ggml_init_params);
void ggml_free(ggml_context*);
void ggml_cpu_init();
ggml_tensor* ggml_new_tensor_2d(ggml_context*,int,int64_t,int64_t);
ggml_tensor* ggml_mul_mat(ggml_context*,ggml_tensor*,ggml_tensor*);
ggml_cgraph* ggml_new_graph_custom(ggml_context*,size_t,bool);
void ggml_build_forward_expand(ggml_cgraph*,ggml_tensor*);
void* ggml_get_data(const ggml_tensor*);
int ggml_graph_compute_with_ctx(ggml_context*,ggml_cgraph*,int);
}

namespace native {
using namespace blocks;
struct Graph {
    ggml_context* ctx;
    ggml_tensor *input, *output;
    ggml_cgraph* graph;
    int tokens;
    Graph(const Pair& weights,int n):tokens(n) {
        ctx=ggml_init({64u<<20,nullptr,false});
        require(ctx!=nullptr);
        auto w=ggml_new_tensor_2d(ctx,12,2048,2*M);
        auto data=static_cast<unsigned char*>(ggml_get_data(w));
        for(int i=0;i<2;i++)
            memcpy(data+i*M*B*W,weights[i].data(),M*B*W);
        input=ggml_new_tensor_2d(ctx,0,2048,n);
        output=ggml_mul_mat(ctx,w,input);
        graph=ggml_new_graph_custom(ctx,64,false);
        ggml_build_forward_expand(graph,output);
    }
    Graph(const Graph&)=delete;
    Graph& operator=(const Graph&)=delete;
    ~Graph(){ggml_free(ctx);}
    Batch execute(const Batch& x) {
        require(int(x.size())==tokens);
        auto in=static_cast<float*>(ggml_get_data(input));
        for(int s=0;s<tokens;s++) copy_n(x[s].data(),2048,in+s*2048);
        require(ggml_graph_compute_with_ctx(ctx,graph,1)==0);
        Batch y(tokens,V(2*M));
        auto out=static_cast<float*>(ggml_get_data(output));
        for(int s=0;s<tokens;s++) copy_n(out+s*2*M,2*M,y[s].data());
        return y;
    }
};

// Policy frozen from native.csv, for an already resident graph of this shape.
int choose(const vector<int>& ids,int n,bool ready) {
    require(n>=1 && n<=int(ids.size()));
    if(n==1) return 0;
    if(!ready || (n!=2 && n!=16)) return 1;
    for(int i=1;i<n;i++) if(ids[i]==ids[i-1]) return 1;
    return 2;
}

template<size_t K>
void bench(string label,int l,string prefix,const Batch& z,const vector<int>& ids) {
    ggml_cpu_init();
    Pair matrices;
    for(int m=0;m<2;m++) {
        auto t=tensors.at(prefix+(m?"ffn_up.weight":"ffn_gate.weight"));
        require(t.type==12 && t.width==2048 && t.rows==M);
        matrices[m].resize(M*B*W);
        load(t.offset,matrices[m].data(),matrices[m].size());
    }
    for(int n:{1,2,4,8,16}) {
        require(int(z.size())>=n);
        Batch x(z.begin(),z.begin()+n);
        auto start=Clock::now();
        Graph graph(matrices,n);
        auto setup=chrono::duration_cast<chrono::microseconds>(Clock::now()-start).count();
        auto ref=run(0,x,matrices);
        auto execute=[&](int mode){
            if(mode==3) mode=choose(ids,n,true);
            if(mode==0) return run(0,x,matrices);
            if(mode==1) return adaptive::prefill(x,matrices,ids,true);
            return graph.execute(x);
        };
        mt19937 rng(416+n+l);
        array<int,K> order{};
        for(size_t i=0;i<K;i++) order[i]=i;
        double worst=0;
        for(int r=-1;r<5;r++) {
            shuffle(order.begin(),order.end(),rng);
            array<long long,K> us{};
            for(int mode:order) {
                start=Clock::now();
                auto y=execute(mode);
                us[mode]=chrono::duration_cast<chrono::microseconds>(Clock::now()-start).count();
                if(mode!=2) require(y==ref);
                else for(int s=0;s<n;s++) for(int j=0;j<2*M;j++){
                    require(isfinite(y[s][j]));
                    worst=max(worst,abs(double(y[s][j])-ref[s][j]));
                }
            }
            if(r<0) continue;
            cout<<label<<","<<l<<","<<n<<","<<r<<","<<setup<<","<<worst<<",";
            for(int v:order) cout<<v;
            for(auto v:us) cout<<","<<v;
            cout<<endl;
        }
    }
}
}
