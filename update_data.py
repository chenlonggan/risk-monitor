import json
from datetime import datetime, timezone, timedelta
import requests
import yfinance as yf

def fetch_yfinance_price(ticker_symbol):
    try:
        ticker = yf.Ticker(ticker_symbol)
        hist = ticker.history(period="5d")
        if hist.empty:
            return None
        latest = float(hist["Close"].iloc[-1])
        prev = float(hist["Close"].iloc[-2]) if len(hist) > 1 else latest
        change_pct = ((latest - prev) / prev) * 100 if prev else 0.0
        return {
            "value": round(latest, 2),
            "change_pct": round(change_pct, 2),
            "history": [round(float(x), 2) for x in hist["Close"].tolist()]
        }
    except Exception as e:
        print(f"Error fetching {ticker_symbol}: {e}")
        return None

def fetch_usd_inr():
    try:
        resp = requests.get("https://open.er-api.com/v6/latest/USD", timeout=10)
        data = resp.json()
        rate = data.get("rates", {}).get("INR")
        return round(float(rate), 2) if rate else None
    except Exception as e:
        print(f"Error fetching USD/INR: {e}")
        return None

def fetch_us_debt():
    try:
        url = "https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v2/accounting/od/debt_to_penny?sort=-record_date&page[size]=1"
        resp = requests.get(url, timeout=10)
        record = resp.json()["data"][0]
        debt_trillions = float(record["tot_pub_debt_out_amt"]) / 1e12
        return {
            "value": round(debt_trillions, 2),
            "date": record["record_date"]
        }
    except Exception as e:
        print(f"Error fetching US Debt: {e}")
        return None

def main():
    taipei_tz = timezone(timedelta(hours=8))
    now_str = datetime.now(taipei_tz).strftime("%Y/%m/%d %H:%M")

    tickers = {
        "orcl": "ORCL",      # 甲骨文
        "nasdaq": "^IXIC",   # 那斯達克指數
        "bizd": "BIZD",      # 私募信貸 BDC ETF
        "brent": "BZ=F",     # 布蘭特原油
        "sensex": "^BSESN"   # 印度 Sensex 指數
    }

    metrics = {}
    for key, symbol in tickers.items():
        res = fetch_yfinance_price(symbol)
        if res:
            metrics[key] = res

    usd_inr = fetch_usd_inr()
    if usd_inr:
        metrics["usd_inr"] = {"value": usd_inr}

    us_debt = fetch_us_debt()
    if us_debt:
        metrics["us_federal_debt"] = us_debt

    output = {
        "updated_at": now_str,
        "source": "GitHub Actions Auto-Crawler",
        "metrics": metrics
    }

    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"Successfully updated data.json at {now_str}")

if __name__ == "__main__":
    main()
  
