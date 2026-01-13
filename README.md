# Smart Agriculture Monitoring System

A comprehensive **Big Data architecture** for agricultural IoT sensor monitoring, disease detection, and data-driven analytics using **Hadoop/Spark** and **MongoDB**.

---

## 🚀 Quick Start (The Easy Way)

This project now features a fully integrated **Web Dashboard** to manage the entire pipeline.

### 1. Start Infrastructure

```bash
docker-compose up -d
```

### 2. Launch Dashboard

```bash
python web_dashboard.py
```

Then open **[http://127.0.0.1:5000](http://127.0.0.1:5000)** in your browser.

### 3. Workflow

Use the buttons in the dashboard sidebar:

1.  **Generate Data**: specifices realistic sensor readings with disease patterns.
2.  **Run Pipeline**: triggers the Spark Batch Processing job (ETL + Analytics).
3.  **Analytics**: visualizes crop statistics, disease alerts, and anomalies.

---

## 🏗️ Architecture

```text
┌─────────────────────────────────────────────────────────────┐
│  Data Sources (Sensors + PlantVillage Dataset)              │
└─────────────────┬───────────────────────────────────────────┘
                  │
┌─────────────────▼───────────────────────────────────────────┐
│  Edge Gateways (Data aggregation & JSON normalization)      │
└─────────────────┬───────────────────────────────────────────┘
                  │
┌─────────────────▼───────────────────────────────────────────┐
│  Data Lake (HDFS/Local) - Raw & Processed Zones             │
└─────────────────┬───────────────────────────────────────────┘
                  │
┌─────────────────▼───────────────────────────────────────────┐
│  Spark Cluster (Analytics, Disease Detection, Anomalies)    │
└─────────────────┬───────────────────────────────────────────┘
                  │
┌─────────────────▼───────────────────────────────────────────┐
│  MongoDB (crop_stats, disease_alerts, anomaly_reports)      │
└─────────────────┬───────────────────────────────────────────┘
                  │
┌─────────────────▼───────────────────────────────────────────┐
│  Dashboard (Visualizations & Reports)                       │
└─────────────────────────────────────────────────────────────┘
```

## 🌟 Project Explanation

This project demonstrates a **complete end-to-end Big Data pipeline** for Smart Agriculture, designed to bridge the gap between raw IoT sensor data and actionable farming insights.

The system simulates a realistic IoT environment where data form soil and atmospheric sensors is:

1.  **Ingested** via edge gateways into a Data Lake.
2.  **Processed** using **Apache Spark** for high-performance batch analytics.
3.  **Stored** in **MongoDB** for flexible, rapid retrieval.
4.  **Visualized** on this interactive dashboard.

Unlike simple monitoring apps, this architecture is built to scale, handling the "Volume, Velocity, and Variety" of Big Data to detect crop diseases and environmental anomalies in real-time.

## 💡 Key Technical Strengths

This system is engineered for **reliability and scalability**:

### 1. Robust Data Pipeline

- **Validation at Ingestion**: The pipeline strictly enforces schema constraints, ensuring invalid sensor readings (e.g., pH > 14) are rejected before analysis.
- **Fault Tolerance**: The distributed architecture allows the system to continue functioning even if individual sensor gateways fail.

### 2. Scalable Analytics

- **Horizontal Scaling**: By using Apache Spark, the processing layer can scale horizontally. Adding more worker nodes allows the system to process millions of sensor readings as easily as thousands.
- **Efficient Storage**: MongoDB is used for rapid operational queries (dashboard), while the Data Lake design supports long-term archival for historical trend analysis.

### 3. Modern Technology Stack

- **Containerization**: Fully Dockerized environment ensures consistent deployment across any infrastructure.
- **Interactive Visualization**: The dashboard leverages **Plotly** for high-performance, interactive charts that run directly in the browser, providing a superior user experience compared to static reports.

---

**Author**: Haroun | **Course**: Big Data Module
