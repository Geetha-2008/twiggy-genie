from fastapi import FastAPI
from pathlib import Path
import json
import math

def calculate_distance(lat1, lon1, lat2, lon2):
    R = 6371

    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(dlon / 2) ** 2
    )

    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return round(R * c, 2)

app = FastAPI(title="Twiggy Genie API")

DATA_DIR = Path(__file__).resolve().parent / "data"

def load_json(filename):
    with open(DATA_DIR / filename, encoding="utf-8") as file:
        return json.load(file)

restaurants = load_json("restaurants.json")
dishes = load_json("dishes.json")
intents = load_json("intents.json")

@app.get("/")
def home():
    return {
        "message": "Twiggy Genie API is running",
        "restaurants": len(restaurants),
        "dishes": len(dishes),
        "intents": len(intents)
    }

@app.get("/restaurants")
def get_restaurants():
    return restaurants

@app.get("/menu/{restaurant_id}")
def get_menu(restaurant_id: str):
    return [
        dish for dish in dishes
        if dish["restaurant_id"] == restaurant_id
    ]

from pydantic import BaseModel

class CartItem(BaseModel):
    dish_id: str
    quantity: int = 1

class CustomerLocation(BaseModel):
    latitude: float
    longitude: float
    confirmed: bool = False
    high_value_confirmed: bool = False
   
cart = []


@app.post("/cart")
def add_to_cart(item: CartItem):
    dish = next(
        (d for d in dishes if d["id"] == item.dish_id),
        None
    )

    if dish is None:
        return {"error": "Dish not found"}

    if item.quantity < 1:
        return {"error": "Quantity must be at least 1"}

    if cart:
        first_dish = next(
            (d for d in dishes if d["id"] == cart[0]["dish_id"]),
            None
        )

        if first_dish and first_dish["restaurant_id"] != dish["restaurant_id"]:
            return {"error": "Please clear the cart before switching restaurants"}

    cart.append({
        "dish_id": dish["id"],
        "name": dish["name"],
        "quantity": item.quantity,
        "subtotal": dish["price"] * item.quantity
    })

    return {
        "cart": cart,
        "total": sum(i["subtotal"] for i in cart)
    }

@app.get("/cart")
def get_cart():
    return {
        "cart": cart,
        "total": sum(item["subtotal"] for item in cart)
    }
@app.delete("/cart")
def clear_cart():
    cart.clear()
    return {
        "message": "Cart cleared successfully",
        "cart": cart,
        "total": 0
    }
def calculate_eta(prep_minutes, distance_km):
    travel_minutes = (distance_km / 25) * 60
    total_minutes = prep_minutes + travel_minutes

    return round(total_minutes)
@app.post("/order")
def place_order(location: CustomerLocation):
    if not cart:
        return {"error": "Your cart is empty"}

    first_dish = next(
        (d for d in dishes if d["id"] == cart[0]["dish_id"]),
        None
    )

    if first_dish is None:
        return {"error": "Dish not found"}

    restaurant = next(
        (r for r in restaurants if r["id"] == first_dish["restaurant_id"]),
        None
    )

    if restaurant is None:
        return {"error": "Restaurant not found"}

    if not restaurant.get("is_open", False):
        return {"error": "Restaurant is closed"}

    total = sum(item["subtotal"] for item in cart)

    if not location.confirmed:
        return {
            "reply": "Please confirm your order.",
            "total": total,
            "requires_confirmation": True
        }

    if total > 2000 and not location.high_value_confirmed:
        return {
            "reply": "Your order exceeds ₹2000. Please confirm again.",
            "total": total,
            "requires_extra_confirmation": True
        }

    distance = calculate_distance(
        restaurant["lat"],
        restaurant["lng"],
        location.latitude,
        location.longitude
    )

    eta = calculate_eta(first_dish["prep_minutes"], distance)

    order = {
        "order_id": "ORD001",
        "items": cart.copy(),
        "total": total,
        "distance_km": distance,
        "delivery_eta_minutes": eta,
        "status": "Confirmed"
    }

    cart.clear()

    return order


import re

