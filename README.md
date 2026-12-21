# Public Transport Planner

By Ammar — AI Engineer

A dependency-free public transport planning platform in pure
Python (standard library only, Python 3.10+). It models a transit
network — stops, routes, trips, timetables, vehicles and fare products —
and provides journey planning, departure boards, fares, service alerts,
accessibility auditing, analytics, validation, persistence and reporting
through both a command line interface and an API-like Python facade.

The built-in demo network, **Riverside City Transit**, has 12 stops,
5 routes (metro, bus, tram, ferry), 459 trips and 2,583 stop times, so
every command works out of the box with no data files.

## Quick start

```bash
cd project60-public-transport-planner

python3 -m transport_planner demo
python3 -m transport_planner plan CEN AIR --at 08:00
python3 -m transport_planner plan HAR UNI --at 08:00 --alternatives 3
python3 -m transport_planner departures CEN --at 08:00 --limit 5
python3 -m transport_planner stops --query central
python3 -m transport_planner nearest 51.500 -0.120
python3 -m transport_planner validate
python3 -m transport_planner report --format markdown
python3 -m transport_planner fare-pass --days 30
python3 -m transport_planner headways M1
```

Example journey:

```text
Central Station -> Airport Link
Depart 08:00  Arrive 08:20  (20 min, 0 transfer(s))
  08:00 metro Metro Line 1 (M1) Central Station -> Airport Link arr 08:20 [2 stop(s)]
Fare (adult): 4.25 [5.429 km, zones [1, 3]]
```

## Python API

```python
from transport_planner import Planner

planner = Planner.demo()                      # or Planner.from_json("network.json")
result = planner.plan("CEN", "AIR", "08:00", category="child")
print(result["text"])
print(result["fare"]["total"], result["itinerary"]["transfers"])

print(planner.departures("CEN", "08:00", limit=5))
print(planner.nearest(51.500, -0.120))
print(planner.validate())
print(planner.cheapest_pass(days=30))
planner.publish_alert(id="a1", title="Track works", route_id="M1",
                      start=0, end=1440, delay_minutes=5)
print(planner.plan("CEN", "AIR", "08:00")["delay"])
planner.save_json("network.json")
```

## Subsystems

| Module | Responsibility |
|---|---|
| `models` | Stops, routes, trips, stop times, vehicles, fare products, itineraries — all validated |
| `network` | In-memory network store with indexes and lookups |
| `routing` | Time-dependent earliest-arrival search with transfer penalties, mode/route bans, step-free filtering, alternatives, reachability |
| `schedule` | Departure boards, headways, service span, departures per hour |
| `fares` | Zone + distance pricing, rider categories, peak pricing, daily cap, pass comparison |
| `alerts` | Service alerts, active-alert queries, delay estimation |
| `accessibility` | Step-free coverage, facility index, route accessibility audit |
| `analytics` | Busiest stops, route lengths, mode share, geographic coverage, capacity |
| `validation` | Integrity checks: short trips, time travel, unserved stops, mode mismatches |
| `persistence` | JSON save/load, CSV export/import for stops and routes |
| `reporting` | Text itineraries and departure boards, Markdown and HTML network reports |
| `geo` / `timeutil` | Haversine distance, bearing, nearest stops; service-day time parsing/formatting |
| `sample_data` | Deterministic fictional demo network |
| `planner` | API-like facade combining every subsystem |
| `cli` | `argparse` command line interface |

## Your own network

Export the demo as a template, edit it, and load it back:

```bash
python3 -m transport_planner export network.json
python3 -m transport_planner --data network.json plan CEN AIR --at 09:15
python3 -m transport_planner --data network.json validate
```

The JSON schema is documented in [docs/data-format.md](docs/data-format.md).

## Tests

```bash
python3 -m unittest discover -s tests -v
```

114 tests cover models, geography, time handling, network storage,
routing, schedules, fares, validation, analytics, accessibility, alerts,
persistence, reporting, the API facade and every CLI command.

## Documentation

- [docs/architecture.md](docs/architecture.md) — design and routing algorithm
- [docs/api.md](docs/api.md) — `Planner` facade reference
- [docs/cli.md](docs/cli.md) — every command and flag
- [docs/data-format.md](docs/data-format.md) — JSON/CSV schemas and fare rules

## License

MIT License.


---

## 🖼️ Project Snapshot

![Public Transport Planner cover](https://capsule-render.vercel.app/api?type=waving&color=0:0f2027,50:203a43,100:2c5364&height=160&section=header&text=Public%20Transport%20Planner&fontSize=38&fontColor=ffffff&animation=fadeIn)

![Public Transport Planner repository card](https://github-readme-stats.vercel.app/api/pin/?username=marbdalftah72-spec&repo=public-transport-planner&theme=tokyonight&hide_border=true)

[🌐 Portfolio](https://marbdalftah72-spec.github.io/portfolio/) · [💼 LinkedIn](https://www.linkedin.com/in/ammar-abdelfttah-4279b0325/) · [🐙 GitHub Profile](https://github.com/marbdalftah72-spec)
