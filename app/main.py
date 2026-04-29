
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.database import HanaDB
from app.database_mssql import MsSqlDB
from app.sap_api import SapServiceLayer
import os
import csv
import json

app = FastAPI()

# Enable CORS for development convenience
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API Routes
@app.get("/api/shopify-errors")
def get_shopify_errors():
    try:
        env = os.getenv("APP_ENV", "DEV").upper()
        db = MsSqlDB(env=env)
        data = db.fetch_integration_errors()

        if data:
            csv_path = "data/bpa_orders.csv"
            with open(csv_path, 'w', newline='', encoding='utf-8') as f:
                fieldnames = data[0].keys()
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(data)
            print(f"Saved Shopify Errors data to {csv_path}")

        return data
    except Exception as e:
        print(f"Error fetching shopify errors: {e}")
        # Return empty list or 500? User friendly implies we might want to handle gracefully
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/sap-data")
def get_sap_data():
    try:
        # Read from environment variable, default to DEV
        env = os.getenv("APP_ENV", "DEV").upper()
        print(f"Fetching data using environment: {env}")
        db = HanaDB(env=env) 
        data = db.fetch_sap_data()

        # Save to CSV
        if data:
            csv_path = "data/sapgl.csv"
            with open(csv_path, 'w', newline='', encoding='utf-8') as f:
                fieldnames = data[0].keys()
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(data)
            print(f"Saved SAP GL data to {csv_path}")

        return data
    except Exception as e:
        # Log error
        print(f"Error fetching data: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/post-step1")
async def post_step1(request: Request):
    try:
        payload = await request.json()
        os.makedirs("data", exist_ok=True)
        with open("data/step1_payload.json", "w", encoding='utf-8') as f:
            json.dump(payload, f, indent=2)

        env = os.getenv("APP_ENV", "DEV").upper()
        sap = SapServiceLayer(env=env)
        result = sap.post_internal_reconciliations(payload)

        with open("data/step1_response.json", "w", encoding='utf-8') as f:
            json.dump(result, f, indent=2)

        if result["status_code"] not in (200, 201, 204):
            raise HTTPException(status_code=result["status_code"], detail=result.get("text", "SAP Error"))
            
        return {"message": "Success", "data": result["json"]}
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error posting step 1: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/post-step2")
async def post_step2(request: Request):
    try:
        payload = await request.json()
        os.makedirs("data", exist_ok=True)
        with open("data/step2_payload.json", "w", encoding='utf-8') as f:
            json.dump(payload, f, indent=2)

        env = os.getenv("APP_ENV", "DEV").upper()
        sap = SapServiceLayer(env=env)
        result = sap.post_journal_entries(payload)

        with open("data/step2_response.json", "w", encoding='utf-8') as f:
            json.dump(result, f, indent=2)

        if result["status_code"] not in (200, 201, 204):
            raise HTTPException(status_code=result["status_code"], detail=result.get("text", "SAP Error"))
            
        return {"message": "Success", "data": result["json"]}
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error posting step 2: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/post-step3")
async def post_step3(request: Request):
    try:
        payload = await request.json()
        os.makedirs("data", exist_ok=True)
        with open("data/step3_payload.json", "w", encoding='utf-8') as f:
            json.dump(payload, f, indent=2)

        env = os.getenv("APP_ENV", "DEV").upper()
        sap = SapServiceLayer(env=env)
        result = sap.post_internal_reconciliations(payload)

        with open("data/step3_response.json", "w", encoding='utf-8') as f:
            json.dump(result, f, indent=2)

        if result["status_code"] not in (200, 201, 204):
            raise HTTPException(status_code=result["status_code"], detail=result.get("text", "SAP Error"))
            
        return {"message": "Success", "data": result["json"]}
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error posting step 3: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/save-json")
async def save_json(request: Request):
    try:
        data = await request.json()
        filename = data.get("filename", "payload_unnamed.json")
        payload = data.get("payload")
        
        os.makedirs("data", exist_ok=True)
        # Ensure filename is safe (basic check)
        filename = os.path.basename(filename)
        
        with open(f"data/{filename}", "w", encoding='utf-8') as f:
            json.dump(payload, f, indent=2)
            
        print(f"Auto-saved JSON to data/{filename}")
        return {"message": f"Saved to {filename}"}
    except Exception as e:
        print(f"Error saving JSON: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Mount Static Files (Frontend)
# Serve current directory files
app.mount("/", StaticFiles(directory=".", html=True), name="static")
