"""Load, profile, clean, validate, and export logistics shipment data."""
from pathlib import Path
import logging
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
DATA_DIR.mkdir(exist_ok=True)

logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")
log = logging.getLogger("logistics-cleaner")

def load_data(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, dtype=str)
    log.info("Loaded %d rows x %d columns", *df.shape)
    return df

def profile(df: pd.DataFrame, title: str) -> pd.DataFrame:
    report = pd.DataFrame({
        "missing": df.isna().sum(),
        "missing_%": (df.isna().mean() * 100).round(1),
        "unique": df.nunique()
    })
    log.info("%s | full-row duplicates: %d", title, df.duplicated().sum())
    return report

def remove_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    before = len(df)
    df = df.drop_duplicates().drop_duplicates(subset="shipment_id", keep="first")
    log.info("Duplicate rows/IDs removed: %d", before - len(df))
    return df

def standardise_text(df: pd.DataFrame) -> pd.DataFrame:
    for column in ["origin_city", "destination_city", "transport_mode", "status"]:
        df[column] = df[column].astype("string").str.strip().str.title()
    mode_map = {"Road Trck": "Road", "Ocean": "Sea"}
    df["transport_mode"] = df["transport_mode"].replace(mode_map)
    return df

def parse_dates(df: pd.DataFrame) -> pd.DataFrame:
    def parse_one(series: pd.Series) -> pd.Series:
        iso = pd.to_datetime(series, format="%Y-%m-%d", errors="coerce")
        day_first = pd.to_datetime(series, format="%d/%m/%Y", errors="coerce")
        return iso.fillna(day_first)
    for column in ["ship_date", "delivery_date"]:
        df[column] = parse_one(df[column])
    return df

def parse_numbers(df: pd.DataFrame) -> pd.DataFrame:
    for column in ["weight_kg", "distance_km", "freight_cost"]:
        cleaned = df[column].astype("string").str.replace(r"[^\d.\-]", "", regex=True)
        df[column] = pd.to_numeric(cleaned, errors="coerce")
    return df

def flag_and_fix_invalid(df: pd.DataFrame) -> pd.DataFrame:
    df.loc[df["weight_kg"] <= 0, "weight_kg"] = np.nan

    q1, q3 = df["distance_km"].quantile([0.25, 0.75])
    upper = q3 + 3 * (q3 - q1)
    df["distance_outlier_flag"] = df["distance_km"] > upper
    log.info("Distance outliers flagged: %d (upper fence %.1f km)",
             int(df["distance_outlier_flag"].sum()), upper)
    df.loc[df["distance_outlier_flag"], "distance_km"] = np.nan

    bad = df["delivery_date"] < df["ship_date"]
    df["date_swapped_flag"] = bad.fillna(False)
    df.loc[bad, ["ship_date", "delivery_date"]] = df.loc[
        bad, ["delivery_date", "ship_date"]
    ].to_numpy()
    log.info("Rows with delivery before shipment (swapped and flagged): %d",
             int(bad.sum()))
    return df

def impute(df: pd.DataFrame) -> pd.DataFrame:
    df["missing_dest_flag"] = df["destination_city"].isna()
    df["destination_city"] = df["destination_city"].fillna("Unknown")

    for column in ["weight_kg", "distance_km"]:
        medians = df.groupby("transport_mode")[column].transform("median")
        df[column] = df[column].fillna(medians)

    cost_per_km = (df["freight_cost"] / df["distance_km"]).replace(
        [np.inf, -np.inf], np.nan
    )
    mode_cost = cost_per_km.groupby(df["transport_mode"]).transform("median")
    df["freight_cost"] = df["freight_cost"].fillna(
        (df["distance_km"] * mode_cost).round(2)
    )

    transit = (df["delivery_date"] - df["ship_date"]).dt.days
    mode_transit = transit.groupby(df["transport_mode"]).transform("median")
    needs_delivery_date = df["delivery_date"].isna() & (df["status"] == "Delivered")
    df.loc[needs_delivery_date, "delivery_date"] = (
        df.loc[needs_delivery_date, "ship_date"]
        + pd.to_timedelta(mode_transit[needs_delivery_date], unit="D")
    )
    return df

def add_features(df: pd.DataFrame) -> pd.DataFrame:
    df["transit_days"] = (df["delivery_date"] - df["ship_date"]).dt.days
    df["cost_per_km"] = (df["freight_cost"] / df["distance_km"]).round(3)
    return df

def validate(df: pd.DataFrame) -> dict:
    checks = {
        "unique shipment IDs": df["shipment_id"].is_unique,
        "positive weights": (df["weight_kg"] > 0).all(),
        "non-negative freight cost": (df["freight_cost"] >= 0).all(),
        "shipment dates parsed": pd.api.types.is_datetime64_any_dtype(df["ship_date"]),
        "delivery not before shipment": (df["transit_days"].dropna() >= 0).all(),
        "valid transport modes": df["transport_mode"].isin(
            ["Road", "Rail", "Air", "Sea"]
        ).all(),
    }
    for name, passed in checks.items():
        log.info("CHECK %-32s %s", name, "PASS" if passed else "FAIL")
    if not all(checks.values()):
        raise ValueError("One or more validation checks failed.")
    return checks

def run(input_path: Path = DATA_DIR / "raw_shipments.csv",
        output_path: Path = DATA_DIR / "clean_shipments.csv"):
    if not input_path.exists():
        raise FileNotFoundError(
            f"{input_path} not found. Run `python src/make_data.py` first."
        )
    raw = load_data(input_path)
    print("\nRAW DATA PROFILE\n", profile(raw, "RAW").to_string())

    cleaned = (
        raw.copy()
        .pipe(remove_duplicates)
        .pipe(standardise_text)
        .pipe(parse_dates)
        .pipe(parse_numbers)
        .pipe(flag_and_fix_invalid)
        .pipe(impute)
        .pipe(add_features)
    )
    validate(cleaned)
    print("\nCLEANED DATA PROFILE\n", profile(cleaned, "CLEAN").to_string())
    cleaned.to_csv(output_path, index=False)
    log.info("Saved %s (%d rows)", output_path, len(cleaned))
    return raw, cleaned

if __name__ == "__main__":
    run()
