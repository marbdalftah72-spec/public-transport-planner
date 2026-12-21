# CLI reference

```bash
python3 -m transport_planner [--data network.json] <command> [options]
```

Without `--data`, every command uses the built-in demo network.

| Command | Description |
|---|---|
| `demo` | network name, entity counts, mode share |
| `stops [--query TEXT]` | list stops with zone and step-free status |
| `routes` | list routes |
| `departures STOP [--at HH:MM] [--weekday DAY] [--limit N] [--route ID]` | departure board |
| `plan ORIGIN DEST [--at HH:MM] [--weekday DAY] [--category CAT] [--accessible] [--alternatives N] [--json]` | journey plan with fare |
| `nearest LAT LON [--limit N]` | closest stops with walking time |
| `validate` | integrity report; exit 1 if errors exist |
| `report [--format markdown\|html\|json]` | network report |
| `export PATH` | write network JSON (template for your own data) |
| `fare-pass [--days N]` | cheapest pass versus pay-as-you-go |
| `headways ROUTE [--weekday DAY]` | headway statistics and service span |

Categories: `adult`, `child`, `senior`, `concession`, `infant`.
Weekdays: `0`–`6` or names. Exit codes: `0` success, `1` validation
errors, `2` planner error (unknown stop, no route, bad input).

Examples:

```bash
python3 -m transport_planner plan HAR UNI --at 08:00 --accessible
python3 -m transport_planner plan CEN AIR --at 08:00 --json
python3 -m transport_planner departures CEN --route M1 --limit 3
python3 -m transport_planner export net.json
python3 -m transport_planner --data net.json validate
```
