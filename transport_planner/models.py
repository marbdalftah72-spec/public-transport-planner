"""Core domain models with validation."""
from __future__ import annotations
from dataclasses import dataclass, field, asdict
from .errors import ValidationError

MODES = {"bus", "tram", "metro", "rail", "ferry", "cablecar"}
SEVERITIES = {"info", "warning", "major", "critical"}

def _require(value, label):
    if value is None or (isinstance(value, str) and not value.strip()):
        raise ValidationError(f"{label} must not be empty")
    return value

def _check_minutes(v, label="time"):
    if not isinstance(v, int) or not 0 <= v < 48 * 60:
        raise ValidationError(f"{label} must be int minutes in [0,2880)")
    return v

@dataclass(frozen=True)
class Stop:
    id: str
    name: str
    lat: float
    lon: float
    zone: int = 1
    accessible: bool = True
    facilities: tuple = ()
    def __post_init__(self):
        _require(self.id, "stop id"); _require(self.name, "stop name")
        if not -90 <= self.lat <= 90: raise ValidationError("lat out of range")
        if not -180 <= self.lon <= 180: raise ValidationError("lon out of range")
        if not isinstance(self.zone, int) or self.zone < 1: raise ValidationError("zone must be >=1")
        object.__setattr__(self, "facilities", tuple(self.facilities))
    def to_dict(self): d=asdict(self); d["facilities"]=list(self.facilities); return d
    @classmethod
    def from_dict(cls, d): return cls(**{**d, "facilities": tuple(d.get("facilities", ()))}) 

@dataclass(frozen=True)
class Route:
    id: str
    name: str
    mode: str = "bus"
    color: str = "#3366cc"
    operator: str = "City Transit"
    def __post_init__(self):
        _require(self.id,"route id"); _require(self.name,"route name")
        if self.mode not in MODES: raise ValidationError(f"unknown mode {self.mode}")
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls,d): return cls(**d)

@dataclass(frozen=True)
class Vehicle:
    id: str
    mode: str = "bus"
    capacity: int = 60
    accessible: bool = True
    electric: bool = False
    def __post_init__(self):
        _require(self.id,"vehicle id")
        if self.mode not in MODES: raise ValidationError("unknown vehicle mode")
        if self.capacity <= 0: raise ValidationError("capacity must be positive")
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls,d): return cls(**d)

@dataclass(frozen=True)
class Trip:
    id: str
    route_id: str
    direction: str = "outbound"
    service_days: tuple = (0,1,2,3,4,5,6)
    vehicle_id: str | None = None
    headsign: str = ""
    def __post_init__(self):
        _require(self.id,"trip id"); _require(self.route_id,"route id")
        days=tuple(self.service_days)
        if not days or any(d<0 or d>6 for d in days): raise ValidationError("service_days must be 0..6")
        object.__setattr__(self,"service_days",days)
    def runs_on(self, weekday): return weekday in self.service_days
    def to_dict(self): d=asdict(self); d["service_days"]=list(self.service_days); return d
    @classmethod
    def from_dict(cls,d): return cls(**{**d,"service_days":tuple(d.get("service_days",(0,1,2,3,4,5,6)))})

@dataclass(frozen=True)
class StopTime:
    trip_id: str
    stop_id: str
    arrival: int
    departure: int
    sequence: int
    def __post_init__(self):
        _require(self.trip_id,"trip id"); _require(self.stop_id,"stop id")
        _check_minutes(self.arrival,"arrival"); _check_minutes(self.departure,"departure")
        if self.departure < self.arrival: raise ValidationError("departure before arrival")
        if self.sequence < 1: raise ValidationError("sequence must be >=1")
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls,d): return cls(**d)

@dataclass(frozen=True)
class FareProduct:
    id: str
    name: str
    price_cents: int
    valid_days: int = 1
    max_zone: int = 9
    def __post_init__(self):
        _require(self.id,"fare id"); _require(self.name,"fare name")
        if self.price_cents < 0: raise ValidationError("price negative")
        if self.valid_days < 1: raise ValidationError("valid_days >=1")
    @property
    def price(self): return self.price_cents/100
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls,d): return cls(**d)

@dataclass
class Leg:
    trip_id: str
    route_id: str
    board_stop: str
    alight_stop: str
    depart: int
    arrive: int
    stops_ridden: int = 1
    mode: str = "bus"
    @property
    def duration(self): return self.arrive-self.depart
    def to_dict(self): return asdict(self)

@dataclass
class Itinerary:
    legs: list = field(default_factory=list)
    origin: str = ""
    destination: str = ""
    depart_after: int = 0
    @property
    def depart(self): return self.legs[0].depart if self.legs else self.depart_after
    @property
    def arrive(self): return self.legs[-1].arrive if self.legs else self.depart_after
    @property
    def duration(self): return self.arrive-self.depart
    @property
    def transfers(self): return max(0,len(self.legs)-1)
    @property
    def wait_minutes(self): return max(0,self.depart-self.depart_after)
    def to_dict(self):
        return {"origin":self.origin,"destination":self.destination,"depart":self.depart,
                "arrive":self.arrive,"duration":self.duration,"transfers":self.transfers,
                "legs":[l.to_dict() for l in self.legs]}
