import json,struct,math,statistics
j=json.load(open("/tmp/noema-meta-f36ii62k/tensors.json"))
f=open(j["path"],"rb")
for layer in [0,12,24,35]:
 for kind in ["gate","up"]:
  dims,t,off=j["tensors"][f"blk.{layer}.ffn_{kind}.weight"]
  assert t==12
  f.seek(j["base"]+off)
  norms=[]
  for row in range(dims[1]):
   raw=f.read(1152); ss=0.
   for b in range(8):
    z=raw[b*144:(b+1)*144];d,dm=struct.unpack_from("<ee",z);sc=z[4:16];q=z[16:]
    for g in range(8):
     if g<4:a=sc[g]&63;m=sc[g+4]&63
     else:a=(sc[g+4]&15)|((sc[g-4]>>6)<<4);m=(sc[g+4]>>4)|((sc[g]>>6)<<4)
     for k in range(32):
      v=q[(g//2)*32+k];v=(v>>4) if g%2 else (v&15)
      w=d*a*v-dm*m;ss+=w*w
   norms.append(math.sqrt(ss))
  norms.sort()
  print(layer,kind,round(norms[0],5),round(norms[len(norms)//10],5),round(statistics.median(norms),5),round(norms[-1],5),sum(x==0 for x in norms),flush=True)
