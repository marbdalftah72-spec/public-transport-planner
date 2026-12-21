"""Step-free and facility analysis."""
from __future__ import annotations

def accessible_stops(network): return [s for s in network.stops.values() if s.accessible]
def inaccessible_stops(network): return [s for s in network.stops.values() if not s.accessible]
def coverage(network):
    total=len(network.stops); acc=len(accessible_stops(network))
    return {"total":total,"accessible":acc,"percent":round(100*acc/total,1) if total else 0.0}
def stops_with_facility(network, facility):
    f=facility.lower()
    return [s for s in network.stops.values() if f in [x.lower() for x in s.facilities]]
def facility_index(network):
    out={}
    for s in network.stops.values():
        for f in s.facilities: out.setdefault(f,[]).append(s.id)
    return {k:sorted(v) for k,v in sorted(out.items())}
def route_accessible(network, route_id):
    stops=network.stops_on_route(route_id)
    return bool(stops) and all(s.accessible for s in stops)
def audit(network):
    return {"coverage":coverage(network),"facilities":facility_index(network),
            "inaccessible":[s.id for s in inaccessible_stops(network)],
            "fully_accessible_routes":[r for r in network.routes if route_accessible(network,r)]}
