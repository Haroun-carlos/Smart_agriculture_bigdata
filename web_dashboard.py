"""
Smart Agriculture Web Dashboard
Interactive browser-based interface with full control
"""
from flask import Flask, render_template, jsonify, request
import pymongo
import json
import subprocess
import threading
import os
from datetime import datetime

app = Flask(__name__)

# Global status tracking
status = {
    "data_generation": "idle",
    "spark_processing": "idle",
    "last_message": "Ready to start"
}

# MongoDB connection
def get_db_connection():
    """Connect to MongoDB"""
    try:
        client = pymongo.MongoClient("mongodb://127.0.0.1:27018/", serverSelectionTimeoutMS=5000)
        client.server_info()  # Test connection
        return client["agri_db"]
    except Exception as e:
        print(f"MongoDB connection error: {e}")
        return None

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('dashboard.html')

@app.route('/api/crop-stats')
def get_crop_stats():
    """API endpoint for crop statistics"""
    db = get_db_connection()
    if db is None:
        return jsonify({"error": "Database connection failed"}), 500
    
    data = list(db["crop_stats"].find({}, {"_id": 0}))
    return jsonify(data)

@app.route('/api/disease-frequency')
def get_disease_frequency():
    """API endpoint for disease frequency data"""
    db = get_db_connection()
    if db is None:
        return jsonify({"error": "Database connection failed"}), 500
    
    data = list(db["disease_frequency"].find({}, {"_id": 0}))
    return jsonify(data)

@app.route('/api/anomalies')
def get_anomalies():
    """API endpoint for anomaly reports"""
    db = get_db_connection()
    if db is None:
        return jsonify({"error": "Database connection failed"}), 500
    
    data = list(db["anomaly_reports"].find({}, {"_id": 0}))
    return jsonify(data)

@app.route('/api/alerts')
def get_alerts():
    """API endpoint for disease alerts"""
    db = get_db_connection()
    if db is None:
        return jsonify({"error": "Database connection failed"}), 500
    
    data = list(db["disease_alerts"].find({}, {"_id": 0}))
    return jsonify(data)

@app.route('/api/summary')
def get_summary():
    """API endpoint for dashboard summary statistics"""
    db = get_db_connection()
    if db is None:
        return jsonify({"error": "Database connection failed"}), 500
    
    summary = {
        "total_crops": db["crop_stats"].count_documents({}),
        "total_diseases": db["disease_frequency"].count_documents({}),
        "total_anomalies": db["anomaly_reports"].count_documents({}),
        "total_alerts": db["disease_alerts"].count_documents({}),
        "high_severity_alerts": db["disease_alerts"].count_documents({"severity": "High"}),
        "timestamp": datetime.now().isoformat()
    }
    return jsonify(summary)

@app.route('/api/status')
def get_status():
    """Get current processing status"""
    return jsonify(status)

@app.route('/api/generate-data', methods=['POST'])
def generate_data():
    """Generate sensor data"""
    global status
    
    if status["data_generation"] == "running":
        return jsonify({"error": "Data generation already running"}), 400
    
    def run_generation():
        global status
        status["data_generation"] = "running"
        status["last_message"] = "Generating sensor data..."
        
        try:
            # Run data generation script
            result = subprocess.run(
                ["python", "ingest_data.py"],
                cwd=os.getcwd(),
                capture_output=True,
                text=True,
                timeout=60
            )
            
            if result.returncode == 0:
                status["data_generation"] = "success"
                status["last_message"] = "✅ Data generated successfully!"
            else:
                status["data_generation"] = "error"
                status["last_message"] = f"❌ Error: {result.stderr[:200]}"
        except Exception as e:
            status["data_generation"] = "error"
            status["last_message"] = f"❌ Error: {str(e)}"
    
    # Run in background thread
    thread = threading.Thread(target=run_generation)
    thread.start()
    
    return jsonify({"message": "Data generation started"})

@app.route('/api/run-spark', methods=['POST'])
def run_spark():
    """Run Spark processing pipeline"""
    global status
    
    if status["spark_processing"] == "running":
        return jsonify({"error": "Spark processing already running"}), 400
    
    def run_spark_job():
        global status
        status["spark_processing"] = "running"
        status["last_message"] = "Running Spark analytics pipeline..."
        
        try:
            # Run Spark submit command (use full path to spark-submit)
            result = subprocess.run([
                "docker", "exec", "spark-master",
                "/opt/spark/bin/spark-submit",
                "--packages", "org.mongodb.spark:mongo-spark-connector_2.12:10.3.0",
                "/opt/spark/scripts/pipeline.py"
            ], capture_output=True, text=True, timeout=300, shell=False)
            
            if result.returncode == 0:
                status["spark_processing"] = "success"
                status["last_message"] = "✅ Spark processing completed successfully!"
            else:
                status["spark_processing"] = "error"
                # Get more detailed error message
                error_msg = result.stderr if result.stderr else result.stdout
                status["last_message"] = f"❌ Spark error: {error_msg[:300]}"
        except subprocess.TimeoutExpired:
            status["spark_processing"] = "error"
            status["last_message"] = "❌ Spark processing timed out (5 minutes)"
        except Exception as e:
            status["spark_processing"] = "error"
            status["last_message"] = f"❌ Error: {str(e)}"
    
    # Run in background thread
    thread = threading.Thread(target=run_spark_job)
    thread.start()
    
    return jsonify({"message": "Spark processing started"})

@app.route('/api/check-docker')
def check_docker():
    """Check if Docker containers are running"""
    try:
        result = subprocess.run(
            ["docker", "ps", "--format", "{{.Names}}"],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        containers = result.stdout.strip().split('\n')
        
        return jsonify({
            "mongodb_running": "agri_mongodb" in containers,
            "spark_master_running": "spark-master" in containers,
            "spark_worker_running": "spark-worker" in containers,
            "containers": containers
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/start-docker', methods=['POST'])
def start_docker():
    """Start Docker containers"""
    try:
        subprocess.run(
            ["docker-compose", "up", "-d"],
            cwd=os.getcwd(),
            timeout=60
        )
        return jsonify({"message": "Docker containers starting..."})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/content/<page_id>')
def get_content(page_id):
    """Serve markdown content"""
    mapping = {
        'home': 'README.md',
        'pipeline': 'PIPELINE_GUIDE.md',
        'runbook': 'RUNBOOK.md',
        'data': 'STORAGE_DESIGN.md',
        'architecture': 'ARCHITECTURE.md'
    }
    
    filename = mapping.get(page_id)
    if not filename:
        return jsonify({"error": "Page not found"}), 404
    
    if not os.path.exists(filename):
        return jsonify({"error": f"File {filename} not found"}), 404
        
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            content = f.read()
        return jsonify({"content": content})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    print("=" * 70)
    print("SMART AGRICULTURE - WEB DASHBOARD")
    print("=" * 70)
    print("\n🌐 Starting web server...")
    print("📊 Dashboard will be available at: http://localhost:5000")
    print("\n✨ Features:")
    print("  • Generate data from web interface")
    print("  • Run Spark processing with one click")
    print("  • View real-time analytics")
    print("  • No command line needed!")
    print("\n💡 Press CTRL+C to stop the server\n")
    print("=" * 70 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000, use_reloader=False)
