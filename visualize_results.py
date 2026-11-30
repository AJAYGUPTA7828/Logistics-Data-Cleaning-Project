"""Create simple raw-vs-cleaned charts for the project report."""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
REPORTS = ROOT / "reports"
REPORTS.mkdir(exist_ok=True)

def main():
    raw_path = DATA / "raw_shipments.csv"
    clean_path = DATA / "clean_shipments.csv"
    if not raw_path.exists() or not clean_path.exists():
        raise FileNotFoundError("Run make_data.py and cleaning_pipeline.py first.")

    raw = pd.read_csv(raw_path)
    clean = pd.read_csv(clean_path)

    columns = ["destination_city", "delivery_date", "distance_km",
               "weight_kg", "freight_cost"]
    raw_missing = raw[columns].isna().sum()
    clean_missing = clean[columns].isna().sum()

    ax = pd.DataFrame({"Raw": raw_missing, "Cleaned": clean_missing}).plot(
        kind="bar", figsize=(10, 5), rot=20
    )
    ax.set_title("Missing values before and after cleaning")
    ax.set_ylabel("Number of missing values")
    ax.set_xlabel("Column")
    plt.tight_layout()
    plt.savefig(REPORTS / "missing_values_before_after.png", dpi=160)
    plt.close()

    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    raw["transport_mode"].astype(str).value_counts().plot(kind="bar", ax=axes[0])
    clean["transport_mode"].astype(str).value_counts().plot(kind="bar", ax=axes[1])
    axes[0].set_title("Raw transport-mode labels")
    axes[1].set_title("Cleaned transport-mode labels")
    for axis in axes:
        axis.set_xlabel("Transport mode")
        axis.set_ylabel("Shipment rows")
        axis.tick_params(axis="x", rotation=35)
    plt.tight_layout()
    plt.savefig(REPORTS / "transport_modes_before_after.png", dpi=160)
    plt.close()
    print(f"Charts saved in {REPORTS}")

if __name__ == "__main__":
    main()
