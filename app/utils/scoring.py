from typing import List, Dict
from ..models import Product

def calculate_color_score(base_colors: List[str], item_colors: List[str]) -> float:
    """
    Calculates a score based on color harmony. 
    Currently uses an overlap check and a list of predefined harmonious pairs.
    """
    # Simplified color harmony: matches or complementary
    # For now, let's say if there's any overlap, it's good.
    # We can also add common harmonies like (black, white), (blue, beige)
    harmonies = [
        ({"pink", "white"}, 1.0),
        ({"black", "white"}, 0.9),
        ({"blue", "beige"}, 0.8),
        ({"black", "grey"}, 0.9),
        ({"white", "blue"}, 0.8),
    ]
    
    # Check for direct overlap
    if set(base_colors) & set(item_colors):
        return 1.0
        
    # Check harmonies
    for harmony, score in harmonies:
        if set(base_colors).issubset(harmony) and set(item_colors).issubset(harmony):
            return score
            
    return 0.5 # Neutral fallback

def calculate_style_score(base_style: str, item_style: str) -> float:
    """
    Calculates style compatibility. 
    Exact matches score 1.0, while compatible style transitions score 0.7.
    """
    if base_style == item_style:
        return 1.0
    
    # Define style compatibility
    compatibility = {
        "streetwear": ["casual", "athleisure"],
        "athleisure": ["casual", "streetwear"],
        "formal": ["casual"],
        "casual": ["streetwear", "athleisure", "formal"]
    }
    
    if item_style in compatibility.get(base_style, []):
        return 0.7
        
    return 0.3

def calculate_occasion_score(base_occasions: List[str], item_occasions: List[str]) -> float:
    """Checks for overlap in intended usage/occasions."""
    overlap = set(base_occasions) & set(item_occasions)
    if overlap:
        return 1.0
    return 0.2

def calculate_season_score(base_seasons: List[str], item_seasons: List[str]) -> float:
    if "all" in base_seasons or "all" in item_seasons:
        return 1.0
    overlap = set(base_seasons) & set(item_seasons)
    if overlap:
        return 1.0
    return 0.3

def calculate_budget_score(current_total: float, budget: float) -> float:
    if current_total <= budget:
        # Higher score if closer to budget but not over? 
        # Actually, maybe just 1.0 if under, 0 if over.
        return 1.0
    return 0.0

def get_match_score(base_product: Product, outfit_items: Dict[str, Product], budget: float) -> float:
    """
    Main scoring function. Combines weighted scores from color, style, occasion, 
    season, and budget adherence.
    """
    # Weights
    # 0.35 * color_score +
    # 0.30 * style_score +
    # 0.20 * occasion_score +
    # 0.10 * season_score +
    # 0.05 * budget_score
    
    total_color_score = 0
    total_style_score = 0
    total_occasion_score = 0
    total_season_score = 0
    total_price = sum(item.price for item in outfit_items.values())
    
    num_items = len(outfit_items)
    if num_items == 0: return 0
    
    for category, item in outfit_items.items():
        if item.id == base_product.id: continue
        total_color_score += calculate_color_score(base_product.colors, item.colors)
        total_style_score += calculate_style_score(base_product.style, item.style)
        total_occasion_score += calculate_occasion_score(base_product.occasion, item.occasion)
        total_season_score += calculate_season_score(base_product.season, item.season)
        
    avg_color = total_color_score / num_items
    avg_style = total_style_score / num_items
    avg_occasion = total_occasion_score / num_items
    avg_season = total_season_score / num_items
    budget_score = calculate_budget_score(total_price, budget)
    
    match_score = (
        0.35 * avg_color +
        0.30 * avg_style +
        0.20 * avg_occasion +
        0.10 * avg_season +
        0.05 * budget_score
    )
    
    return round(match_score, 2)
