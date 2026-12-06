"""Clean Delhivery trip data -> trip-level table + drone-eligible demand profile."""
import pandas as pd, numpy as np, json, re
R='data/raw/'; C='data/clean/'; log={}
d=pd.read_csv(R+'delhivery.csv',low_memory=False)
log['raw_rows']=len(d); log['raw_trips']=int(d.trip_uuid.nunique())
d=d.drop_duplicates(); log['rows_after_dedupe']=len(d)
for c in ['trip_creation_time','od_start_time','od_end_time','cutoff_timestamp']:
    d[c]=pd.to_datetime(d[c],errors='coerce')
log['missing_source_name']=int(d.source_name.isna().sum()); log['missing_dest_name']=int(d.destination_name.isna().sum())
d['source_name']=d.source_name.fillna('Unknown'); d['destination_name']=d.destination_name.fillna('Unknown')
d=d.drop(columns=['is_cutoff','cutoff_factor','cutoff_timestamp'])
# drop non-positive or impossible values
bad=(d.actual_time<=0)|(d.osrm_distance<=0)|(d.actual_distance_to_destination<=0)|(d.od_end_time<d.od_start_time)
log['rows_dropped_invalid']=int(bad.sum()); d=d[~bad]
def state(x):
    m=re.search(r'\(([^)]+)\)\s*$',x); return m.group(1) if m else 'Unknown'
def city(x): return re.split(r'[_ ]',x)[0]
# segment level -> OD (leg) level: last cumulative row per trip+od pair
d=d.sort_values(['trip_uuid','od_start_time'])
leg=d.groupby(['trip_uuid','source_center','destination_center']).agg(
    trip_creation_time=('trip_creation_time','first'),route_type=('route_type','first'),
    source_name=('source_name','first'),destination_name=('destination_name','first'),
    od_start_time=('od_start_time','first'),od_end_time=('od_end_time','first'),
    actual_distance_km=('actual_distance_to_destination','last'),actual_time_min=('actual_time','last'),
    osrm_time_min=('osrm_time','last'),osrm_distance_km=('osrm_distance','last'),
    segments=('segment_actual_time','count')).reset_index()
leg['source_state']=leg.source_name.map(state); leg['dest_state']=leg.destination_name.map(state)
leg['source_city']=leg.source_name.map(city); leg['dest_city']=leg.destination_name.map(city)
leg['hour']=leg.od_start_time.dt.hour; leg['dow']=leg.od_start_time.dt.dayofweek
leg['delay_factor']=leg.actual_time_min/leg.osrm_time_min
leg['avg_road_speed_kmh']=leg.osrm_distance_km/(leg.actual_time_min/60)
log['legs']=len(leg)
# cap outliers at 1st/99th pct of delay factor
lo,hi=leg.delay_factor.quantile([.01,.99]); leg['delay_factor']=leg.delay_factor.clip(lo,hi)
leg['intra_state']=leg.source_state==leg.dest_state
leg.round(4).to_csv(C+'delhivery_legs_clean.csv',index=False)
# drone eligible: short legs
for km in (10,20,30): log[f'legs_le_{km}km']=int((leg.actual_distance_km<=km).sum())
el=leg[leg.actual_distance_km<=20].copy()
log['drone_eligible_legs_le20km']=len(el)
prof=el.groupby('hour').size().rename('legs').reset_index(); prof['share']=prof.legs/prof.legs.sum()
prof.round(5).to_csv(C+'demand_hourly_profile.csv',index=False)
dist=el.actual_distance_km.describe().round(3).to_dict(); log['eligible_distance_km']=dist
el[['actual_distance_km','osrm_time_min','actual_time_min','hour']].round(3).to_csv(C+'drone_eligible_trip_distances.csv',index=False)
log['road_median_speed_kmh_eligible']=float(el.avg_road_speed_kmh.median())
log['median_delay_factor_all']=float(leg.delay_factor.median())
json.dump(log,open(C+'delhivery_cleaning_log.json','w'),indent=2,default=float); print(json.dumps(log,indent=1,default=float)); print(prof.T)
