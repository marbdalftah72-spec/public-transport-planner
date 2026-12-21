# API reference

All results are plain dicts/lists, ready for `json.dumps`.

```python
from transport_planner import Planner
planner = Planner.demo()                 # built-in Riverside City network
planner = Planner.from_json("net.json")  # your own network
```

| Method | Returns |
|---|---|
| `stops(query=None)` | stop dicts, optionally filtered by name/id substring |
| `routes()` | route dicts |
| `nearest(lat, lon, limit=5)` | stops with `distance_km` and `walk_minutes` |
| `departures(stop, after="08:00", weekday=0, limit=10, route_id=None)` | departure-board rows with headsign and minutes away |
| `plan(origin, destination, depart_after="08:00", weekday=0, category="adult", **routing_options)` | `itinerary`, human `text`, `fare` quote, alert `delay` estimate |
| `alternatives(origin, destination, ..., count=3)` | successive later options |
| `reachable(origin, depart_after, within_minutes=60)` | `{stop_id: arrival_minute}` |
| `validate()` | `{valid, errors, warnings, info, issues}` |
| `overview()` | counts, mode share, zones, busiest stops, bounding box, route lengths |
| `accessibility()` | step-free coverage, facility index, inaccessible stops, fully step-free routes |
| `headways(route_id, weekday=0)` | trip count and average/min/max gap |
| `service_span(route_id, weekday=0)` | first/last service times |
| `report_markdown()` / `report_html()` | rendered network report |
| `publish_alert(id=, title=, route_id=, stop_id=, severity=, start=, end=, delay_minutes=)` | stored alert |
| `active_alerts(at="08:00", route_id=None, stop_id=None)` | alerts in force |
| `cheapest_pass(days, single_cents=280, trips_per_day=2)` | best product and total |
| `save_json(path)` | writes the network, returns the path |

Routing options passed through `plan`/`alternatives`: `max_transfers`,
`transfer_penalty`, `accessible_only`, `allowed_modes`, `banned_routes`,
`banned_stops`.

Errors: `ValidationError`, `NotFoundError`, `NoRouteError` and
`PersistenceError`, all subclasses of `PlannerError`.

Weekdays accept `0`–`6` (Monday first), digit strings, or names like
`"Friday"` / `"fri"`. Times accept `"HH:MM"` or integer minutes.
