# Smart Agriculture Monitoring System - Architecture

## System Overview

The Smart Agriculture Monitoring System is a **Batch Big Data architecture** designed to collect, process, store, and analyze agricultural IoT sensor data to enable data-driven decision-making in modern farming operations.

---

## High-Level Architecture Diagram

```mermaid
graph TB
    subgraph "Data Sources"
        S1[Soil Sensors]
        S2[Atmospheric Sensors]
        S3[Disease Detection Sensors]
        S4[PlantVillage Dataset]
    end

    subgraph "Edge Layer - Gateways"
        G1[Gateway 1]
        G2[Gateway 2]
        G3[Gateway N]
    end

    subgraph "Ingestion Layer"
        I1[Batch Ingestion<br/>JSON Files]
        I2[Data Lake<br/>Raw Zone]
    end

    subgraph "Processing Layer - Spark"
        SP1[Spark Master]
        SP2[Spark Worker 1]
        SP3[Spark Worker N]
        SP4[Analytics Pipeline<br/>- Statistics<br/>- Anomaly Detection<br/>- Disease Analysis]
    end

    subgraph "Storage Layer"
        HDFS[(HDFS<br/>Distributed Storage)]
        MONGO[(MongoDB<br/>NoSQL Database)]
    end

    subgraph "User Access Layer"
        U1[Real-time Users<br/>Farmers/Operators]
        U2[Database Users<br/>Researchers/Analysts]
        U3[Dashboard<br/>Visualization]
    end

    S1 --> G1
    S2 --> G1
    S3 --> G2
    S4 --> I1

    G1 --> I1
    G2 --> I1
    G3 --> I1

    I1 --> I2
    I2 --> SP1

    SP1 --> SP2
    SP1 --> SP3

    SP4 --> HDFS
    SP4 --> MONGO

    HDFS --> U2
    MONGO --> U1
    MONGO --> U3
    U3 --> U1
    U3 --> U2
```
