from fastapi import FastAPI, Request, Response
from fastapi.responses import HTMLResponse
from scoring_logic import SecurityEngine
import time
import os

app = FastAPI()

# Initialize the upgraded Quad-Engine
engine = SecurityEngine()

# --- FIX: Absolute Path Helper ---
# This ensures it finds the templates folder regardless of how the script is launched
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_DIR = os.path.join(BASE_DIR, "templates")

@app.middleware("http")
async def hbds_security_layer(request: Request, call_next):
    start_time = time.time()
    
    # 1. Monitoring Phase: Feature Extraction
    path = request.url.path
    # Skip security logic for the dashboard's internal API and static requests
    if path == "/" or path.startswith("/api/"):
        return await call_next(request)

    # Map the request path to an index (e.g., /admin=2, others=1)
    endpoint_idx = 2 if "admin" in path else 1
    
    # Features for the Analysis Engine
    simulated_status = 200
    simulated_latency = 15 

    # 2. Analysis Phase: Real Model Scoring
    security_report = engine.analyze_request(
        status_code=simulated_status, 
        latency=simulated_latency, 
        endpoint_idx=endpoint_idx
    )
    
    threat_score = security_report.get('final_score', 0.0)
    action = security_report.get('action', 'ALLOW')

    # 3. Mitigation Phase: Graduated Response
    if action == "BLOCK":
        return Response(content="HBDS: Malicious Activity Blocked", status_code=403)
    
    if action == "THROTTLE":
        time.sleep(2.0) 
        
    # 4. Process Request
    response = await call_next(request)
    
    # 5. Performance Monitoring & Header Injection
    process_time = (time.time() - start_time) * 1000
    print(f"HBDS Logic: {action} | Score: {threat_score:.4f} | Latency: {process_time:.2f}ms")
    
    response.headers["X-HBDS-Score"] = str(threat_score)
    response.headers["X-HBDS-Action"] = action
    
    return response

# --- DASHBOARD ROUTES ---

@app.get("/", response_class=HTMLResponse)
async def get_dashboard():
    """Serves the dashboard directly to bypass Jinja2/Python 3.14 compatibility errors"""
    # Check for both index.html and index.html.html just in case
    potential_files = ["index.html", "index.html.html"]
    
    for filename in potential_files:
        target_path = os.path.join(TEMPLATE_DIR, filename)
        if os.path.exists(target_path):
            try:
                with open(target_path, "r", encoding="utf-8") as f:
                    content = f.read()
                return HTMLResponse(content=content)
            except Exception as e:
                return HTMLResponse(content=f"Error reading file: {e}", status_code=500)
                
    return HTMLResponse(
        content=f"❌ Dashboard not found at {TEMPLATE_DIR}. Please ensure index.html is in the templates folder.", 
        status_code=404
    )

@app.get("/api/stats")
async def get_stats():
    """Endpoint for the dashboard to pull real-time engine status"""
    return {
        "status": "ACTIVE",
        "engines": ["Random Forest", "Isolation Forest", "Gradient Boosting", "LSTM"],
        "neural_active": engine.has_neural
    }

if __name__ == "__main__":
    import uvicorn
    print(f"--- Launching HBDS Gateway on http://127.0.0.1:5000 ---")
    uvicorn.run(app, host="127.0.0.1", port=5000)
    @app.get("/admin-panel")
    async def admin_panel():
        return HTMLResponse(content="<h1>Admin Panel - Under Construction</h1><p>More features coming soon!</p>")   
    @app.get("/admin-panel")
    async def admin_portal():
        """This is a dummy sensitive endpoint to test the HBDS Blocking"""
        return {"status": "Access Granted", "message": "Welcome, Superuser"}
    @app.get("/admin-panel")
    async def admin_portal():
        """This is a dummy sensitive endpoint to test the HBDS Blocking"""
        return {"status": "Access Granted", "message": "Admin Area"}