"""High-level API-like facade: one object for every subsystem."""
from __future__ import annotations
from . import routing, schedule, fares, validation, analytics, accessibility, reporting, persistence
from .alerts import AlertBoard, Alert, apply_delay
from .geo import nearest_stops, walk_minutes
from .timeutil import parse_time, parse_weekday, is_peak
from .sample_data import build_sample_network

class Planner:
    """API surface mirroring a REST service, usable in-process.

    Example:
        p = Planner.demo()
        trip = p.plan("CEN", "AIR", "08:00")
        print(trip["text"], trip["fare"]["total"])
    """
    def __init__(self, network, fare_policy=None):
        self.network=network; self.fare_policy=fare_policy or fares.FarePolicy()
        self.alerts=AlertBoard()
    @classmethod
    def demo(cls): return cls(build_sample_network())
    @classmethod
    def from_json(cls,path): return cls(persistence.load_json(path))
    def save_json(self,path): return persistence.save_json(self.network,path)

    def stops(self, query=None):
        items=self.network.find_stops(query) if query else list(self.network.stops.values())
        return [s.to_dict() for s in items]
    def routes(self): return [r.to_dict() for r in self.network.routes.values()]
    def nearest(self, lat, lon, limit=5):
        return [{"stop":s.to_dict(),"distance_km":round(d,3),
                 "walk_minutes":round(walk_minutes(d),1)}
                for d,s in nearest_stops(self.network.stops.values(),lat,lon,limit)]
    def departures(self, stop_id, after="08:00", weekday=0, limit=10, route_id=None):
        return schedule.departures(self.network,stop_id,parse_time(after),
                                   parse_weekday(weekday),limit,route_id)
    def plan(self, origin, destination, depart_after="08:00", weekday=0, category="adult", **kw):
        after=parse_time(depart_after); day=parse_weekday(weekday)
        itin=routing.plan(self.network,origin,destination,after,day,**kw)
        fare=fares.quote(self.network,itin,self.fare_policy,category,peak=is_peak(itin.depart))
        delay=max([self.alerts.delay_for(itin.depart,leg.route_id,leg.board_stop)
                   for leg in itin.legs] or [0])
        return {"itinerary":itin.to_dict(),"text":reporting.itinerary_text(self.network,itin),
                "fare":fare,"delay":apply_delay(itin,delay)}
    def alternatives(self, origin, destination, depart_after="08:00", weekday=0, count=3, **kw):
        after=parse_time(depart_after); day=parse_weekday(weekday)
        return [{"itinerary":i.to_dict(),"text":reporting.itinerary_text(self.network,i),
                 "fare":fares.quote(self.network,i,self.fare_policy)}
                for i in routing.plan_alternatives(self.network,origin,destination,after,day,count,**kw)]
    def reachable(self, origin, depart_after="08:00", weekday=0, within_minutes=60):
        return routing.reachable(self.network,origin,parse_time(depart_after),
                                 parse_weekday(weekday),within_minutes)
    def validate(self): return validation.summary(self.network)
    def overview(self): return analytics.overview(self.network)
    def accessibility(self): return accessibility.audit(self.network)
    def headways(self, route_id, weekday=0):
        return schedule.headways(self.network,route_id,parse_weekday(weekday))
    def service_span(self, route_id, weekday=0):
        return schedule.service_span(self.network,route_id,parse_weekday(weekday))
    def report_markdown(self): return reporting.network_markdown(self.network)
    def report_html(self): return reporting.network_html(self.network)
    def publish_alert(self, **kw): return self.alerts.publish(Alert(**kw)).to_dict()
    def active_alerts(self, at="08:00", route_id=None, stop_id=None):
        return [a.to_dict() for a in self.alerts.active(parse_time(at),route_id,stop_id)]
    def cheapest_pass(self, days, single_cents=280, trips_per_day=2):
        name,cents=fares.cheapest_product(list(self.network.fare_products.values()),
                                          days,single_cents,trips_per_day)
        return {"product":name,"total_cents":cents,"total":cents/100,"days":days}
