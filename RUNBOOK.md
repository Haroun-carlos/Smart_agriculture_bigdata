# 📘 Operational Runbook

## Smart Agriculture System

This document outlines the standard operating procedures (SOPs) and incident response guidelines for the platform.

---

## 🟢 Standard Operations

### 1. System Startup

**Objective**: Bring up the entire cluster safely.

1.  **Check Resources**: Ensure system has >4GB RAM free.
2.  **Launch Interface**:
    ```bash
    docker-compose up -d
    python web_dashboard.py
    ```
3.  **Verify Services**: open Dashboard -> Check "Green" status badges.

### 2. Routine Data Processing

**Objective**: Run the daily ETL batch.

1.  **Trigger**: Click "Run Pipeline" on Dashboard.
2.  **SLA**: Job should complete within 60 seconds.
3.  **Verification**: Check "Last Updated" timestamp in Dashboard Summary.

### 3. System Shutdown

**Objective**: Graceful stop to prevent data corruption.

```bash
docker-compose down
# DO NOT use 'docker kill' unless hung
```

---

## 🔴 Incident Response

### Severity 1: Database Down

**Symptoms**: Dashboard shows "Connection Failed", Charts empty.
**Diagnosis**:

```bash
docker ps | grep agri_mongodb
docker logs agri_mongodb
```

**Resolution**:

1.  If container missing: `docker-compose up -d`
2.  If "Exit Code 14" (Corruption):
    - Stop system: `docker-compose down`
    - Prune volume: `rm -rf mongo_data_fresh`
    - Restart: `docker-compose up -d`
    - Reload data: `python ingest_data.py`

### Severity 2: Spark Job Stuck using "100% CPU"

**Symptoms**: "Processing..." spinner hangs for >5 minutes.
**Resolution**:

1.  Kill job: `docker restart spark-master`
2.  Check logs: `docker logs spark-master`
3.  Retry pipeline with smaller batch if needed.

---

## 🧹 Maintenance Procedures

### Data Rotation

The system accumulates JSON files in `data_lake/raw`.
**Procedure (Weekly)**:

1.  Archive old files: `move data_lake/raw/*.json data_lake/archive/`
2.  Verify disk space.

### Docker Cleanup

If images utilize too much space:

```bash
docker system prune -f
```

---

## 📞 Escalation Path

- **L1 Support**: Restart Services via Dashboard.
- **L2 Support**: Re-run `ingest_data.py` to fix data gaps.
- **L3 Engineering**: Review `scripts/pipeline.py` for logic errors.

_(Maintained by Data Engineering Team)_
