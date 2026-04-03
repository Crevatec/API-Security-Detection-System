import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta

# Settings for a 2026-era Dataset
NUM_SAMPLES = 100000
START_DATE = datetime(2026, 3, 1)

def generate_dataset(n_samples):
    data = []
    user_ids = [f"user_{i}" for i in range(1000)]
    endpoints = ["/api/v1/login", "/api/v1/profile", "/api/v1/cart", "/api/v1/checkout", "/api/v1/admin"]
    methods = ["GET", "POST", "PUT"]

    for i in range(n_samples):
        # 1. Basic Features
        timestamp = START_DATE + timedelta(seconds=i * random.randint(1, 60))
        user = random.choice(user_ids)
        ip = f"192.168.1.{random.randint(1, 255)}"

        # 2. Determine Attack Label (Balanced for Training)
        rand_val = random.random()
        if rand_val < 0.70:
            label = "Normal"
            endpoint = random.choice(endpoints[:4])
            status = 200
            latency = random.uniform(10, 50)
        elif rand_val < 0.85:
            label = "Credential_Stuffing"
            endpoint = "/api/v1/login"
            status = 401 # Unauthorized
            latency = random.uniform(5, 15) # Bots are fast
        else:
            label = "Business_Logic"
            endpoint = "/api/v1/admin" # Accessing restricted area
            status = 200 # App thinks it's okay
            latency = random.uniform(30, 100)

        data.append([timestamp, user, ip, endpoint, methods[1], status, latency, label])

    df = pd.DataFrame(data, columns=['timestamp', 'user_id', 'ip_address', 'endpoint', 'method', 'status_code', 'latency_ms', 'label'])
    return df

# Generate and save
dataset = generate_dataset(NUM_SAMPLES)
dataset.to_csv("api_security_dataset_2026.csv", index=False)
print(f"Success! Generated {NUM_SAMPLES} samples for 2026 Thesis.")

#Generate and Save the File
from google.colab import files
files.download('api_security_dataset_2026.csv')