import joblib
import numpy as np
import os
import warnings

# Silence the computer's background noise
warnings.filterwarnings("ignore")

class SecurityEngine:
    def __init__(self):
        # Professional Relative Paths
        self.base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.trad_path = os.path.join(self.base_dir, "models", "traditional")
        self.neur_path = os.path.join(self.base_dir, "models", "neural")
        
        print(f"--- Initializing HBDS Quad-Engine Security ---")
        
        try:
            # 1. Load the "Translator" (Scaler)
            self.scaler = joblib.load(os.path.join(self.trad_path, "scaler.pkl"))
            
            # 2. Load Traditional Models
            self.rf = joblib.load(os.path.join(self.trad_path, "random_forest.pkl"))
            self.iface = joblib.load(os.path.join(self.trad_path, "isolation_forest.pkl"))
            self.gb = joblib.load(os.path.join(self.trad_path, "gradient_boost.pkl"))
            print("✔ Traditional Engines (RF, IF, GB): ONLINE")
            
            # 3. Load Neural Models (Safety check for local environment)
            import tensorflow as tf
            self.lstm = tf.keras.models.load_model(os.path.join(self.neur_path, "lstm_sequence.h5"))
            self.ann = tf.keras.models.load_model(os.path.join(self.neur_path, "ann_judge.h5"))
            self.has_neural = True
            print("✔ Neural Engines (LSTM, ANN): ONLINE")
        except Exception as e:
            self.has_neural = False
            print(f"⚠ System running in Lite Mode: Neural components bypassed.")

    def analyze_request(self, status_code, latency, endpoint_idx):
        """
        Performs Multi-Engine Analysis and returns a detailed report.
        """
        # Step 1: Scale the features
        features = np.array([[status_code, latency, endpoint_idx]])
        features_scaled = self.scaler.transform(features)
        
        # Step 2: Extract Traditional Opinions (0.0 to 1.0)
        rf_score = float(self.rf.predict_proba(features_scaled)[0][1])
        gb_score = float(self.gb.predict_proba(features_scaled)[0][1])
        # IF decision_function returns negative for anomalies; we flip it for a 0-1 score
        if_score = float((self.iface.decision_function(features_scaled) < 0).astype(float)[0])
        
        # Step 3: Neural Analysis & Final Decision Logic
        lstm_score = 0.0 # Default if offline
        if self.has_neural:
            # Prepare sequence for LSTM (simulated temporal context)
            lstm_input = np.tile(features_scaled[0, 0], (1, 5, 1))
            lstm_score = float(self.lstm.predict(lstm_input, verbose=0).flatten()[0])
            
            # The ANN Judge performs Meta-Classification
            meta_input = np.array([[if_score, rf_score, gb_score, lstm_score]])
            final_risk = float(self.ann.predict(meta_input, verbose=0).flatten()[0])
        else:
            # Lite Mode: Heuristic Fusion (Average)
            final_risk = (rf_score + gb_score + if_score) / 3
            
        # Return a dictionary for easy Dashboard integration
        return {
            "final_score": final_risk,
            "rf_prob": rf_score,
            "if_prob": if_score,
            "gb_prob": gb_score,
            "lstm_prob": lstm_score,
            "action": "BLOCK" if final_risk > 0.70 else "THROTTLE" if final_risk > 0.30 else "ALLOW"
        }

# --- TEST EXECUTION ---
if __name__ == "__main__":
    engine = SecurityEngine()
    
    # Test Scenario: Suspicious high-latency request
    report = engine.analyze_request(status_code=401, latency=450, endpoint_idx=2)
    
    print("\n" + "="*40)
    print(f"HBDS REAL-TIME SECURITY REPORT")
    print("-" * 40)
    print(f"Final Risk Score: {report['final_score']*100:.2f}%")
    print(f"Decision Action:  {report['action']}")
    print("-" * 40)
    print(f"Individual Model Opinions:")
    print(f" - Random Forest:     {report['rf_prob']*100:.1f}%")
    print(f" - Isolation Forest:  {report['if_prob']*100:.1f}%")
    print(f" - Gradient Boost:    {report['gb_prob']*100:.1f}%")
    print(f" - LSTM Sequential:   {report['lstm_prob']*100:.1f}%")
    print("="*40)