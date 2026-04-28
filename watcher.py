import json
import os
from datetime import datetime
from api import get_cheapest_prices
from dotenv import load_dotenv
from notifier import send_telegram
from history import save_price, init_db
load_dotenv()
init_db()

MARKER = os.getenv("TRAVELPAYOUTS_MARKER", "")

def load_routes():
    with open("routes.json", "r", encoding="utf-8") as f:
        return json.load(f)["routes"]

def next_month_str(now):
    if now.month == 12:
        return now.replace(year=now.year + 1, month=1).strftime("%Y-%m")
    return now.replace(month=now.month + 1).strftime("%Y-%m")

def check_prices():
    routes = load_routes()
    now = datetime.now()
    months = [now.strftime("%Y-%m"), next_month_str(now)]

    print(f"\n{'='*50}")
    print(f"🔍 가격 체크 시작: {now.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*50}")

    for route in routes:
        for month in months:
            try:
                result = get_cheapest_prices(
                    origin=route["origin"],
                    destination=route["destination"],
                    departure_month=month
                )
                data = result.get("data", [])
                if not data:
                    print(f"⚠️  {route['name']} ({month}): 데이터 없음")
                    continue

                cheapest = data[0]
                price = cheapest.get("price", 0)
                airline = cheapest.get("airline", "N/A")
                departure = cheapest.get("departure_at", "N/A")[:10]
                raw_link = cheapest.get("link", "")
                link = f"https://www.aviasales.com{raw_link}?marker={MARKER}"

                print(f"✈️  {route['name']} ({month})")
                print(f"   최저가: {price:,}원 | 항공사: {airline} | 출발: {departure}")
                save_price(route["origin"], route["destination"], price, airline, departure)

                if price <= route.get("threshold", 999999999):
                    message = (
                        f"🚨 <b>특가 항공권 발견!</b>\n"
                        f"✈️ {route['name']}\n"
                        f"📅 출발일: {departure}\n"
                        f"💰 가격: {price:,}원\n"
                        f"🏢 항공사: {airline}\n"
                        f"🔗 {link}"
                    )
                    send_telegram(message)

            except Exception as e:
                print(f"❌ {route['name']} ({month}) 조회 실패: {e}")
