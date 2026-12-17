import ast,pathlib,subprocess
D=pathlib.Path(__file__).parent
def compile_noe(src):
 nodes={}; users={}; ir=[]
 def lower(t):
  if isinstance(t,ast.Constant) and type(t.value)==int:return str(t.value)
  if isinstance(t,ast.Name):return "v["+str(nodes[t.id])+"]"
  if isinstance(t,ast.BinOp) and type(t.op) in (ast.Add,ast.Sub,ast.Mult):return "("+lower(t.left)+{ast.Add:"+",ast.Sub:"-",ast.Mult:"*"}[type(t.op)]+lower(t.right)+")"
  raise ValueError("expression")
 for line in src.splitlines():
  if not line.strip():continue
  kind,rest=line.split(None,1);name,expr=map(str.strip,rest.split("=",1));t=ast.parse(expr,mode="eval").body
  assert name not in nodes and kind in ("sense","derive")
  if kind=="sense":assert isinstance(t,ast.Constant) and type(t.value)==int
  code=lower(t);i=len(ir)
  deps=sorted({nodes[x.id] for x in ast.walk(t) if isinstance(x,ast.Name)})
  for d in deps:users.setdefault(d,[]).append(i)
  nodes[name]=i;ir.append((kind,code,deps))
 out=["#include <bits/stdc++.h>","using namespace std;","long long v["+str(len(ir))+"];","long long count_eval=0;","void init(){"]+[f"v[{i}]={c};" for i,(k,c,d) in enumerate(ir)]+["}","void update(int i,long long x){if(v[i]==x)return;v[i]=x; switch(i){"]
 for i,(k,c,d) in enumerate(ir):
  if k!="sense":continue
  seen=set();todo=list(users.get(i,[]))
  while todo:
   a=todo.pop()
   if a not in seen:seen.add(a);todo.extend(users.get(a,[]))
  out += [f"case {i}:"]+[f"v[{a}]={ir[a][1]};++count_eval;" for a in sorted(seen)]+["break;"]
 out+=["default:abort();}}"]
 return "\n".join(out),ir
n=1000
src="\n".join([f"sense x{i} = 0" for i in range(n)]+[f"derive y{i} = x{i} * 3 + 1" for i in range(n)]+[f"derive z{i} = y{i} + x{i}" for i in range(n)])
code,ir=compile_noe(src)
import json
(D/"native.noe").write_text(src);(D/"native.cir.json").write_text(json.dumps(ir))
code+=r"""
int main(){init();mt19937 rng(42);vector<int> ids;for(int i=0;i<10000;i++)ids.push_back(rng()%1000);auto t=chrono::steady_clock::now();for(int i=0;i<10000;i++)update(ids[i],i+1);auto dt=chrono::steady_clock::now()-t;for(int i=0;i<1000;i++){assert(v[1000+i]==3*v[i]+1);assert(v[2000+i]==4*v[i]+1);}cout<<"native ns "<<chrono::duration_cast<chrono::nanoseconds>(dt).count()<<" evaluations "<<count_eval<<endl;init();t=chrono::steady_clock::now();for(int i=0;i<10000;i++){v[ids[i]]=i+1;for(int j=0;j<1000;j++){v[1000+j]=3*v[j]+1;v[2000+j]=v[1000+j]+v[j];}asm volatile("" : : "g"(v) : "memory");}dt=chrono::steady_clock::now()-t;cout<<"dense ns "<<chrono::duration_cast<chrono::nanoseconds>(dt).count()<<endl;}
"""
(D/"native.cpp").write_text(code)
subprocess.run(["g++","-O2",str(D/"native.cpp"),"-o",str(D/"native")],check=True)
subprocess.run([str(D/"native")],check=True)
