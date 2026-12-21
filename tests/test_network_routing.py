import unittest
from transport_planner import Planner, build_sample_network
from transport_planner.network import Network
from transport_planner.models import Stop, Route
from transport_planner.errors import ValidationError, NotFoundError, NoRouteError
from transport_planner import routing

class NetworkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.net=build_sample_network()
    def test_counts(self):
        c=self.net.counts(); self.assertEqual(c["stops"],12); self.assertEqual(c["routes"],5)
        self.assertGreater(c["trips"],400)
    def test_duplicate_stop(self):
        n=Network(); n.add_stop(Stop("A","A",0,0))
        with self.assertRaises(ValidationError): n.add_stop(Stop("A","Again",0,0))
    def test_missing_stop(self):
        with self.assertRaises(NotFoundError): self.net.stop("ZZZ")
    def test_find_stops(self): self.assertEqual(self.net.find_stops("central")[0].id,"CEN")
    def test_routes_serving(self):
        ids={r.id for r in self.net.routes_serving("CEN")}; self.assertIn("M1",ids); self.assertIn("F1",ids)
    def test_stops_on_route(self): self.assertIn("AIR",[s.id for s in self.net.stops_on_route("M1")])
    def test_neighbours(self): self.assertTrue(self.net.neighbours("CEN"))
    def test_roundtrip_dict(self):
        n2=Network.from_dict(self.net.to_dict()); self.assertEqual(n2.counts(),self.net.counts())

class RoutingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.net=build_sample_network(); cls.p=Planner(cls.net)
    def test_direct(self):
        r=self.p.plan("CEN","AIR","08:00"); self.assertEqual(r["itinerary"]["arrive"],500)
        self.assertEqual(r["itinerary"]["transfers"],0)
    def test_same_stop(self):
        r=self.p.plan("CEN","CEN","08:00"); self.assertEqual(r["itinerary"]["legs"],[])
    def test_transfer_journey(self):
        r=self.p.plan("HAR","UNI","08:00"); self.assertGreaterEqual(r["itinerary"]["transfers"],0)
        self.assertGreater(r["itinerary"]["arrive"],480)
    def test_no_route_late(self):
        with self.assertRaises(NoRouteError): routing.plan(self.net,"CEN","AIR",23*60+59)
    def test_banned_route(self):
        it=routing.plan(self.net,"CEN","LIB",480,banned_routes={"M1"})
        self.assertTrue(all(l.route_id != "M1" for l in it.legs))
    def test_allowed_modes(self):
        it=routing.plan(self.net,"RIV","MKT",480,allowed_modes={"tram"})
        self.assertTrue(all(l.mode=="tram" for l in it.legs))
    def test_accessible_only(self):
        it=routing.plan(self.net,"CEN","NOR",480,accessible_only=True)
        for l in it.legs:
            self.assertTrue(self.net.stops[l.board_stop].accessible)
            self.assertTrue(self.net.stops[l.alight_stop].accessible)
    def test_max_transfers_zero(self):
        it=routing.plan(self.net,"CEN","AIR",480,max_transfers=0); self.assertEqual(it.transfers,0)
    def test_alternatives(self):
        alts=self.p.alternatives("CEN","AIR","08:00",count=3); self.assertEqual(len(alts),3)
        deps=[a["itinerary"]["depart"] for a in alts]; self.assertEqual(deps,sorted(deps))
    def test_reachable(self):
        r=self.p.reachable("CEN","08:00",within_minutes=60); self.assertIn("AIR",r)
    def test_weekend_no_express(self):
        # express is weekday-only; Saturday still has regular metro
        it=routing.plan(self.net,"CEN","AIR",480,weekday=5); self.assertGreater(it.arrive,480)

if __name__=="__main__": unittest.main()
