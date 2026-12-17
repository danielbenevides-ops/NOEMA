import subprocess, statistics, json, random
from pathlib import Path
models=['fair_dense_256','scale_v4_256','adaptive_v6','adaptive_v8','adaptive_v8b']
data={m:{n:[] for n in (0,10,25)} for m in models}
for trial in range(7):
 order=models[:];random.Random(trial).shuffle(order)
 for m in order:
  lines=subprocess.check_output(['./'+m],text=True).splitlines()
  fixed=int(lines[0].split()[1])
  for line in lines[1:]:
   v=line.split()
   if int(v[1])==3:
    data[m][int(v[0])].append([float(v[2]),float(v[4]),float(v[5]) if len(v)>5 else fixed])
summary={m:{n:{'accuracy':statistics.mean(x[0] for x in rows),'ns':statistics.median(x[1] for x in rows),'bytes':max(x[2] for x in rows),'ns_range':[min(x[1] for x in rows),max(x[1] for x in rows)]} for n,rows in d.items()} for m,d in data.items()}
# Train on 0 and 10 noise; evaluate held-out 25 noise. Budgets are mean structure bytes, not hard caps.
for budget in (500,650,700,800,900,1100):
 eligible=[m for m in models if max(summary[m][n]['bytes'] for n in (0,10))<=budget]
 if not eligible: print(budget,'no candidate');continue
 m=min(eligible,key=lambda m:statistics.mean(summary[m][n]['ns'] for n in (0,10)))
 r=summary[m][25];print(budget,m,r,'budget_ok',r['bytes']<=budget)
Path('selector_v9.json').write_text(json.dumps(summary,indent=2))
print(json.dumps({m:d[25] for m,d in summary.items()}))
