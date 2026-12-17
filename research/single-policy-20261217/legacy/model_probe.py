import urllib.request,json,time
def run(p):
 q={"model":"qwen2.5-coder:3b","prompt":p,"stream":False,"options":{"temperature":0,"seed":42,"num_predict":24}}
 r=json.load(urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:11434/api/generate",data=json.dumps(q).encode(),headers={"Content-Type":"application/json"}),timeout=90))
 return {k:r.get(k) for k in ["response","prompt_eval_count","prompt_eval_duration","eval_count","eval_duration","total_duration"]}
if __name__ == "__main__":
    for p in ["Return only the integer: 17 * 23.","Return only the integer: 17 * 23.","Return only the integer: 19 * 23."]:
     print(json.dumps(run(p)),flush=True)
