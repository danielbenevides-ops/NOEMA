import ast,operator
ops={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul}
class Mind:
 def __init__(self,source):
  self.nodes={};self.values={};self.users={};self.dirty=set();self.count=0
  for line in source.splitlines():
   if not line.strip():continue
   kind,rest=line.split(None,1);name,expr=map(str.strip,rest.split("=",1))
   if name in self.nodes:raise ValueError("duplicate")
   tree=ast.parse(expr,mode="eval").body
   deps={n.id for n in ast.walk(tree) if isinstance(n,ast.Name)}
   if not deps<=self.nodes.keys():raise ValueError("forward reference")
   if kind=="sense":
    if not isinstance(tree,ast.Constant) or type(tree.value)!=int:raise ValueError("integer sense")
    self.values[name]=tree.value
   elif kind=="derive":
    self.dirty.add(name)
    for d in deps:self.users.setdefault(d,set()).add(name)
   else:raise ValueError(kind)
   self.nodes[name]=(kind,tree)
 def eval(self,t):
  if isinstance(t,ast.Constant) and type(t.value)==int:return t.value
  if isinstance(t,ast.Name):return self.get(t.id)
  if isinstance(t,ast.BinOp) and type(t.op) in ops:return ops[type(t.op)](self.eval(t.left),self.eval(t.right))
  raise ValueError("unsupported expression")
 def get(self,n):
  if n in self.dirty:
   self.values[n]=self.eval(self.nodes[n][1]);self.dirty.remove(n);self.count+=1
  return self.values[n]
 def sense(self,n,v):
  assert self.nodes[n][0]=="sense" and type(v)==int
  if self.values[n]==v:return
  self.values[n]=v;todo=list(self.users.get(n,()))
  while todo:
   d=todo.pop()
   if d not in self.dirty:self.dirty.add(d);todo.extend(self.users.get(d,()))
if __name__=="__main__":
 import random,time,pathlib
 n=10000
 source="\n".join(["sense x"+str(i)+" = 0" for i in range(n)]+["derive y"+str(i)+" = x"+str(i)+" * 3 + 1" for i in range(n)])
 pathlib.Path(__file__).with_name("demo.noe").write_text(source)
 m=Mind(source);names=["y"+str(i) for i in range(n)]
 for k in names:m.get(k)
 rng=random.Random(42);m.count=0;t=time.perf_counter()
 for i in range(1000):
  k=rng.randrange(n);m.sense("x"+str(k),i+1);assert m.get("y"+str(k))==3*(i+1)+1
 print("updates",1000,"derived_evaluations",m.count,"dense_full_refresh_count",n*1000,"seconds",time.perf_counter()-t)
 assert all(m.get("y"+str(i))==3*m.get("x"+str(i))+1 for i in range(n))
 print("all outputs verified")
