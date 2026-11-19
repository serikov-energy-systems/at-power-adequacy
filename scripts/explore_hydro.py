import sys; sys.path.insert(0,'src')
import pandas as pd, numpy as np
from sklearn.linear_model import LinearRegression
from atadeq import data, weather
g=data.generation(); cap=data.hourly_capacity(g.index)
R=pd.concat([weather.load_river(n,*xy,data.RAW.parent/"rivers") for n,xy in weather.RIVERS.items() if (data.RAW.parent/"rivers"/f"{n}.csv").exists()],axis=1)
print(R.columns.tolist())
ror=(g["hydro_ror"]/cap["hydro_ror"]).resample("D").mean()
ror.index=ror.index.tz_localize(None).normalize()
X=(R/R["2019":"2025"].mean())
d=pd.concat([ror.rename("y"),X],axis=1).dropna()
fit=d["2019":"2024"]; hold=d["2025":"2026-09"]
m=LinearRegression(positive=True).fit(fit.drop(columns="y"),fit.y)
p=pd.Series(m.predict(hold.drop(columns="y")),index=hold.index)
print("coef",dict(zip(X.columns,m.coef_.round(3))),"icpt",round(m.intercept_,3))
print("hold corr",np.corrcoef(p,hold.y)[0,1].round(3),"MAE",(p-hold.y).abs().mean().round(3),"mean obs",hold.y.mean().round(3),"mean mod",p.mean().round(3))
print("fit corr",np.corrcoef(m.predict(fit.drop(columns="y")),fit.y)[0,1].round(3))
