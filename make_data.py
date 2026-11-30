"""Generate a synthetic logistics shipment dataset with known data-quality issues."""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
DATA_DIR.mkdir(exist_ok=True)

def make_data(output_path: Path = DATA_DIR / "raw_shipments.csv") -> pd.DataFrame:
    rng = np.random.default_rng(42)
    n = 5000
    cities = ["Mumbai", "Delhi", "Bengaluru", "Chennai", "Kolkata",
              "Hyderabad", "Pune", "Ahmedabad"]
    modes = ["Road", "Rail", "Air", "Sea"]
    statuses = ["Delivered", "In Transit", "Delayed", "Cancelled"]

    start = pd.Timestamp("2025-01-01")
    ship = start + pd.to_timedelta(rng.integers(0, 365, n), unit="D")
    distance = rng.gamma(4, 300, n).round(1)
    transit = (distance / rng.uniform(300, 700, n)).round(0).astype(int) + 1
    delivery = ship + pd.to_timedelta(transit + rng.integers(0, 3, n), unit="D")

    df = pd.DataFrame({
        "shipment_id": [f"SHP{100000+i}" for i in range(n)],
        "origin_city": rng.choice(cities, n),
        "destination_city": rng.choice(cities, n),
        "transport_mode": rng.choice(modes, n, p=[.60, .15, .10, .15]),
        "ship_date": ship,
        "delivery_date": delivery,
        "distance_km": distance,
        "weight_kg": rng.gamma(3, 120, n).round(1),
        "freight_cost": (distance * rng.uniform(1.5, 4, n)).round(2),
        "status": rng.choice(statuses, n, p=[.70, .12, .13, .05]),
    })

    # Inconsistent text values
    idx = rng.choice(n, 400, replace=False)
    df.loc[idx, "origin_city"] = df.loc[idx, "origin_city"].str.upper()
    idx = rng.choice(n, 300, replace=False)
    df.loc[idx, "destination_city"] = " " + df.loc[idx, "destination_city"].str.lower() + " "
    idx = rng.choice(n, 200, replace=False)
    df.loc[idx, "transport_mode"] = df.loc[idx, "transport_mode"].replace(
        {"Road": "road trck", "Air": "AIR", "Sea": "Ocean"}
    )

    # Mixed date formats
    df["ship_date"] = df["ship_date"].dt.strftime("%Y-%m-%d")
    df["delivery_date"] = df["delivery_date"].dt.strftime("%Y-%m-%d")
    idx = rng.choice(n, 500, replace=False)
    df.loc[idx, "ship_date"] = pd.to_datetime(df.loc[idx, "ship_date"]).dt.strftime("%d/%m/%Y")
    idx = rng.choice(n, 400, replace=False)
    df.loc[idx, "delivery_date"] = pd.to_datetime(df.loc[idx, "delivery_date"]).dt.strftime("%d/%m/%Y")

    # Numeric values stored as text
    df["freight_cost"] = df["freight_cost"].astype(object)
    idx = rng.choice(n, 250, replace=False)
    df.loc[idx, "freight_cost"] = "Rs " + df.loc[idx, "freight_cost"].astype(str)
    df["weight_kg"] = df["weight_kg"].astype(object)
    idx = rng.choice(n, 150, replace=False)
    df.loc[idx, "weight_kg"] = df.loc[idx, "weight_kg"].astype(str) + " kg"

    # Missing values
    for column, count in [
        ("weight_kg", 300), ("distance_km", 250), ("freight_cost", 200),
        ("delivery_date", 350), ("destination_city", 100)
    ]:
        df.loc[rng.choice(n, count, replace=False), column] = np.nan

    # Invalid values and logical date errors
    df.loc[rng.choice(n, 15, replace=False), "weight_kg"] = -50
    df.loc[rng.choice(n, 10, replace=False), "distance_km"] = 99999

    iso_rows = df[
        df["ship_date"].str.match(r"\d{4}-", na=False)
        & df["delivery_date"].fillna("").str.match(r"\d{4}-")
    ]
    bad_idx = iso_rows.sample(40, random_state=3).index
    df.loc[bad_idx, ["ship_date", "delivery_date"]] = df.loc[
        bad_idx, ["delivery_date", "ship_date"]
    ].to_numpy()

    # Add 180 duplicate rows
    df = pd.concat([df, df.sample(180, random_state=1)], ignore_index=True)
    df.to_csv(output_path, index=False)
    print(f"Saved {output_path} ({len(df):,} rows)")
    return df

if __name__ == "__main__":
    make_data()
