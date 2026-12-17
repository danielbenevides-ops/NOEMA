"""Paired synthetic controls. External simulation can independently check flagged proposals."""
import csv
import random
from statistics import mean
from awareness.calibration import Calibration
from awareness.controller import Controller, key

def run(seed, drift, mode):
    rng = random.Random(seed)
    c, scores = Controller(), Calibration()
    wins = reviews = 0
    errors = []
    for i in range(240):
        ctx = str(i % 3)
        best = (int(ctx) + int(drift and i >= 120)) % 3
        labels = {str(j): rng.random() < (.9 if j == best else .2) for j in range(3)}
        if mode == 'controller':
            d = c.choose(ctx, {'0':1, '1':.8, '2':.6})
            if d.review:
                reviews += 1

            a, p = d.action, d.confidence
            c.resolve(d, labels[a], reviewed=d.review)
        else:
            a = '0' if mode == 'first' else max(labels, key=lambda x:scores.predict(key(ctx,x)))
            p = scores.predict(key(ctx,a))
            scores.update(key(ctx,a), labels[a])
        wins += labels[a]
        errors.append((p-labels[a])**2)
    return wins/240, reviews/240, mean(errors)

if __name__ == '__main__':
    with open('results.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['drift','mode','seed','success','review','brier_answered'])
        for drift in (False,True):
            for mode in ('first','frequency','controller'):
                rows = []
                for seed in range(10301,10331):
                    row = run(seed,drift,mode)
                    w.writerow([drift,mode,seed,*row])
                    rows.append(row)
                print(drift,mode,*[round(mean(col),4) for col in zip(*rows)],
                      'worst',round(min(x[0] for x in rows),4))
