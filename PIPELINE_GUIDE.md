# Smart Agriculture Data Pipeline

This document details the **technical implementation** of the data pipeline, from sensor simulation to Spark batch processing.

---

## 🏗️ Architecture Overview

The pipeline implements a **Batch Big Data Architecture** using the following components:

- **Ingestion**: Python scripts generating JSON batches at edge gateways
- **Storage**: Data Lake (local file system) and MongoDB (NoSQL)
- **Processing**: Apache Spark 3.5.0 (PySpark)
- **Orchestration**: Docker Compose

---

## 1. Data Ingestion (`ingest_data.py`)

The ingestion layer simulates IoT edge gateways collecting data from fields.

### Data Generation Logic

- **Sensors**: Simulates temperature, humidity, soil moisture, pH, and light intensity.
- **Disease Simulation**: Uses probabilistic models based on **PlantVillage** metadata.
  - _Example_: High humidity (>80%) + Warm temp (20-25°C) increases probability of "Late Blight" in Tomatoes.
- **Batching**: Generates JSON files containing 100+ readings.

### Output Format

Files are stored in `data_lake/raw/` as `sensor_batch_YYYYMMDD_HH.json`:

```json
{
  "sensor_id": "SN-247",
  "plant_type": "Tomato",
  "measurements": {
    "soil_moisture": 45.2,
    "temperature": 24.5,
    "humidity": 68.3,
    "ph_level": 6.8
  },
  "disease_info": {
    "detected": "Healthy",
    "confidence": 0.95
  }
}
```

---

## 2. Spark Processing Pipeline (`scripts/pipeline.py`)

The core analytics are performed by a PySpark job structured in **8 distinct steps**.

### Step 1: Ingestion & Flattening

- Reads all JSON files from `data_lake/raw/*.json` using `multiline=true`.
- Flattens the nested JSON structure (e.g., `measurements.soil_moisture` → `soil_moisture`) into a tabular DataFrame.

### Step 2: Data Quality & Cleaning

- **Validation**: Filters out invalid sensor readings.
  - Soil Moisture: 0-100%
  - pH Level: 4-9
  - Temperature: -10°C to 50°C
- **Null Checks**: Drops records with missing critical data.

### Step 3: Statistical Aggregations

- Groups data by `plant_type`.
- Calculates:
  - Average/Min/Max for Temperature & Humidity
  - Standard Deviation of Soil Moisture
- **Output**: Writes to MongoDB collection `crop_stats`.

### Step 4: Disease Frequency Analysis

- Filters for non-healthy plants.
- Aggregates by `plant_type` and `disease_detected`.
- Correlates disease occurrences with average environmental conditions.
- **Output**: Writes to MongoDB collection `disease_frequency`.

### Step 5: Anomaly Detection

- Rules-based detection engine identifies outliers:
  - **Heat Stress**: Temp > 35°C
  - **Oversaturation**: Moisture > 75%
  - **Critical Dryness**: Moisture < 25%
  - **pH Imbalance**: pH < 5.5 or pH > 7.8
- **Output**: Writes to MongoDB collection `anomaly_reports`.

### Step 6: Disease Risk Alerts

- Identifies emerging outbreaks.
- **Logic**: Triggers alert if a specific disease appears >3 times in the same field.
- **Severity Classification**:
  - High: >10 cases
  - Medium: >5 cases
  - Low: >3 cases
- **Output**: Writes to MongoDB collection `disease_alerts`.

### Step 7: Correlation Analysis

- Categorizes raw data into bands (e.g., "High Humidity", "Cool Temp").
- Calculates **Disease Rate %** for each environmental combination.
- _Goal_: Identify which conditions most strongly correlate with disease outbreaks.

### Step 8: Data Export

- Exports processed results to the Data Lake (`data_lake/processed/`) as CSV files for archival or external use.

---

## 3. Data Storage Schema

The pipeline populates the **MongoDB** `agri_db` database:

| Collection          | Description                 | Usage                      |
| :------------------ | :-------------------------- | :------------------------- |
| `crop_stats`        | Aggregated metrics per crop | Dashboard Bar Charts       |
| `disease_frequency` | Counts of disease types     | Top Disease Chart          |
| `anomaly_reports`   | Individual defect readings  | Anomaly Distribution Chart |
| `disease_alerts`    | Grouped outbreaks by field  | Active Alerts List         |

---

## 4. Execution Flow

To run the full pipeline manually:

```bash
# 1. Generate new data batch
python ingest_data.py

# 2. Submit Spark job to cluster
docker exec -it spark-master /opt/spark/bin/spark-submit \
  --packages org.mongodb.spark:mongo-spark-connector_2.12:10.3.0 \
  /opt/spark/scripts/pipeline.py
```

_Note: The web dashboard automates these commands via the "Generate Data" and "Run Spark" buttons._
