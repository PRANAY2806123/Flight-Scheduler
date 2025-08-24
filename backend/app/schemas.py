from pydantic import BaseModel
from datetime import date, datetime
from typing import Optional, List

class FlightOut(BaseModel):
    id: int
    flight_number: str
    date: date
    from_airport_code: str
    to_airport_code: str
    dep_delay_min: float | None
    arr_delay_min: float | None
    std: datetime | None
    atd: datetime | None
    sta: datetime | None
    ata: datetime | None
    class Config:
        from_attributes = True

class SlotPoint(BaseModel):
    hour: int
    count: int
    avg_delay_min: float | None

class Summary(BaseModel):
    airport: str
    type: str  # arrival | departure
    total_flights: int
    avg_delay_min: float | None
    on_time_pct: float
    worst_hour: int | None
    best_hour: int | None

class BestSlot(BaseModel):
    airport: str
    type: str
    hours: list[int]
