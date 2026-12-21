"""Run: python3 examples/quickstart.py"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from transport_planner import Planner

planner = Planner.demo()
for origin, dest in [("CEN", "AIR"), ("HAR", "UNI"), ("WES", "EAS")]:
    result = planner.plan(origin, dest, "08:00")
    print(result["text"])
    print(f"Fare: {result['fare']['total']:.2f}\n")

print("Next departures from Central Station:")
for row in planner.departures("CEN", "08:00", limit=5):
    print(f"  {row['time']} {row['route_id']} to {row['headsign']}")

print("\nCheapest for 30 days:", planner.cheapest_pass(30))
print("Validation:", planner.validate()["valid"])
print("Step-free coverage:", planner.accessibility()["coverage"])
