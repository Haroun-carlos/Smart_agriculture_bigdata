# Storage Design - Smart Agriculture Monitoring System

## Overview

This document details the storage architecture for the Smart Agriculture project, covering both **MongoDB** (NoSQL) and **HDFS** (distributed file system) storage designs.

---

## MongoDB Schema Design

### Database: `agri_db`

MongoDB is chosen for its flexible schema, fast queries, and excellent support for JSON documents.

---

### Collection 1: `sensor_data`

**Purpose**: Store raw sensor readings (backup/archival)

**Sample Document**:

```json
{
  "_id": ObjectId("65a1b2c3d4e5f6g7h8i9j0k1"),
  "sensor_id": "SN-247",
  "gateway_id": "GW-001",
  "timestamp": ISODate("2026-01-12T17:30:00Z"),
  "plant_type": "Tomato",
  "location": {
    "type": "Point",
    "coordinates": [-7.5898, 33.5731]
  },
  "measurements": {
    "soil_moisture": 45.2,
    "temperature": 24.5,
    "humidity": 68.3,
    "ph_level": 6.8
  },
  "disease_info": {
    "detected": "Healthy",
    "confidence": 0.95
  },
  "batch_id": "batch_20260112_12"
}
```

**Indexes**:

- `timestamp` (descending) - for time-range queries
- `plant_type` - for filtering by crop
- `sensor_id` - for device tracking
- Geospatial index on `location` - for spatial queries

**Retention Policy**: 1 year (older data archived to HDFS)

---

### Collection 2: `crop_stats`

**Purpose**: Aggregated statistics by plant type (output from Spark)

**Sample Document**:

```json
{
  "_id": ObjectId("65a1b2c3d4e5f6g7h8i9j0k2"),
  "plant_type": "Tomato",
  "date": ISODate("2026-01-12T00:00:00Z"),
  "statistics": {
    "avg_humidity": 67.8,
    "avg_temp": 24.3,
    "avg_soil_moisture": 43.6,
    "avg_ph": 6.7,
    "min_temp": 18.2,
    "max_temp": 31.5
  },
  "sample_count": 1247,
  "computed_at": ISODate("2026-01-12T18:00:00Z")
}
```

**Indexes**:

- Compound index: `{plant_type: 1, date: -1}`

---

### Collection 3: `disease_alerts`

**Purpose**: Detected diseases and health risks

**Sample Document**:

```json
{
  "_id": ObjectId("65a1b2c3d4e5f6g7h8i9j0k3"),
  "alert_id": "ALERT-2026-001",
  "timestamp": ISODate("2026-01-12T14:25:00Z"),
  "plant_type": "Tomato",
  "disease_name": "Early Blight",
  "severity": "Medium",
  "affected_areas": ["Field-A", "Field-B"],
  "conditions": {
    "humidity": 78.5,
    "temperature": 26.3,
    "soil_moisture": 55.2
  },
  "frequency": 23,
  "recommendation_id": "REC-2026-001",
  "status": "Active"
}
```

**Indexes**:

- `timestamp` (descending)
- `plant_type`
- `status` - for filtering active vs resolved alerts

---

### Collection 4: `recommendations`

**Purpose**: Automated intervention suggestions

**Sample Document**:

```json
{
  "_id": ObjectId("65a1b2c3d4e5f6g7h8i9j0k4"),
  "recommendation_id": "REC-2026-001",
  "created_at": ISODate("2026-01-12T14:30:00Z"),
  "plant_type": "Tomato",
  "issue": "Early Blight Risk",
  "actions": [
    {
      "type": "Treatment",
      "description": "Apply fungicide spray (Chlorothalonil)",
      "priority": "High",
      "estimated_cost": 150.00
    },
    {
      "type": "Irrigation",
      "description": "Reduce watering frequency to lower humidity",
      "priority": "Medium"
    },
    {
      "type": "Monitoring",
      "description": "Increase inspection frequency to daily",
      "priority": "High"
    }
  ],
  "affected_fields": ["Field-A", "Field-B"],
  "expected_outcome": "Prevent disease spread within 7 days",
  "status": "Pending"
}
```

**Indexes**:

- `created_at` (descending)
- `status`
- `plant_type`

---

### Collection 5: `anomaly_reports`

**Purpose**: Detected anomalies in sensor readings

**Sample Document**:

```json
{
  "_id": ObjectId("65a1b2c3d4e5f6g7h8i9j0k5"),
  "detected_at": ISODate("2026-01-12T16:45:00Z"),
  "sensor_id": "SN-158",
  "plant_type": "Potato",
  "anomaly_type": "Low Soil Moisture",
  "value": 12.3,
  "expected_range": {"min": 30, "max": 60},
  "deviation": -17.7,
  "severity": "Critical",
  "potential_impact": "Water stress, reduced yield",
  "auto_alert_sent": true
}
```

---

## HDFS Storage Design

### Directory Structure

