from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import Literal, List

from .database import Base, engine, get_db
from .models import Flight
from .schemas import FlightOut, SlotPoint, Summary, BestSlot
from .ingest import ingest_excel
from .analytics import hourly_stats, summary, best_hours

import os

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Airport Scheduling Insights API", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"],
)

DATA_PATH = os.getenv("FLIGHT_XLSX", os.path.join(os.path.dirname(__file__), "..", "data", "Flight_Data.xlsx"))

@app.post("/ingest")
def ingest(db: Session = Depends(get_db)):
    count = ingest_excel(db, DATA_PATH)
    return {"inserted": count}

@app.get("/flights", response_model=List[FlightOut])
def list_flights(airport: str | None = None, kind: Literal["arrival","departure","any"]="any", db: Session = Depends(get_db)):
    q = db.query(Flight)
    if airport and kind == "departure":
        q = q.filter(Flight.from_airport_code == airport)
    elif airport and kind == "arrival":
        q = q.filter(Flight.to_airport_code == airport)
    elif airport:
        q = q.filter((Flight.to_airport_code == airport) | (Flight.from_airport_code == airport))
    return q.limit(1000).all()

@app.get("/stats/{airport}/{kind}/hourly", response_model=List[SlotPoint])
def stats_hourly(airport: str, kind: Literal["arrival","departure"], db: Session = Depends(get_db)):
    return hourly_stats(db, airport.upper(), kind)

@app.get("/stats/{airport}/{kind}/summary", response_model=Summary)
def stats_summary(airport: str, kind: Literal["arrival","departure"], db: Session = Depends(get_db)):
    return summary(db, airport.upper(), kind)

@app.get("/stats/{airport}/{kind}/best-slots", response_model=BestSlot)
def stats_best_slots(airport: str, kind: Literal["arrival","departure"], db: Session = Depends(get_db)):
    return {"airport": airport.upper(), "type": kind, "hours": best_hours(db, airport.upper(), kind)}
