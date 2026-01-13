from pyspark.sql import SparkSession
import os

spark = SparkSession.builder \
    .appName("DebugPipeline") \
    .config("spark.mongodb.write.connection.uri", "mongodb://agri_mongodb:27017/agri_db") \
    .getOrCreate()

path = "/opt/spark/data_lake/raw/*.json"
print("Reading from:", path)

try:
    df = spark.read.json(path)
    count = df.count()
    print(f"DEBUG: Read {count} records from {path}")
    
    if count > 0:
        df.show(5)
        
        print("DEBUG: Attempting write to MongoDB (agri_mongodb)...")
        df.limit(5).write \
            .format("mongodb") \
            .option("spark.mongodb.write.connection.uri", "mongodb://agri_mongodb:27017/agri_db") \
            .option("collection", "debug_collection") \
            .mode("overwrite") \
            .save()
        print("DEBUG: Write SUCCESS")
    else:
        print("DEBUG: DataFrame is empty!")
        
except Exception as e:
    print(f"DEBUG: Error occurred: {e}")

spark.stop()
