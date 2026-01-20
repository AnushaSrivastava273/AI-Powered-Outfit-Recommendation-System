from pydantic import BaseModel
from typing import List, Optional, Dict

class Product(BaseModel):
    id: str
    name: str
    category: str  # top, bottom, footwear, accessory
    colors: List[str]
    style: str # casual, streetwear, athleisure, formal
    season: List[str] # summer, winter, fall, spring, all
    occasion: List[str] # casual, gym, outing, formal
    price: float
    gender: str # male, female, unisex

class Outfit(BaseModel):
    items: Dict[str, Product]
    match_score: float
