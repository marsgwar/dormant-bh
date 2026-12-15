import requests, io, time, pandas as pd
BASE="https://gea.esac.esa.int/tap-server/tap"
def adql_async(query, timeout=1800):
    r=requests.post(f"{BASE}/async",data={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","PHASE":"RUN","QUERY":query},timeout=60,allow_redirects=False)
    r.raise_for_status()
    job=r.headers['Location'].rstrip('/').split('/')[-1]
    t0=time.time()
    while time.time()-t0<timeout:
        s=requests.get(f"{BASE}/async/{job}/phase",timeout=60).text.strip()
        if s=="COMPLETED":
            res=requests.get(f"{BASE}/async/{job}/results/result",timeout=300)
            return pd.read_csv(io.StringIO(res.text))
        if s in ("ERROR","ABORTED"): raise RuntimeError(f"job {s}")
        time.sleep(15)
    raise TimeoutError(job)
