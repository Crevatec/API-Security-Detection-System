# HBDS Core v1.0: AI-Powered API Security Gateway
**Architect:** Olakunle Sunday Olalekan
**Company:** Clevatec

## 🛡️ Project Overview
The **Hybrid Behavior Detection System (HBDS)** is a high-performance security middleware designed to protect APIs from malicious traffic using a multi-engine AI architecture.

## 🧠 The Quad-Engine Architecture
The system uses a **Hybrid Ensemble** approach to calculate a real-time **Threat Score** (0.0 to 1.0) for every incoming request:
1. **Random Forest (RF):** Classification of known attack signatures.
2. **Gradient Boosting (GB):** High-precision refinement of threat detection.
3. **Isolation Forest (IF):** Unsupervised anomaly detection for "Zero-Day" threats.
4. **LSTM (Neural):** Deep learning sequence analysis (Deep Behavioral Tracking).

## 🚀 Key Features
- **Dynamic Mitigation:** Automatic 403 Blocking for high-risk scores and 2s Tarpit Throttling for medium-risk traffic.
- **System Resilience:** Automatic "Lite Mode" failover if deep learning libraries are unavailable.
- **Live Dashboard:** Real-time visualization of security metrics and engine status.
- **Extreme Performance:** Sub-60ms end-to-end processing latency.

## 🛠️ Tech Stack
- **Language:** Python 3.14
- **Framework:** FastAPI / Uvicorn
- **AI/ML:** Scikit-Learn, TensorFlow, Keras
- **Frontend:** Jinja2 / HTML5 / CSS3