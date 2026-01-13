# Business Use Cases - Smart Agriculture Monitoring System

## Overview

This document outlines practical business scenarios where the Smart Agriculture Big Data system provides value to farmers, agricultural managers, and researchers.

---

## Use Case 1: Early Disease Outbreak Detection

### Objective

Detect and alert farmers about potential disease outbreaks before they spread across entire fields, minimizing crop losses.

### Actors

- **Primary**: Farm Manager, Field Operators
- **Secondary**: Agricultural Consultants

### Scenario

**Background**: A tomato farm has 500 plants monitored by soil and atmospheric sensors, plus periodic leaf image analysis.

**Problem**: Early Blight disease starts appearing on a few plants in Field-A.

**System Response**:

1. **Data Collection** (Day 1-3)

   - Sensors detect increased humidity (>75%) in Field-A
   - Temperature readings show favorable conditions for fungal growth (22-26°C)
   - Disease detection sensors/images flag 5 plants with spots

2. **Batch Processing** (Day 3 - Evening)

   - Spark pipeline processes 72 hours of sensor data
   - Disease frequency analysis identifies pattern:
     ```
     Plant Type: Tomato
     Disease: Early Blight
     Affected Count: 5 plants
     Conditions: High humidity + Moderate temp
     Risk Score: 7.8/10 (High)
     ```

3. **Alert Generation** (Day 3 - Night)

   - System writes to `disease_alerts` collection in MongoDB
   - Alert severity: **Medium → High** (trending upward)
   - Prediction: 15-20 more plants at risk within 7 days

4. **Recommendation Engine** (Automated)

   ```json
   {
     "actions": [
       "Apply Chlorothalonil fungicide spray within 24h",
       "Reduce irrigation in Field-A by 30%",
       "Remove and dispose of 5 infected plants",
       "Increase monitoring to daily inspections"
     ],
     "estimated_cost": "$180",
     "expected_outcome": "Contain spread to <2% of crop"
   }
   ```

5. **Farmer Action** (Day 4)
   - Receives dashboard alert
   - Reviews recommendations
   - Implements treatment plan

### Outcome

- **Without System**: Disease spreads to 30-40% of crop → $15,000 loss
- **With System**: Disease contained to <5% → $1,200 loss + $180 treatment = **$13,620 saved**

### Technical Implementation

**Spark Query**:

```python
# Detect disease frequency spike
disease_df = df.filter(col("disease_detected") != "Healthy") \
  .groupBy("plant_type", "disease_detected") \
  .agg(
    count("*").alias("occurrence_count"),
    avg("humidity").alias("avg_humidity"),
    avg("temperature").alias("avg_temp")
  ) \
  .filter(col("occurrence_count") > 5)  # Threshold
```

**MongoDB Alert Document**:

```javascript
{
  "plant_type": "Tomato",
  "disease_name": "Early Blight",
  "severity": "High",
  "frequency": 5,
  "conditions": {"humidity": 76.3, "temperature": 24.1},
  "recommendation_id": "REC-2026-045"
}
```

---

## Use Case 2: Irrigation Optimization

### Objective

Recommend precise irrigation schedules based on real-time soil conditions, reducing water waste and preventing over/under-watering.

### Actors

- **Primary**: Irrigation Managers
- **Secondary**: Water Resource Planners, Sustainability Officers

### Scenario

**Background**: Corn farm with automated irrigation system, 200 sensors across 50 hectares.

**Problem**: Manual irrigation schedules don't account for micro-variations in soil moisture across fields.

**System Response**:

1. **Data Collection** (Continuous)

   - Soil moisture readings every 15 minutes
   - Weather data integration (rainfall, evapotranspiration)

2. **Batch Analysis** (Every 6 hours)

   - Identify zones with low soil moisture (<30%)
   - Detect zones with oversaturation (>70%)
   - Calculate average moisture by field section

3. **Anomaly Detection**

   ```
   Field Section: North-East Quadrant
   Soil Moisture: 18.3% (Expected: 35-50%)
   Status: CRITICAL - Water Stress Detected
   ```

4. **Recommendation**

   ```json
   {
     "field": "North-East Quadrant",
     "action": "Irrigation",
     "description": "Apply 25mm water within 12 hours",
     "priority": "High",
     "reason": "Soil moisture below critical threshold (18.3%)",
     "expected_result": "Restore to 40-45% moisture"
   }
   ```

5. **Automated Execution** (Optional)
   - System can trigger irrigation valves automatically
   - Or send alert to operator for manual activation

### Outcome

- **Water Savings**: 30% reduction (from 500,000L/day → 350,000L/day)
- **Yield Improvement**: +12% due to optimal moisture levels
- **Cost Savings**: $4,500/month in water costs

### Technical Implementation

**Spark Anomaly Detection**:

```python
# Flag low moisture zones
anomalies = df.filter(
  (col("soil_moisture") < 30) | (col("soil_moisture") > 70)
).select(
  "sensor_id", "plant_type", "soil_moisture", "location"
)

# Write to anomaly_reports collection
anomalies.write.format("mongodb") \
  .option("collection", "anomaly_reports") \
  .mode("append").save()
```

