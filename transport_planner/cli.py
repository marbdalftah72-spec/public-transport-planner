"""Command line interface.

Examples:
  python -m transport_planner demo
  python -m transport_planner plan CEN AIR --at 08:00
  python -m transport_planner departures CEN --at 08:00 --limit 5
  python -m transport_planner report --format markdown
  python -m transport_planner export network.json
  python -m transport_planner --data network.json stops
"""
from __future__ import annotations
import argparse, json, sys
from .planner import Planner
from . import reporting
from .errors import PlannerError

def build_parser():
    p=argparse.ArgumentParser(prog="transport-planner",description="Public Transport Planner")
    p.add_argument("--data",help="JSON network file (default: built-in demo network)")
    sub=p.add_subparsers(dest="command",required=True)
    sub.add_parser("demo",help="show demo network overview")
    sub.add_parser("stops",help="list stops").add_argument("--query",default=None)
    sub.add_parser("routes",help="list routes")
    d=sub.add_parser("departures",help="departure board"); d.add_argument("stop")
    d.add_argument("--at",default="08:00"); d.add_argument("--weekday",default="0")
    d.add_argument("--limit",type=int,default=10); d.add_argument("--route",default=None)
    pl=sub.add_parser("plan",help="plan a journey"); pl.add_argument("origin"); pl.add_argument("destination")
    pl.add_argument("--at",default="08:00"); pl.add_argument("--weekday",default="0")
    pl.add_argument("--category",default="adult"); pl.add_argument("--accessible",action="store_true")
    pl.add_argument("--alternatives",type=int,default=1); pl.add_argument("--json",action="store_true")
    n=sub.add_parser("nearest",help="nearest stops"); n.add_argument("lat",type=float); n.add_argument("lon",type=float)
    n.add_argument("--limit",type=int,default=5)
    sub.add_parser("validate",help="validate network integrity")
    r=sub.add_parser("report",help="network report"); r.add_argument("--format",choices=["markdown","html","json"],default="markdown")
    e=sub.add_parser("export",help="export network JSON"); e.add_argument("path")
    f=sub.add_parser("fare-pass",help="cheapest pass for N days"); f.add_argument("--days",type=int,default=7)
    h=sub.add_parser("headways",help="route headways"); h.add_argument("route"); h.add_argument("--weekday",default="0")
    return p

def _planner(args):
    return Planner.from_json(args.data) if args.data else Planner.demo()

def main(argv=None):
    args=build_parser().parse_args(argv)
    try:
        planner=_planner(args); cmd=args.command
        if cmd=="demo":
            ov=planner.overview(); print(planner.network.name)
            for k,v in ov["counts"].items(): print(f"{k}: {v}")
            print("modes:",ov["mode_share"])
        elif cmd=="stops":
            for s in planner.stops(args.query):
                print(f"{s['id']:<5} {s['name']:<22} zone {s['zone']} {'step-free' if s['accessible'] else 'steps'}")
        elif cmd=="routes":
            for r in planner.routes(): print(f"{r['id']:<5} {r['mode']:<7} {r['name']}")
        elif cmd=="departures":
            print(reporting.departures_text(planner.departures(args.stop,args.at,args.weekday,args.limit,args.route)))
        elif cmd=="plan":
            kw={"accessible_only":True} if args.accessible else {}
            if args.alternatives>1:
                results=planner.alternatives(args.origin,args.destination,args.at,args.weekday,args.alternatives,**kw)
                for i,res in enumerate(results,1):
                    print(f"Option {i}:\n{res['text']}\nFare: {res['fare']['total']:.2f}\n")
            else:
                res=planner.plan(args.origin,args.destination,args.at,args.weekday,args.category,**kw)
                if args.json: print(json.dumps(res,indent=2))
                else:
                    print(res["text"]); print(f"Fare ({args.category}): {res['fare']['total']:.2f} "
                                              f"[{res['fare']['distance_km']} km, zones {res['fare']['zones']}]")
        elif cmd=="nearest":
            for row in planner.nearest(args.lat,args.lon,args.limit):
                print(f"{row['stop']['id']:<5} {row['stop']['name']:<22} {row['distance_km']} km ({row['walk_minutes']} min walk)")
        elif cmd=="validate":
            v=planner.validate()
            print(f"valid={v['valid']} errors={v['errors']} warnings={v['warnings']} info={v['info']}")
            for issue in v["issues"]: print(f"[{issue['level']}] {issue['code']}: {issue['message']}")
            return 0 if v["valid"] else 1
        elif cmd=="report":
            print(planner.report_html() if args.format=="html" else
                  json.dumps(planner.overview(),indent=2,default=str) if args.format=="json" else
                  planner.report_markdown())
        elif cmd=="export":
            print(planner.save_json(args.path))
        elif cmd=="fare-pass":
            print(json.dumps(planner.cheapest_pass(args.days),indent=2))
        elif cmd=="headways":
            print(json.dumps({"headways":planner.headways(args.route,args.weekday),
                              "span":planner.service_span(args.route,args.weekday)},indent=2))
        return 0
    except PlannerError as e:
        print(f"error: {e}",file=sys.stderr); return 2

if __name__=="__main__":
    raise SystemExit(main())
