"""
Enhanced Spark Batch Processing Pipeline
Performs comprehensive agricultural data analytics
"""
from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    avg, min, max, count, col, sum as spark_sum,
    when, lit, round as spark_round, stddev
)
from pyspark.sql.types import StructType, StructField, StringType, DoubleType, StructType

# Initialize Spark Session with MongoDB connector
spark = SparkSession.builder \
    .appName("SmartAgriAnalytics") \
    .config("spark.mongodb.write.connection.uri", "mongodb://agri_mongodb:27017") \
    .config("spark.mongodb.write.database", "agri_db") \
    .getOrCreate()

print("=" * 70)
print("SMART AGRICULTURE - SPARK BATCH PROCESSING PIPELINE")
print("=" * 70)

try:
    # ========================================================================
    # STEP 1: DATA INGESTION
    # ========================================================================
    print("\n[STEP 1] Reading raw sensor data from data lake...")
    
    # Read all JSON files from raw zone
    df_raw = spark.read.option("multiline", "true").json("/opt/spark/data_lake/raw/sensor_batch_*.json")
    
    total_records = df_raw.count()
    print(f"✓ Loaded {total_records} sensor readings")
    
    # Flatten nested structure for easier processing
    df = df_raw.select(
        col("sensor_id"),
        col("gateway_id"),
        col("timestamp"),
        col("plant_type"),
        col("field"),
        col("measurements.soil_moisture").alias("soil_moisture"),
        col("measurements.temperature").alias("temperature"),
        col("measurements.humidity").alias("humidity"),
        col("measurements.ph_level").alias("ph_level"),
        col("measurements.light_intensity").alias("light_intensity"),
        col("disease_info.detected").alias("disease_detected"),
        col("disease_info.confidence").alias("disease_confidence")
    )
    
    print("✓ Data schema validated and flattened")
    
    # ========================================================================
    # STEP 2: DATA QUALITY & CLEANING
    # ========================================================================
    print("\n[STEP 2] Data quality checks and cleaning...")
    
    # Remove invalid readings
    df_clean = df.filter(
        (col("soil_moisture").isNotNull()) &
        (col("temperature").isNotNull()) &
        (col("soil_moisture") >= 0) &
        (col("soil_moisture") <= 100) &
        (col("temperature") > -10) &
        (col("temperature") < 50) &
        (col("ph_level") >= 4) &
        (col("ph_level") <= 9)
    )
    
    invalid_count = total_records - df_clean.count()
    print(f"✓ Removed {invalid_count} invalid readings")
    print(f"✓ Clean dataset: {df_clean.count()} readings")
    
    # ========================================================================
    # STEP 3: STATISTICAL AGGREGATIONS BY PLANT TYPE
    # ========================================================================
    print("\n[STEP 3] Calculating statistical aggregations by plant type...")
    
    crop_stats = df_clean.groupBy("plant_type").agg(
        count("*").alias("sample_count"),
        spark_round(avg("humidity"), 2).alias("avg_humidity"),
        spark_round(avg("temperature"), 2).alias("avg_temp"),
        spark_round(avg("soil_moisture"), 2).alias("avg_soil_moisture"),
        spark_round(avg("ph_level"), 2).alias("avg_ph"),
        spark_round(avg("light_intensity"), 1).alias("avg_light"),
        spark_round(min("temperature"), 2).alias("min_temp"),
        spark_round(max("temperature"), 2).alias("max_temp"),
        spark_round(stddev("soil_moisture"), 2).alias("stddev_moisture")
    )
    
    print("✓ Crop statistics calculated:")
    crop_stats.show()
    
    # Write to MongoDB
    print("DEBUG: Writing crop_stats to MongoDB (agri_mongodb)...")
    crop_stats.write \
        .format("mongodb") \
        .option("spark.mongodb.write.connection.uri", "mongodb://agri_mongodb:27017/agri_db") \
        .option("collection", "crop_stats") \
        .mode("overwrite") \
        .save()
    
    print("✓ Written to MongoDB collection: crop_stats")
    
    # ========================================================================
    # STEP 4: DISEASE FREQUENCY ANALYSIS
    # ========================================================================
    print("\n[STEP 4] Analyzing disease frequency...")
    
    disease_stats = df_clean.filter(col("disease_detected") != "Healthy") \
        .groupBy("plant_type", "disease_detected") \
        .agg(
            count("*").alias("occurrence_count"),
            spark_round(avg("humidity"), 2).alias("avg_humidity"),
            spark_round(avg("temperature"), 2).alias("avg_temp"),
            spark_round(avg("soil_moisture"), 2).alias("avg_soil_moisture")
        ) \
        .orderBy(col("occurrence_count").desc())
    
    print("✓ Disease frequency analysis:")
    disease_stats.show(20)
    
    # Write to MongoDB
    print("DEBUG: Writing disease_frequency to MongoDB...")
    disease_stats.write \
        .format("mongodb") \
        .option("spark.mongodb.write.connection.uri", "mongodb://agri_mongodb:27017/agri_db") \
        .option("collection", "disease_frequency") \
        .mode("overwrite") \
        .save()
    
    print("✓ Written to MongoDB collection: disease_frequency")
    
    # ========================================================================
    # STEP 5: ANOMALY DETECTION
    # ========================================================================
    print("\n[STEP 5] Detecting anomalies in sensor readings...")
    
    # Define thresholds
    anomalies = df_clean.filter(
        (col("soil_moisture") < 25) |  # Critical low moisture
        (col("soil_moisture") > 75) |   # Oversaturation
        (col("temperature") > 35) |     # Heat stress
        (col("ph_level") < 5.5) |       # Too acidic
        (col("ph_level") > 7.8)         # Too alkaline
    ).select(
        col("sensor_id"),
        col("gateway_id"),
        col("plant_type"),
        col("field"),
        col("soil_moisture"),
        col("temperature"),
        col("ph_level"),
        when(col("soil_moisture") < 25, "Low Soil Moisture")
            .when(col("soil_moisture") > 75, "Oversaturated Soil")
            .when(col("temperature") > 35, "Heat Stress")
            .when(col("ph_level") < 5.5, "Soil Too Acidic")
            .when(col("ph_level") > 7.8, "Soil Too Alkaline")
            .otherwise("Unknown").alias("anomaly_type"),
        when(col("soil_moisture") < 15, "Critical")
            .when(col("temperature") > 38, "Critical")
            .otherwise("Warning").alias("severity")
    )
    
    anomaly_count = anomalies.count()
    print(f"✓ Detected {anomaly_count} anomalies")
    
    if anomaly_count > 0:
        anomalies.show(10)
        
        # Write anomaly reports to MongoDB
        print("DEBUG: Writing anomaly_reports to MongoDB...")
        anomalies.write \
            .format("mongodb") \
            .option("spark.mongodb.write.connection.uri", "mongodb://agri_mongodb:27017/agri_db") \
            .option("collection", "anomaly_reports") \
            .mode("overwrite") \
            .save()
        
        print("✓ Written to MongoDB collection: anomaly_reports")
    
    # ========================================================================
    # STEP 6: DISEASE RISK ALERTS
    # ========================================================================
    print("\n[STEP 6] Generating disease risk alerts...")
    
    # Count diseases per plant type
    disease_alerts = df_clean.filter(col("disease_detected") != "Healthy") \
        .groupBy("plant_type", "disease_detected", "field") \
        .agg(
            count("*").alias("frequency"),
            spark_round(avg("humidity"), 2).alias("avg_humidity"),
            spark_round(avg("temperature"), 2).alias("avg_temp")
        ) \
        .filter(col("frequency") >= 3) \
        .select(
            col("plant_type"),
            col("disease_detected").alias("disease_name"),
            col("field"),
            col("frequency"),
            col("avg_humidity"),
            col("avg_temp"),
            when(col("frequency") >= 10, "High")
                .when(col("frequency") >= 5, "Medium")
                .otherwise("Low").alias("severity"),
            lit("Active").alias("status")
        )
    
    alert_count = disease_alerts.count()
    print(f"✓ Generated {alert_count} disease alerts")
    
    if alert_count > 0:
        disease_alerts.show()
        
        # Write disease alerts to MongoDB
        print("DEBUG: Writing disease_alerts to MongoDB...")
        disease_alerts.write \
            .format("mongodb") \
            .option("spark.mongodb.write.connection.uri", "mongodb://agri_mongodb:27017/agri_db") \
            .option("collection", "disease_alerts") \
            .mode("overwrite") \
            .save()
        
        print("✓ Written to MongoDB collection: disease_alerts")
    
    # ========================================================================
    # STEP 7: CORRELATION ANALYSIS
    # ========================================================================
    print("\n[STEP 7] Correlation analysis (conditions vs diseases)...")
    
    # Calculate disease rate by environmental bands
    df_with_bands = df_clean.withColumn(
        "humidity_band",
        when(col("humidity") < 50, "Low (< 50%)")
            .when(col("humidity") < 70, "Medium (50-70%)")
            .otherwise("High (> 70%)")
    ).withColumn(
        "temp_band",
        when(col("temperature") < 20, "Cool (< 20°C)")
            .when(col("temperature") < 28, "Moderate (20-28°C)")
            .otherwise("Hot (> 28°C)")
    )
    
    correlation = df_with_bands.groupBy("humidity_band", "temp_band") \
        .agg(
            count("*").alias("total_readings"),
            spark_sum(when(col("disease_detected") != "Healthy", 1).otherwise(0)).alias("diseased_readings"),
            spark_round(
                (spark_sum(when(col("disease_detected") != "Healthy", 1).otherwise(0)) / count("*")) * 100, 
                2
            ).alias("disease_rate_percent")
        ) \
        .orderBy(col("disease_rate_percent").desc())
    
    print("✓ Environmental conditions vs disease correlation:")
    correlation.show()
    
    # ========================================================================
    # STEP 8: EXPORT REPORTS
    # ========================================================================
    print("\n[STEP 8] Exporting reports to processed zone...")
    
    # Export aggregated stats as CSV
    crop_stats.coalesce(1).write \
        .mode("overwrite") \
        .option("header", "true") \
        .csv("/opt/spark/data_lake/processed/crop_statistics")
    
    print("✓ Exported: crop_statistics.csv")
    
    if anomaly_count > 0:
        anomalies.coalesce(1).write \
            .mode("overwrite") \
            .option("header", "true") \
            .csv("/opt/spark/data_lake/processed/anomaly_reports")
        print("✓ Exported: anomaly_reports.csv")
    
    # ========================================================================
    # FINAL SUMMARY
    # ========================================================================
    print("\n" + "=" * 70)
    print("PROCESSING COMPLETE - SUMMARY")
    print("=" * 70)
    print(f"Total Records Processed:    {total_records}")
    print(f"Clean Records:              {df_clean.count()}")
    print(f"Disease Cases Detected:     {df_clean.filter(col('disease_detected') != 'Healthy').count()}")
    print(f"Anomalies Found:            {anomaly_count}")
    print(f"Disease Alerts Generated:   {alert_count}")
    print("\nMongoDB Collections Updated:")
    print("  • crop_stats")
    print("  • disease_frequency")
    if anomaly_count > 0:
        print("  • anomaly_reports")
    if alert_count > 0:
        print("  • disease_alerts")
    print("\n✓ All data ready for dashboard visualization!")
    print("=" * 70)

except Exception as e:
    print("\n" + "!" * 70)
    print("ERROR OCCURRED")
    print("!" * 70)
    print(f"Error: {str(e)}")
    import traceback
    traceback.print_exc()
    print("!" * 70)

finally:
    spark.stop()
    print("\n✓ Spark session closed")