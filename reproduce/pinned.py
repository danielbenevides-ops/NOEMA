"""Linux only. Select the least busy eligible logical CPU in a 1 s sample."""
import os
import time
from pathlib import Path

from reproduce.genesis import main


def snapshot():
    result = {}
    for line in Path("/proc/stat").read_text().splitlines():
        label, *fields = line.split()
        if label.startswith("cpu") and label[3:].isdigit():
            ticks = list(map(int, fields[:8]))
            result[int(label[3:])] = sum(ticks), ticks[3]
    return result


if __name__ == "__main__":
    first = snapshot()
    time.sleep(1)
    last = snapshot()
    idle = {}
    for cpu in os.sched_getaffinity(0) & first.keys() & last.keys():
        ticks = last[cpu][0] - first[cpu][0]
        if ticks > 0:
            idle[cpu] = (last[cpu][1] - first[cpu][1]) / ticks
    chosen = max(sorted(idle), key=idle.get) if idle else min(os.sched_getaffinity(0))
    os.sched_setaffinity(0, {chosen})
    main(measure_load=True)
