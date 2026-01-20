# AI-Powered Outfit Recommendation System

A production-grade, high-performance backend system for generating complete fashion outfits (Top, Bottom, Footwear, Accessory) based on a single base product.

##  Performance Overview
- **Target Latency:** < 200ms
- **Actual Latency:** ~2-15ms (on mock data)
- **Caching Strategy:** In-memory TTL cache
- **LLM Usage:** Zero at request time (deterministic logic for speed and reliability)

---

##  System Architecture
The system is built using **FastAPI** for its asynchronous capabilities and performance. The architecture follows a modular service-oriented pattern:

1.  **API Layer (`app/main.py`)**: Handles REST requests, validation via Pydantic, and caching.
2.  **Recommendation Service (`app/services/recommender.py`)**: Core engine that handles filtering and candidate selection.
3.  **Scoring Utility (`app/utils/scoring.py`)**: Deterministic weighted scoring algorithm.
4.  **Data Layer (`app/data/products.json`)**: In-memory JSON product catalog (can be swapped for Redis/Postgres).

### Data Flow
1.  User sends `base_product_id` and `budget`.
2.  System checks **In-memory Cache** for an existing recommendation.
3.  If cache miss:
    - Load base product context.
    - Filter candidates for other categories based on **Hard Filters** (Gender, Season, Occasion).
    - Generate outfit combinations using **Greedy Sampling**.
    - Calculate **Weighted Match Score** for each combination.
    - Select top N recommendations.
    - Save to cache.
4.  Return response.

---

##  Recommendation Logic & Scoring

### 1. Hard Filters (Pruning)
To ensure recommendations make sense, we apply strict filtering before scoring:
- **Gender Match**: Items must match the base product gender or be `unisex`.
- **Season Compatibility**: Overlap in seasons (e.g., Summer items shouldn't be paired with heavy Winter gear unless defined as `all`).
- **Occasion Alignment**: Ensuring the outfit is context-appropriate (e.g., Gym + Gym).
- **Budget Constraint**: Total outfit price must be <= User Budget.

### 2. Weighted Scoring Algorithm
The match score (0.0 to 1.0) is calculated as:
```
match_score = (0.35 * color_score) + 
              (0.30 * style_score) + 
              (0.20 * occasion_score) + 
              (0.10 * season_score) + 
              (0.05 * budget_score)
```

- **Color Harmony**: Checks for overlaps or predefined complementary pairs.
- **Style Compatibility**: Rewards exact style matches and allows compatible transitions (e.g., Streetwear + Athleisure).
- **Occasion/Season**: Measures the degree of overlap.
- **Budget**: Simple binary or proximity score.

---

##  Performance Optimization
- **Precomputed Indexes**: Products are indexed by category on startup to avoid O(N) scans.
- **Greedy Sampling**: Instead of O(K^N) cartesian product (which explodes with large catalogs), we use randomized sampling from refined candidate pools.
- **In-Memory Cache**: Rapidly serves frequent requests for popular items.
- **Type Safety**: Pydantic ensures zero overhead in parsing and validation errors.

---

##  How to Run Locally

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Start the Server
```bash
uvicorn app.main:app --reload
```

### 3. Test the Endpoint
Using `test_latency.py`:
```bash
python test_latency.py
```

Or using `curl`:
```bash
curl -X POST "http://127.0.0.1:8000/recommend-outfits" \
     -H "Content-Type: application/json" \
     -d '{"base_product_id": "nike_dunk_pink", "budget": 30000}'
```

---

##  Assumptions & Trade-offs
- **Deterministic Approach**: We chose deterministic logic over real-time LLM inference to meet the <1s latency SLA. AI can be used for **pre-computing** embeddings or tags, but not in the request path.
- **In-Memory Storage**: Assuming the product catalog fits in memory (<100k products). For millions of items, a vector database (like Milvus/Pinecone) or ElasticSearch would be used for the candidate selection step.
- **Sampling vs Exhaustive**: Greedy sampling provides high-quality results instantly, even if it doesn't always find the "mathematically perfect" global maximum.
