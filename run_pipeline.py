"""
Quick Start Script - Smart Agriculture Project
Automates the full workflow from data generation to visualization
"""
import subprocess
import sys
import time
import os

def print_header(text):
    """Print a formatted section header"""
    print("\n" + "=" * 70)
    print(text.center(70))
    print("=" * 70 + "\n")

def run_command(cmd, shell=True):
    """Run a command and return success status"""
    try:
        result = subprocess.run(cmd, shell=shell, check=True, text=True, 
                               capture_output=True)
        print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error: {e}")
        print(e.stderr)
        return False

def main():
    print_header("SMART AGRICULTURE - AUTOMATED WORKFLOW")
    
    # Step 1: Check Docker
    print("📍 STEP 1: Checking Docker status...")
    if not run_command("docker --version"):
        print("❌ Docker not found. Please install Docker Desktop.")
        sys.exit(1)
    print("✅ Docker is installed")
    
    # Step 2: Start containers
    print("\n📍 STEP 2: Starting Docker containers...")
    print("Starting MongoDB and Spark cluster...")
    if not run_command("docker-compose up -d"):
        print("❌ Failed to start containers")
        sys.exit(1)
    print("✅ Containers started")
    print("Waiting 10 seconds for services to initialize...")
    time.sleep(10)
    
    # Step 3: Verify containers
    print("\n📍 STEP 3: Verifying containers...")
    run_command("docker ps")
    
    # Step 4: Generate data
    print("\n📍 STEP 4: Generating sensor data...")
    if not subprocess.run([sys.executable, "ingest_data.py"]).returncode == 0:
        print("❌ Data generation failed")
        sys.exit(1)
    print("✅ Data generated successfully")
    
    # Step 5: Run Spark pipeline
    print("\n📍 STEP 5: Running Spark batch processing pipeline...")
    print("This may take 30-60 seconds...")
    
    spark_cmd = (
        "docker exec spark-master /opt/spark/bin/spark-submit "
        "--packages org.mongodb.spark:mongo-spark-connector_2.12:10.3.0 "
        "/opt/spark/scripts/pipeline.py"
    )
    
    if not run_command(spark_cmd):
        print("❌ Spark pipeline failed")
        print("\nTroubleshooting:")
        print("  1. Check Spark logs: docker logs spark-master")
        print("  2. Verify MongoDB: docker ps | grep mongo")
        print("  3. Check network: docker network inspect agribigdataproject_default")
        sys.exit(1)
    print("✅ Spark processing complete")
    
    # Step 6: Launch dashboard
    print("\n📍 STEP 6: Launching dashboard...")
    print("Opening visualization dashboard...")
    
    # Run dashboard (this will block until user closes it)
    subprocess.run([sys.executable, "dashboard.py"])
    
    print_header("WORKFLOW COMPLETE")
    print("Summary:")
    print("  ✅ Data generated and stored in data_lake/raw/")
    print("  ✅ Spark batch processing completed")
    print("  ✅ Results saved to MongoDB (agri_db)")
    print("  ✅ Dashboard displayed")
    print("\nNext steps:")
    print("  • View MongoDB: Use MongoDB Compass (localhost:27017)")
    print("  • Check reports: data_lake/processed/")
    print("  • Spark UI: http://localhost:8080")
    print("\nTo stop services: docker-compose down")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️ Workflow interrupted by user")
        sys.exit(0)
