"""Text, Markdown and HTML reporting."""
from __future__ import annotations
import html, json
from . import analytics, accessibility, validation
from .timeutil import format_time, format_duration

def itinerary_text(network, itinerary):
    if not itinerary.legs: return "Already at destination."
    lines=[f"{network.stops[itinerary.origin].name} -> {network.stops[itinerary.destination].name}",
           f"Depart {format_time(itinerary.depart)}  Arrive {format_time(itinerary.arrive)}  "
           f"({format_duration(itinerary.duration)}, {itinerary.transfers} transfer(s))"]
    for leg in itinerary.legs:
        route=network.routes[leg.route_id]
        lines.append(f"  {format_time(leg.depart)} {route.mode} {route.name} ({leg.route_id}) "
                     f"{network.stops[leg.board_stop].name} -> {network.stops[leg.alight_stop].name} "
                     f"arr {format_time(leg.arrive)} [{leg.stops_ridden} stop(s)]")
    return "\n".join(lines)

def network_markdown(network):
    ov=analytics.overview(network); val=validation.summary(network); acc=accessibility.coverage(network)
    lines=[f"# {network.name}","","## Counts",""]
    lines += [f"- {k}: {v}" for k,v in ov["counts"].items()]
    lines += ["","## Routes","","| Route | Name | Mode | Length km |","|---|---|---|---|"]
    for r in network.routes.values():
        lines.append(f"| {r.id} | {r.name} | {r.mode} | {ov['route_lengths_km'].get(r.id,0)} |")
    lines += ["","## Quality","",f"- Valid: {val['valid']} (errors {val['errors']}, warnings {val['warnings']})",
              f"- Step-free stops: {acc['accessible']}/{acc['total']} ({acc['percent']}%)",""]
    return "\n".join(lines)

def network_html(network):
    md=network_markdown(network)
    return ("<!DOCTYPE html>\n<html><head><meta charset='utf-8'>"
            f"<title>{html.escape(network.name)}</title></head><body><pre>"
            f"{html.escape(md)}</pre></body></html>\n")

def departures_text(rows):
    if not rows: return "No departures."
    return "\n".join(f"{r['time']}  {r['mode']:<7} {r['route_id']:<6} to {r['headsign']}  ({r['minutes_away']} min)"
                     for r in rows)

def to_json(obj): return json.dumps(obj,indent=2,default=str)
