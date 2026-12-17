import struct,glob,os
p=max(glob.glob("/var/lib/noema-ai/.ollama/models/blobs/*"),key=os.path.getsize)
f=open(p,"rb")
def u(fmt):return struct.unpack("<"+fmt,f.read(struct.calcsize("<"+fmt)))[0]
def st():return f.read(u("Q")).decode()
def val(t):
 if t==8:return st()
 if t==9:
  a,n=u("I"),u("Q")
  for _ in range(n):val(a)
  return None
 return u({0:"B",1:"b",2:"H",3:"h",4:"I",5:"i",6:"f",7:"?",10:"Q",11:"q",12:"d"}[t])
assert f.read(4)==b"GGUF"
v,n,k=u("I"),u("Q"),u("Q")
for _ in range(k):key=st();val(u("I"))
ts={}
for _ in range(n):
 name=st(); dims=[u("Q") for i in range(u("I"))];typ,off=u("I"),u("Q");ts[name]=(dims,typ,off)
base=(f.tell()+31)//32*32
print(v,n,base)
for name in ts:
 if name.startswith("blk.0.") or name.startswith("blk.35.ffn"):print(name,ts[name])
import json
json.dump({"path":p,"base":base,"tensors":ts},open("/tmp/noema-meta-f36ii62k/tensors.json","w"))
