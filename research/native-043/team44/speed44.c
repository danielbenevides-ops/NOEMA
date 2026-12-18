// Synthetic stream of two-score updates. No training data or model needed.
#define _POSIX_C_SOURCE 200809L
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <time.h>

enum { ROWS=96, MAX=51561, TRIALS=10 };
static float full[ROWS][MAX], table[1280], a[2][MAX], b[2][MAX];
static uint16_t ids[ROWS][MAX];
static unsigned rng=17;
static unsigned next(void) {
    rng ^= rng<<13; rng ^= rng>>17; rng ^= rng<<5; return rng;
}
static double now(clockid_t kind) {
    struct timespec t; clock_gettime(kind,&t); return t.tv_sec+1e-9*t.tv_nsec;
}
static void build(int width, int n) {
    // First eight equalities are sampled independently; remaining matches
    // only use unit-weight positions so every generated index is reachable.
    const int w[] = {24,18,14,12,10,9,8,7};
    int d = width==32 ? 166 : 200;
    for (int p=0;p<=4;p++) for (int s=0;s<=200;s++) {
        float x = (float)s/d;
        table[p*256+s]=x*x*.45f+.10f*(p>=1)+.15f*(p>=2)+.18f*(p>=3)+.12f*(p>=4);
    }
    for (int i=0;i<ROWS;i++) for (int j=0;j<n;j++) {
        unsigned mask=next()&255;
        int s=next()%(width-23);
        for (int k=0;k<8;k++) if (mask&(1u<<k)) s+=w[k];
        int p=(mask&1)+((mask&3)==3)+((mask&15)==15)+(mask==255);
        ids[i][j]=p*256+s;
        full[i][j]=table[ids[i][j]];
    }
}
static void update(int mode, int n) {
    float *restrict x=a[mode], *restrict y=b[mode];
    for (int i=0;i<ROWS;i++) {
        int r=(i*37)%ROWS;
        float step=.35f/(1+i%9);
        if (mode) {
            const uint16_t *restrict row=ids[r];
            for (int j=0;j<n;j++) {
                float v=step*table[row[j]]; x[j]+=v; y[j]-=v;
            }
        } else {
            const float *restrict row=full[r];
            for (int j=0;j<n;j++) {
                float v=step*row[j]; x[j]+=v; y[j]-=v;
            }
        }
    }
}
int main(void) {
    for (int width=32;width<=64;width+=32) {
        int n=width==32?36265:51561;
        build(width,n);
        printf("width=%d cols=%d rows=%d\n",width,n,ROWS);
        for (int t=-1;t<TRIALS;t++) {
            memset(a,0,sizeof a); memset(b,0,sizeof b);
            double cpu[2],wall[2];
            for (int k=0;k<2;k++) {
                int m=(t+1+k)%2;
                double w=now(CLOCK_MONOTONIC), c=now(CLOCK_PROCESS_CPUTIME_ID);
                update(m,n);
                cpu[m]=1e3*(now(CLOCK_PROCESS_CPUTIME_ID)-c);
                wall[m]=1e3*(now(CLOCK_MONOTONIC)-w);
            }
            if (memcmp(a[0],a[1],n*sizeof(float)) || memcmp(b[0],b[1],n*sizeof(float))) return 1;
            double sum=0;
            for (int j=0;j<n;j++) sum+=a[0][j]-b[0][j];
            if (t>=0) printf("%d %.6f %.6f %.6f %.6f %.9f\n",t,cpu[0],cpu[1],wall[0],wall[1],sum);
        }
    }
    return 0;
}
