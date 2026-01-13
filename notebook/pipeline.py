from pyspark.sql import SparkSession
from pyspark.sql.functions import avg

# Use the direct Docker IP 172.18.0.2 found in your network inspect
spark = SparkSession.builder \
    .appName("AgriProjectFinal") \
    .config("spark.mongodb.write.connection.string", "mongodb://172.18.0.2:27017") \
    .config("spark.mongodb.write.database", "agri_db") \
    .config("spark.mongodb.write.collection", "crop_stats") \
    .getOrCreate()

try:
    print("--- STEP 1: READING RAW JSON DATA ---")
    df = spark.read.json("/opt/spark/data_lake/raw/*.json")
    
    print("--- STEP 2: CALCULATING ALL AGGREGATES ---")
    all_stats = df.groupBy("plant_type").agg(
        avg("humidity").alias("avg_humidity"),
        avg("temperature").alias("avg_temp"),
        avg("soil_moisture").alias("avg_soil_moisture"),
        avg("ph_level").alias("avg_ph")
    )
    all_stats.show() # This prints the results in your terminal
    
    print("--- STEP 3: WRITING TO MONGODB AT 172.18.0.2 ---")
    all_stats.write.format("mongodb").mode("append").save()
    
    print("!!! SUCCESS !!! Database updated with all metrics.")

except Exception as e:
    print(f"!!! CONNECTION ERROR: {e}")

finally:
    spark.stop()