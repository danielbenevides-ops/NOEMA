// Independent verifier, no access to Genesis training state or scheduler.
#include <cstdint>
#include <iostream>
using namespace std;

bool exact(const int *g) {
    for (int x = 0; x < 256; ++x)
        for (int y = 0; y < 256; ++y) {
            uint8_t r[8] = {uint8_t(x), uint8_t(y), 0, 1};
            for (int k = 0; k < 24; k += 3) {
                auto &a = r[g[k+1] & 7];
                auto b = r[g[k+2] & 7];
                switch (g[k] % 6) {
                    case 0: a += b; break;
                    case 1: a ^= b; break;
                    case 2: a *= b; break;
                    case 3: a = b; break;
                    case 4: a -= b; break;
                    case 5: a &= b; break;
                }
            }
            if (r[0] != uint8_t((x+1)*(y+1)-1)) return false;
        }
    return true;
}

int main() {
    cout << "ready" << endl;
    cin.peek();
    confine();
    for (;;) {
        int genes[24];
        for (auto &v : genes)
            if (!(cin >> v) || v < 0 || v > 255) _exit(0);
        cout << exact(genes) << endl;
    }
}
