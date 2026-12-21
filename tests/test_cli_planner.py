import unittest, io, json, tempfile, os
from contextlib import redirect_stdout, redirect_stderr
from transport_planner import Planner
from transport_planner.cli import main, build_parser

def run(argv):
    out,err=io.StringIO(),io.StringIO()
    with redirect_stdout(out),redirect_stderr(err): code=main(argv)
    return code,out.getvalue(),err.getvalue()

class PlannerApi(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.p=Planner.demo()
    def test_stops(self): self.assertEqual(len(self.p.stops()),12)
    def test_stops_query(self): self.assertEqual(self.p.stops("harbour")[0]["id"],"HAR")
    def test_routes(self): self.assertEqual(len(self.p.routes()),5)
    def test_nearest(self): self.assertEqual(self.p.nearest(51.500,-0.120)[0]["stop"]["id"],"CEN")
    def test_departures_api(self): self.assertTrue(self.p.departures("CEN","08:00"))
    def test_validate_api(self): self.assertTrue(self.p.validate()["valid"])
    def test_overview_api(self): self.assertIn("mode_share",self.p.overview())
    def test_headways_api(self): self.assertIn("average",self.p.headways("M1"))
    def test_span_api(self): self.assertIn("first_time",self.p.service_span("M1"))
    def test_reports_api(self):
        self.assertIn("#",self.p.report_markdown()); self.assertIn("<html>",self.p.report_html())

class Cli(unittest.TestCase):
    def test_parser(self): self.assertIsNotNone(build_parser())
    def test_demo(self):
        code,out,_=run(["demo"]); self.assertEqual(code,0); self.assertIn("stops: 12",out)
    def test_stops(self):
        code,out,_=run(["stops"]); self.assertEqual(code,0); self.assertIn("Central Station",out)
    def test_routes(self):
        code,out,_=run(["routes"]); self.assertIn("Metro Line 1",out)
    def test_plan(self):
        code,out,_=run(["plan","CEN","AIR","--at","08:00"]); self.assertEqual(code,0); self.assertIn("Fare",out)
    def test_plan_json(self):
        code,out,_=run(["plan","CEN","AIR","--at","08:00","--json"])
        self.assertEqual(json.loads(out)["itinerary"]["destination"],"AIR")
    def test_plan_alternatives(self):
        code,out,_=run(["plan","CEN","AIR","--alternatives","2"]); self.assertIn("Option 2",out)
    def test_departures(self):
        code,out,_=run(["departures","CEN","--limit","3"]); self.assertEqual(code,0); self.assertEqual(len(out.strip().splitlines()),3)
    def test_nearest(self):
        code,out,_=run(["nearest","51.5","-0.12"]); self.assertIn("CEN",out)
    def test_validate(self):
        code,out,_=run(["validate"]); self.assertEqual(code,0); self.assertIn("valid=True",out)
    def test_report(self):
        code,out,_=run(["report"]); self.assertIn("# Riverside",out)
    def test_report_json(self):
        code,out,_=run(["report","--format","json"]); self.assertIn("counts",json.loads(out))
    def test_fare_pass(self):
        code,out,_=run(["fare-pass","--days","7"]); self.assertIn("product",json.loads(out))
    def test_headways(self):
        code,out,_=run(["headways","M1"]); self.assertIn("headways",json.loads(out))
    def test_bad_stop_exit(self):
        code,_,err=run(["plan","ZZZ","AIR"]); self.assertEqual(code,2); self.assertIn("error",err)
    def test_export_and_reload(self):
        with tempfile.TemporaryDirectory() as d:
            path=os.path.join(d,"net.json")
            code,out,_=run(["export",path]); self.assertEqual(code,0)
            code,out,_=run(["--data",path,"stops"]); self.assertEqual(code,0); self.assertIn("CEN",out)

if __name__=="__main__": unittest.main()
