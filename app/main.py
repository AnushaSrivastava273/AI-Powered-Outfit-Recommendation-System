from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict
import time

from .models import Outfit
from .services.recommender import recommender
from .services.cache import cache

app = FastAPI(title="AI Outfit Recommendation System")

class RecommendationRequest(BaseModel):
    base_product_id: str
    budget: float

class RecommendationResponse(BaseModel):
    outfits: List[Outfit]
    latency_ms: float

@app.post("/recommend-outfits", response_model=RecommendationResponse)
async def recommend_outfits(request: RecommendationRequest):
    start_time = time.time()
    
    # Check cache
    cache_key = f"{request.base_product_id}_{request.budget}"
    cached_result = cache.get(cache_key)
    if cached_result:
        latency = (time.time() - start_time) * 1000
        return RecommendationResponse(outfits=cached_result, latency_ms=round(latency, 2))

    # Generate recommendations
    outfits = recommender.generate_recommendations(request.base_product_id, request.budget)
    
    if not outfits:
        # Check if product even exists
        if not recommender.get_product(request.base_product_id):
            raise HTTPException(status_code=404, detail="Base product not found")
        # Product exists but no outfits found
        return RecommendationResponse(outfits=[], latency_ms=round((time.time() - start_time) * 1000, 2))

    # Store in cache
    cache.set(cache_key, outfits)
    
    latency = (time.time() - start_time) * 1000
    return RecommendationResponse(outfits=outfits, latency_ms=round(latency, 2))

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
