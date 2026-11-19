"""Backtest: simulated storage-hydro dispatch vs observed generation of reservoir + pumped-storage plants, 2025."""
import sys; sys.path.insert(0,'src')
import numpy as np, pandas as pd
from atadeq import run, hydro, data
wx,obs,cap,gen,rivers=run.load_inputs()
chk,cf,load,t2m=run.fit_models(wx,obs,cap)
m_ror,norm_ror,_,bal,m_in,norm_in,_=run.hydro_models(gen,rivers,cap)
base,inflow,sl,sn=run.build_base(cf,load,t2m,rivers,m_ror,norm_ror,m_in,norm_in,bal)
y=base.index.year==2025
d=base["load"]-base["cf_onshore"]*4035-base["cf_solar"]*8254-base["cf_ror"]*5895
sim=hydro.simulate(inflow,sl,sn,6570.,float(sl[0]))
d2=pd.Series(hydro.shave_blocks(d.to_numpy(),6570.,sim["release"].to_numpy()),index=base.index)
shave=(d-d2)[y]
o=(gen["hydro_res"].fillna(0)+gen["hydro_pumped"].fillna(0)).reindex(base.index)[y]
print("hourly corr",round(np.corrcoef(shave,o)[0,1],3),"mean sim MW",round(shave.mean()),"mean obs MW (gross)",round(o.mean()))
wk=lambda s:s.resample("W").mean()
print("weekly corr",round(np.corrcoef(wk(shave),wk(o))[0,1],3))
hr=base.index[y].tz_convert("Europe/Vienna").hour
print("winter evening (16-20h) mean MW sim/obs",round(shave[(hr>=16)&(hr<=20)&(base.index[y].month.isin([12,1,2]))].mean()),round(o[(hr>=16)&(hr<=20)&(base.index[y].month.isin([12,1,2]))].mean()))
