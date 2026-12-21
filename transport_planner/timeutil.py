"""Service-day time helpers. Times are minutes after midnight, may exceed 1440."""
from __future__ import annotations
import re
from .errors import ValidationError
DAY_NAMES=["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]

def parse_time(text):
    if isinstance(text,int): return text
    m=re.fullmatch(r"\s*(\d{1,2}):(\d{2})(?::(\d{2}))?\s*", str(text))
    if not m: raise ValidationError(f"bad time {text!r}, expected HH:MM")
    h,mi=int(m.group(1)),int(m.group(2))
    if mi>59 or h>47: raise ValidationError("time out of range")
    return h*60+mi

def format_time(minutes):
    minutes=int(minutes); return f"{minutes//60:02d}:{minutes%60:02d}"

def format_duration(minutes):
    minutes=int(minutes)
    if minutes<60: return f"{minutes} min"
    return f"{minutes//60} h {minutes%60:02d} min"

def add_minutes(minutes, delta): return minutes+delta
def is_peak(minutes): return (7*60<=minutes<9*60) or (16*60<=minutes<19*60)
def period_name(minutes):
    if minutes<5*60: return "night"
    if minutes<7*60: return "early"
    if minutes<9*60: return "morning peak"
    if minutes<16*60: return "midday"
    if minutes<19*60: return "evening peak"
    if minutes<23*60: return "evening"
    return "late"
def parse_weekday(value):
    if isinstance(value,int) and 0<=value<=6: return value
    s=str(value).strip().lower()
    if s.isdigit() and 0<=int(s)<=6: return int(s)
    for i,n in enumerate(DAY_NAMES):
        if s==n.lower() or s==n[:3].lower(): return i
    raise ValidationError(f"bad weekday {value!r}")
