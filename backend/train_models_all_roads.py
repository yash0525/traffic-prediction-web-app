import pandas as pd
from prophet import Prophet
import joblib
import os

# Ensure the 'models' directory exists
os.makedirs("backend/models", exist_ok=True)

# Load the traffic dataset
df = pd.read_csv("backend/data/all_roads_traffic.csv")

# Ensure necessary columns exist
required_columns = {"road", "datetime", "vehicle_count", "rainfall"}
if not required_columns.issubset(df.columns):
    raise ValueError(f"CSV is missing one or more required columns: {required_columns - set(df.columns)}")

# Get the unique roads
roads = df['road'].unique()

# Train a model for each road
for road in roads:
    df_road = df[df['road'] == road].copy()
    df_road = df_road.rename(columns={
        "datetime": "ds",
        "vehicle_count": "y"
    })

    # Prophet requires 'ds' to be datetime
    df_road['ds'] = pd.to_datetime(df_road['ds'])

    # Initialize Prophet model and add rainfall as a regressor
    model = Prophet()
    model.add_regressor("rainfall")

    # Fit the model
    model.fit(df_road)

    # Save the trained model
    model_filename = f"backend/models/traffic_model_{road}.pkl"
    joblib.dump(model, model_filename)
    print(f"✅ Model trained and saved for: {road}")
