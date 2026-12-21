"""Departure boards, headways and frequency analysis."""
from __future__ import annotations
from collections import defaultdict
from .timeutil import format_time

def departures(network, stop_id, after=0, weekday=0, limit=10, route_id=None):
    network.stop(stop_id); rows=[]
    for st in network.stop_times_for_stop(stop_id):
        trip=network.trips[st.trip_id]
        if not trip.runs_on(weekday) or st.departure<after: continue
        if route_id and trip.route_id!=route_id: continue
        times=network.stop_times_for_trip(trip.id)
        if times and times[-1].stop_id==stop_id: continue  # terminus arrival
        rows.append({"stop_id":stop_id,"route_id":trip.route_id,"trip_id":trip.id,
                     "departure":st.departure,"time":format_time(st.departure),
                     "headsign":trip.headsign or network.stops[times[-1].stop_id].name,
                     "mode":network.routes[trip.route_id].mode,
                     "minutes_away":st.departure-after})
    rows.sort(key=lambda r:r["departure"]); return rows[:limit]

def headways(network, route_id, weekday=0):
    starts=sorted(min(st.departure for st in network.stop_times_for_trip(t.id))
                  for t in network.trips_for_route(route_id)
                  if t.runs_on(weekday) and network.stop_times_for_trip(t.id))
    gaps=[b-a for a,b in zip(starts,starts[1:])]
    if not gaps: return {"trips":len(starts),"average":None,"min":None,"max":None,"gaps":[]}
    return {"trips":len(starts),"average":round(sum(gaps)/len(gaps),2),
            "min":min(gaps),"max":max(gaps),"gaps":gaps}

def service_span(network, route_id, weekday=0):
    times=[st for t in network.trips_for_route(route_id) if t.runs_on(weekday)
           for st in network.stop_times_for_trip(t.id)]
    if not times: return None
    first=min(st.departure for st in times); last=max(st.arrival for st in times)
    return {"first":first,"last":last,"first_time":format_time(first),
            "last_time":format_time(last),"span_minutes":last-first}

def departures_per_hour(network, stop_id, weekday=0):
    buckets=defaultdict(int)
    for st in network.stop_times_for_stop(stop_id):
        if network.trips[st.trip_id].runs_on(weekday): buckets[st.departure//60]+=1
    return dict(sorted(buckets.items()))

def next_departure(network, stop_id, after, weekday=0, route_id=None):
    rows=departures(network,stop_id,after,weekday,1,route_id)
    return rows[0] if rows else None
