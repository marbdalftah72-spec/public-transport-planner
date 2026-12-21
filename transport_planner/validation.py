"""Network integrity validation producing structured issues."""
from __future__ import annotations
from dataclasses import dataclass, asdict

@dataclass
class Issue:
    level:str; code:str; message:str; ref:str=""
    def to_dict(self): return asdict(self)

def validate(network):
    issues=[]
    served=set()
    for trip in network.trips.values():
        times=network.stop_times_for_trip(trip.id)
        if len(times)<2:
            issues.append(Issue("error","trip_too_short",f"trip {trip.id} has <2 stops",trip.id))
        seqs=[t.sequence for t in times]
        if seqs!=sorted(seqs) or len(set(seqs))!=len(seqs):
            issues.append(Issue("error","bad_sequence",f"trip {trip.id} sequences",trip.id))
        for a,b in zip(times,times[1:]):
            if b.arrival<a.departure:
                issues.append(Issue("error","time_travel",f"trip {trip.id} goes backwards",trip.id))
            if a.stop_id==b.stop_id:
                issues.append(Issue("warning","repeated_stop",f"trip {trip.id} repeats {a.stop_id}",trip.id))
        served.update(t.stop_id for t in times)
        if trip.vehicle_id:
            veh=network.vehicles.get(trip.vehicle_id); route=network.routes.get(trip.route_id)
            if veh and route and veh.mode!=route.mode:
                issues.append(Issue("warning","mode_mismatch",f"trip {trip.id} vehicle/route mode",trip.id))
    for stop in network.stops.values():
        if stop.id not in served:
            issues.append(Issue("warning","unserved_stop",f"stop {stop.id} has no service",stop.id))
    for route in network.routes.values():
        if not network.trips_for_route(route.id):
            issues.append(Issue("warning","route_no_trips",f"route {route.id} has no trips",route.id))
    names={}
    for s in network.stops.values():
        names.setdefault(s.name.lower(),[]).append(s.id)
    for name,ids in names.items():
        if len(ids)>1: issues.append(Issue("info","duplicate_name",f"name {name!r}: {ids}",",".join(ids)))
    return issues

def is_valid(network): return not any(i.level=="error" for i in validate(network))
def summary(network):
    issues=validate(network)
    return {"valid":is_valid(network),"errors":sum(i.level=="error" for i in issues),
            "warnings":sum(i.level=="warning" for i in issues),
            "info":sum(i.level=="info" for i in issues),
            "issues":[i.to_dict() for i in issues]}
