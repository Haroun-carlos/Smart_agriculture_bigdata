"""
Smart Agriculture Data Ingestion Script
Generates realistic sensor data batches with disease metadata
"""
import json
import os
import random
from datetime import datetime, timedelta

# Create necessary directories
os.makedirs("data_lake/raw", exist_ok=True)
os.makedirs("data_lake/processed", exist_ok=True)

# Plant disease metadata from PlantVillage dataset
PLANT_DISEASES = {
    "Tomato": [
        {"name": "Healthy", "probability": 0.70, "conditions": {"humidity": (40, 70), "temp": (18, 28)}},
        {"name": "Early Blight", "probability": 0.12, "conditions": {"humidity": (70, 90), "temp": (24, 29)}},
        {"name": "Late Blight", "probability": 0.08, "conditions": {"humidity": (75, 95), "temp": (15, 25)}},
        {"name": "Leaf Mold", "probability": 0.06, "conditions": {"humidity": (80, 95), "temp": (22, 27)}},
        {"name": "Septoria Leaf Spot", "probability": 0.04, "conditions": {"humidity": (70, 90), "temp": (20, 25)}}
    ],
    "Potato": [
        {"name": "Healthy", "probability": 0.75, "conditions": {"humidity": (40, 65), "temp": (15, 25)}},
        {"name": "Early Blight", "probability": 0.10, "conditions": {"humidity": (65, 85), "temp": (22, 28)}},
        {"name": "Late Blight", "probability": 0.15, "conditions": {"humidity": (75, 95), "temp": (10, 20)}}
    ],
    "Corn": [
        {"name": "Healthy", "probability": 0.72, "conditions": {"humidity": (40, 70), "temp": (20, 30)}},
        {"name": "Common Rust", "probability": 0.13, "conditions": {"humidity": (70, 90), "temp": (16, 23)}},
        {"name": "Gray Leaf Spot", "probability": 0.10, "conditions": {"humidity": (75, 95), "temp": (22, 30)}},
        {"name": "Northern Leaf Blight", "probability": 0.05, "conditions": {"humidity": (70, 90), "temp": (18, 27)}}
    ],
    "Grape": [
        {"name": "Healthy", "probability": 0.68, "conditions": {"humidity": (40, 65), "temp": (20, 28)}},
        {"name": "Black Rot", "probability": 0.15, "conditions": {"humidity": (75, 95), "temp": (20, 27)}},
        {"name": "Esca (Black Measles)", "probability": 0.10, "conditions": {"humidity": (60, 80), "temp": (25, 32)}},
        {"name": "Leaf Blight", "probability": 0.07, "conditions": {"humidity": (70, 90), "temp": (22, 29)}}
    ]
}

# Gateway locations (simulated edge devices)
GATEWAYS = [
    {"id": "GW-001", "location": {"lat": 33.5731, "lon": -7.5898}, "field": "Field-A"},
    {"id": "GW-002", "location": {"lat": 33.5745, "lon": -7.5910}, "field": "Field-B"},
    {"id": "GW-003", "location": {"lat": 33.5720, "lon": -7.5885}, "field": "Field-C"}
]

def determine_disease(plant_type, humidity, temperature):
    """
    Determine disease based on environmental conditions
    Uses probabilistic approach weighted by conditions
    """
    diseases = PLANT_DISEASES[plant_type]
    
    # Calculate weights based on condition match
    weights = []
    for disease in diseases:
        hum_range = disease["conditions"]["humidity"]
        temp_range = disease["conditions"]["temp"]
        
        # Check if conditions favor this disease
        if hum_range[0] <= humidity <= hum_range[1] and temp_range[0] <= temperature <= temp_range[1]:
            weight = disease["probability"] * 2  # Double probability if conditions match
        else:
            weight = disease["probability"] * 0.3  # Reduce if conditions don't match
        
        weights.append(weight)
    
    # Normalize weights
    total_weight = sum(weights)
    normalized_weights = [w / total_weight for w in weights]
    
    # Select disease based on weighted probability
    selected = random.choices(diseases, weights=normalized_weights, k=1)[0]
    
    return {
        "detected": selected["name"],
        "confidence": round(random.uniform(0.80, 0.98), 2)
    }

