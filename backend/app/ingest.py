import pandas as pd
from datetime import timedelta
from sqlalchemy.orm import Session
from .models import Flight
from .utils import parse_airport, to_minutes, combine_date_time

EXPECTED_COLS = [
    "S.No","Flight Number","Date","From","To","Aircraft",
    "Flight time","STD","ATD","STA","ATA"
]

def _normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    # Some sheets have "Unnamed: 2" for Date — fix it
    cols = list(df.columns)
    if "Date" not in cols and "Unnamed: 2" in cols:
        df = df.rename(columns={"Unnamed: 2": "Date"})
    # drop fully-empty columns (often 'Unnamed: 10/12/13')
    for c in list(df.columns):
        if c.startswith("Unnamed"):
            if df[c].isna().all():
                df = df.drop(columns=[c])
    # ensure required columns exist
    for need in ["Date","Flight Number","From","To","Flight time","STD","ATD","STA","ATA"]:
        if need not in df.columns:
            df[need] = None
    return df

def _clean(df: pd.DataFrame) -> pd.DataFrame:
    df = _normalize_columns(df)
    df = df[df["Flight Number"].notna()]  # remove header spacer rows
    df["Date"] = pd.to_datetime(df["Date"]).dt.date

    # Parse airports
    df[["from_city","from_code"]] = df["From"].apply(lambda x: pd.Series(parse_airport(x)))
    df[["to_city","to_code"]]     = df["To"].apply(lambda x: pd.Series(parse_airport(x)))

    # times
    for c in ["STD","ATD","STA","ATA"]:
        # keep as string/time; combine with Date later
        df[c] = pd.to_datetime(df[c], errors="coerce").dt.time

    # durations
    tt = pd.to_timedelta(df["Flight time"], errors="coerce")
    df["flight_time_min"] = (tt.dt.total_seconds()/60.0).round(1)

    # combine
    df["std_dt"] = [combine_date_time(d,t) for d,t in zip(df["Date"], df["STD"])]
    df["atd_dt"] = [combine_date_time(d,t) for d,t in zip(df["Date"], df["ATD"])]
    df["sta_dt"] = [combine_date_time(d,t) for d,t in zip(df["Date"], df["STA"])]
    df["ata_dt"] = [combine_date_time(d,t) for d,t in zip(df["Date"], df["ATA"])]

    # If arrival scheduled after midnight, fix by adding a day where needed
    after_midnight = (df["sta_dt"].notna()) & (df["std_dt"].notna()) & (df["sta_dt"] < df["std_dt"])
    df.loc[after_midnight, "sta_dt"] = df.loc[after_midnight, "sta_dt"] + timedelta(days=1)
    df.loc[(df["ata_dt"].notna()) & (df["sta_dt"].notna()) & (df["ata_dt"] < df["std_dt"]), "ata_dt"] = \
        df.loc[(df["ata_dt"].notna()) & (df["sta_dt"].notna()) & (df["ata_dt"] < df["std_dt"]), "ata_dt"] + timedelta(days=1)

    # delays (minutes)
    df["dep_delay_min"] = (pd.to_datetime(df["atd_dt"]) - pd.to_datetime(df["std_dt"])).dt.total_seconds()/60.0
    df["arr_delay_min"] = (pd.to_datetime(df["ata_dt"]) - pd.to_datetime(df["sta_dt"])).dt.total_seconds()/60.0

    # tidy names
    df = df.rename(columns={
        "Flight Number":"flight_number",
        "Aircraft":"aircraft"
    })

    keep = [
        "flight_number","Date","from_code","from_city","to_code","to_city","aircraft",
        "flight_time_min","std_dt","atd_dt","sta_dt","ata_dt","dep_delay_min","arr_delay_min"
    ]
    return df[keep].reset_index(drop=True)

def ingest_excel(db: Session, xlsx_path: str):
    xls = pd.ExcelFile(xlsx_path)
    frames = []
    for sheet in xls.sheet_names:
        frames.append(_clean(pd.read_excel(xlsx_path, sheet_name=sheet)))
    df = pd.concat(frames, ignore_index=True)

    # insert
    rows = []
    for _, r in df.iterrows():
        rows.append(Flight(
            flight_number=r["flight_number"],
            date=r["Date"],
            from_airport_code=r["from_code"],
            from_airport_city=r["from_city"],
            to_airport_code=r["to_code"],
            to_airport_city=r["to_city"],
            aircraft=r["aircraft"],
            flight_time_min=(None if pd.isna(r["flight_time_min"]) else float(r["flight_time_min"])),
            std=r["std_dt"], atd=r["atd_dt"],
            sta=r["sta_dt"], ata=r["ata_dt"],
            dep_delay_min=(None if pd.isna(r["dep_delay_min"]) else float(r["dep_delay_min"])),
            arr_delay_min=(None if pd.isna(r["arr_delay_min"]) else float(r["arr_delay_min"]))
        ))
    db.add_all(rows)
    db.commit()
    return len(rows)
