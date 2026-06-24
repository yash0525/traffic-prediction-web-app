import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

# Define list of roads in Sindhudurg
roads = [
    
    "SH115_Kudal_Vengurla",
    "SH121_Kankavli_Banda",
    "SH123_Vaibhavwadi_kankavli",
    "SH144_Kankavli_Deobag",
    "SH145_Banda_Vaibhavwadi",
    "DR1_Kudal_Sawantwadi",
    "DR2_Malvan_Tarkarli",
    "DR3_Vaibhavwadi_Banda",
    "DR4_Kankavli_Devgad"
]

# Set simulation start date and duration (1 week, hourly data)
start_date = datetime(2025, 9, 1, 6)  # Sept 1, 2025 at 6 AM
hours = 24 * 7  # 1 week = 168 hours
data = []

# Generate synthetic traffic data
for road in roads:
    for i in range(hours):
        dt = start_date + timedelta(hours=i)
        hour = dt.hour

        # Traffic pattern: higher during morning and evening peak hours
        if 6 <= hour <= 9 or 17 <= hour <= 20:
            base = np.random.randint(180, 300)
        else:
            base = np.random.randint(50, 150)

        # Adjust traffic based on road type
        if "NH66" in road:
            vehicle_count = base + 50
        elif "SH" in road:
            vehicle_count = base
        else:
            vehicle_count = base - 20

        # Simulate rainfall (weighted random)
        rainfall = np.random.choice([0, 0, 0, 5, 10], p=[0.6, 0.1, 0.1, 0.1, 0.1])

        # Mark Sundays as holidays
        day_of_week = dt.strftime("%A")
        holiday = 1 if day_of_week == "Sunday" else 0

        # Append data row
        data.append([dt, road, vehicle_count, rainfall, day_of_week, holiday])

# Create DataFrame
df = pd.DataFrame(data, columns=["datetime", "road", "vehicle_count", "rainfall", "day_of_week", "holiday"])

# Ensure output directory exists
output_path = "backend/data"
os.makedirs(output_path, exist_ok=True)

# Export to CSV
csv_file = os.path.join(output_path, "all_roads_traffic.csv")
df.to_csv(csv_file, index=False)

print(f"✅ CSV for all major Sindhudurg roads created at: {csv_file}")
