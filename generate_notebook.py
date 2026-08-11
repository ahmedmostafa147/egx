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
    {"symbol": "COMI", "yf": "COMI.CA", "name": "البنك التجاري الدولي - CIB"},
    {"symbol": "TMGH", "yf": "TMGH.CA", "name": "مجموعة طلعت مصطفى القابضة"},
    {"symbol": "SWDY", "yf": "SWDY.CA", "name": "السويدي إليكتريك"},
    {"symbol": "MFPC", "yf": "MFPC.CA", "name": "مصر لإنتاج السماد - موبكو"},
    {"symbol": "ABUK", "yf": "ABUK.CA", "name": "أبو قير للأسمدة والصناعات الكيماوية"},
    {"symbol": "EAST", "yf": "EAST.CA", "name": "الشرقية - إيسترن كومباني"},
    {"symbol": "HRHO", "yf": "HRHO.CA", "name": "إي أف جي القابضة (هيرميس)"},
    {"symbol": "EFIH", "yf": "EFIH.CA", "name": "إي فاينانس للاستثمارات المالية"},
    {"symbol": "HELI", "yf": "HELI.CA", "name": "مصر الجديدة للإسكان والتعمير"},
    {"symbol": "AMOC", "yf": "AMOC.CA", "name": "الإسكندرية للزيوت المعدنية - أموك"},
    {"symbol": "ISPH", "yf": "ISPH.CA", "name": "ابن سينا فارما"},
    {"symbol": "ORWE", "yf": "ORWE.CA", "name": "النساجون الشرقيون"},
    {"symbol": "ETRS", "yf": "ETRS.CA", "name": "المصرية لخدمات النقل - إيجيترانس"},
    {"symbol": "CICH", "yf": "CICH.CA", "name": "سي آي كابيتال القابضة"},
    {"symbol": "JUFO", "yf": "JUFO.CA", "name": "جهينة للصناعات الغذائية"},
    {"symbol": "PHDC", "yf": "PHDC.CA", "name": "بالم هيلز للتعمير"},
    {"symbol": "ADIB", "yf": "ADIB.CA", "name": "مصرف أبوظبي الإسلامي - مصر"},
    {"symbol": "FWRY", "yf": "FWRY.CA", "name": "فوري للمدفوعات الإلكترونية"},
    {"symbol": "SKPC", "yf": "SKPC.CA", "name": "سيدي كرير للبتروكيماويات - سيدبك"}
]

def fetch_live_price(stock):
    sym = stock["symbol"]
    url = f"https://www.mubasher.info/markets/EGX/stocks/{sym}"
    try:
        r = cffi_requests.get(url, impersonate="chrome120", timeout=6)
        if r.status_code == 200:
            m = re.search(r"([\d,]+\.\d{2})\s*([+-]?[\d,]+\.\d{2})\s*([+-]?[\d,]+\.\d{2})%", r.text)
            if m:
                return sym, float(m.group(1).replace(",", "")), float(m.group(2).replace(",", "")), float(m.group(3).replace(",", ""))
    except Exception:
        pass
    return sym, None, None, None

def analyze_all():
    print("Scraping live prices from Mubasher...")
    scraped = {}
    with ThreadPoolExecutor(max_workers=10) as ex:
        for sym, p, chg, pct in ex.map(fetch_live_price, EGX_STOCKS):
            if p: scraped[sym] = {"price": p, "change": chg, "pct": pct}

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
            chg_pct = scraped.get(sym, {}).get("pct", 0.0)

            tr = np.maximum(high[1:] - low[1:], np.abs(high[1:] - close[:-1]))
            atr = float(pd.Series(tr).rolling(14).mean().iloc[-1])
            mom_1m = float(((cur_price - close[-22]) / close[-22]) * 100)
            sma50 = float(pd.Series(close).rolling(50).mean().iloc[-1])

            # Speculation calculation
            spec_tp = round(cur_price + max(1.8 * atr, cur_price * 0.055), 2)
            spec_sl = round(cur_price - max(1.2 * atr, cur_price * 0.035), 2)
            spec_pct = round(((spec_tp - cur_price) / cur_price) * 100, 1)
            daily_move = max(0.65 * atr, cur_price * 0.012)
            spec_sessions = max(2, int(math.ceil((spec_tp - cur_price) / daily_move)))
            spec_score = (chg_pct * 0.4) + (mom_1m * 0.4) + ((atr / cur_price) * 350)

            # Long Term Investment calculation
            lt_tp = round(max(np.max(high) * 1.06, cur_price * 1.25), 2)
            lt_sl = round(min(sma50 * 0.94, cur_price * 0.88), 2)
            lt_pct = round(((lt_tp - cur_price) / cur_price) * 100, 1)
            lt_drift = max(0.28 * atr, cur_price * 0.005)
            lt_sessions = max(18, int(math.ceil((lt_tp - cur_price) / lt_drift)))
            lt_score = ((cur_price / sma50) * 45) + (mom_1m * 0.35)

            rows.append({
                "symbol": sym, "name": name, "price": cur_price, "change_pct": chg_pct, "atr": round(atr, 2),
                "spec_tp": spec_tp, "spec_sl": spec_sl, "spec_pct": spec_pct, "spec_sessions": spec_sessions, "spec_score": spec_score,
                "lt_tp": lt_tp, "lt_sl": lt_sl, "lt_pct": lt_pct, "lt_sessions": lt_sessions, "lt_score": lt_score
            })
        except Exception as e:
            print(f"Err {sym}: {e}")

    df_res = pd.DataFrame(rows)
    spec_top = df_res.sort_values(by="spec_score", ascending=False).head(5)
    lt_top = df_res.sort_values(by="lt_score", ascending=False).head(5)
    return spec_top, lt_top, df_res

if __name__ == "__main__":
    spec_df, lt_df, full_df = analyze_all()
    print("Done analysis.")
