"""Time-dependent earliest-arrival routing with transfer penalties.

State is (stop, trip-or-None). Riding a trip can alight at any later stop;
boarding a different trip costs a transfer penalty in the search objective
(but not in the clock), which prefers simpler itineraries at equal times.

Pruning (keeps the search fast on dense timetables):
* at each stop only the earliest departure of each distinct remaining
  stopping pattern is boarded — a later identical-pattern trip is dominated;
* states are dropped before pushing when a cheaper state for the same
  (stop, trip) is already known;
* re-boarding the trip you just alighted from is never useful.
"""
from __future__ import annotations
import heapq, itertools
from .errors import NoRouteError
from .models import Leg, Itinerary

def _index(network):
    cache=getattr(network,"_routing_cache",None)
    key=len(network.stop_times)
    if cache and cache[0]==key: return cache[1],cache[2]
    trip_times={tid:network.stop_times_for_trip(tid) for tid in network.trips}
    by_stop={}
    for sid in network.stops:
        rows=[]
        for st in network.stop_times_for_stop(sid):
            times=trip_times[st.trip_id]
            idx=next(i for i,x in enumerate(times) if x.sequence==st.sequence)
            pattern=tuple((x.stop_id,x.arrival-st.departure) for x in times[idx:])
            rows.append((st.departure,st,trip_times[st.trip_id],idx,pattern))
        rows.sort(key=lambda r:r[0]); by_stop[sid]=rows
    network._routing_cache=(key,trip_times,by_stop)
    return trip_times,by_stop

def plan(network, origin, destination, depart_after, weekday=0,
         max_transfers=4, transfer_penalty=5, accessible_only=False,
         allowed_modes=None, banned_routes=(), banned_stops=()):
    network.stop(origin); network.stop(destination)
    if origin==destination:
        return Itinerary([],origin,destination,depart_after)
    banned_routes=set(banned_routes); banned_stops=set(banned_stops)
    if destination in banned_stops: raise NoRouteError("destination is closed")
    _,by_stop=_index(network)
    counter=itertools.count()
    heap=[(depart_after,depart_after,next(counter),origin,None,(),0)]
    best={(origin,None):depart_after}
    while heap:
        cost,clock,_,stop,cur_trip,legs,transfers=heapq.heappop(heap)
        if best.get((stop,cur_trip),10**9)<cost: continue
        if stop==destination and legs:
            return Itinerary(list(legs),origin,destination,depart_after)
        seen_patterns=set()
        for dep,st,times,idx,pattern in by_stop.get(stop,[]):
            if dep<clock: continue
            if st.trip_id==cur_trip: continue
            trip=network.trips[st.trip_id]
            if not trip.runs_on(weekday): continue
            route=network.routes[trip.route_id]
            if route.id in banned_routes: continue
            if allowed_modes and route.mode not in allowed_modes: continue
            is_transfer=cur_trip is not None
            if is_transfer and transfers+1>max_transfers: continue
            if accessible_only:
                if not network.stops[stop].accessible: break
                veh=network.vehicles.get(trip.vehicle_id) if trip.vehicle_id else None
                if veh is not None and not veh.accessible: continue
            pkey=(route.id,pattern)
            if pkey in seen_patterns: continue
            seen_patterns.add(pkey)
            new_transfers=transfers+(1 if is_transfer else 0)
            for j in range(idx+1,len(times)):
                dest_st=times[j]
                if dest_st.stop_id in banned_stops: continue
                if accessible_only and not network.stops[dest_st.stop_id].accessible: continue
                new_cost=dest_st.arrival+transfer_penalty*new_transfers
                state=(dest_st.stop_id,trip.id)
                if best.get(state,10**9)<=new_cost: continue
                best[state]=new_cost
                leg=Leg(trip.id,route.id,stop,dest_st.stop_id,st.departure,
                        dest_st.arrival,j-idx,route.mode)
                heapq.heappush(heap,(new_cost,dest_st.arrival,next(counter),
                                     dest_st.stop_id,trip.id,legs+(leg,),new_transfers))
    raise NoRouteError(f"no route {origin} -> {destination} after {depart_after}")

def plan_alternatives(network, origin, destination, depart_after, weekday=0, count=3, **kw):
    """Successively later departures: re-plan after each found departure."""
    results=[]; cursor=depart_after
    for _ in range(count):
        try: itin=plan(network,origin,destination,cursor,weekday,**kw)
        except NoRouteError: break
        results.append(itin); cursor=itin.depart+1
    return results

def reachable(network, origin, depart_after, weekday=0, within_minutes=60):
    out={}
    for sid in network.stops:
        if sid==origin: continue
        try:
            it=plan(network,origin,sid,depart_after,weekday)
            if it.arrive-depart_after<=within_minutes: out[sid]=it.arrive
        except NoRouteError: pass
    return out
