"""India airports from OpenFlights -> no-fly buffer zones (assumption: 5 km radius)."""
import pandas as pd, json
cols=['id','name','city','country','iata','icao','lat','lon','alt_ft','tz_off','dst','tz','type','source']
a=pd.read_csv('data/raw/airports.dat',header=None,names=cols,na_values=['\\N'])
n0=len(a); a=a[(a.country=='India')&(a.type=='airport')].dropna(subset=['lat','lon'])
a=a[a.iata.notna()]
a['no_fly_radius_km']=5.0
a[['name','city','iata','icao','lat','lon','alt_ft','no_fly_radius_km']].to_csv('data/clean/india_airports_nofly_zones.csv',index=False)
print(n0,len(a))
json.dump({'rows_raw':n0,'india_airports_with_iata':len(a),'buffer_km_assumption':5.0},open('data/clean/airports_cleaning_log.json','w'))
