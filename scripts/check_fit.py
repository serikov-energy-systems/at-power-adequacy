import sys; sys.path.insert(0,'src')
import pandas as pd, numpy as np
from atadeq import run
wx,obs,cap,gen,rivers=run.load_inputs()
chk,cf,load,t2m=run.fit_models(wx,obs,cap)
print(chk.round(3).to_string())
m_ror,norm_ror,ror_val,bal,m_in,norm_in,in_val=run.hydro_models(gen,rivers,cap)
print("ror hold corr",np.corrcoef(ror_val.obs,ror_val.model)[0,1].round(3),ror_val.mean().round(3).to_dict())
print("inflow hold corr",np.corrcoef(in_val.obs,in_val.model)[0,1].round(3))
base,inflow,sl,sn=run.build_base(cf,load,t2m,rivers,m_ror,norm_ror,m_in,norm_in,bal)
print(base.describe().round(2).T.to_string()); print(len(base), len(inflow))
print("annual CF onshore",base.groupby("year").cf_onshore.mean().round(3).iloc[[0,10,20,-1]].to_dict(),"solar",base.groupby("year").cf_solar.mean().round(3).iloc[[0,-1]].to_dict(),"ror",base.groupby("year").cf_ror.mean().round(3).iloc[[0,10,20,-1]].to_dict())
