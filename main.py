import schedule
import time
import sys
import threading
from watcher import check_prices
from web import Handler
from http.server import HTTPServer

def run_scheduler():
    check_prices()
    schedule.every().day.at("09:00").do(check_prices)
    while True:
        schedule.run_pending()
        time.sleep(60)

def run_web():
    port = 8080
    server = HTTPServer(("", port), Handler)
    print(f"🌐 웹 UI: http://localhost:{port}")
    server.serve_forever()

if __name__ == "__main__":
    print("🛫 FlightWatcher 시작!\n")

    web_thread = threading.Thread(target=run_web, daemon=True)
    web_thread.start()

    try:
        run_scheduler()
    except KeyboardInterrupt:
        print("\n👋 FlightWatcher 종료")
        sys.exit(0)
