import unittest, tempfile, os
from transport_planner import Planner, build_sample_network
from transport_planner import schedule, fares, validation, analytics, accessibility, persistence, reporting
from transport_planner.alerts import Alert, AlertBoard, apply_delay
from transport_planner.errors import ValidationError

class Schedule(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.net=build_sample_network()
    def test_departures_sorted(self):
        rows=schedule.departures(self.net,"CEN",480,limit=8)
        self.assertEqual([r["departure"] for r in rows],sorted(r["departure"] for r in rows))
    def test_departures_limit(self): self.assertEqual(len(schedule.departures(self.net,"CEN",480,limit=3)),3)
    def test_departures_route_filter(self):
        rows=schedule.departures(self.net,"CEN",480,limit=5,route_id="M1")
        self.assertTrue(all(r["route_id"]=="M1" for r in rows))
    def test_next(self): self.assertIsNotNone(schedule.next_departure(self.net,"CEN",480))
    def test_headways(self):
        h=schedule.headways(self.net,"M1"); self.assertGreater(h["trips"],10); self.assertIsNotNone(h["average"])
    def test_span(self):
        s=schedule.service_span(self.net,"M1"); self.assertLess(s["first"],s["last"])
    def test_per_hour(self): self.assertTrue(schedule.departures_per_hour(self.net,"CEN"))

class Fares(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.p=Planner.demo()
    def test_quote_positive(self): self.assertGreater(self.p.plan("CEN","AIR","08:00")["fare"]["total_cents"],0)
    def test_child_half(self):
        a=self.p.plan("CEN","AIR","08:00",category="adult")["fare"]["total_cents"]
        c=self.p.plan("CEN","AIR","08:00",category="child")["fare"]["total_cents"]
        self.assertAlmostEqual(c,a/2,delta=1)
    def test_bad_category(self):
        with self.assertRaises(ValidationError): self.p.plan("CEN","AIR","08:00",category="vip")
    def test_daily_cap(self): self.assertEqual(fares.apply_daily_cap([500,500,500]),[500,400,0])
    def test_cheapest_pass(self):
        r=self.p.cheapest_pass(30); self.assertIn(r["product"],["month","week","day","pay-as-you-go"])
        self.assertLess(r["total_cents"],280*2*30)
    def test_zones(self):
        q=self.p.plan("CEN","AIR","08:00")["fare"]; self.assertEqual(q["zones"],[1,3])

class ValidationAnalyticsAccess(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.net=build_sample_network()
    def test_sample_valid(self): self.assertTrue(validation.is_valid(self.net))
    def test_summary(self): self.assertEqual(validation.summary(self.net)["errors"],0)
    def test_overview(self):
        ov=analytics.overview(self.net); self.assertEqual(ov["counts"]["stops"],12)
    def test_mode_share_sums(self): self.assertAlmostEqual(sum(analytics.mode_share(self.net).values()),100,delta=0.2)
    def test_route_length(self): self.assertGreater(analytics.route_length_km(self.net,"M1"),3)
    def test_busiest(self): self.assertTrue(analytics.busiest_stops(self.net))
    def test_coverage_points(self):
        r=analytics.coverage_points(self.net,[(51.500,-0.120),(0,0)],radius_km=1)
        self.assertEqual(r["covered"],1)
    def test_accessibility_coverage(self):
        c=accessibility.coverage(self.net); self.assertEqual(c["accessible"],10)
    def test_facility(self):
        self.assertIn("CEN",[s.id for s in accessibility.stops_with_facility(self.net,"lift")])
    def test_audit(self):
        a=accessibility.audit(self.net); self.assertIn("F1",a["fully_accessible_routes"])
        self.assertIn("HIL",a["inaccessible"])

class AlertsPersistenceReporting(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.net=build_sample_network(); cls.p=Planner(cls.net)
    def test_alert_active(self):
        a=Alert("a1","Delay",severity="warning",route_id="M1",start=470,end=540,delay_minutes=10)
        self.assertTrue(a.active_at(480)); self.assertTrue(a.affects("M1"))
    def test_alert_bad_severity(self):
        with self.assertRaises(ValidationError): Alert("a","t",severity="huge")
    def test_board_delay(self):
        b=AlertBoard(); b.publish(Alert("a1","D",route_id="M1",start=0,end=1440,delay_minutes=7))
        self.assertEqual(b.delay_for(480,"M1"),7); self.assertEqual(b.delay_for(480,"B7"),0)
    def test_planner_alert_flow(self):
        p=Planner.demo(); p.publish_alert(id="x",title="Works",route_id="M1",start=0,end=1440,delay_minutes=5)
        self.assertEqual(len(p.active_alerts("08:00",route_id="M1")),1)
        r=p.plan("CEN","AIR","08:00"); self.assertEqual(r["delay"]["delay"],5)
    def test_apply_delay(self):
        from transport_planner.models import Itinerary,Leg
        it=Itinerary([Leg("T","R","A","B",480,500)],"A","B",480)
        self.assertEqual(apply_delay(it,10)["estimated_arrive"],510)
    def test_json_roundtrip_file(self):
        with tempfile.TemporaryDirectory() as d:
            path=os.path.join(d,"net.json"); persistence.save_json(self.net,path)
            self.assertEqual(persistence.load_json(path).counts(),self.net.counts())
    def test_json_string(self):
        self.assertEqual(persistence.loads(persistence.dumps(self.net)).counts(),self.net.counts())
    def test_csv_stops(self):
        stops=persistence.stops_from_csv(persistence.stops_to_csv(self.net)); self.assertEqual(len(stops),12)
    def test_csv_export(self):
        with tempfile.TemporaryDirectory() as d:
            files=persistence.export_csv_files(self.net,d); self.assertEqual(len(files),2)
            self.assertTrue(all(os.path.exists(f) for f in files))
    def test_markdown_report(self): self.assertIn("# Riverside",reporting.network_markdown(self.net))
    def test_html_report(self): self.assertIn("<html>",reporting.network_html(self.net))
    def test_itinerary_text(self):
        self.assertIn("Airport Link",self.p.plan("CEN","AIR","08:00")["text"])
    def test_departures_text(self):
        rows=schedule.departures(self.net,"CEN",480,limit=2)
        self.assertIn("08:",reporting.departures_text(rows))

if __name__=="__main__": unittest.main()
