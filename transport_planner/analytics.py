"""Network analytics: degree, route length, coverage, capacity."""
from __future__ import annotations
from collections import Counter
from .geo import distance_between, haversine_km, bounding_box

def stop_degree(network):
    deg=Counter()
    for trip in network.trips.values():
        times=network.stop_times_for_trip(trip.id)
        for a,b in zip(times,times[1:]):
            deg[a.stop_id]+=1; deg[b.stop_id]+=1
    return dict(deg)
def busiest_stops(network, limit=5):
    counts=Counter(st.stop_id for st in network.stop_times)
    return counts.most_common(limit)
def route_length_km(network, route_id):
    best=0.0
    for trip in network.trips_for_route(route_id):
        times=network.stop_times_for_trip(trip.id); total=0.0
        for a,b in zip(times,times[1:]):
            total+=distance_between(network.stops[a.stop_id],network.stops[b.stop_id])
        best=max(best,total)
    return round(best,3)
def mode_share(network):
    c=Counter(r.mode for r in network.routes.values()); total=sum(c.values()) or 1
    return {k:round(100*v/total,1) for k,v in sorted(c.items())}
def zone_counts(network): return dict(sorted(Counter(s.zone for s in network.stops.values()).items()))
def coverage_points(network, points, radius_km=0.8):
    """points: iterable of (lat,lon). Fraction within radius of any stop."""
    pts=list(points)
    if not pts: return {"points":0,"covered":0,"percent":0.0}
    covered=sum(1 for lat,lon in pts
                if any(haversine_km(lat,lon,s.lat,s.lon)<=radius_km for s in network.stops.values()))
    return {"points":len(pts),"covered":covered,"percent":round(100*covered/len(pts),1)}
def capacity_per_hour(network, route_id, weekday=0, hour=8):
    total=0
    for trip in network.trips_for_route(route_id):
        if not trip.runs_on(weekday): continue
        times=network.stop_times_for_trip(trip.id)
        if times and times[0].departure//60==hour:
            veh=network.vehicles.get(trip.vehicle_id) if trip.vehicle_id else None
            total+= veh.capacity if veh else 60
    return total
def overview(network):
    return {"name":network.name,"counts":network.counts(),"mode_share":mode_share(network),
            "zones":zone_counts(network),"busiest_stops":busiest_stops(network),
            "bounding_box":bounding_box(list(network.stops.values())),
            "route_lengths_km":{r:route_length_km(network,r) for r in network.routes}}