---

## Use Case 3: Historical Yield Analysis & Predictive Modeling

### Objective

Enable agricultural researchers to analyze historical data to understand factors influencing crop yields and train ML models for yield prediction.

### Actors

- **Primary**: Agricultural Researchers, Data Scientists
- **Secondary**: Farm Consultants, Government Agencies

### Scenario

**Background**: University research team studying potato yields across multiple seasons.

**Problem**: Unknown correlation between environmental factors and final yield.

**System Response**:

1. **Data Access** (Researchers)

   - Query MongoDB for 2 years of historical data
   - Extract from HDFS:
     - Daily statistics by plant type
     - Disease occurrence records
     - Weather correlations

2. **Analysis Performed** (Spark + Python)

   ```python
   # Load historical data
   df = spark.read.format("mongodb") \
     .option("database", "agri_db") \
     .option("collection", "crop_stats") \
     .load()

   # Calculate correlations
   correlation_matrix = df.select(
     "avg_humidity", "avg_temp", "avg_soil_moisture",
     "avg_ph", "yield_kg_per_hectare"
   ).toPandas().corr()
   ```

3. **Findings**

   - **Strong Positive Correlation** (+0.78): Soil moisture & yield
   - **Moderate Negative Correlation** (-0.54): High temps (>32°C) & yield
   - **Disease Impact**: Early Blight reduces yield by avg 18%

4. **Predictive Model Training**

   - Use Spark MLlib to train Random Forest model
   - Features: moisture, temp, humidity, pH, disease history
   - Target: yield_kg_per_hectare
   - Accuracy: 87% (R² = 0.85)

5. **Deployment**
   - Model deployed to predict yields 30 days in advance
   - Helps farmers plan harvest logistics and sales

### Outcome

- **Research Publication**: 3 peer-reviewed papers
- **Farmer Benefit**: Better market timing → +$8,000/season
- **Agricultural Policy**: Data-driven subsidy allocation

### Technical Implementation

**Historical Query (MongoDB)**:

```javascript
db.crop_stats.aggregate([
  {
    $match: {
      date: {
        $gte: ISODate("2024-01-01"),
        $lt: ISODate("2026-01-01"),
      },
    },
  },
  {
    $group: {
      _id: "$plant_type",
      avg_yield: { $avg: "$yield_kg_per_hectare" },
      avg_moisture: { $avg: "$statistics.avg_soil_moisture" },
      disease_frequency: { $sum: "$disease_count" },
    },
  },
]);
```

---

## Use Case 4: Disease Progression Tracking Over Time

### Objective

Track how specific diseases evolve across seasons to identify patterns and improve prevention strategies.

### Scenario

**Question**: "When is Grape Black Rot most likely to occur?"

**Analysis**:

1. Query 3 years of disease data
2. Group by month and environmental conditions
3. Identify peak occurrence: **June-July, when humidity >80% and temp 24-28°C**

**Action**:

- Schedule preventive fungicide application in May
- Reduce irrigation in June to lower humidity

**Result**: 60% reduction in Black Rot incidence

---

## Use Case 5: Multi-Field Comparison & Benchmarking

### Objective

Compare performance across different fields to identify best practices.

### Scenario

**Farmer has 3 fields**:

- Field A: Avg yield = 45 tons/hectare
- Field B: Avg yield = 38 tons/hectare
- Field C: Avg yield = 52 tons/hectare

**Analysis**:

```
Field C has:
- Better pH levels (6.5-7.0 vs 6.0-6.3)
- More consistent soil moisture (40-50% vs 30-60% variation)
- Lower disease frequency (2 vs 8 and 5)
```

**Action**: Apply Field C's practices to Fields A & B

**Result**: +15% yield improvement projected

---

## Summary of Business Value

| Use Case                    | Primary Benefit        | Estimated ROI  |
| --------------------------- | ---------------------- | -------------- |
| **Disease Detection**       | Crop loss prevention   | $13,600/season |
| **Irrigation Optimization** | Water & cost savings   | $4,500/month   |
| **Yield Prediction**        | Better market timing   | $8,000/season  |
| **Disease Tracking**        | Preventive strategies  | 60% reduction  |
| **Benchmarking**            | Best practice adoption | +15% yield     |

**Total Annual Value**: ~$80,000 for a mid-sized farm (50 hectares)

---

## Stakeholder Benefits

### Farmers

- Reduced losses from disease and water stress
- Data-driven decision making
- Automated alerts and recommendations

### Researchers

- Access to large-scale agricultural datasets
- Ability to train ML models
- Publication opportunities

### Agricultural Consultants

- Evidence-based recommendations
- Performance tracking across clients
- Benchmarking capabilities

### Government/Policy Makers

- Regional agricultural health monitoring
- Subsidy allocation optimization
- Food security planning

---

> [!NOTE]
> These use cases demonstrate how batch Big Data analytics can transform traditional agriculture into a data-driven, predictive industry.
