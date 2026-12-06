
import pandas as pd
import joblib
import time
import os

MODEL_PATH = "ml/cpu_prediction_model.pkl"
DATA_PATH = "dataset/workload.csv"

model = joblib.load(MODEL_PATH)

def make_resource_decision():

    if not os.path.exists(DATA_PATH):
        print("Monitoring dataset not found.")
        return

    data = pd.read_csv(DATA_PATH)

    # Get the latest cloud-node reading
    cloud_data = data[data["container"] == "cloud-node"]

    if cloud_data.empty:
        print("No cloud-node monitoring data available.")
        return

    latest = cloud_data.iloc[-1]

    # Prepare live monitoring values
    input_data = pd.DataFrame([{
        "cpu": latest["cpu"],
        "ram_percent": latest["ram_percent"],
        "network_rx": latest["network_rx"],
        "network_tx": latest["network_tx"]
    }])

    # Predict next CPU usage
    predicted_cpu = model.predict(input_data)[0]

    print("\n--- LIVE RESOURCE MANAGEMENT ---")
    print("Current CPU:", round(latest["cpu"], 2), "%")
    print("Current RAM:", round(latest["ram_percent"], 2), "%")
    print("Predicted CPU:", round(predicted_cpu, 2), "%")

    if predicted_cpu >= 80:
        decision = "INCREASE RESOURCES"

    elif predicted_cpu <= 30:
        decision = "REDUCE RESOURCES"

    else:
        decision = "MAINTAIN RESOURCES"

    print("Resource Decision:", decision)


if __name__ == "__main__":

    while True:
        make_resource_decision()
        time.sleep(5)
