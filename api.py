"""
Production REST API Microservice for Indian Postal Address Parsing & Standardization.
Provides high-throughput endpoints for single/batch address standardization,
India Post DIGIPIN generation, and active learning triage metrics.
"""

import os
import time
from typing import List, Optional
from pydantic import BaseModel
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from src.pipeline import AddressParsingPipeline
from src.digipin_generator import encode_digipin, decode_digipin, generate_postal_barcode_data
from src.active_learning import ActiveLearningTriage

# Initialize FastAPI App
app = FastAPI(
    title="India Postal Address Parsing & Standardization API",
    description="High-performance NLP and ML pipeline for noisy, abbreviated, multilingual Indian address standardization and DIGIPIN generation.",
    version="2.0.0"
)

# Enable CORS for frontend integrations
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Singleton pipeline instances
pipeline: Optional[AddressParsingPipeline] = None
triage: Optional[ActiveLearningTriage] = None

@app.on_event("startup")
def load_models():
    """Initializes models upon server launch."""
    global pipeline, triage
    pipeline = AddressParsingPipeline(
        models_dir="d:/AIML/models",
        geo_data_path="d:/AIML/data/geo_data.json"
    )
    triage = ActiveLearningTriage()
    print("Address Parsing Pipeline & Triage Engine loaded successfully.")


# Request & Response Schemas
class StandardizeRequest(BaseModel):
    raw_address: str
    online_geocode: bool = False

class BatchStandardizeRequest(BaseModel):
    addresses: List[str]
    online_geocode: bool = False

class DigipinRequest(BaseModel):
    latitude: float
    longitude: float

class DigipinDecodeRequest(BaseModel):
    digipin: str


# Endpoints
@app.get("/")
def root():
    """Health check and service metadata."""
    return {
        "service": "India Postal Address Parsing & Standardization API",
        "version": "2.0.0",
        "status": "HEALTHY",
        "supported_scripts": ["Latin / English", "Tamil (தமிழ்)", "Devanagari / Hindi (हिन्दी)"],
        "pipeline_latency_target": "< 5 ms"
    }

@app.post("/api/v1/standardize")
def standardize_address(req: StandardizeRequest):
    """Standardizes a single unstructured, noisy, or multilingual Indian address."""
    if not req.raw_address.strip():
        raise HTTPException(status_code=400, detail="raw_address cannot be empty.")
        
    t0 = time.time()
    res = pipeline.process(req.raw_address, online_geocode=req.online_geocode)
    duration_ms = round((time.time() - t0) * 1000, 2)
    
    # Calculate DIGIPIN and barcode
    geo = res.get("steps", {}).get("geospatial_validation", {})
    coords = geo.get("coordinates")
    digipin = None
    barcode = None
    if coords and coords[0] is not None and coords[1] is not None:
        digipin = encode_digipin(coords[0], coords[1])
        barcode = generate_postal_barcode_data(res["standardized_address"], digipin)
        
    # Active Learning Triage evaluation
    triage_info = triage.evaluate_and_route(res, req.raw_address)
    
    return {
        "raw_address": req.raw_address,
        "standardized_address": res["standardized_address"],
        "formatted_postal_card": res["formatted_address"],
        "overall_confidence": res["overall_confidence"],
        "coordinates": coords,
        "digipin": digipin,
        "postal_barcode": barcode,
        "deliverability": res.get("deliverability", {}),
        "triage_decision": triage_info["status"],
        "triage_severity": triage_info["severity"],
        "diagnostics": triage_info["reasons"],
        "latency_ms": duration_ms
    }

@app.post("/api/v1/batch")
def batch_standardize(req: BatchStandardizeRequest):
    """Batched standardization for courier manifests and shipping batch runs."""
    if not req.addresses:
        raise HTTPException(status_code=400, detail="addresses list cannot be empty.")
        
    t0 = time.time()
    results = []
    for addr in req.addresses:
        res = pipeline.process(addr, online_geocode=req.online_geocode)
        geo = res.get("steps", {}).get("geospatial_validation", {})
        coords = geo.get("coordinates")
        digipin = encode_digipin(coords[0], coords[1]) if coords and coords[0] is not None else None
        
        results.append({
            "raw_address": addr,
            "standardized_address": res["standardized_address"],
            "overall_confidence": res["overall_confidence"],
            "digipin": digipin
        })
        
    total_duration_ms = round((time.time() - t0) * 1000, 2)
    avg_duration_ms = round(total_duration_ms / len(req.addresses), 2)
    
    return {
        "total_processed": len(req.addresses),
        "total_duration_ms": total_duration_ms,
        "avg_latency_ms_per_address": avg_duration_ms,
        "results": results
    }

@app.post("/api/v1/digipin/encode")
def encode_digipin_endpoint(req: DigipinRequest):
    """Encodes latitude and longitude into a 10-character India Post DIGIPIN."""
    digipin = encode_digipin(req.latitude, req.longitude)
    return {
        "latitude": req.latitude,
        "longitude": req.longitude,
        "digipin": digipin
    }

@app.post("/api/v1/digipin/decode")
def decode_digipin_endpoint(req: DigipinDecodeRequest):
    """Decodes a DIGIPIN string into bounding box and centroid coordinates."""
    decoded = decode_digipin(req.digipin)
    if not decoded:
        raise HTTPException(status_code=400, detail="Invalid DIGIPIN format.")
    return decoded

@app.get("/api/v1/metrics")
def get_metrics():
    """Returns real-time triage queue and operational metrics."""
    return triage.get_triage_stats()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=True)
