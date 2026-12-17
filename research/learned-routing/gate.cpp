#include "reference.hpp"
#include <cstdlib>
#include <fstream>
#include <string>

// Each deployed router has one global score and one score for each context.
// Supervision is generated only on disagreements, before consuming the label.
using Table = std::array<uint8_t, 240>;
struct Router {
    Table choose_local{};
    int local[16]{}, root = 0, bias = 0;
    int key(int s) const {
        int r = std::min(std::abs(root), 7);
        int l = std::min(std::abs(local[s]), 5);
        int b = std::min(std::abs(bias) / 200, 4);
        return (r * 6 + l) * 5 + b;
    }
    int predict(int s) const {
        return sign(choose_local[key(s)] ? local[s] : root);
    }
    void update(int s, int obs) {
        local[s] = clamp(local[s] + obs, -5, 5);
        root = clamp(root + obs, -8, 8);
        bias = (63 * bias) / 64 + 16 * obs;
    }
};
static_assert(sizeof(Router) <= sizeof(Policy));

struct Trainer {
    int votes[240]{};
    void record(const Router &a, int s, int obs) {
        if (sign(a.root) != sign(a.local[s]))
            votes[a.key(s)] += sign(a.local[s]) == obs ? 1 : -1;
    }
    Table freeze() const {
        Table t{};
        for (int i = 0; i < 240; ++i) t[i] = votes[i] > 0;
        return t;
    }
};

template<class F>
void stream(int family, int noise, int period, int seed, F visit) {
    std::mt19937 rng(seed);
    int labels[16];
    for (auto &v : labels) v = rng()%2 ? 1 : -1;
    for (int t = 0; t < 6000; ++t) {
        int phase = (t / period) % 2;
        int s = rng()%16;
        int truth = phase ? 1 : labels[s];
        if (family == 1) truth = phase ? -labels[s] : labels[s];
        if (family == 2) truth = phase ? -1 : labels[s];
        if (family == 3) truth = ((t + s*period/16)/period)%2 ? -labels[s] : labels[s];
        if (family == 4) truth = labels[s];
        int obs = int(rng()%100) < noise ? -truth : truth;
        visit(t, s, obs, truth);
    }
}

int main() {
    Trainer trainer;
    for (int f : {0,1,2}) for (int noise : {10,25,40})
    for (int period : {137,731,1703}) for (int seed=41000; seed<41100; ++seed) {
        Router state;
        stream(f, noise, period, seed, [&](int, int s, int obs, int) {
            trainer.record(state, s, obs);
            state.update(s, obs);
        });
    }
    const Table learned = trainer.freeze();
    std::ofstream model("routing.txt");
    for (auto v : learned) model << int(v);
    model << '\n';
    model.close();
    if (!model) return 1;
    std::cerr << "bytes: reference=" << sizeof(Policy) << " router=" << sizeof(Router) << '\n';
    std::cout << "family,noise,period,seed,grow,prune,random,adaptive,local,margin,learned,local_calls\n";
    for (int f : {0,1,2,3,4}) for (int noise : {10,25,40})
    for (int period : {137,731,1703}) for (int seed=51000; seed<51300; ++seed) {
        if (f == 4 && period != 137) continue; // stationary: do not count duplicates
        Policy controls[4]{};
        Router a{learned};
        std::mt19937 coins(seed + 100000);
        int hits[8]{};
        stream(f, noise, period, seed, [&](int t, int s, int obs, int truth) {
            int coin = coins()%2;
            if (t >= 500) {
                for (int m=0; m<4; ++m) hits[m] += controls[m].predict(s) == truth;
                hits[4] += sign(a.local[s]) == truth;
                hits[5] += sign(std::abs(a.local[s]) >= std::abs(a.root) ? a.local[s] : a.root) == truth;
                hits[6] += a.predict(s) == truth;
                hits[7] += a.choose_local[a.key(s)];
            }
            for (int m=0; m<4; ++m) controls[m].observe(s, obs, Mode(m), coin);
            a.update(s, obs);
        });
        assert(a.choose_local == learned);
        std::cout << f << ',' << noise << ',' << (f == 4 ? 0 : period) << ',' << seed;
        for (int v : hits) std::cout << ',' << v;
        std::cout << '\n';
    }
}
