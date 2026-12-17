// Original Policy from PR #15, commit 7bfdcfd9e06020bb49438bad07907cfc2ef2a9c1, without main.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <random>

using std::clamp;
#ifndef FIRST_SEED
#define FIRST_SEED 21000
#endif
#ifndef REVISION
#define REVISION 0
#endif
enum Mode { grow, prune, random_gate, adaptive };
int sign(int x) { return x >= 0 ? 1 : -1; }

struct Slot {
    int weight = 0, errors = 0, utility = 0, evidence = 0, active = 0;
};
struct Policy {
    std::array<Slot,16> slots{};
    int root = 0, count = 0;

    int predict(int s) const {
        const auto &v = slots[s];
        return sign(v.active ? v.weight : root);
    }

    // Same candidate calculations for every arm. Only one state is committed.
    void observe(int s, int obs, Mode mode, int coin) {
        auto &v = slots[s];
        int r = sign(root), p = predict(s);
        int errors = clamp(v.errors + (r == obs ? -1 : 2), 0, 12);
        int weight = clamp(v.weight + obs, -8, 8);
        int utility = clamp(v.utility + (p == obs) - (r == obs) - 1, -16, 16);
        // Track recent signed observations even while dormant.
        int evidence = clamp(v.evidence + obs, -5, 5);
        int support = r * evidence;
        int open[] = {errors >= 10, errors >= 10, errors >= (coin ? 6 : 10),
                      support <= -3};
        int close[] = {0, utility <= -12, (utility <= -12) & coin,
                       REVISION ? ((support >= 4) & (utility <= -12)) : (support >= 3)};
        int add = (1 - v.active) & open[mode];
        int drop = v.active & close[mode];
        int keep = v.active - drop;
        count += add - drop;
        v = {keep * weight + add * (REVISION && mode == adaptive ? evidence : obs), (1 - keep - add - drop) * errors,
             keep * utility + add * 8, evidence, keep + add};
        root = clamp(root + obs, -8, 8);
        assert(count >= 0 && count <= 16);
    }
};

