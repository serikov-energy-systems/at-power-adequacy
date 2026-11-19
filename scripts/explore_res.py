import sys; sys.path.insert(0,'src')
import pandas as pd, numpy as np
from atadeq import data, weather, hydro
g=data.generation(); fill=data.reservoir()
R=pd.concat([weather.load_river(n,*xy,data.RAW.parent/"rivers") for n,xy in weather.RIVERS.items()],axis=1)
bal=hydro.weekly_balance(g,fill)
print(bal.describe().round(0).to_string())
m,norm,pred=hydro.inflow_model(bal,R,"2024-12-31")
print("coef",dict(zip(R.columns,m.coef_.round(0))),round(m.intercept_))
print("hold corr",np.corrcoef(pred.obs,pred.model)[0,1].round(3),"mean obs/mod GWh",(pred.obs.mean()/1e3).round(1),(pred.model.mean()/1e3).round(1))
wkq=R.resample("W-MON",label="left",closed="left").mean()/norm
inflow=pd.Series(m.predict(wkq["2019":"2026-09"].dropna()),index=wkq["2019":"2026-09"].dropna().index).clip(lower=0)
seas=bal.groupby(hydro.woy(bal.index))
sl=seas["level"].mean().reindex(range(52)).interpolate().to_numpy(); sn=seas["net"].mean().reindex(range(52)).interpolate().clip(lower=0).to_numpy()
sim=hydro.simulate(inflow["2019-01-07":"2025-12-31"],sl,sn,6500.,bal["level"].iloc[0])
j=sim.join(bal["level"].rename("obs_level"),how="inner")
print("level corr",np.corrcoef(j.level,j.obs_level)[0,1].round(3),"MAE GWh",((j.level-j.obs_level).abs().mean()/1e3).round(0))
print("obs min by yr",bal["level"].groupby(bal.index.year).min().div(1e3).round(0).to_dict())
print("sim min by yr",sim["level"].groupby(sim.index.year).min().div(1e3).round(0).to_dict())
