"""In-memory transit network: stops, routes, trips, stop times, vehicles."""
from __future__ import annotations
from collections import defaultdict
from .errors import NotFoundError, ValidationError
from .models import Stop, Route, Trip, StopTime, Vehicle, FareProduct

class Network:
    def __init__(self, name="City Network"):
        self.name=name
        self.stops={}; self.routes={}; self.trips={}; self.vehicles={}
        self.fare_products={}; self.stop_times=[]
        self._by_trip=defaultdict(list); self._by_stop=defaultdict(list)

    # --- mutation -----------------------------------------------------
    def add_stop(self, stop):
        if stop.id in self.stops: raise ValidationError(f"duplicate stop {stop.id}")
        self.stops[stop.id]=stop; return stop
    def add_route(self, route):
        if route.id in self.routes: raise ValidationError(f"duplicate route {route.id}")
        self.routes[route.id]=route; return route
    def add_vehicle(self, vehicle):
        if vehicle.id in self.vehicles: raise ValidationError(f"duplicate vehicle {vehicle.id}")
        self.vehicles[vehicle.id]=vehicle; return vehicle
    def add_fare_product(self, product):
        if product.id in self.fare_products: raise ValidationError("duplicate fare product")
        self.fare_products[product.id]=product; return product
    def add_trip(self, trip):
        if trip.id in self.trips: raise ValidationError(f"duplicate trip {trip.id}")
        if trip.route_id not in self.routes: raise NotFoundError(f"route {trip.route_id}")
        if trip.vehicle_id and trip.vehicle_id not in self.vehicles:
            raise NotFoundError(f"vehicle {trip.vehicle_id}")
        self.trips[trip.id]=trip; return trip
    def add_stop_time(self, st):
        if st.trip_id not in self.trips: raise NotFoundError(f"trip {st.trip_id}")
        if st.stop_id not in self.stops: raise NotFoundError(f"stop {st.stop_id}")
        self.stop_times.append(st)
        self._by_trip[st.trip_id].append(st); self._by_stop[st.stop_id].append(st)
        self._by_trip[st.trip_id].sort(key=lambda x:x.sequence)
        return st
    def add_trip_with_times(self, trip, times):
        """times: iterable of (stop_id, arrival, departure)."""
        self.add_trip(trip)
        for i,(sid,arr,dep) in enumerate(times,1):
            self.add_stop_time(StopTime(trip.id,sid,arr,dep,i))
        return trip

    # --- lookup -------------------------------------------------------
    def stop(self,sid):
        try: return self.stops[sid]
        except KeyError: raise NotFoundError(f"stop {sid}") from None
    def route(self,rid):
        try: return self.routes[rid]
        except KeyError: raise NotFoundError(f"route {rid}") from None
    def trip(self,tid):
        try: return self.trips[tid]
        except KeyError: raise NotFoundError(f"trip {tid}") from None
    def find_stops(self, query):
        q=query.lower(); return [s for s in self.stops.values() if q in s.name.lower() or q==s.id.lower()]
    def stop_times_for_trip(self,tid): return list(self._by_trip.get(tid,[]))
    def stop_times_for_stop(self,sid): return list(self._by_stop.get(sid,[]))
    def trips_for_route(self,rid): return [t for t in self.trips.values() if t.route_id==rid]
    def routes_serving(self,sid):
        out={}
        for st in self._by_stop.get(sid,[]):
            t=self.trips.get(st.trip_id)
            if t: out[t.route_id]=self.routes[t.route_id]
        return list(out.values())
    def stops_on_route(self,rid):
        seen=[]
        for t in self.trips_for_route(rid):
            for st in self.stop_times_for_trip(t.id):
                if st.stop_id not in seen: seen.append(st.stop_id)
        return [self.stops[s] for s in seen]
    def neighbours(self,sid):
        out=set()
        for st in self._by_stop.get(sid,[]):
            times=self._by_trip[st.trip_id]
            idx=times.index(st)
            if idx+1<len(times): out.add(times[idx+1].stop_id)
        return sorted(out)
    def counts(self):
        return {"stops":len(self.stops),"routes":len(self.routes),"trips":len(self.trips),
                "stop_times":len(self.stop_times),"vehicles":len(self.vehicles),
                "fare_products":len(self.fare_products)}
    def to_dict(self):
        return {"name":self.name,
                "stops":[s.to_dict() for s in self.stops.values()],
                "routes":[r.to_dict() for r in self.routes.values()],
                "vehicles":[v.to_dict() for v in self.vehicles.values()],
                "trips":[t.to_dict() for t in self.trips.values()],
                "stop_times":[s.to_dict() for s in self.stop_times],
                "fare_products":[f.to_dict() for f in self.fare_products.values()]}
    @classmethod
    def from_dict(cls,d):
        net=cls(d.get("name","City Network"))
        for s in d.get("stops",[]): net.add_stop(Stop.from_dict(s))
        for r in d.get("routes",[]): net.add_route(Route.from_dict(r))
        for v in d.get("vehicles",[]): net.add_vehicle(Vehicle.from_dict(v))
        for t in d.get("trips",[]): net.add_trip(Trip.from_dict(t))
        for st in d.get("stop_times",[]): net.add_stop_time(StopTime.from_dict(st))
        for f in d.get("fare_products",[]): net.add_fare_product(FareProduct.from_dict(f))
        return net
