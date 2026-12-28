"""ERA5-Land daily export -> temperature, rain, degree days and FAO-56 ET0.
Assumptions: altitude 400 m; wind speed from daily mean u/v (tends to underestimate ET0)."""
import numpy as np
import pandas as pd
from common import RAW, PROC

m=pd.read_csv(RAW/'era5_land_daily_raw.csv.gz',parse_dates=['date'])
lat=pd.read_csv(PROC/'ndvi_series_clean.csv').groupby('pivot').lat.first()
for c in ['temperature_2m','temperature_2m_min','temperature_2m_max','dewpoint_temperature_2m']: m[c]-=273.15
m['pluie_mm']=m.total_precipitation_sum.clip(lower=0)*1000
# ET0 FAO-56 Penman-Monteith (altitude supposée 400 m)
z=400
T=(m.temperature_2m_max+m.temperature_2m_min)/2
es_=lambda t:0.6108*np.exp(17.27*t/(t+237.3))
es=(es_(m.temperature_2m_max)+es_(m.temperature_2m_min))/2; ea=es_(m.dewpoint_temperature_2m)
D=4098*es_(T)/(T+237.3)**2
g=0.000665*101.3*((293-0.0065*z)/293)**5.26
u2=np.hypot(m.u_component_of_wind_10m,m.v_component_of_wind_10m)*4.87/np.log(67.8*10-5.42)
Rs=m.surface_solar_radiation_downwards_sum/1e6
J=m.date.dt.dayofyear; phi=np.radians(m['pivot'].map(lat))
dr=1+0.033*np.cos(2*np.pi*J/365); dec=0.409*np.sin(2*np.pi*J/365-1.39); ws=np.arccos(-np.tan(phi)*np.tan(dec))
Ra=24*60/np.pi*0.082*dr*(ws*np.sin(phi)*np.sin(dec)+np.cos(phi)*np.cos(dec)*np.sin(ws))
Rso=(0.75+2e-5*z)*Ra
Rn=0.77*Rs-4.903e-9*((m.temperature_2m_max+273.16)**4+(m.temperature_2m_min+273.16)**4)/2*(0.34-0.14*np.sqrt(ea))*(1.35*(Rs/Rso).clip(0.3,1)-0.35)
m['et0_mm']=((0.408*D*Rn+g*900/(T+273)*u2*(es-ea))/(D+g*(1+0.34*u2))).clip(lower=0)
m['gdd0']=T.clip(lower=0)
out=m[['pivot','date','temperature_2m_min','temperature_2m_max','temperature_2m','pluie_mm','gdd0','et0_mm']].round({'temperature_2m_min':2,'temperature_2m_max':2,'temperature_2m':2,'pluie_mm':2,'gdd0':2,'et0_mm':2}).rename(columns={'temperature_2m_min':'tmin','temperature_2m_max':'tmax','temperature_2m':'tmoy'})
out.to_csv(PROC/'weather_daily_et0.csv',index=False,date_format='%Y-%m-%d')
print(len(out),'daily rows')
