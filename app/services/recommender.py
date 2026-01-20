import json
import os
import random
from typing import List, Dict, Optional
from ..models import Product, Outfit
from ..utils.scoring import get_match_score

class RecommenderService:
    def __init__(self, data_path: str):
        self.products: Dict[str, Product] = {}
        self.categories: Dict[str, List[Product]] = {
            "top": [],
            "bottom": [],
            "footwear": [],
            "accessory": []
        }
        self._load_data(data_path)

    def _load_data(self, data_path: str):
        if not os.path.exists(data_path):
            raise FileNotFoundError(f"Data file not found at {data_path}")
        
        with open(data_path, 'r') as f:
            data = json.load(f)
            for item in data:
                product = Product(**item)
                self.products[product.id] = product
                self.categories[product.category].append(product)

    def get_product(self, product_id: str) -> Optional[Product]:
        return self.products.get(product_id)

    def generate_recommendations(self, base_product_id: str, budget: float, limit: int = 5) -> List[Outfit]:
        """
        Generates outfit recommendations by:
        1. Identifying the base product.
        2. Filtering candidates by gender, season, and occasion.
        3. Sampling combinations that fit the budget.
        4. Scoring and ranking the results.
        """
        base_product = self.get_product(base_product_id)
        if not base_product:
            return []

        # Categories to fill
        target_categories = ["top", "bottom", "footwear", "accessory"]
        target_categories.remove(base_product.category)

        # Filters
        def is_compatible(item: Product) -> bool:
            # 1. Gender match (or unisex)
            if item.gender != "unisex" and base_product.gender != "unisex" and item.gender != base_product.gender:
                return False
            
            # 2. Season overlap
            if "all" not in base_product.season and "all" not in item.season:
                if not set(base_product.season) & set(item.season):
                    return False
            
            # 3. Occasion overlap
            if not set(base_product.occasion) & set(item.occasion):
                return False
            
            return True

        # Find candidates for each category
        candidates = {}
        for cat in target_categories:
            cat_candidates = [p for p in self.categories[cat] if is_compatible(p)]
            candidates[cat] = cat_candidates

        # Generate outfits using a cartesian-product-like approach or random sampling if count is high
        # To keep it fast (<200ms), we can't do exhaustive search if many products.
        # But our mock data is small.
        
        outfits = []
        
        # Simple heuristic: try to build combinations
        # For a production system with millions of products, we'd use vector search or precomputed sets.
        # Here we can do a smart sampling.
        
        # We'll generate a few random combinations from candidates and score them.
        for _ in range(50): # Try 50 combinations
            current_items = {base_product.category: base_product}
            valid_outfit = True
            
            for cat in target_categories:
                if not candidates[cat]:
                    valid_outfit = False
                    break
                # Pick a random candidate that fits budget
                # Note: this is a simple greedy approach. A better one would look at total price.
                current_items[cat] = random.choice(candidates[cat])
            
            if valid_outfit:
                total_price = sum(p.price for p in current_items.values())
                if total_price <= budget:
                    score = get_match_score(base_product, current_items, budget)
                    outfits.append(Outfit(items=current_items, match_score=score))

        # Sort by score and remove duplicates (item IDs set)
        outfits.sort(key=lambda x: x.match_score, reverse=True)
        
        # Dedup items
        unique_outfits = []
        seen_ids = set()
        for o in outfits:
            ids = tuple(sorted([p.id for p in o.items.values()]))
            if ids not in seen_ids:
                unique_outfits.append(o)
                seen_ids.add(ids)
            if len(unique_outfits) >= limit:
                break
                
        return unique_outfits

# Initialize service
DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "products.json")
recommender = RecommenderService(DATA_PATH)
