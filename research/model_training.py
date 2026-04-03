import os
import numpy as np
import pandas as pd
import time
import warnings
import matplotlib.pyplot as plt
import seaborn as sns
import joblib
from sklearn.ensemble import RandomForestClassifier, IsolationForest, GradientBoostingClassifier
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import confusion_matrix, classification_report
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Input

# Optimization & Silence
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
warnings.filterwarnings("ignore")

# THESIS CONFIG
THRESHOLD_T = 0.50
SEQUENCE_LENGTH = 5
FIG_SIZE = (6, 4)

class HybridAPIProtector:
    def __init__(self):
        # 1. TRADITIONAL MODELS (Scikit-Learn)
        self.if_model = IsolationForest(contamination=0.1, random_state=42)
        self.rf_model = RandomForestClassifier(n_estimators=50, max_depth=10, random_state=42)
        
        # 2. GRADIENT BOOSTING (Behavioral)
        self.gb_model = GradientBoostingClassifier(n_estimators=50, random_state=42)
        
        # 3. NEURAL MODELS (TensorFlow)
        self.lstm_model = self._build_lstm()
        self.ann_model = self._build_ann()
        
        self.scaler = StandardScaler()
        self.label_encoder = LabelEncoder()
        self.is_trained = False

    def _build_lstm(self):
        model = Sequential([
            Input(shape=(SEQUENCE_LENGTH, 1)),
            LSTM(16),
            Dense(1, activation='sigmoid')
        ])
        model.compile(optimizer='adam', loss='binary_crossentropy')
        return model

    def _build_ann(self):
        # Input shape is 4 because it takes scores from: IF, RF, GB, and LSTM
        model = Sequential([
            Input(shape=(4,)), 
            Dense(12, activation='relu'),
            Dense(1, activation='sigmoid')
        ])
        model.compile(optimizer='adam', loss='binary_crossentropy')
        return model

    def _create_sequences(self, data, seq_length):
        padded_data = np.pad(data, (seq_length - 1, 0), mode='edge')
        xs = []
        for i in range(len(padded_data) - seq_length + 1):
            x = padded_data[i:(i + seq_length)]
            xs.append(x)
        return np.array(xs)

    def train_system(self, df):
        print("Starting Triple-Engine Hybrid Training...")
        df['endpoint_idx'] = self.label_encoder.fit_transform(df['endpoint'])
        X = df[['status_code', 'latency_ms', 'endpoint_idx']].values
        y = (df['label'] != 'Normal').astype(int).values

        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
        X_train_scaled = self.scaler.fit_transform(X_train)

        print("Training Layer 1: Isolation Forest (Anomaly)...")
        self.if_model.fit(X_train_scaled)

        print("Training Layer 2: Random Forest (Signatures)...")
        self.rf_model.fit(X_train_scaled, y_train)

        print("Training Layer 3: Gradient Boosting (Behavior)...")
        self.gb_model.fit(X_train_scaled, y_train)

        print("Training Layer 4: LSTM (Neural Sequences)...")
        X_train_seq = self._create_sequences(X_train_scaled[:, 0], SEQUENCE_LENGTH)
        X_train_seq = X_train_seq.reshape((X_train_seq.shape[0], SEQUENCE_LENGTH, 1))
        self.lstm_model.fit(X_train_seq, y_train, epochs=2, batch_size=512, verbose=0)

        print("Training Master Layer: ANN (The Judge)...")
        if_s = (self.if_model.decision_function(X_train_scaled) < 0).astype(float)
        rf_s = self.rf_model.predict_proba(X_train_scaled)[:, 1]
        gb_s = self.gb_model.predict_proba(X_train_scaled)[:, 1]
        lstm_s = self.lstm_model.predict(X_train_seq, verbose=0).flatten()

        meta_X = np.column_stack((if_s, rf_s, gb_s, lstm_s))
        self.ann_model.fit(meta_X, y_train, epochs=10, verbose=0)

        self.is_trained = True
        print("All models trained successfully.")
        return self.scaler.transform(X_test), y_test

    def predict(self, X_scaled):
        if_s = (self.if_model.decision_function(X_scaled) < 0).astype(float)
        rf_s = self.rf_model.predict_proba(X_scaled)[:, 1]
        gb_s = self.gb_model.predict_proba(X_scaled)[:, 1]

        X_test_seq = self._create_sequences(X_scaled[:, 0], SEQUENCE_LENGTH)
        X_test_seq = X_test_seq.reshape((X_test_seq.shape[0], SEQUENCE_LENGTH, 1))
        lstm_s = self.lstm_model.predict(X_test_seq, verbose=0).flatten()

        meta = np.column_stack((if_s, rf_s, gb_s, lstm_s))
        # Using ANN judge to make final prediction
        raw_output = self.ann_model.predict(meta, verbose=0).flatten()
        return (raw_output > THRESHOLD_T).astype(int)

def load_thesis_data():
    try:
        df = pd.read_csv("api_security_dataset_2026.csv")
    except:
        np.random.seed(42)
        n = 10000
        data = {
            'endpoint': np.random.choice(['/login', '/data', '/search', '/admin'], n),
            'status_code': np.random.choice([200, 401, 500], n),
            'latency_ms': np.random.gamma(2, 10, n),
            'label': ['Normal'] * n
        }
        df = pd.DataFrame(data)
        attack_idx = np.random.choice(n, 2000, replace=False)
        df.loc[attack_idx, 'label'] = 'Attack'
        df.loc[attack_idx, 'status_code'] = np.random.choice([401, 500], 2000)
        df.loc[attack_idx, 'latency_ms'] = df.loc[attack_idx, 'latency_ms'] * 3
    return df

# --- RUN TRAINING ---
df = load_thesis_data()
protector = HybridAPIProtector()
X_test, y_test = protector.train_system(df)

# --- VISUALIZATION ---
y_pred = protector.predict(X_test)
plt.figure(figsize=FIG_SIZE)
sns.heatmap(confusion_matrix(y_test, y_pred), annot=True, fmt='d', cmap='Greens')
plt.title('Complete Hybrid Ensemble Matrix')
plt.show()

# --- SAVE MODELS INTO STRUCTURED FOLDERS ---
TRAD_PATH = '../models/traditional'
NEUR_PATH = '../models/neural'

for p in [TRAD_PATH, NEUR_PATH]:
    if not os.path.exists(p): os.makedirs(p)

# Save Scikit & Gradient Boosting
joblib.dump(protector.rf_model, f'{TRAD_PATH}/random_forest.pkl')
joblib.dump(protector.if_model, f'{TRAD_PATH}/isolation_forest.pkl')
joblib.dump(protector.gb_model, f'{TRAD_PATH}/gradient_boost.pkl')
joblib.dump(protector.scaler, f'{TRAD_PATH}/scaler.pkl')

# Save TensorFlow
protector.lstm_model.save(f'{NEUR_PATH}/lstm_sequence.h5')
protector.ann_model.save(f'{NEUR_PATH}/ann_judge.h5')

print(f"\nSuccess! Traditional models saved in {TRAD_PATH}")
print(f"Neural models saved in {NEUR_PATH}")