# Architecture

## Layers

1. **Domain models** (`models.py`) — immutable, validated dataclasses:
   `Stop`, `Route`, `Trip`, `StopTime`, `Vehicle`, `FareProduct`, plus
   result types `Leg` and `Itinerary`. Invalid coordinates, zones, modes,
   service days or times raise `ValidationError` at construction.
2. **Network store** (`network.py`) — owns all entities, enforces unique
   ids and referential integrity, maintains by-trip and by-stop indexes,
   and serialises to/from plain dicts.
3. **Services** — pure functions over a `Network`: `routing`, `schedule`,
   `fares`, `validation`, `analytics`, `accessibility`, `alerts`,
   `persistence`, `reporting`, supported by `geo` and `timeutil`.
4. **Facade** (`planner.py`) — the `Planner` class combines services into
   an API-like surface returning JSON-ready dicts.
5. **CLI** (`cli.py`) — thin `argparse` wrapper over the facade.

Times are integer minutes after midnight of the service day and may exceed
1440 for after-midnight trips. Money is integer cents everywhere.

## Routing algorithm

Earliest-arrival search over states `(stop, trip)` with a priority queue
ordered by `arrival + transfer_penalty * transfers`, so among equally fast
journeys the one with fewer changes wins. Boarding a trip can alight at any
later stop on that trip. Options: `max_transfers`, `transfer_penalty`,
`accessible_only` (step-free stops and vehicles), `allowed_modes`,
`banned_routes`, `banned_stops`, and `weekday` service-day filtering.

Three prunings keep dense timetables fast:

- only the earliest departure of each distinct remaining stopping pattern
  (stops plus relative timings) is boarded at a stop — a later identical
  trip is strictly dominated, while a faster later trip has a different
  timing pattern and is still considered;
- states are dropped before pushing when a cheaper state for the same
  `(stop, trip)` is known;
- re-boarding the trip just alighted from is skipped.

`plan_alternatives` re-plans from one minute after each found departure.
`reachable` plans to every stop and filters by a time budget.

## Fares

`FarePolicy` = base fare + per-zone-span charge + per-kilometre charge
(haversine between boarding and alighting stops) + optional transfer fee,
with an optional peak multiplier and rider-category multipliers
(adult 1.0, child 0.5, senior 0.7, concession 0.6, infant 0).
`apply_daily_cap` caps a sequence of charges; `cheapest_product` compares
pay-as-you-go against passes over a number of days.

## Validation

`validation.validate` returns structured `Issue` records (level, code,
message, ref): trips with fewer than two stops, broken sequences, times
going backwards, repeated stops, unserved stops, routes without trips,
vehicle/route mode mismatches and duplicate stop names.
