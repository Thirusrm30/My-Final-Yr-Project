import docker
import csv
import time
import os
from datetime import datetime

# Connect to Docker
client = docker.from_env()

# Containers to monitor
containers = ["cloud-node", "edge-node"]

# Dataset location
os.makedirs("dataset", exist_ok=True)

csv_file = "dataset/workload.csv"

# Create CSV file and headers
with open(csv_file, "w", newline="") as file:
    writer = csv.writer(file)

    writer.writerow([
        "timestamp",
        "container",
        "cpu",
        "ram",
        "ram_percent",
        "network_rx",
        "network_tx"
    ])

print("Cloud-Edge Resource Monitoring Started")

while True:

    for name in containers:

        try:
            container = client.containers.get(name)

            # Get container statistics
            stats = container.stats(stream=False)

            # CPU calculation
            cpu_stats = stats["cpu_stats"]
            previous = stats["precpu_stats"]

            cpu_delta = (
                cpu_stats["cpu_usage"]["total_usage"]
                - previous["cpu_usage"]["total_usage"]
            )

            system_delta = (
                cpu_stats["system_cpu_usage"]
                - previous["system_cpu_usage"]
            )

            online_cpus = cpu_stats.get(
                "online_cpus",
                len(cpu_stats["cpu_usage"].get("percpu_usage", []))
            )

            cpu_percent = 0

            if system_delta > 0 and cpu_delta >= 0:
                cpu_percent = (
                    cpu_delta / system_delta
                ) * online_cpus * 100

            # RAM calculation
            memory = stats["memory_stats"]

            ram_bytes = memory.get("usage", 0)
            ram_mb = ram_bytes / (1024 * 1024)

            memory_limit = memory.get("limit", 0)

            ram_percent = (
                (ram_bytes / memory_limit) * 100
                if memory_limit else 0
            )

            # Network calculation
            networks = stats.get("networks", {})

            network_rx = sum(
                item.get("rx_bytes", 0)
                for item in networks.values()
            )

            network_tx = sum(
                item.get("tx_bytes", 0)
                for item in networks.values()
            )

            # Save information
            record = [
                datetime.now().isoformat(),
                name,
                round(cpu_percent, 2),
                round(ram_mb, 2),
                round(ram_percent, 2),
                round(network_rx / (1024 * 1024), 4),
                round(network_tx / (1024 * 1024), 4)
            ]

            with open(csv_file, "a", newline="") as file:
                writer = csv.writer(file)
                writer.writerow(record)

            print(record)

        except Exception as error:
            print(f"Error monitoring {name}: {error}")

    # Wait before next collection
    time.sleep(5)
