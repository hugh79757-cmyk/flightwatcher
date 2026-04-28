import json
import os
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
from api import get_cheapest_prices, get_price_calendar, get_pexels_image
from dotenv import load_dotenv

load_dotenv()

MARKER = os.getenv("TRAVELPAYOUTS_MARKER", "")

CITY_IMAGES = {}

CITY_KO = {
    "TYO": "도쿄", "OSA": "오사카", "BKK": "방콕",
    "SIN": "싱가포르", "HKG": "홍콩", "CDG": "파리",
    "LHR": "런던", "JFK": "뉴욕", "LAX": "로스앤젤레스",
    "ICN": "인천", "DPS": "발리", "NRT": "나리타",
}

CITY_EN = {
    "TYO": "tokyo", "OSA": "osaka", "BKK": "bangkok",
    "SIN": "singapore", "HKG": "hong kong", "CDG": "paris",
    "LHR": "london", "JFK": "new york", "LAX": "los angeles",
    "ICN": "incheon", "DPS": "bali", "NRT": "tokyo",
}

def load_routes():
    with open("routes.json", "r", encoding="utf-8") as f:
        return json.load(f)["routes"]

def next_month_str(now):
    if now.month == 12:
        return now.replace(year=now.year + 1, month=1).strftime("%Y-%m")
    return now.replace(month=now.month + 1).strftime("%Y-%m")

def get_city_image(iata: str) -> str:
    if iata not in CITY_IMAGES:
        query = CITY_EN.get(iata, iata)
        CITY_IMAGES[iata] = get_pexels_image(f"{query} city travel")
    return CITY_IMAGES[iata]

