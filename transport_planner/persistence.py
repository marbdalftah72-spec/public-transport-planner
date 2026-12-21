"""JSON and CSV persistence."""
from __future__ import annotations
import csv, json, io
from pathlib import Path
from .network import Network
from .models import Stop, Route
from .errors import PersistenceError

def save_json(network, path):
    Path(path).write_text(json.dumps(network.to_dict(),indent=2,ensure_ascii=False),encoding="utf-8")
    return str(path)
def load_json(path):
    try: data=json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception as e: raise PersistenceError(str(e)) from e
    return Network.from_dict(data)
def dumps(network): return json.dumps(network.to_dict(),indent=2)
def loads(text): return Network.from_dict(json.loads(text))

def stops_to_csv(network):
    buf=io.StringIO(); w=csv.writer(buf)
    w.writerow(["id","name","lat","lon","zone","accessible","facilities"])
    for s in network.stops.values():
        w.writerow([s.id,s.name,s.lat,s.lon,s.zone,str(s.accessible).lower(),";".join(s.facilities)])
    return buf.getvalue()

def stops_from_csv(text):
    stops=[]
    for row in csv.DictReader(io.StringIO(text)):
        stops.append(Stop(row["id"],row["name"],float(row["lat"]),float(row["lon"]),
                          int(row.get("zone") or 1),
                          str(row.get("accessible","true")).lower() in ("true","1","yes"),
                          tuple(x for x in (row.get("facilities") or "").split(";") if x)))
    return stops

def routes_to_csv(network):
    buf=io.StringIO(); w=csv.writer(buf); w.writerow(["id","name","mode","color","operator"])
    for r in network.routes.values(): w.writerow([r.id,r.name,r.mode,r.color,r.operator])
    return buf.getvalue()

def export_csv_files(network, directory):
    d=Path(directory); d.mkdir(parents=True,exist_ok=True)
    (d/"stops.csv").write_text(stops_to_csv(network),encoding="utf-8")
    (d/"routes.csv").write_text(routes_to_csv(network),encoding="utf-8")
    return [str(d/"stops.csv"),str(d/"routes.csv")]
