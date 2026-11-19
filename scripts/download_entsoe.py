"""Download Austrian ENTSO-E data (generation by type, load, installed capacity, reservoir filling, cross-border flows)."""
import sys
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from atadeq import entsoe as e

RAW = Path(__file__).resolve().parents[1] / "data" / "raw" / "entsoe"
AT = "10YAT-APG------L"
NEIGH = {"DE": "10Y1001A1001A83F", "CZ": "10YCZ-CEPS-----N", "HU": "10YHU-MAVIR----U", "SI": "10YSI-ELES-----O",
         "IT": "10Y1001A1001A73I", "CH": "10YCH-SWISSGRIDZ"}
START, END = "2019-01-01", "2026-10-01"

e.fetch("gen", {"documentType": "A75", "processType": "A16", "in_Domain": AT}, START, END, RAW, "quantity"); print("gen", flush=True)
e.fetch("load", {"documentType": "A65", "processType": "A16", "outBiddingZone_Domain": AT}, START, END, RAW, "quantity"); print("load", flush=True)
# installed capacity per year (one document per year)
frames = []
for y in range(2019, 2027):
    x = e._get({"documentType": "A68", "processType": "A33", "in_Domain": AT, "periodStart": f"{y}01010000", "periodEnd": f"{y+1}01010000"})
    if x is not None:
        d = e.parse(x, "quantity"); d["year"] = y; frames.append(d)
pd.concat(frames).to_parquet(RAW / "installed.parquet"); print("installed", flush=True)
# reservoir filling, weekly
frames = []
for y in range(2019, 2027):
    x = e._get({"documentType": "A72", "processType": "A16", "in_Domain": AT, "periodStart": f"{y}01010000", "periodEnd": f"{y+1}01010000"})
    if x is not None:
        frames.append(e.parse(x, "quantity"))
pd.concat(frames).to_parquet(RAW / "reservoir.parquet"); print("reservoir", flush=True)
for n, z in NEIGH.items():
    e.fetch(f"flow_{n}_to_AT", {"documentType": "A11", "in_Domain": AT, "out_Domain": z}, START, END, RAW, "quantity")
    e.fetch(f"flow_AT_to_{n}", {"documentType": "A11", "in_Domain": z, "out_Domain": AT}, START, END, RAW, "quantity")
    print("flow", n, flush=True)
print("DONE")
