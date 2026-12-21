"""Deterministic fictional demo network: Riverside City.

Grid of stops served by a metro line, two bus routes, a tram and a ferry,
with departures through the day so routing, fares and boards all work.
"""
from __future__ import annotations
from .network import Network
from .models import Stop, Route, Trip, Vehicle, FareProduct

STOPS=[
 ("CEN","Central Station",51.500,-0.120,1,True,("lift","ticket hall","toilets")),
 ("MKT","Market Square",51.505,-0.115,1,True,("shelter",)),
 ("LIB","Library",51.510,-0.110,1,True,("shelter","bench")),
 ("UNI","University Gate",51.518,-0.104,2,True,("shelter","cycle parking")),
 ("HIL","Hillcrest",51.526,-0.098,2,False,("bench",)),
 ("NOR","Northgate",51.534,-0.092,3,True,("lift","parking")),
 ("RIV","Riverside Pier",51.496,-0.128,1,True,("shelter",)),
 ("HAR","Harbour",51.488,-0.136,2,True,("ticket hall",)),
 ("EAS","Eastfield",51.502,-0.100,2,True,("shelter",)),
 ("WES","Westbrook",51.498,-0.140,2,False,("bench",)),
 ("AIR","Airport Link",51.542,-0.080,3,True,("lift","ticket hall","toilets")),
 ("GAR","Botanic Garden",51.514,-0.126,1,True,("bench",)),
]
# route -> ordered (stop, minutes from trip start)
PATTERNS={
 "M1":[("WES",0),("CEN",6),("MKT",10),("LIB",14),("UNI",20),("HIL",26),("NOR",32),("AIR",40)],
 "B7":[("HAR",0),("RIV",5),("CEN",11),("GAR",16),("LIB",21),("EAS",27)],
 "T2":[("WES",0),("RIV",4),("MKT",9),("EAS",15),("UNI",22)],
 "F1":[("HAR",0),("RIV",8),("CEN",15)],
 "B9":[("GAR",0),("CEN",5),("EAS",12),("NOR",22)],
}

def build_sample_network():
    net=Network("Riverside City Transit")
    for sid,name,lat,lon,zone,acc,fac in STOPS:
        net.add_stop(Stop(sid,name,lat,lon,zone,acc,fac))
    for rid,name,mode in [("M1","Metro Line 1","metro"),("B7","Bus 7","bus"),
                          ("T2","Tram 2","tram"),("F1","Ferry 1","ferry"),("B9","Bus 9","bus")]:
        net.add_route(Route(rid,name,mode))
    for vid,mode,cap,acc,elec in [("V-M1","metro",320,True,True),("V-B1","bus",70,True,True),
                                  ("V-T1","tram",180,True,True),("V-F1","ferry",150,True,False),
                                  ("V-B2","bus",55,False,False)]:
        net.add_vehicle(Vehicle(vid,mode,cap,acc,elec))
    vehicle_for={"M1":"V-M1","B7":"V-B1","T2":"V-T1","F1":"V-F1","B9":"V-B2"}
    headway={"M1":15,"B7":20,"T2":20,"F1":30,"B9":30}
    for rid,pattern in PATTERNS.items():
        start=6*60; n=0
        while start<=22*60:
            n+=1
            for direction,pat in (("outbound",pattern),("inbound",list(reversed(pattern)))):
                offset=0 if direction=="outbound" else 7
                base=start+offset
                span=pattern[-1][1]
                if direction=="outbound":
                    times=[(sid,base+m,base+m) for sid,m in pat]
                else:
                    times=[(sid,base+(span-m),base+(span-m)) for sid,m in pat]
                headsign=net.stops[pat[-1][0]].name
                net.add_trip_with_times(
                    Trip(f"{rid}-{direction[:3]}-{n}",rid,direction,(0,1,2,3,4,5,6),
                         vehicle_for[rid],headsign),times)
            start+=headway[rid]
    # weekday-only express
    net.add_trip_with_times(Trip("M1-exp-1","M1","outbound",(0,1,2,3,4),"V-M1","Airport Link"),
                            [("CEN",8*60,8*60),("NOR",8*60+14,8*60+14),("AIR",8*60+20,8*60+20)])
    for pid,name,cents,days in [("single","Single ticket",280,1),("day","Day pass",650,1),
                                ("week","7-day pass",2400,7),("month","30-day pass",7200,30)]:
        net.add_fare_product(FareProduct(pid,name,cents,days))
    return net
