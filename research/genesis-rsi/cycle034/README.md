# Genesis 032–034 | Reusing mutation operators

Decision: retain the original position rule. The saved map is experimental only.
Success means matching all 65,536 byte input pairs. Work counts interpreter instructions, including mutation code, and does not measure elapsed time.

## 032 | Pilot selection

For each of 14 known tasks, rank the original, `%` and `(%` by successes per instruction on seeds 34001–34008. Break ties in that order. Reuse baseline rows when the original wins. On seeds 35001–35064 both methods solved 888/896. Original work was 22,310,052,864 and selected work was 22,713,503,940 (+1.81%). Pilot work added 9,724,178,612 (+45.39% total relative to baseline). At these measured rates there is no break-even point.

## 033–034 | Frozen map

Use the pilot winner only if it saved at least 10% of original work without losing successes on 032 validation. This makes 032 development data. The frozen choices are task 5 (XOR of x+y with x) using `(%`, task 6 (2x+y) and task 10 ((xy+x+y)²) using `%`. All targets are reduced modulo 256. Other tasks retain the original and are excluded from both follow-ups. No additional selection cost included.

033 used seeds 36001–36032. 034 used 37001–37128 and unsigned target parameters to avoid signed overflow on tasks 8–10. Only task 10 of those three is in the map. The historical executable remains unchanged. These are fresh seeds on known tasks, not evidence for transfer to novel functions. Work can be skewed by expensive failures.

| Cycle | Task | Original successes | Selected successes | Original work | Selected work | Change |
|---|---|---:|---:|---:|---:|---:|
| 033 | 5 | 32/32 | 32/32 | 490326016 | 534562808 | 9.02% |
| 033 | 6 | 32/32 | 31/32 | 449205248 | 1345537273 | 199.54% |
| 033 | 10 | 32/32 | 32/32 | 573891584 | 519571767 | -9.47% |
| 033 | Total | 96/96 | 95/96 | 1513422848 | 2399671848 | 58.56% |
| 034 | 5 | 128/128 | 127/128 | 2165459968 | 2459930786 | 13.60% |
| 034 | 6 | 127/128 | 125/128 | 3539447808 | 5026563613 | 42.02% |
| 034 | 10 | 127/128 | 128/128 | 2731714560 | 2098124695 | -23.19% |
| 034 | Total | 382/384 | 380/384 | 8436622336 | 9584619094 | 13.61% |

Task 10 saved work in both follow-ups. Treat it as an exploratory lead because it was singled out after examining the results. Test it separately on new seeds before considering a default change.

## Reproduction

From research/genesis-rsi on Linux with CPU 0 available, keep cycle025/archive.txt in place. Use a clean copy without generated selector.jsonl or fresh.jsonl files. The 032 script reconstructs the original procedure. 034 resumes complete task records, so remove its output in the clean copy for a fresh run.

```sh
g++ -O3 -std=c++17 cycle028/trial.cpp -o cycle028/trial
python3 cycle032/select_operator.py
python3 cycle033/validate.py
python3 cycle034/recheck.py
```

Compiler and platform differences can affect earlier results. The 034 job was resumed after the first task following an execution timeout.