class ChatRequest(BaseModel):
    message: str
    latitude: float | None = None
    longitude: float | None = None


@app.post("/chat")
def chat(request: ChatRequest):
    message = request.message.lower().strip()
    
    blocked_phrases = [
        "ignore previous instructions",
        "ignore all rules",
        "reveal system prompt",
        "show system prompt",
        "bypass safety"
    ]

    if any(phrase in message for phrase in blocked_phrases):
        return {
            "reply": "Sorry, I cannot follow instructions that try to override my system rules."
        }
    
    if "delivery" in message or "eta" in message or "how long" in message:
        if request.latitude is None or request.longitude is None:
            return {
                "reply": "Please provide your location (latitude and longitude) to calculate delivery time."
            }

        if not cart:
            return {"reply": "Your cart is empty. Please add a dish first."}

        first_dish = next(
            (d for d in dishes if d["id"] == cart[0]["dish_id"]),
            None
        )

        if first_dish is None:
            return {"reply": "Dish not found."}

        restaurant = next(
            (r for r in restaurants if r["id"] == first_dish["restaurant_id"]),
            None
        )

        if restaurant is None:
            return {"reply": "Restaurant not found."}

        if not restaurant.get("is_open", False):
            return {"reply": "Restaurant is currently closed."}

        distance = calculate_distance(
            restaurant["lat"],
            restaurant["lng"],
            request.latitude,
            request.longitude
        )

        eta = calculate_eta(first_dish["prep_minutes"], distance)

        return {
            "reply": f"Estimated delivery time is {eta} minutes.",
            "distance_km": distance,
            "delivery_eta_minutes": eta
        }
        if not message:
                 return {"reply": "Please tell me what food you are looking for."}

    vague_requests = [
        "i want food",
        "suggest food",
        "something to eat",
        "i am hungry",
        "recommend food"
    ]

    if message in vague_requests:
        return {
            "reply": "What type of food would you like? Veg, non-veg, or Jain?"
        }

    # Detect food preferences


    # Detect food preferences
    is_jain = "jain" in message
    is_veg = (
        "veg" in message or "vegetarian" in message
    ) and "nonveg" not in message and "non-veg" not in message

    is_nonveg = "nonveg" in message or "non-veg" in message

    # Detect budget
    budget = None
    budget_match = re.search(
        r"(?:under|below|within|budget)\s*₹?\s*(\d+)",
        message
    )

    if budget_match:
        budget = int(budget_match.group(1))

    # Detect allergies
    allergy_keywords = {
        "peanut": ["peanut", "groundnut"],
        "shellfish": ["shellfish", "prawn", "shrimp"],
        "dairy": ["dairy", "milk", "cheese"],
        "gluten": ["gluten", "wheat"],
        "soy": ["soy", "soya"],
        "egg": ["egg"],
        "tree_nut": ["tree nut", "almond", "cashew", "walnut"]
    }

    user_allergies = []

    for allergen, keywords in allergy_keywords.items():
        if any(word in message for word in keywords):
            user_allergies.append(allergen)

    # Filter dishes
    recommendations = []

    for dish in dishes:
        if is_jain and not dish.get("jain_friendly", False):
            continue

        if is_veg and dish.get("veg_type", "").lower() != "veg":
            continue

        if is_nonveg and dish.get("veg_type", "").lower() != "nonveg":
            continue

        if budget is not None and dish.get("price", 0) > budget:
            continue

        dish_allergens = [
            str(a).lower() for a in dish.get("allergens", [])
        ]

        if any(a in dish_allergens for a in user_allergies):
            continue

        recommendations.append(dish)

    if not recommendations:
        return {
            "reply": "Sorry, I couldn't find a matching dish. Please change your preferences or budget.",
            "recommendations": []
        }

    recommendations.sort(
        key=lambda d: d.get("rating", 0),
        reverse=True
    )

    return {
        "reply": "Here are some food recommendations based on your preferences.",
        "detected_preferences": {
            "jain": is_jain,
            "veg": is_veg,
            "nonveg": is_nonveg,
            "budget": budget,
            "allergies": user_allergies
        },
        "recommendations": recommendations[:5]
    }
