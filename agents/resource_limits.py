import os,resource,subprocess,sys
def run_bounded(argv,cpu_seconds=2,memory_bytes=128*1024*1024,wall_seconds=5):
    if not argv or not all(isinstance(x,str) for x in argv): raise ValueError("argv")
    if not 1<=cpu_seconds<=60 or not 32*1024*1024<=memory_bytes<=1024**3 or not 0<wall_seconds<=120: raise ValueError("limits")
    def limits():
        resource.setrlimit(resource.RLIMIT_CPU,(cpu_seconds,cpu_seconds))
        resource.setrlimit(resource.RLIMIT_AS,(memory_bytes,memory_bytes))
    try:
        r=subprocess.run(argv,preexec_fn=limits,timeout=wall_seconds,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        return r.returncode
    except subprocess.TimeoutExpired: return "timeout"