def generate_sensor_reading(sensor_id, gateway, plant_type, timestamp):
    """Generate a single sensor reading with all metrics"""
    
    # Environmental conditions with realistic variations
    soil_moisture = round(random.uniform(10, 70), 2)
    temperature = round(random.uniform(15, 38), 2)
    humidity = round(random.uniform(20, 95), 2)
    ph_level = round(random.uniform(5.5, 7.8), 2)
    light_intensity = round(random.uniform(200, 1200), 1)  # lux
    
    # Determine disease based on conditions
    disease_info = determine_disease(plant_type, humidity, temperature)
    
    return {
        "sensor_id": sensor_id,
        "gateway_id": gateway["id"],
        "timestamp": timestamp.isoformat(),
        "plant_type": plant_type,
        "location": gateway["location"],
        "field": gateway["field"],
        "measurements": {
            "soil_moisture": soil_moisture,
            "temperature": temperature,
            "humidity": humidity,
            "ph_level": ph_level,
            "light_intensity": light_intensity
        },
        "disease_info": disease_info
    }

def generate_batch(batch_id, start_time=None, num_readings=100):
    """
    Generate a batch of sensor readings
    
    Args:
        batch_id: Unique identifier for this batch
        start_time: Starting timestamp (default: now)
        num_readings: Number of readings to generate (default: 100)
    """
    if start_time is None:
        start_time = datetime.now()
    
    data = []
    plant_types = list(PLANT_DISEASES.keys())
    
    for i in range(num_readings):
        # Distribute sensors across gateways
        gateway = random.choice(GATEWAYS)
        plant_type = random.choice(plant_types)
        sensor_id = f"SN-{random.randint(100, 999)}"
        
        # Add some time variation within the batch (simulate real sensor timing)
        reading_time = start_time + timedelta(minutes=random.randint(0, 30))
        
        reading = generate_sensor_reading(sensor_id, gateway, plant_type, reading_time)
        data.append(reading)
    
    # Save batch file
    batch_filename = f"data_lake/raw/sensor_batch_{batch_id}.json"
    with open(batch_filename, "w") as f:
        json.dump(data, f, indent=2)
    
    # Statistics
    disease_counts = {}
    for reading in data:
        disease = reading["disease_info"]["detected"]
        disease_counts[disease] = disease_counts.get(disease, 0) + 1
    
    print(f"✓ Batch {batch_id} generated: {num_readings} readings")
    print(f"  File: {batch_filename}")
    print(f"  Diseases detected: {dict(sorted(disease_counts.items()))}")
    
    return batch_filename

def generate_multiple_batches(num_batches=3, readings_per_batch=100):
    """Generate multiple batches simulating data collection over time"""
    print("=" * 60)
    print("SMART AGRICULTURE - DATA INGESTION")
    print("=" * 60)
    
    base_time = datetime.now() - timedelta(hours=num_batches * 6)  # Start from X hours ago
    
    for i in range(1, num_batches + 1):
        batch_time = base_time + timedelta(hours=i * 6)
        timestamp_str = batch_time.strftime("%Y%m%d_%H")
        batch_id = f"{timestamp_str}"
        
        generate_batch(batch_id, start_time=batch_time, num_readings=readings_per_batch)
        print()
    
    print("=" * 60)
    print(f"✓ All batches generated successfully!")
    print(f"  Total files: {num_batches}")
    print(f"  Ready for Spark processing")
    print("=" * 60)

# Main execution
if __name__ == "__main__":
    try:
        # Generate 3 batches with 100 readings each (simulating 18 hours of data)
        generate_multiple_batches(num_batches=3, readings_per_batch=100)
        
        # Also save disease metadata for reference
        metadata_file = "data_lake/raw/disease_metadata.json"
        with open(metadata_file, "w") as f:
            json.dump(PLANT_DISEASES, f, indent=2)
        print(f"\n✓ Disease metadata saved to: {metadata_file}")
        print("\n" + "=" * 60)
        print("SUCCESS! Data generation complete.")
        print("=" * 60)
    except Exception as e:
        print("\n" + "!" * 60)
        print("ERROR during data generation:")
        print(str(e))
        print("!" * 60)
        import traceback
        traceback.print_exc()
