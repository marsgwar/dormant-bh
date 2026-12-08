import requests, io, pandas as pd
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
def adql(query):
    r = requests.get(TAP, params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":query}, timeout=600)
    r.raise_for_status()
    return pd.read_csv(io.StringIO(r.text))
