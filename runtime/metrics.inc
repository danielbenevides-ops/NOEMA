// Distinct raw genomes in the elite and empirical score entropy in millibits.
int unique_elites = 0;
for (int i = 0; i < 16; ++i) {
    bool fresh = true;
    for (int j = 0; j < i; ++j)
        if (p[i].a == p[j].a) fresh = false;
    unique_elites += fresh;
}
int freq[513] = {};
for (const auto &g : p) ++freq[g.score];
double entropy = 0;
for (int n : freq) if (n) {
    double q = n / 128.0;
    entropy -= q * log2(q);
}
cout << ' ' << unique_elites << ' ' << int(1000 * entropy + 0.5);
