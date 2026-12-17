// Replay the seed-800 joint controller. Compile without reassociation.
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <fstream>
#include <iostream>
#include <iterator>
#include <random>
#include <stdexcept>
#include <vector>

using State = std::array<float,96>;
using Trace = std::vector<State>;
alignas(64) State columns[96]{}, embedding[256]{};

int active[96][4];

template<int Width>
void replay(const std::vector<unsigned char>& input, Trace& out) {
    State h{};
    for (size_t t=0; t<input.size(); ++t) {
        State y = embedding[input[t]];
        if constexpr (Width==8) {
            for (int j=0; j<96; ++j)
                for (int offset:active[j])
                    for (int i=offset; i<offset+8; ++i)
                        y[i] += columns[j][i]*h[j];
        } else for (int block=0; block<96; block+=Width)
            for (int j=block; j<block+Width; ++j)
                for (int i=block; i<block+Width; ++i)
                    y[i] += columns[j][i]*h[j];
        for (int i=0; i<96; ++i) h[i] = std::tanh(y[i]);
        out[t] = h;
    }
}

int main() {
    std::ifstream weights("weights.bin", std::ios::binary), text("ROADMAP.md");
    const int omit[] = {1,0,3,5,2,4};
    for (int i=0; i<96; ++i)
        for (int j=0; j<96; ++j) {
            int a=i%48/8, b=j%48/8;
            if (i/48==j/48 && a!=b && omit[a]!=b)
                if (!weights.read(reinterpret_cast<char*>(&columns[j][i]),4)) return 2;
        }
    if (weights.peek()!=EOF) return 3;
    std::vector<unsigned char> input(std::istreambuf_iterator<char>(text), {});
    if (input.size()!=938) return 4;
    std::mt19937 rng(800);
    for (auto& e:embedding)
        for (auto& x:e) x = float(int(rng()%2049)-1024)/1024;
    for (int j=0; j<96; ++j) {
        int n=0;
        for (int i=0; i<96; i+=8)
            if (std::any_of(columns[j].begin()+i, columns[j].begin()+i+8,
                            [](float x){return x!=0;})) {
                if (n==4) return 5;
                active[j][n++]=i;
            }
        if (n!=4) return 6;
    }
    Trace sparse(input.size());
    replay<8>(input,sparse);
    Trace dense(input.size()), split(input.size());
    replay<96>(input,dense);
    replay<48>(input,split);
    std::cout << "round,order,dense_ns,split_ns,sparse_ns,equal_values\n";
    for (int r=0; r<21; ++r) {
        std::array<int,3> order{0,1,2};
        std::shuffle(order.begin(),order.end(),rng);
        long long ns[3];
        for (int k:order) {
            auto start=std::chrono::steady_clock::now();
            if (k==2) replay<8>(input,sparse);
            else if (k) replay<48>(input,split);
            else replay<96>(input,dense);
            ns[k]=std::chrono::duration_cast<std::chrono::nanoseconds>(
                std::chrono::steady_clock::now()-start).count();
        }
        if (dense!=split || dense!=sparse) throw std::runtime_error("state mismatch");
        std::cout << r << ',' << order[0] << order[1] << order[2] << ',' << ns[0] << ',' << ns[1] << ',' << ns[2]
                  << ',' << input.size()*96 << '\n';
    }
}
