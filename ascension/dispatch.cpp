// Shape-specific recurrent replay. Build without fast-math or FMA contraction.
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <iostream>
#include <random>
#include <stdexcept>
#include <vector>

namespace {
using State = std::array<float, 96>;
using Trace = std::vector<State>;
using Shape = std::vector<int>;
using Clock = std::chrono::steady_clock;
struct Model {
    alignas(64) State columns[96]{};
    Shape widths;
};

long long elapsed(Clock::time_point start) {
    return std::chrono::duration_cast<std::chrono::nanoseconds>(Clock::now()-start).count();
}

// Same column-major recurrence and output order as arm_replay.cpp.
template<int Width>
void replay(const Model& m, const Trace& x, Trace& out) {
    State h{};
    for (size_t t=0; t<x.size(); ++t) {
        State y = x[t];
        int begin = 0;
        for (size_t k=0; begin<96; ++k) {
            int end = begin + (Width ? Width : m.widths[k]);
            for (int j=begin; j<end; ++j)
                for (int i=begin; i<end; ++i)
                    y[i] += m.columns[j][i]*h[j];
            begin = end;
        }
        for (int i=0; i<96; ++i) h[i] = std::tanh(y[i]);
        out[t] = h;
    }
}
using Kernel = decltype(&replay<0>);

Kernel specialized(const Shape& widths) {
    if (widths == Shape{96}) return replay<96>;
    if (widths == Shape{48,48}) return replay<48>;
    if (widths == Shape{32,32,32}) return replay<32>;
    if (widths == Shape{24,24,24,24}) return replay<24>;
    return replay<0>;
}

Model model(const Shape& widths, unsigned seed) {
    Model m{};
    m.widths = widths;
    std::mt19937 rng(seed);
    int b=0;
    for (int w:widths) {
        if (w<=0 || w>96-b) throw std::invalid_argument("width");
        for (int j=b; j<b+w; ++j)
            for (int i=b; i<b+w; ++i)
                m.columns[j][i] = float(int(rng()%2049)-1024)/(512*std::sqrt(float(w)));
        b+=w;
    }
    if (b!=96) throw std::invalid_argument("sum");
    return m;
}

Trace inputs(unsigned seed, int n) {
    Trace x(n);
    std::mt19937 rng(seed);
    for (auto& s:x)
        for (float& f:s) f = float(int(rng()%2049)-1024)/1024;
    return x;
}

struct Plan {
    int choice;
    long long cost;
    Kernel selected;
};

Plan calibrate(const Model& m, const Trace& train, std::mt19937& rng) {
    auto start = Clock::now();
    Kernel options[]{replay<96>, replay<0>, specialized(m.widths)};
    Trace ref(train.size()), tmp(train.size());
    options[0](m,train,ref);
    std::array<int,3> order{0,1,2};
    std::array<long long,3> medians{};
    long long times[3][5];
    for (int r=0; r<5; ++r) {
        std::shuffle(order.begin(),order.end(),rng);
        for (int k:order) {
            auto t = Clock::now();
            options[k](m,train,tmp);
            times[k][r] = elapsed(t);
            if (tmp!=ref) throw std::runtime_error("calibration mismatch");
        }
    }
    for (int k=0; k<3; ++k) {
        std::sort(times[k],times[k]+5);
        medians[k]=times[k][2];
    }
    int best = std::min_element(medians.begin(),medians.end())-medians.begin();
    return {best,elapsed(start),options[best]};
}

void benchmark(const Shape& widths, unsigned seed) {
    auto m = model(widths,seed);
    auto train = inputs(seed+100,96), test = inputs(seed+200,512);
    std::mt19937 rng(seed+300);
    auto plan = calibrate(m,train,rng);
    Kernel options[]{replay<96>, replay<0>, specialized(widths), plan.selected};
    Trace ref(test.size()), tmp(test.size());
    replay<96>(m,test,ref);
    std::array<int,4> order{0,1,2,3};
    for (int r=0; r<7; ++r) {
        std::shuffle(order.begin(),order.end(),rng);
        long long ns[4];
        for (int k:order) {
            auto t = Clock::now();
            options[k](m,test,tmp);
            ns[k] = elapsed(t);
            if (tmp!=ref) throw std::runtime_error("held-out mismatch");
        }
        for (int w:widths) std::cout << w << '-';
        std::cout << ',' << seed << ',' << plan.choice << ',' << plan.cost << ',' << r << ',';
        for (int k:order) std::cout << k;
        for (auto v:ns) std::cout << ',' << v;
        std::cout << '\n';
    }
}
}

int main() {
    std::cout << "shape,seed,choice,calibration_ns,round,order,dense_ns,block_ns,special_ns,selected_ns\n";
    for (auto widths:std::vector<Shape>{{96},{48,48},{32,32,32},{24,24,24,24},{24,72}})
        for (unsigned seed:{901,902,903}) benchmark(widths,seed);
}
