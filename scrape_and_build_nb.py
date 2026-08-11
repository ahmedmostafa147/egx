import json
import re
import math
from concurrent.futures import ThreadPoolExecutor
from bs4 import BeautifulSoup
from curl_cffi import requests as cffi_requests
import yfinance as yf
import pandas as pd
import numpy as np

EGX_STOCKS = [
    {"symbol": "COMI", "yf": "COMI.CA", "name": "البنك التجاري الدولي"},
    {"symbol": "TMGH", "yf": "TMGH.CA", "name": "طلعت مصطفى القابضة"},
    {"symbol": "SWDY", "yf": "SWDY.CA", "name": "السويدي إليكتريك"},
    {"symbol": "MFPC", "yf": "MFPC.CA", "name": "مصر لإنتاج السماد - موبكو"},
    {"symbol": "ABUK", "yf": "ABUK.CA", "name": "أبو قير للأسمدة"},
    {"symbol": "EAST", "yf": "EAST.CA", "name": "إيسترن كومباني"},
    {"symbol": "HRHO", "yf": "HRHO.CA", "name": "إي أف جي القابضة"},
    {"symbol": "EFIH", "yf": "EFIH.CA", "name": "إي فاينانس"},
    {"symbol": "HELI", "yf": "HELI.CA", "name": "مصر الجديدة للإسكان"},
    {"symbol": "AMOC", "yf": "AMOC.CA", "name": "أموك للبترول"},
    {"symbol": "ISPH", "yf": "ISPH.CA", "name": "ابن سينا فارما"},
    {"symbol": "ORWE", "yf": "ORWE.CA", "name": "النساجون الشرقيون"},
    {"symbol": "ETRS", "yf": "ETRS.CA", "name": "إيجيترانس"},
    {"symbol": "CICH", "yf": "CICH.CA", "name": "سي آي كابيتال"},
    {"symbol": "JUFO", "yf": "JUFO.CA", "name": "جهينة للصناعات الغذائية"},
    {"symbol": "PHDC", "yf": "PHDC.CA", "name": "بالم هيلز للتعمير"},
    {"symbol": "AUTO", "yf": "AUTO.CA", "name": "جي بي كورب (غبور)"},
    {"symbol": "ADIB", "yf": "ADIB.CA", "name": "مصرف أبوظبي الإسلامي"},
    {"symbol": "FWRY", "yf": "FWRY.CA", "name": "فوري للمدفوعات"},
    {"symbol": "SKPC", "yf": "SKPC.CA", "name": "سيدي كرير للبتروكيماويات"}
]

def fetch_mubasher_price(stock):
    sym = stock["symbol"]
    url = f"https://www.mubasher.info/markets/EGX/stocks/{sym}"
    try:
        r = cffi_requests.get(url, impersonate="chrome120", timeout=5)
        if r.status_code == 200:
            m = re.search(r"([\d,]+\.\d{2})\s*([+-]?[\d,]+\.\d{2})\s*([+-]?[\d,]+\.\d{2})%", r.text)
            if m:
                return sym, float(m.group(1).replace(",", "")), float(m.group(3).replace(",", ""))
    except Exception:
        pass
    return sym, None, None

def run_analysis():
    print("Scraping live prices from Mubasher in parallel...")
    scraped = {}
    with ThreadPoolExecutor(max_workers=10) as executor:
        for sym, price, chg in executor.map(fetch_mubasher_price, EGX_STOCKS):
            if price:
                scraped[sym] = {"price": price, "change": chg}

    print(f"Scraped live prices for {len(scraped)} stocks.")
    
    yf_tickers = [s["yf"] for s in EGX_STOCKS]
    hist = yf.download(yf_tickers, period="6mo", interval="1d", progress=False)

    rows = []
    for s in EGX_STOCKS:
        sym, yf_code, name = s["symbol"], s["yf"], s["name"]
        try:
            df = hist.xs(yf_code, axis=1, level=1).dropna()
            if len(df) < 20: continue
            close, high, low = df["Close"].values, df["High"].values, df["Low"].values
            cur_price = scraped.get(sym, {}).get("price", float(close[-1]))

            tr = np.maximum(high[1:] - low[1:], np.abs(high[1:] - close[:-1]))
            atr = float(pd.Series(tr).rolling(14).mean().iloc[-1])
            mom_1m = float(((cur_price - close[-22]) / close[-22]) * 100)
            sma50 = float(pd.Series(close).rolling(50).mean().iloc[-1])

            # Speculation (Short Term)
            spec_tp = round(cur_price + max(1.8 * atr, cur_price * 0.05), 2)
            spec_sl = round(cur_price - max(1.2 * atr, cur_price * 0.03), 2)
            spec_pct = round(((spec_tp - cur_price) / cur_price) * 100, 1)
            spec_sessions = max(2, int(math.ceil((spec_tp - cur_price) / max(0.6 * atr, cur_price * 0.01))))
            spec_score = (mom_1m * 0.6) + ((atr / cur_price) * 400)

            # Long Term Investment
            lt_tp = round(max(np.max(high) * 1.05, cur_price * 1.22), 2)
            lt_sl = round(min(sma50 * 0.95, cur_price * 0.90), 2)
            lt_pct = round(((lt_tp - cur_price) / cur_price) * 100, 1)
            lt_sessions = max(15, int(math.ceil((lt_tp - cur_price) / max(0.25 * atr, cur_price * 0.004))))
            lt_score = ((cur_price / sma50) * 50) + (mom_1m * 0.4)

            rows.append({
                "symbol": sym, "name": name, "price": cur_price, "atr": round(atr, 2),
                "spec_tp": spec_tp, "spec_sl": spec_sl, "spec_pct": spec_pct, "spec_sessions": spec_sessions, "spec_score": spec_score,
                "lt_tp": lt_tp, "lt_sl": lt_sl, "lt_pct": lt_pct, "lt_sessions": lt_sessions, "lt_score": lt_score
            })
        except Exception as e:
            print(f"Error {sym}: {e}")

    df_res = pd.DataFrame(rows)
    spec_top = df_res.sort_values(by="spec_score", ascending=False).head(5)
    lt_top = df_res.sort_values(by="lt_score", ascending=False).head(5)
    
    return spec_top, lt_top, df_res

if __name__ == "__main__":
    spec_df, lt_df, full_df = run_analysis()
    print("SPECULATION TOP 5:\n", spec_df[["symbol", "name", "price", "spec_tp", "spec_sl", "spec_pct", "spec_sessions"]])
    print("\nLONG TERM TOP 5:\n", lt_df[["symbol", "name", "price", "lt_tp", "lt_sl", "lt_pct", "lt_sessions"]])
