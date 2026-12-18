import ctypes as c,json,struct,math,random
if __name__ == "__main__":
    j=json.load(open("tensors.json"))
    lib=c.CDLL("/opt/noema/infer/lib/ollama/libggml-base.so")
    fn=lib.dequantize_row_q4_K
    fn.argtypes=[c.c_void_p,c.POINTER(c.c_float),c.c_int64]
    f=open(j["path"],"rb");rng=random.Random(42);mx=0;count=0
    for l in [0,12,24,35]:
     for kind in ["gate","up"]:
      dims,t,off=j["tensors"][f"blk.{l}.ffn_{kind}.weight"]
      for row in rng.sample(range(dims[1]),32):
       f.seek(j["base"]+off+row*1152);raw=f.read(1152);out=(c.c_float*2048)();fn(c.create_string_buffer(raw),out,2048)
       for b in range(8):
        z=raw[b*144:(b+1)*144];d,dm=struct.unpack_from("<ee",z);sc=z[4:16];q=z[16:]
        for g in range(8):
         a=sc[g]&63 if g<4 else (sc[g+4]&15)|((sc[g-4]>>6)<<4)
         m=sc[g+4]&63 if g<4 else (sc[g+4]>>4)|((sc[g]>>6)<<4)
         for k in range(32):
          v=q[g//2*32+k];v=v>>4 if g%2 else v&15
          mx=max(mx,abs(d*a*v-dm*m-out[b*256+g*32+k]));count+=1
    print("validated",count,"max_abs_error",mx)
