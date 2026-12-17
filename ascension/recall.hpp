#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <cstddef>
#include <stdexcept>
#include <vector>

namespace recall {
using State = std::array<float, 96>;

// Separate bias-free ridge readouts for delayed recall. State t already
// includes input t. The first lag states have no target and are excluded.
inline std::array<int, 4> correct(const std::vector<State>& train, const std::vector<int>& a,
                                  const std::vector<State>& test, const std::vector<int>& b) {
    constexpr int dim = 96;
    constexpr int lags[] = {3, 5, 7, 9};
    auto check = [](const std::vector<State>& x, const std::vector<int>& y) {
        if (x.size() != y.size() || x.size() <= 9)
            throw std::invalid_argument("recall requires aligned sequences longer than lag 9");
        for (int label : y)
            if (label < 0 || label >= 4) throw std::invalid_argument("invalid recall label");
        for (const auto& row : x)
            for (float v : row)
                if (!std::isfinite(v)) throw std::invalid_argument("nonfinite recall state");
    };
    check(train, a);
    check(test, b);

    // Factor I + X[9:]^T X[9:] = L L^T once, storing L transposed.
    double u[dim][dim]{};
    for (int i = 0; i < dim; ++i) u[i][i] = 1;
    for (std::size_t t = 9; t < train.size(); ++t)
        for (int i = 0; i < dim; ++i) {
            const double v = train[t][i];
            for (int j = i; j < dim; ++j) u[i][j] += v * train[t][j];
        }
    for (int i = 0; i < dim; ++i) {
        if (!(u[i][i] > 0)) throw std::runtime_error("ridge factorization failed");
        u[i][i] = std::sqrt(u[i][i]);
        for (int j = i+1; j < dim; ++j) u[i][j] /= u[i][i];
        for (int j = i+1; j < dim; ++j)
            for (int k = j; k < dim; ++k) u[j][k] -= u[i][j] * u[i][k];
    }

    std::array<int, 4> hits{};
    int start = 9;
    for (int task = 3; task >= 0; --task) {
        const int lag = lags[task];
        // For each newly eligible training row, triangularize [U; row]
        // with Givens rotations, preserving its Gram matrix.
        while (start > lag) {
            const auto& row = train[--start];
            double x[dim];
            std::copy(row.begin(), row.end(), x);
            for (int i = 0; i < dim; ++i) {
                const double r = std::hypot(u[i][i], x[i]);
                const double c = u[i][i] / r, s = x[i] / r;
                u[i][i] = r;
                for (int j = i+1; j < dim; ++j) {
                    const double prev = u[i][j];
                    u[i][j] = c * prev + s * x[j];
                    x[j] = c * x[j] - s * prev;
                }
            }
        }

        // Accumulate X^T Y by label, then solve U^T U W = X^T Y.
        double w[dim][4]{};
        for (std::size_t t = lag; t < train.size(); ++t)
            for (int i = 0; i < dim; ++i) w[i][a[t-lag]] += train[t][i];
        for (int i = 0; i < dim; ++i) {
            for (double& v : w[i]) v /= u[i][i];
            for (int j = i+1; j < dim; ++j)
                for (int k = 0; k < 4; ++k) w[j][k] -= u[i][j] * w[i][k];
        }
        for (int i = dim-1; i >= 0; --i) {
            for (int j = i+1; j < dim; ++j)
                for (int k = 0; k < 4; ++k) w[i][k] -= u[i][j] * w[j][k];
            for (double& v : w[i]) v /= u[i][i];
        }

        for (std::size_t t = lag; t < test.size(); ++t) {
            double scores[4]{};
            for (int i = 0; i < dim; ++i)
                for (int k = 0; k < 4; ++k) scores[k] += test[t][i] * w[i][k];
            const int top = int(std::max_element(scores, scores+4) - scores);
            hits[task] += top == b[t-lag];
        }
    }
    return hits;
}
} // namespace recall