def build_html():
    routes = load_routes()
    now = datetime.now()
    months = [now.strftime("%Y-%m"), next_month_str(now)]
    hero_image = get_pexels_image("airplane sky travel")

    cards_html = ""
    for route in routes:
        dest = route["destination"]
        city_name = CITY_KO.get(dest, dest)
        city_image = get_city_image(dest)
        threshold = route.get("threshold", 0)

        best_price = None
        best_airline = ""
        best_date = ""
        best_link = ""

        for month in months:
            try:
                result = get_cheapest_prices(route["origin"], dest, month)
                data = result.get("data", [])
                if data:
                    p = data[0].get("price", 0)
                    if best_price is None or p < best_price:
                        best_price = p
                        best_airline = data[0].get("airline", "")
                        best_date = data[0].get("departure_at", "")[:10]
                        raw_link = data[0].get("link", "")
                        best_link = f"https://www.aviasales.com{raw_link}?marker={MARKER}"
            except Exception:
                pass

        if best_price is None:
            price_html = "<span class='no-data'>데이터 없음</span>"
            badge_html = ""
            btn_html = ""
        else:
            is_deal = best_price <= threshold
            badge_html = "<span class='badge deal'>🔥 특가!</span>" if is_deal else ""
            price_color = "#ff6b6b" if is_deal else "#ffffff"
            price_html = f"<span class='price' style='color:{price_color}'>{best_price:,}원</span>"
            btn_html = f"<a href='{best_link}' target='_blank' class='btn'>예약하기 →</a>"

        cards_html += f"""
        <div class='card' style='background-image: linear-gradient(to bottom, rgba(0,0,0,0.2), rgba(0,0,0,0.75)), url({city_image});'>
            <div class='card-content'>
                {badge_html}
                <div class='card-title'>{route['name']}</div>
                <div class='card-city'>{city_name}</div>
                <div class='card-meta'>📅 {best_date} &nbsp;|&nbsp; ✈️ {best_airline}</div>
                <div class='card-price'>{price_html}</div>
                <div class='card-threshold'>알림 기준: {threshold:,}원 이하</div>
                {btn_html}
            </div>
        </div>
        """

    updated = now.strftime("%Y-%m-%d %H:%M:%S")

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>✈️ FlightWatcher</title>
<style>
  @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@300;400;600;700&display=swap');

  * {{ margin: 0; padding: 0; box-sizing: border-box; }}

  body {{
    font-family: 'Noto Sans KR', sans-serif;
    background: #0a0a0a;
    color: #fff;
    min-height: 100vh;
  }}

  /* 히어로 섹션 */
  .hero {{
    position: relative;
    height: 420px;
    background-image: linear-gradient(to bottom, rgba(0,0,0,0.3), rgba(10,10,10,1)),
                      url({hero_image});
    background-size: cover;
    background-position: center;
    display: flex;
    align-items: center;
    justify-content: center;
    text-align: center;
    flex-direction: column;
    gap: 12px;
  }}

  .hero h1 {{
    font-size: 3rem;
    font-weight: 700;
    letter-spacing: -1px;
    text-shadow: 0 2px 20px rgba(0,0,0,0.8);
  }}

  .hero p {{
    font-size: 1.1rem;
    color: rgba(255,255,255,0.75);
    font-weight: 300;
  }}

  .hero .updated {{
    font-size: 0.8rem;
    color: rgba(255,255,255,0.45);
    margin-top: 4px;
  }}

  /* 카드 그리드 */
  .container {{
    max-width: 1200px;
    margin: 0 auto;
    padding: 48px 24px;
  }}

  .section-title {{
    font-size: 1.4rem;
    font-weight: 600;
    margin-bottom: 28px;
    color: rgba(255,255,255,0.9);
    border-left: 4px solid #4fc3f7;
    padding-left: 14px;
  }}

  .grid {{
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
    gap: 24px;
  }}

  .card {{
    border-radius: 20px;
    overflow: hidden;
    background-size: cover;
    background-position: center;
    height: 320px;
    display: flex;
    align-items: flex-end;
    transition: transform 0.3s ease, box-shadow 0.3s ease;
    cursor: pointer;
    border: 1px solid rgba(255,255,255,0.08);
  }}

  .card:hover {{
    transform: translateY(-6px);
    box-shadow: 0 20px 60px rgba(0,0,0,0.6);
  }}

  .card-content {{
    padding: 24px;
    width: 100%;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }}

  .badge {{
    display: inline-block;
    padding: 4px 10px;
    border-radius: 20px;
    font-size: 0.75rem;
    font-weight: 600;
    width: fit-content;
    margin-bottom: 4px;
  }}

  .badge.deal {{
    background: rgba(255, 107, 107, 0.9);
    color: #fff;
  }}

  .card-title {{
    font-size: 1.2rem;
    font-weight: 700;
    line-height: 1.3;
  }}

  .card-city {{
    font-size: 0.85rem;
    color: rgba(255,255,255,0.6);
    font-weight: 300;
  }}

  .card-meta {{
    font-size: 0.8rem;
    color: rgba(255,255,255,0.55);
    margin-top: 2px;
  }}

  .card-price {{
    margin-top: 4px;
  }}

  .price {{
    font-size: 1.8rem;
    font-weight: 700;
    letter-spacing: -1px;
  }}

  .no-data {{
    font-size: 1rem;
    color: rgba(255,255,255,0.4);
  }}

  .card-threshold {{
    font-size: 0.72rem;
    color: rgba(255,255,255,0.35);
  }}

  .btn {{
    display: inline-block;
    margin-top: 10px;
    padding: 10px 20px;
    background: rgba(79, 195, 247, 0.9);
    color: #000;
    border-radius: 10px;
    font-size: 0.85rem;
    font-weight: 700;
    text-decoration: none;
    width: fit-content;
    transition: background 0.2s;
  }}

  .btn:hover {{
    background: #fff;
  }}

  /* 푸터 */
  footer {{
    text-align: center;
    padding: 32px;
    color: rgba(255,255,255,0.25);
    font-size: 0.8rem;
  }}
</style>
</head>
<body>

<div class="hero">
  <h1>✈️ FlightWatcher</h1>
  <p>관심 노선의 최저가를 실시간으로 감시합니다</p>
  <div class="updated">마지막 업데이트: {updated}</div>
</div>

<div class="container">
  <div class="section-title">🔥 관심 노선 최저가</div>
  <div class="grid">
    {cards_html}
  </div>
</div>

<footer>
  Powered by Travelpayouts &amp; Pexels &nbsp;|&nbsp; FlightWatcher
</footer>

</body>
</html>"""
    return html


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        html = build_html()
        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(html.encode("utf-8"))

    def log_message(self, format, *args):
        print(f"[{datetime.now().strftime('%H:%M:%S')}] {args[0]} {args[1]}")


if __name__ == "__main__":
    port = 8080
    print(f"🌐 FlightWatcher 웹 서버 시작!")
    print(f"👉 브라우저에서 열기: http://localhost:{port}")
    print(f"종료하려면 Ctrl+C\n")
    server = HTTPServer(("", port), Handler)
    server.serve_forever()
