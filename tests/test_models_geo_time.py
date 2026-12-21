import unittest
from transport_planner.models import Stop, Route, Trip, StopTime, Vehicle, FareProduct, Itinerary, Leg
from transport_planner.errors import ValidationError
from transport_planner import geo, timeutil

class Models(unittest.TestCase):
    def test_stop_ok(self): self.assertEqual(Stop("A","Alpha",0,0).zone,1)
    def test_stop_lat(self):
        with self.assertRaises(ValidationError): Stop("A","Alpha",91,0)
    def test_stop_lon(self):
        with self.assertRaises(ValidationError): Stop("A","Alpha",0,181)
    def test_stop_empty_name(self):
        with self.assertRaises(ValidationError): Stop("A"," ",0,0)
    def test_stop_zone(self):
        with self.assertRaises(ValidationError): Stop("A","Alpha",0,0,zone=0)
    def test_stop_roundtrip(self):
        s=Stop("A","Alpha",1,2,2,False,("lift",)); self.assertEqual(Stop.from_dict(s.to_dict()),s)
    def test_route_mode(self):
        with self.assertRaises(ValidationError): Route("R","R","rocket")
    def test_vehicle_capacity(self):
        with self.assertRaises(ValidationError): Vehicle("V",capacity=0)
    def test_trip_days(self):
        self.assertTrue(Trip("T","R",service_days=(0,1)).runs_on(1))
        self.assertFalse(Trip("T","R",service_days=(0,1)).runs_on(2))
    def test_trip_bad_day(self):
        with self.assertRaises(ValidationError): Trip("T","R",service_days=(7,))
    def test_stop_time_order(self):
        with self.assertRaises(ValidationError): StopTime("T","A",100,99,1)
    def test_fare_price(self): self.assertEqual(FareProduct("d","Day",650).price,6.5)
    def test_itinerary_props(self):
        it=Itinerary([Leg("T","R","A","B",480,500,2),Leg("T2","R2","B","C",505,520,1)],"A","C",470)
        self.assertEqual((it.duration,it.transfers,it.wait_minutes),(40,1,10))
    def test_empty_itinerary(self):
        it=Itinerary([],"A","A",480); self.assertEqual(it.duration,0)

class Geo(unittest.TestCase):
    def test_zero_distance(self): self.assertEqual(geo.haversine_km(51,-0.1,51,-0.1),0)
    def test_known_distance(self): self.assertAlmostEqual(geo.haversine_km(0,0,0,1),111.195,places=2)
    def test_bearing_north(self): self.assertAlmostEqual(geo.bearing_deg(0,0,1,0),0,places=5)
    def test_compass(self): self.assertEqual(geo.compass(90),"E")
    def test_nearest(self):
        stops=[Stop("A","A",0,0),Stop("B","B",0,1)]
        self.assertEqual(geo.nearest_stops(stops,0,0.1)[0][1].id,"A")
    def test_nearest_max(self):
        self.assertEqual(geo.nearest_stops([Stop("A","A",0,1)],0,0,max_km=10),[])
    def test_bounding_box(self):
        box=geo.bounding_box([Stop("A","A",1,2),Stop("B","B",3,4)])
        self.assertEqual((box["max_lat"],box["min_lon"]),(3,2))
    def test_walk(self): self.assertEqual(geo.walk_minutes(5),60)
    def test_walk_bad(self):
        with self.assertRaises(ValueError): geo.walk_minutes(-1)

class Time(unittest.TestCase):
    def test_parse(self): self.assertEqual(timeutil.parse_time("08:30"),510)
    def test_parse_int(self): self.assertEqual(timeutil.parse_time(510),510)
    def test_parse_bad(self):
        with self.assertRaises(ValidationError): timeutil.parse_time("8-30")
    def test_format(self): self.assertEqual(timeutil.format_time(1500),"25:00")
    def test_duration(self): self.assertEqual(timeutil.format_duration(95),"1 h 35 min")
    def test_peak(self): self.assertTrue(timeutil.is_peak(480)); self.assertFalse(timeutil.is_peak(600))
    def test_period(self): self.assertEqual(timeutil.period_name(480),"morning peak")
    def test_weekday_name(self): self.assertEqual(timeutil.parse_weekday("Friday"),4)
    def test_weekday_digit(self): self.assertEqual(timeutil.parse_weekday("0"),0)
    def test_weekday_bad(self):
        with self.assertRaises(ValidationError): timeutil.parse_weekday("Funday")

if __name__=="__main__": unittest.main()
