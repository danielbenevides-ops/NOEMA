"""Compare the ARM-compatible C++ ridge evaluator with independent NumPy solves."""
from pathlib import Path
import subprocess
import tempfile

import numpy as np

DRIVER = r'''
#include "recall.hpp"
#include <iostream>
int main() {
    std::vector<recall::State> x(160), z(97);
    std::vector<int> y(160), a(97);
    for (int i=0; i<24; ++i) {
        for (auto* v:{&x,&z})
            std::cin.read(reinterpret_cast<char*>(v->data()),v->size()*sizeof(recall::State));
        for (auto* v:{&y,&a})
            std::cin.read(reinterpret_cast<char*>(v->data()),v->size()*sizeof(int));
        if (!std::cin) return 1;
        for (int h:recall::correct(x,y,z,a)) std::cout << h << " ";
    }
}
'''


def main():
    payload = bytearray()
    expected = []
    for seed in range(24):
        rng = np.random.default_rng(seed)
        x, z = (rng.standard_normal((n,96)).astype('f') for n in (160,97))
        y, a = (rng.integers(4,size=n,dtype=np.int32) for n in (160,97))
        for features, labels in ((x,y),(z,a)):
            if seed == 0:
                features.fill(0)
            elif seed == 1:
                features[:,48:] = features[:,:48]
            elif seed == 2:
                features[7:,:4] = np.eye(4)[labels[:-7]]
        for array in (x,z,y,a):
            payload.extend(array.tobytes())
        for lag in (3,5,7,9):
            design = x[lag:].astype(float)
            coef = np.linalg.solve(design.T@design + np.eye(96), design.T@np.eye(4)[y[:-lag]])
            expected.append(int(((z[lag:]@coef).argmax(axis=1)==a[:-lag]).sum()))
    with tempfile.TemporaryDirectory() as d:
        exe = Path(d)/'check'
        subprocess.run(['g++','-std=c++17','-O3','-I',str(Path(__file__).resolve().parent),
                        '-x','c++','-','-o',str(exe)],input=DRIVER.encode(),check=True)
        found = subprocess.check_output([str(exe)],input=payload)
    np.testing.assert_array_equal(list(map(int,found.split())),expected)
    print('96/96 ridge counts matched')


if __name__ == '__main__':
    main()
