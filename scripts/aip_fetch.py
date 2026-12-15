import sys, time, urllib.parse, urllib.request, urllib.error
sys.path.insert(0,"/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request
BASE="https://gaia.aip.de/tap"
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a): return None
opener=urllib.request.build_opener(NoRedirect())
def call(url,data=None,timeout=60):
    body=urllib.parse.urlencode(data).encode() if data else None
    req=urllib.request.Request(url,data=body)
    add_surrogate_to_request(req,"custom.gaia-aip",allowed_hosts=["gaia.aip.de"])
    try:
        with opener.open(req,timeout=timeout) as r: return r.status,r.headers,r.read()
    except urllib.error.HTTPError as e: return e.code,e.headers,e.read()
def fetch(query,out,dl_attempts=25,fmt="csv"):
    for attempt in range(8):
        try:
            status,headers,body=call(BASE+"/async",{"REQUEST":"doQuery","LANG":"ADQL","FORMAT":fmt,"QUERY":query,"queue":"2h"})
            if status<500: break
        except Exception as e: status,headers,body=0,{},b""
        time.sleep(10)
    loc=headers.get("Location")
    if status not in (200,201,303) or not loc: raise RuntimeError(f"submit {status} {body[:300]!r}")
    job=urllib.parse.urljoin(BASE+"/",loc); print("job",job,flush=True)
    for _ in range(10):
        try: call(job+"/phase",{"PHASE":"RUN"}); break
        except Exception: time.sleep(5)
    t0=time.time()
    while True:
        try:
            _,_,body=call(job+"/phase",timeout=30); phase=body.decode(errors="replace").strip()
        except Exception: phase="?"
        if phase=="COMPLETED": break
        if phase in ("ERROR","ABORTED"):
            _,_,err=call(job+"/error"); raise RuntimeError(f"{phase} {err[:500]!r}")
        if time.time()-t0>3600: raise RuntimeError("job timeout")
        time.sleep(8)
    for attempt in range(dl_attempts):
        try:
            status,_,body=call(job+"/results/csv",timeout=45)
            if status==200 and (body.startswith(b"source_id") or body.startswith(b"PAR1")):
                open(out,"wb").write(body); print("wrote",out,len(body),flush=True); return
            print("dl",attempt,"status",status,body[:60],flush=True)
        except Exception as e: print("dl",attempt,type(e).__name__,flush=True)
        time.sleep(6)
    raise RuntimeError(f"download failed {job}")
