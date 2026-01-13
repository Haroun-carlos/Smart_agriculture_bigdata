# 🎓 Project Defense & Technical Explanation

This document is designed to help you answer **technical questions** about the architecture, choices, and implementation details of your Smart Agriculture Big Data project.

---

## 1. Apache Spark Deep Dive

### **Q: Why use Apache Spark instead of standard Python scripts?**

**A:** Standard Python (pandas) processes data on a single machine (memory limited). **Spark** is a distributed processing engine that:

- **Scales Horizontally**: Can process Terabytes of data by splitting it across multiple nodes (Workers).
- **In-Memory Processing**: Keeps data in RAM for much faster execution than Hadoop MapReduce (which writes to disk).
- **Fault Tolerance**: If a node fails, Spark rebuilds the lost data using the lineage graph (DAG).

### **Q: How does the Spark Job actually run?**

1.  **Driver Program**: The main script (`pipeline.py`) that defines the logic. It converts the code into a **DAG** (Directed Acyclic Graph) of tasks.
2.  **Spark Master**: The resource manager that allocates CPU/RAM from Workers.
3.  **Executors (Workers)**: The processes that actually crunch the data in parallel. Each worker processes a "partition" of the simulated sensor data.

### **Q: What is "Lazy Evaluation"?**

**A:** Spark doesn't execute transformations (like `.filter()` or `.map()`) immediately. It records them in a plan. Execution only happens when an **Action** is called (like `.count()`, `.show()`, or `.save()`). This allows Spark to optimize the entire query plan before running it.

---

## 2. HDFS & Data Lake (Simulated)

### **Q: Why do we have a "Data Lake" (JSON files) and a Database?**

**A:** This implements the **Lambda Architecture** concept:

- **Data Lake (`data_lake/raw`)**: Acts as the "Immutable Master Dataset". It stores the raw, untouched sensor data in JSON format. Even if our processing logic has a bug, we can always re-process everything from here. We simulate HDFS using a local directory for this project.
- **Database (MongoDB)**: Stores the _processed views_ (aggregates, alerts) optimized for the dashboard to read quickly.

### **Q: Why JSON format?**

**A:** JSON is **semi-structured**. IoT/Sensor data often changes (e.g., adding a new sensor capabilities). JSON allows us to ingest data without strictly defining a schema upfront (unlike a CSV or SQL table), handling schema evolution gracefully.

---

## 3. MongoDB & Integration

### **Q: Why MongoDB (NoSQL) instead of MySQL?**

**A:**

1.  **Schema Flexibility**: Sensor data varies. MongoDB documents can store different fields for different sensors without `ALTER TABLE` commands.
2.  **Write Performance**: IoT systems generate massive write loads. MongoDB is optimized for high ingestion rates.
3.  **JSON Native**: Our raw data is JSON, and Spark DataFrames map easily to JSON/BSON, making the pipeline smooth.

### **Q: How does Spark connect to MongoDB?**

**A:** We use the `mongo-spark-connector`.

- **Read**: Spark can read collections into DataFrames.
- **Write**: In `pipeline.py`, we use `.write.format("mongodb")`. The connector batches the records and sends them to MongoDB efficiently, handling connection pooling and network transmission.

---

## 4. The "Big Data" Aspects

### **Q: What makes this a "Big Data" project?**

Even though the sample data is small, the **Architecture** is Big Data compliant:

- **Volume**: Decoupled storage (Data Lake) and Compute (Spark).
- **Velocity**: Batch automation handles continuous streams of file uploads.
- **Variety**: Handles semi-structured JSON sensor data.

---

## 5. Potential Exam Questions & Answers

**Q: "If I add 1000 more sensors, will this break?"**

> **A:** No. The architecture is decoupled. We would just add more **Spark Worker** nodes to the cluster to handle the increased load. The code (`pipeline.py`) does not need to change.

**Q: "How do you detect diseases?"**

> **A:** We use a probabilistic model based on environmental conditions (Temp + Humidity) derived from the **PlantVillage** dataset. For example, high humidity + specific temp ranges significantly increase the probability of 'Late Blight' in the data generation logic. The Spark pipeline then aggregates these occurrences.

**Q: "How is the system fault-tolerant?"**

> **A:**
>
> 1.  **Data**: Raw data is persisted in the Data Lake (JSON).
> 2.  **Compute**: Spark automatically restarts failed tasks on other nodes.
> 3.  **Deployment**: Docker Compose restarts containers if they crash.

**Q: "What acts as the ETL process?"**

> **A:** `pipeline.py` is the ETL engine:
>
> - **Extract**: Reading JSON from `data_lake/raw`.
> - **Transform**: Cleaning, Filtering, Aggregating, Anomaly Detection.
> - **Load**: Saving results to MongoDB collections.

---

## 🧱 Tech Stack Summary

- **Language**: Python 3.9 (PySpark)
- **Engine**: Apache Spark 3.5.0
- **Database**: MongoDB 6.0
- **Containerization**: Docker & Docker Compose
- **Visualization**: Flask + Plotly JS
