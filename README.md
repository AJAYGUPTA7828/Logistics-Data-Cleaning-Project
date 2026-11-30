# Logistics Data Collection and Cleaning Project

**Author:** Ajay Gupta  
**Internship:** Logistics Data Science Analyst Internship – YuvaIntern  
**Intern ID:** AJAYGU2356

## Project overview

This project demonstrates a repeatable Python workflow for preparing shipment data for logistics analysis. It covers:

- Loading and profiling shipment records
- Removing duplicate shipment records
- Standardising city names, transport modes, and status labels
- Parsing mixed date formats and numeric values stored as text
- Flagging outliers and correcting selected logical date errors
- Handling missing values with column-specific rules
- Creating transit-time and cost-per-kilometre features
- Validating the cleaned output and exporting CSV files
- Creating basic before/after visualisations

## Important data note

The accompanying dataset is **synthetic demonstration data**, not a downloaded public dataset and not real customer or shipment records. The report reviews public dataset sources (DataCo, Olist, NYC TLC, and US BTS), but explains that they could not be downloaded in the environment used to prepare the report. The generator intentionally introduces common data-quality issues so the cleaning workflow can be demonstrated and tested.

## Repository structure

```text
Logistics-Data-Cleaning-Project/
├── data/
│   ├── raw_shipments.csv
│   └── clean_shipments.csv
├── reports/
│   └── Logistics_Data_Cleaning_Report.docx
├── src/
│   ├── make_data.py
│   ├── cleaning_pipeline.py
│   └── visualize_results.py
├── .gitignore
├── README.md
└── requirements.txt
```

## Requirements

- Python 3.9 or newer
- pandas
- NumPy
- matplotlib

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the project

Run these commands from the repository root:

```bash
python src/make_data.py
python src/cleaning_pipeline.py
python src/visualize_results.py
```

The scripts write the raw and cleaned CSV files to `data/` and charts to `reports/`.

## Expected demonstration results

With the fixed random seed in the generator, the demonstration starts with 5,180 rows (5,000 generated shipment IDs plus 180 duplicate rows). The cleaning pipeline removes duplicate shipment IDs and exports 5,000 rows. It also standardises labels, parses dates and numeric fields, flags distance outliers, handles missing values, and checks business rules before export.

Exact counts for imputed values and flagged outliers are data- and rule-dependent; use the console output and generated charts as the run evidence.

## Data dictionary

| Column | Meaning |
|---|---|
| `shipment_id` | Unique shipment identifier |
| `origin_city` | Shipment origin city |
| `destination_city` | Shipment destination city |
| `transport_mode` | Road, Rail, Air, or Sea |
| `ship_date` | Shipment/dispatch date |
| `delivery_date` | Delivery date; may remain blank for non-delivered shipments |
| `distance_km` | Shipment distance in kilometres |
| `weight_kg` | Shipment weight in kilograms |
| `freight_cost` | Freight cost in rupees |
| `status` | Shipment status |
| `distance_outlier_flag` | Indicates a distance value flagged by the outlier rule |
| `date_swapped_flag` | Indicates a delivery-before-shipment date pair that was swapped |
| `missing_dest_flag` | Indicates a missing destination before filling |
| `transit_days` | Derived transit duration in days |
| `cost_per_km` | Derived freight cost per kilometre |

## Cleaning decisions

1. Remove exact duplicate rows and repeated `shipment_id` values.
2. Trim text and standardise category capitalisation and known transport-mode synonyms.
3. Parse ISO (`YYYY-MM-DD`) and day-first (`DD/MM/YYYY`) dates explicitly.
4. Convert weights, distances, and freight costs to numeric values.
5. Treat non-positive weights as missing; flag distance outliers before setting them missing.
6. Swap and flag records where delivery date precedes shipment date. This is a demonstration assumption and should be verified against source systems in production.
7. Fill missing destination with `Unknown`; fill weight and distance with transport-mode medians; estimate freight cost from distance and the mode-specific median cost per kilometre.
8. Keep missing delivery dates for shipments that are not marked `Delivered`.
9. Run validation checks before exporting.

## Limitations and responsible use

- Synthetic data is useful for demonstrating known defects, but it cannot represent every issue found in live logistics systems.
- Median imputation can reduce natural variation.
- Outlier rules can flag legitimate long-distance shipments; review flags with domain experts.
- The date-swap rule is an assumption for this demonstration, not a universal correction rule.
- Do not commit private customer data, credentials, API keys, or confidential company records to a public repository.

## GitHub upload

1. Create a new GitHub repository named `Logistics-Data-Cleaning-Project`.
2. Keep it **Public** only if you are comfortable sharing the report and code. Otherwise choose **Private**.
3. Upload the files and folders from this project (or upload the ZIP and extract it locally first).
4. Check that `README.md` is visible on the repository home page.
5. Add the repository URL to your internship submission only after confirming the files are uploaded.

## Author

**Ajay Gupta**  
Intern ID: **AJAYGU2356**
