import requests
import os
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("TRAVELPAYOUTS_API_TOKEN")
MARKER = os.getenv("TRAVELPAYOUTS_MARKER")
PEXELS_API_KEY = os.getenv("PEXELS_API_KEY")
BASE_URL = "https://api.travelpayouts.com"

def get_cheapest_prices(origin: str, destination: str, departure_month: str, currency: str = "krw"):
    url = f"{BASE_URL}/aviasales/v3/prices_for_dates"
    params = {
        "origin": origin,
        "destination": destination,
        "departure_at": departure_month,
        "one_way": "true",
        "currency": currency,
        "sorting": "price",
        "limit": 5,
        "token": TOKEN
    }
    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()
    return response.json()

def get_price_calendar(origin: str, destination: str, departure_month: str, currency: str = "krw"):
    url = f"{BASE_URL}/v2/prices/month-matrix"
    params = {
        "origin": origin,
        "destination": destination,
        "month": f"{departure_month}-01",
        "currency": currency,
        "token": TOKEN
    }
    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()
    return response.json()

def get_pexels_image(query: str) -> str:
    """Pexels에서 도시 이미지 URL 가져오기"""
    if not PEXELS_API_KEY:
        return "https://images.pexels.com/photos/62623/wing-plane-flying-airplane-62623.jpeg"
    headers = {"Authorization": PEXELS_API_KEY}
    params = {"query": query, "per_page": 1, "orientation": "landscape"}
    try:
        response = requests.get("https://api.pexels.com/v1/search", headers=headers, params=params, timeout=10)
        data = response.json()
        photos = data.get("photos", [])
        if photos:
            return photos[0]["src"]["large2x"]
    except Exception:
        pass
    return "https://images.pexels.com/photos/62623/wing-plane-flying-airplane-62623.jpeg"
