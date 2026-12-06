
import pandas as pd
import joblib

from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error

# Load monitoring data
data = pd.read_csv("dataset/workload.csv")

# Keep data for one container initially
data = data[data["container"] == "cloud-node"].copy()

# Remove missing values
data = data.dropna()

# Use recent readings to predict the next CPU reading
data["next_cpu"] = data["cpu"].shift(-1)
data = data.dropna()

# Input features
X = data[["cpu", "ram_percent", "network_rx", "network_tx"]]

# Target: next CPU reading
y = data["next_cpu"]

# Split data into training and testing sets
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# Train the model
model = RandomForestRegressor(
    n_estimators=100,
    random_state=42
)

model.fit(X_train, y_train)

# Evaluate the model
predictions = model.predict(X_test)
error = mean_absolute_error(y_test, predictions)

print("Model training completed!")
print("Mean Absolute Error:", round(error, 2))

# Save the trained model
joblib.dump(model, "ml/cpu_prediction_model.pkl")

print("Model saved successfully!")
