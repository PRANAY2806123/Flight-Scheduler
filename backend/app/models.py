from sqlalchemy import Column, Integer, String, Date, DateTime, Float
from .database import Base

class Flight(Base):
    __tablename__ = "flights"

    id = Column(Integer, primary_key=True, index=True)
    flight_number = Column(String, index=True)
    date = Column(Date, index=True)

    from_airport_code = Column(String, index=True)
    from_airport_city = Column(String)

    to_airport_code = Column(String, index=True)
    to_airport_city = Column(String)

    aircraft = Column(String)
    flight_time_min = Column(Float)

    std = Column(DateTime)   # scheduled dep time
    atd = Column(DateTime)   # actual dep time
    sta = Column(DateTime)   # scheduled arr time
    ata = Column(DateTime)   # actual arr time

    dep_delay_min = Column(Float)  # atd - std
    arr_delay_min = Column(Float)  # ata - sta
