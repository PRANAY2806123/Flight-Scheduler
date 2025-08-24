import re
from datetime import datetime, date, time

CODE_RE = re.compile(r"\((?P<code>[A-Z]{3})\)")
CITY_RE = re.compile(r"^\s*([A-Za-z\s]+)")

def parse_airport(cell: str | None):
    if not isinstance(cell, str):
        return None, None
    code_m = CODE_RE.search(cell)
    city_m = CITY_RE.search(cell.replace("\xa0"," ").strip())
    code = code_m.group("code") if code_m else None
    city = city_m.group(1).strip() if city_m else None
    return city, code

def to_minutes(td) -> float | None:
    if td is None:
        return None
    return td.total_seconds() / 60.0

def combine_date_time(d: date | None, t) -> datetime | None:
    if d is None or t is None:
        return None
    if isinstance(t, datetime):
        # already combined
        return t
    if isinstance(t, time):
        return datetime.combine(d, t)
    # sometimes Excel reads as string "06:00:00"
    try:
        return datetime.combine(d, datetime.strptime(str(t), "%H:%M:%S").time())
    except Exception:
        return None
