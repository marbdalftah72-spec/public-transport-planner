"""Geographic helpers (haversine, bearing, nearest)."""
from __future__ import annotations
import math
EARTH_R_KM = 6371.0088

def haversine_km(lat1, lon1, lat2, lon2):
    p1,p2=math.radians(lat1),math.radians(lat2)
    dp=math.radians(lat2-lat1); dl=math.radians(lon2-lon1)
    a=math.sin(dp/2)**2+math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    return 2*EARTH_R_KM*math.asin(min(1,math.sqrt(a)))

def distance_between(a,b): return haversine_km(a.lat,a.lon,b.lat,b.lon)

def bearing_deg(lat1,lon1,lat2,lon2):
    p1,p2=math.radians(lat1),math.radians(lat2); dl=math.radians(lon2-lon1)
    x=math.sin(dl)*math.cos(p2)
    y=math.cos(p1)*math.sin(p2)-math.sin(p1)*math.cos(p2)*math.cos(dl)
    return (math.degrees(math.atan2(x,y))+360)%360

def compass(deg):
    dirs=["N","NE","E","SE","S","SW","W","NW"]
    return dirs[int(((deg%360)+22.5)//45)%8]

def nearest_stops(stops, lat, lon, limit=5, max_km=None):
    ranked=sorted(((haversine_km(lat,lon,s.lat,s.lon),s) for s in stops), key=lambda x:x[0])
    if max_km is not None: ranked=[r for r in ranked if r[0]<=max_km]
    return ranked[:limit]

def bounding_box(stops):
    if not stops: return None
    return {"min_lat":min(s.lat for s in stops),"max_lat":max(s.lat for s in stops),
            "min_lon":min(s.lon for s in stops),"max_lon":max(s.lon for s in stops)}

def walk_minutes(km, speed_kmh=5.0):
    if km<0 or speed_kmh<=0: raise ValueError("invalid walk inputs")
    return km/speed_kmh*60
