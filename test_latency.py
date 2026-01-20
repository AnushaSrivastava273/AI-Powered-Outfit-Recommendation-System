import httpx
import time
import json

def test_recommendation(base_id, budget):
    url = "http://127.0.0.1:8000/recommend-outfits"
    payload = {
        "base_product_id": base_id,
        "budget": budget
    }
    
    print(f"\nTesting with product: {base_id}, Budget: {budget}")
    
    try:
        start = time.time()
        response = httpx.post(url, json=payload, timeout=5.0)
        end = time.time()
        
        if response.status_code == 200:
            result = response.json()
            print(f"Latency (reported by API): {result['latency_ms']}ms")
            print(f"Number of outfits: {len(result['outfits'])}")
            if result['outfits']:
                first_outfit = result['outfits'][0]
                print(f"Top Match Score: {first_outfit['match_score']}")
                items = [f"{p['category']}: {p['name']}" for p in first_outfit['items'].values()]
                print(f"Items: {', '.join(items)}")
        else:
            print(f"Error! Status: {response.status_code}")
            
    except Exception as e:
        print(f"Failed to connect: {e}")

if __name__ == "__main__":
    test_recommendation("nike_dunk_pink", 30000)
    test_recommendation("adidas_ultraboost_black", 50000)
    test_recommendation("compression_shirt_white", 10000)
