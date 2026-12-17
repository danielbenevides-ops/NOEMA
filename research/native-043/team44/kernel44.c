// Native 0.43 proof of compact kernel indexing. See kernel44.txt for build steps.
#include <arm_neon.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include "original.h"  // only weights[] and kernel() from the selected train.c

enum { WIDTH = sizeof weights, STRIDE = 256 };
_Static_assert((WIDTH == 32 || WIDTH == 64) && sizeof(float)==4, "unsupported");
static const unsigned divisor = WIDTH == 32 ? 166 : 200;
static float lut[5 * STRIDE];

static uint16_t encode(const unsigned char *a, const unsigned char *b) {
    unsigned s = 0;
    for (int i = 0; i < WIDTH; ++i)
        if (a[i] == b[i]) s += weights[i];
    unsigned p = (a[0] == b[0]) + !memcmp(a,b,2)
                + !memcmp(a,b,4) + !memcmp(a,b,8);
    return (uint16_t)(p * STRIDE + s);
}

static float value(unsigned s, unsigned p) {
    float x = s / (float)divisor;
    return x*x*.45f + .10f*(p>=1) + .15f*(p>=2)
         + .18f*(p>=3) + .12f*(p>=4);
}

int main(void) {
    unsigned total = 0;
    for (int i = 0; i < WIDTH; ++i) total += weights[i];
    if (total >= STRIDE) return 2;
    for (unsigned p = 0; p < 5; ++p)
        for (unsigned s = 0; s <= total; ++s)
            lut[p*STRIDE+s] = value(s,p);

    // For each possible suffix sum, construct a matching-position witness.
    // Prefix decisions depend only on the first eight equality bits.
    uint64_t witness[STRIDE] = {0};
    int exists[STRIDE] = {1}, seen[5*STRIDE] = {0};
    for (int i = 8; i < WIDTH; ++i)
        for (int s = (int)total; s >= weights[i]; --s)
            if (exists[s-weights[i]]) {
                exists[s] = 1;
                witness[s] = witness[s-weights[i]] | (UINT64_C(1) << i);
            }
    unsigned char a[WIDTH] = {0}, b[WIDTH];
    unsigned tested = 0, unique = 0, failures = 0;
    for (int mask = 0; mask < 256; ++mask)
        for (unsigned s = 0; s <= total; ++s) if (exists[s]) {
            uint64_t bits = witness[s] | (unsigned)mask;
            for (int i = 0; i < WIDTH; ++i)
                b[i] = 1 - ((bits >> i) & 1u);
            uint16_t id = encode(a,b);
            if (!seen[id]) { seen[id] = 1; ++unique; }
            float expected = kernel(a,b);
            failures += memcmp(&expected, &lut[id], sizeof expected) != 0;
            ++tested;
        }
    printf("width=%d sum=%u divisor=%u Kii=%.9g cases=%u reachable=%u mismatches=%u lut_bytes=%zu\n",
           WIDTH,total,divisor,kernel(a,a),tested,unique,failures,sizeof lut);
    return failures != 0;
}
