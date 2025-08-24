from sqlalchemy.orm import Session
from sqlalchemy import func, select
from datetime import datetime
from typing import Literal

from .models import Flight

def _hour(col):
    # SQLite strftime returns 'HH' string -> cast back to int in Python layer
    return func.cast(func.strftime("%H", col), int)

def hourly_stats(db: Session, airport: str, kind: Literal["arrival","departure"]):
    if kind == "departure":
        time_col = Flight.std
        delay_col = Flight.dep_delay_min
        where = (Flight.from_airport_code == airport)
    else:
        time_col = Flight.sta
        delay_col = Flight.arr_delay_min
        where = (Flight.to_airport_code == airport)

    q = (
        select(_hour(time_col).label("hour"),
               func.count().label("count"),
               func.avg(delay_col).label("avg_delay"))
        .where(where, time_col.isnot(None))
        .group_by(_hour(time_col))
        .order_by("hour")
    )
    rows = db.execute(q).all()
    return [{"hour": int(h or 0), "count": int(c), "avg_delay_min": (float(a) if a is not None else None)} for h,c,a in rows]

def summary(db: Session, airport: str, kind: Literal["arrival","departure"]):
    if kind == "departure":
        delay_col = Flight.dep_delay_min
        where = (Flight.from_airport_code == airport)
        time_col = Flight.std
    else:
        delay_col = Flight.arr_delay_min
        where = (Flight.to_airport_code == airport)
        time_col = Flight.sta

    total = db.query(Flight).filter(where).count()
    avg = db.query(func.avg(delay_col)).filter(where).scalar()
    on_time = db.query(func.count()).filter(where, delay_col <= 5).scalar()  # within 5 mins
    on_time_pct = (on_time/total*100.0) if total else 0.0

    hrs = hourly_stats(db, airport, kind)
    worst_hour = max(hrs, key=lambda r: (r["avg_delay_min"] if r["avg_delay_min"] is not None else -1), default=None)
    best_hour  = min(hrs, key=lambda r: (r["avg_delay_min"] if r["avg_delay_min"] is not None else  9999), default=None)

    return {
        "airport": airport,
        "type": kind,
        "total_flights": total,
        "avg_delay_min": (float(avg) if avg is not None else None),
        "on_time_pct": round(on_time_pct,2),
        "worst_hour": (worst_hour["hour"] if worst_hour else None),
        "best_hour": (best_hour["hour"] if best_hour else None),
    }

def best_hours(db: Session, airport: str, kind: Literal["arrival","departure"]):
    hrs = hourly_stats(db, airport, kind)
    # choose hours with avg delay <= 25th percentile of available hours
    vals = [h["avg_delay_min"] for h in hrs if h["avg_delay_min"] is not None]
    if not vals:
        return []
    threshold = sorted(vals)[max(0, int(0.25*len(vals))-1)]
    return [h["hour"] for h in hrs if (h["avg_delay_min"] is not None and h["avg_delay_min"] <= threshold)]
