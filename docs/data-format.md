# Data format

## JSON network file

```json
{
  "name": "My City Transit",
  "stops": [
    {"id": "CEN", "name": "Central Station", "lat": 51.5, "lon": -0.12,
     "zone": 1, "accessible": true, "facilities": ["lift", "toilets"]}
  ],
  "routes": [
    {"id": "M1", "name": "Metro Line 1", "mode": "metro",
     "color": "#3366cc", "operator": "City Transit"}
  ],
  "vehicles": [
    {"id": "V1", "mode": "metro", "capacity": 320,
     "accessible": true, "electric": true}
  ],
  "trips": [
    {"id": "M1-1", "route_id": "M1", "direction": "outbound",
     "service_days": [0, 1, 2, 3, 4], "vehicle_id": "V1",
     "headsign": "Airport Link"}
  ],
  "stop_times": [
    {"trip_id": "M1-1", "stop_id": "CEN", "arrival": 480,
     "departure": 480, "sequence": 1}
  ],
  "fare_products": [
    {"id": "day", "name": "Day pass", "price_cents": 650,
     "valid_days": 1, "max_zone": 9}
  ]
}
```

Rules enforced on load:

- ids are unique within each collection; trips reference existing routes
  (and vehicles), stop times reference existing trips and stops;
- `mode` is one of `bus`, `tram`, `metro`, `rail`, `ferry`, `cablecar`;
- `service_days` uses Monday=0 … Sunday=6;
- `arrival`/`departure` are minutes after midnight, `0 <= t < 2880`,
  departure not before arrival, sequences start at 1;
- latitude/longitude in range, `zone >= 1`, capacity positive.

Generate a full working example with
`python3 -m transport_planner export network.json`, then edit it.

## CSV

`persistence.export_csv_files(network, directory)` writes `stops.csv`
(`id,name,lat,lon,zone,accessible,facilities` with `;`-joined facilities)
and `routes.csv` (`id,name,mode,color,operator`).
`persistence.stops_from_csv(text)` parses the stops format back.

## Fare rules

Default policy: 200c base + 80c per zone of span + 12c per kilometre,
900c daily cap. Category multipliers: adult 1.0, child 0.5, senior 0.7,
concession 0.6, infant 0. Passes in the demo network: single 280c,
day 650c, 7-day 2400c, 30-day 7200c.
