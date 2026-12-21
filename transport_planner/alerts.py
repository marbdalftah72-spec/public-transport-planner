"""Service alerts and delay propagation."""
from __future__ import annotations
from dataclasses import dataclass, asdict
from .errors import ValidationError
from .models import SEVERITIES

@dataclass
class Alert:
    id:str; title:str; message:str=""; severity:str="info"
    route_id:str|None=None; stop_id:str|None=None
    start:int=0; end:int=24*60; delay_minutes:int=0
    def __post_init__(self):
        if self.severity not in SEVERITIES: raise ValidationError("bad severity")
        if self.end<self.start: raise ValidationError("alert end before start")
        if self.delay_minutes<0: raise ValidationError("delay negative")
    def active_at(self, minute): return self.start<=minute<=self.end
    def affects(self, route_id=None, stop_id=None):
        return (self.route_id in (None,route_id)) and (self.stop_id in (None,stop_id))
    def to_dict(self): return asdict(self)

class AlertBoard:
    def __init__(self): self.alerts={}
    def publish(self, alert):
        if alert.id in self.alerts: raise ValidationError("duplicate alert")
        self.alerts[alert.id]=alert; return alert
    def withdraw(self, alert_id): return self.alerts.pop(alert_id,None)
    def active(self, minute, route_id=None, stop_id=None):
        return [a for a in self.alerts.values() if a.active_at(minute) and a.affects(route_id,stop_id)]
    def delay_for(self, minute, route_id=None, stop_id=None):
        return max([a.delay_minutes for a in self.active(minute,route_id,stop_id)] or [0])
    def by_severity(self, severity): return [a for a in self.alerts.values() if a.severity==severity]
    def summary(self, minute=0):
        act=self.active(minute)
        return {"total":len(self.alerts),"active":len(act),
                "max_delay":max([a.delay_minutes for a in act] or [0])}

def apply_delay(itinerary, delay_minutes):
    """Return shifted arrival estimate without mutating the itinerary."""
    return {"original_arrive":itinerary.arrive,"delay":delay_minutes,
            "estimated_arrive":itinerary.arrive+delay_minutes}
