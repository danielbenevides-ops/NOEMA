#include <bits/stdc++.h>
using namespace std;
struct G{array<unsigned char,24> a;int score;};
int library=0, elite=16, mutations=3, interval=24; vector<array<unsigned char,24>> archive; vector<int> arity; unsigned long long work=0;
unsigned eval(const array<unsigned char,24>&a,unsigned x,unsigned y,int n){unsigned r[8]={x,y,0,1,0,0,0,0};for(int i=0;i<24;i+=3){work++;int op=a[i]%(6+n),d=a[i+1]%8,v=a[i+2]%8;switch(op){case 0:r[d]+=r[v];break;case 1:r[d]^=r[v];break;case 2:r[d]*=r[v];break;case 3:r[d]=r[v];break;case 4:r[d]-=r[v];break;case 5:r[d]&=r[v];break;default:r[d]=eval(archive[op-6],r[d],r[v],arity[op-6]);break;}}return r[0]&255;}
int run(const G&g,int x,int y){return eval(g.a,x,y,library?archive.size():0);}
int task, weight, policy;
vector<unsigned> code;
unsigned position(unsigned rnd,unsigned gen,unsigned stale,unsigned score,const G&g){
 unsigned r[4]={rnd,gen,stale,score};
 for(unsigned b:code){work++; unsigned d=(b>>3)%4,v=(b>>5)%4;
 switch(b%8){case 0:r[d]+=r[v];break;case 1:r[d]^=r[v];break;case 2:r[d]*=r[v]|1;break;case 3:r[d]=r[v];break;case 4:r[d]>>=r[v]%32;break;case 5:r[d]=g.a[r[v]%24];break;case 6:if(r[v]&1)r[d]+=b;break;case 7:r[d]^=b;break;}}
 return r[0]%24;
}
int target(int x,int y) {
    switch (task) {
        case 0: return (x*y+x+y)&255;
        case 1: return (x+y)&255;
        case 2: return (x*y)&255;
        case 3: return (3*x+y)&255;
        case 4: return (x*x+y*y)&255;
        case 5: return ((x+y)^x)&255;
        
        case 6: return (2*x+y)&255;
        case 7: return (x+3*y)&255;
        case 8: return (x*x*x*x+y)&255; case 9: return (x*x*x*x+y*y*y*y)&255; case 10: return ((x*y+x+y)*(x*y+x+y))&255; case 11: return (unsigned(x)*x*x*x*x*x*x*x+unsigned(y)*y)&255;
        case 12:return (unsigned(x)*x*x*x*x*x*x*x+unsigned(y)*y*y*y)&255; case 13:{unsigned z=unsigned(x)*y+x+y;return (z*z*z*z)&255;} default: abort();
    }
}
int main(int argc,char** argv){ifstream f("cycle025/archive.txt"); string h; int n; while(f>>n>>h){arity.push_back(n);array<unsigned char,24> a;for(int j=0;j<24;j++)a[j]=stoi(h.substr(2*j,2),nullptr,16);archive.push_back(a);} for(char c:string(argv[5]))code.push_back(unsigned(c)-33); elite=stoi(argv[1]); mutations=stoi(argv[2]); interval=stoi(argv[3]); task=stoi(argv[4]);library=1;policy=3;weight=3;for(int iarg=6;iarg<argc;iarg++){weight=3; work=0; int seed=stoi(argv[iarg]);mt19937 rng(seed);vector<pair<int,int>>train,test;for(int i=0;i<64;i++)train.push_back({int(rng()%16),int(rng()%16)});for(int x=16;x<32;x++)for(int y=16;y<32;y++)test.push_back({x,y});auto score=[&](G&g){g.score=0;for(auto [x,y]:train)g.score+=(weight*255*(8-__builtin_popcount(unsigned(run(g,x,y)^target(x,y))))+(16-weight)*8*(255-abs(run(g,x,y)-target(x,y))));};vector<G>p(128);for(auto&g:p){for(auto&a:g.a)a=rng()%256;score(g);}auto cmp=[](G a,G b){return a.score>b.score;};sort(p.begin(),p.end(),cmp);int initial=p[0].score;auto t=chrono::steady_clock::now();int count=0;
        int cap = 192, patience = cap == -2 ? -2 : -1; if(cap==-2) cap=96;
        int best = initial, last = 0; int changed=0;
        
        vector<int> changes;
        int history[97] = {initial};
        vector<array<int,3>> checks;
        
        for(int gen=0;gen<cap&&p[0].score<2088960;gen++){int next=weight; if(policy==1) next=(gen/32)%2?3:0; if(policy>=2 && gen-last >= interval && gen-changed >= interval) next=weight==3?0:3; if(next!=weight){weight=next;for(auto &g:p){score(g);count++;}sort(p.begin(),p.end(),cmp);best=p[0].score;last=gen;changed=gen;}for(int i=elite;i<128;i++){p[i]=p[rng()%elite];for(int j=0;j<1+int(rng()%mutations);j++){unsigned val=rng()%256;unsigned pos=position(rng(),gen,gen-last,p[i].score,p[i]);p[i].a[pos]=val;}score(p[i]);count++;}
        sort(p.begin(),p.end(),cmp);
        if (p[0].score > best) {
            best = p[0].score;
            last = gen + 1;
            changes.push_back(last);
        }
        
        if (patience == -2) {
            int step = gen + 1;
            history[step] = best;
            if (step >= 16 && step % 4 == 0 && best < 2088960) {
                set<array<unsigned char,24>> elite;
                for (int i=0; i<16; ++i) {
                    auto code = p[i].a;
                    for (int j=0; j<24; ++j) code[j] %= (j%3 == 0 ? 6 : 8);
                    elite.insert(code);
                }
                int gain = best - history[step-16];
                int limit = 8 + 8*(gain >= 8) + 8*(2088960-best <= 96) + 4*(elite.size() >= 8);
                checks.push_back({best, gain, int(elite.size())});
                if (step-last >= limit) break;
            }
        }
        if (patience > 0 && gen+1-last >= patience) break;
        }int correct=0;for(auto [x,y]:test)correct+=run(p[0],x,y)==target(x,y);
    int full = 0;
    if (p[0].score==2088960) for (int x=0; x<256; ++x)
        for (int y=0; y<256; ++y)
            full += run(p[0],x,y)==target(x,y);
    cout << seed << ' ' << initial << ' ' << p[0].score << ' '
         << correct << ' ' << full << ' ' << count << ' ' << hex;
    for (auto b : p[0].a) cout << setfill('0') << setw(2) << unsigned(b);
    
        cout << dec;
        for (int step : changes) cout << ' ' << step;
        
        if (patience == -2) {
            cout << " |";
            for (auto q : checks) cout << ' ' << q[0] << ',' << q[1] << ',' << q[2];
        }
        cout << " W=" << work << endl;
}}