```
/agri/
├── raw/                                    # Raw sensor data archive
│   ├── year=2026/
│   │   ├── month=01/
│   │   │   ├── day=12/
│   │   │   │   ├── sensor_batch_06.json
│   │   │   │   ├── sensor_batch_12.json
│   │   │   │   └── sensor_batch_18.json
│   │   │   └── day=13/
│   │   └── month=02/
│   └── year=2025/
│
├── processed/                              # Spark output
│   ├── daily_stats/
│   │   ├── plant_type=Tomato/
│   │   │   └── date=2026-01-12/
│   │   │       └── stats.parquet
│   │   ├── plant_type=Potato/
│   │   └── plant_type=Corn/
│   │
│   ├── disease_frequency/
│   │   └── date=2026-01-12/
│   │       ├── disease_counts.csv
│   │       └── disease_by_plant.csv
│   │
│   └── correlations/
│       └── humidity_disease_correlation.csv
│
├── metadata/                               # Reference data
│   ├── plant_disease_catalog.json
│   └── sensor_registry.json
│
└── reports/                                # Generated reports
    ├── weekly/
    └── monthly/
```

---

### Partitioning Strategy

#### Time-Based Partitioning (Hive-style)

```
year=YYYY/month=MM/day=DD/
```

**Benefits**:

- Efficient time-range queries
- Easy data lifecycle management
- Automatic partition pruning

#### Plant-Type Partitioning

```
plant_type=Tomato/date=YYYY-MM-DD/
```

**Benefits**:

- Fast filtering by crop type
- Parallel processing per plant
- Logical data organization

---

### File Formats

| Data Type            | Format  | Reason                                |
| -------------------- | ------- | ------------------------------------- |
| Raw sensor data      | JSON    | Human-readable, flexible schema       |
| Processed statistics | Parquet | Columnar, compressed, Spark-optimized |
| Reports              | CSV     | Universal compatibility               |

---

## Local Filesystem Simulation (For This Project)

Since deploying a full Hadoop cluster is beyond the scope, we simulate HDFS using the local filesystem with the same structure:

**Mapping**:

- HDFS `/agri/` → Local `data_lake/`
- HDFS operations → Python file I/O
- Partitions → Directory structure

**Implementation**:

```python
# Simulated HDFS write
def write_to_hdfs(data, path):
    """Simulate HDFS write using local filesystem"""
    local_path = path.replace("/agri/", "data_lake/")
    os.makedirs(os.path.dirname(local_path), exist_ok=True)
    with open(local_path, 'w') as f:
        json.dump(data, f)
```

---

## Data Partitioning Examples

### Example 1: Daily Statistics

```
data_lake/processed/daily_stats/plant_type=Tomato/date=2026-01-12/stats.json
```

### Example 2: Raw Batch Archive

```
data_lake/raw/year=2026/month=01/day=12/sensor_batch_12.json
```

---

## Sample MongoDB Queries

### Query 1: Get Today's Crop Statistics

```javascript
db.crop_stats
  .find({
    date: ISODate("2026-01-12T00:00:00Z"),
  })
  .sort({ plant_type: 1 });
```

### Query 2: Active Disease Alerts for Tomatoes

```javascript
db.disease_alerts
  .find({
    plant_type: "Tomato",
    status: "Active",
  })
  .sort({ timestamp: -1 });
```

### Query 3: All Recommendations for a Specific Alert

```javascript
db.recommendations.find({
  recommendation_id: "REC-2026-001",
});
```

### Query 4: Anomalies in Last 24 Hours

```javascript
db.anomaly_reports.find({
  detected_at: {
    $gte: ISODate("2026-01-11T17:00:00Z"),
  },
  severity: "Critical",
});
```

---

## Storage Sizing Estimates

### Assumptions

- 100 sensors
- 1 reading per sensor every 15 minutes
- 9,600 readings/day = ~19.2 MB/day (JSON)

### Projections

| Period  | Raw Data (JSON) | Processed (Parquet) | MongoDB (with indexes) |
| ------- | --------------- | ------------------- | ---------------------- |
| 1 Day   | 19.2 MB         | ~5 MB               | ~8 MB                  |
| 1 Month | 576 MB          | 150 MB              | 240 MB                 |
| 1 Year  | 7 GB            | 1.8 GB              | 2.9 GB                 |

---

## Data Lifecycle Management

1. **Hot Data** (0-7 days): MongoDB + HDFS raw
2. **Warm Data** (8-90 days): MongoDB aggregates only, HDFS raw
3. **Cold Data** (> 90 days): HDFS archive only, MongoDB purged

---

## Backup Strategy

- **MongoDB**: Daily automated dumps to `/backups/mongodb/`
- **HDFS**: Replication factor = 3 (in production)
- **Local Simulation**: Git-ignored `mongo_data/` directory with Docker volumes

---

> [!TIP]
> Use MongoDB Compass to visually explore collections and validate document structures during development.

> [!IMPORTANT]
> The partitioning strategy enables efficient Spark reads. Always use partition pruning in queries: `df.filter(col("plant_type") == "Tomato")`
