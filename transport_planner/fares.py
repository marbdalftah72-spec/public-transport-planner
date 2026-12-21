"""Fare engine: zone + distance pricing, categories, caps, passes."""
from __future__ import annotations
from dataclasses import dataclass
from .geo import distance_between
from .errors import ValidationError

CATEGORY_MULTIPLIER={"adult":1.0,"child":0.5,"senior":0.7,"concession":0.6,"infant":0.0}

@dataclass(frozen=True)
class FarePolicy:
    base_cents:int=200
    per_zone_cents:int=80
    per_km_cents:int=12
    transfer_cents:int=0
    daily_cap_cents:int=900
    peak_multiplier:float=1.0
    def __post_init__(self):
        if min(self.base_cents,self.per_zone_cents,self.per_km_cents)<0:
            raise ValidationError("fare components must be >= 0")

def itinerary_distance_km(network, itinerary):
    total=0.0
    for leg in itinerary.legs:
        total+=distance_between(network.stops[leg.board_stop],network.stops[leg.alight_stop])
    return round(total,3)

def zones_crossed(network, itinerary):
    zones=set()
    for leg in itinerary.legs:
        zones.add(network.stops[leg.board_stop].zone)
        zones.add(network.stops[leg.alight_stop].zone)
    return sorted(zones)

def quote(network, itinerary, policy=None, category="adult", peak=False):
    policy=policy or FarePolicy()
    if category not in CATEGORY_MULTIPLIER: raise ValidationError(f"unknown category {category}")
    if not itinerary.legs:
        return {"total_cents":0,"total":0.0,"category":category,"distance_km":0.0,"zones":[],"breakdown":{}}
    dist=itinerary_distance_km(network,itinerary); zones=zones_crossed(network,itinerary)
    zone_span=(max(zones)-min(zones)) if zones else 0
    base=policy.base_cents; zone_part=zone_span*policy.per_zone_cents
    dist_part=round(dist*policy.per_km_cents)
    transfer_part=itinerary.transfers*policy.transfer_cents
    subtotal=base+zone_part+dist_part+transfer_part
    if peak: subtotal=round(subtotal*policy.peak_multiplier)
    total=round(subtotal*CATEGORY_MULTIPLIER[category])
    return {"total_cents":total,"total":total/100,"category":category,
            "distance_km":dist,"zones":zones,
            "breakdown":{"base":base,"zones":zone_part,"distance":dist_part,"transfers":transfer_part}}

def apply_daily_cap(quotes_cents, policy=None):
    policy=policy or FarePolicy(); running=0; out=[]
    for q in quotes_cents:
        charge=min(q, max(0,policy.daily_cap_cents-running)); out.append(charge); running+=charge
    return out

def cheapest_product(products, days, single_cents, trips_per_day=2):
    """Compare pay-as-you-go with passes covering the period."""
    options=[("pay-as-you-go", single_cents*trips_per_day*days)]
    for p in products:
        needed=-(-days//p.valid_days)
        options.append((p.id, needed*p.price_cents))
    return min(options,key=lambda x:x[1])
