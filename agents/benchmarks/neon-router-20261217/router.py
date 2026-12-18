from pathlib import Path
Path('kernels.hpp').write_text(Path('simd.cpp').read_text().split('int main(')[0])
