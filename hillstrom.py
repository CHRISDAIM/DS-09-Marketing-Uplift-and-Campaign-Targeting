import pandas as pd
from common import source
URL="https://github.com/maks-sh/scikit-uplift-data/releases/download/hillstrom-v1/hillstorm_no_indices.csv.gz"
AUTHOR="https://blog.minethatdata.com/2008/03/minethatdata-e-mail-analytics-and-data.html"
ARMS=["Mens E-Mail","No E-Mail"]
FEATURES=["recency","history","mens","womens","zip_code","newbie","channel"]
def ingest():
    with source("hillstrom.csv.gz",URL) as (path,p):
        d=pd.read_csv(path)
    d.columns=d.columns.str.lower()
    if len(d)!=64000 or d[FEATURES+["visit","conversion","segment"]].isna().any().any():
        raise ValueError("unexpected Hillstrom schema or missing data")
    if set(d.segment)!={"Womens E-Mail",*ARMS} or set(d.visit)!={0,1} or set(d.conversion)!={0,1}:
        raise ValueError("invalid randomized arm or binary label")
    return d,p|{"publisher":AUTHOR,"source_records":len(d)}
