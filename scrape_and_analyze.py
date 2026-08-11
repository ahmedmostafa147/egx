import requests
from curl_cffi import requests as cffi_requests
from bs4 import BeautifulSoup
import yfinance as yf
import pandas as pd
import numpy as np
import re
import math

# List of major EGX tickers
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
    {"symbol": "BINV", "yf": "BINV.CA", "name": "بي إنفستمنتس القابضة"},
    {"symbol": "CLHO", "yf": "CLHO.CA", "name": "كليوباترا للمستشفيات"},
    {"symbol": "CERE", "yf": "CERE.CA", "name": "القاهرة لزيوت والصابون"},
    {"symbol": "JUFO", "yf": "JUFO.CA", "name": "جهينة للصناعات الغذائية"},
    {"symbol": "PHDC", "yf": "PHDC.CA", "name": "بالم هيلز للتعمير"},
    {"symbol": "AUTO", "yf": "AUTO.CA", "name": "جي بي كورب (غبور أوتو)"},
    {"symbol": "ADIB", "yf": "ADIB.CA", "name": "مصرف أبوظبي الإسلامي - مصر"},
    {"symbol": "ORAS", "yf": "ORAS.CA", "name": "أوراسكوم للإنشاءات"},
    {"symbol": "FWRY", "yf": "FWRY.CA", "name": "فوري لتكنولوجيا البنوك والمدفوعات الإلكترونية"},
    {"symbol": "ORHD", "yf": "ORHD.CA", "name": "أوراسكوم للتنمية مصر"},
    {"symbol": "SKPC", "yf": "SKPC.CA", "name": "سيدي كرير للبتروكيماويات - سيدبك"}
]

def scrape_mubasher_stock(symbol):
    """Scrape live real-time price from Mubasher for given symbol."""
    url = f"https://www.mubasher.info/markets/EGX/stocks/{symbol}"
    try:
        r = cffi_requests.get(url, impersonate="chrome120", timeout=10)
        if r.status_code != 200:
            return None
        soup = BeautifulSoup(r.text, "html.parser")
        
        # Regex search for price text like "140.00-0.50-0.36%"
        pattern = r"([\d,]+\.\d{2})\s*([+-]?[\d,]+\.\d{2})\s*([+-]?[\d,]+\.\d{2})%"
        match = re.search(pattern, r.text)
        if match:
            price = float(match.group(1).replace(",", ""))
            change = float(match.group(2).replace(",", ""))
            change_p = float(match.group(3).replace(",", ""))
            return {"price": price, "change": change, "change_percent": change_p, "source": "Mubasher Live"}
        
        # Alternative parse from raw text
        for elem in soup.find_all(['span', 'div', 'td']):
            txt = elem.get_text(strip=True)
            if symbol in txt and "%" in txt:
                m = re.search(r"([\d,]+\.\d{2})", txt)
                if m:
                    return {"price": float(m.group(1).replace(",", "")), "change": 0.0, "change_percent": 0.0, "source": "Mubasher Live"}
    except Exception as e:
        print(f"Error scraping {symbol}: {e}")
    return None

def analyze_stocks():
    scraped_data = {}
    print("Step 1: Web Scraping Mubasher for live prices...")
    for s in EGX_STOCKS:
        sym = s["symbol"]
        live = scrape_mubasher_stock(sym)
        if live:
            scraped_data[sym] = live
            print(f"  [Scraped] {sym}: {live['price']} EGP ({live['change_percent']}%)")
        else:
            print(f"  [Fallback yfinance] {sym}")

    print("\nStep 2: Downloading historical data via yfinance for technical indicators...")
    yf_tickers = [s["yf"] for s in EGX_STOCKS]
    hist_data = yf.download(yf_tickers, period="6mo", interval="1d", progress=False)

    results = []
    
    for s in EGX_STOCKS:
        sym = s["symbol"]
        yf_code = s["yf"]
        name = s["name"]
        
        try:
            df = hist_data.xs(yf_code, axis=1, level=1).dropna()
            if len(df) < 30:
                continue
            
            close = df["Close"].values
            high = df["High"].values
            low = df["Low"].values
            vol = df["Volume"].values
            
            last_close = scraped_data.get(sym, {}).get("price", float(close[-1]))
            
            # Indicators
            # 1. RSI (14)
            delta = np.diff(close)
            gain = np.where(delta > 0, delta, 0)
            loss = np.where(delta < 0, -delta, 0)
            avg_gain = pd.Series(gain).rolling(14).mean().iloc[-1]
            avg_loss = pd.Series(loss).rolling(14).mean().iloc[-1]
            rs = avg_gain / (avg_loss + 1e-9)
            rsi = 100 - (100 / (1 + rs))
            
            # 2. ATR (14)
            tr = np.maximum(high[1:] - low[1:], np.abs(high[1:] - close[:-1]), np.abs(low[1:] - close[:-1]))
            atr = pd.Series(tr).rolling(14).mean().iloc[-1]
            atr_pct = (atr / last_close) * 100
            
            # 3. Moving Averages
            ema20 = pd.Series(close).ewm(span=20).mean().iloc[-1]
            sma50 = pd.Series(close).rolling(50).mean().iloc[-1]
            
            # 4. Volatility & Momentum
            daily_returns = np.diff(close) / close[:-1]
            hist_volatility = np.std(daily_returns[-30:]) * np.sqrt(252) * 100
            mom_1m = ((last_close - close[-22]) / close[-22]) * 100
            
            # 5. Volume spike ratio
            vol_sma20 = np.mean(vol[-20:])
            vol_ratio = vol[-1] / (vol_sma20 + 1e-9)
            
            # Support and Resistance
            recent_high_20 = np.max(high[-20:])
            recent_low_20 = np.min(low[-20:])
            high_6m = np.max(high)
            low_6m = np.min(low)
            
            # SPECULATION CALCULATION
            # Target = Current + 1.8 * ATR or recent 20-day high (whichever is reasonable)
            spec_tp = max(last_close + (1.8 * atr), recent_high_20 * 1.02)
            spec_sl = last_close - (1.2 * atr)
            spec_return_pct = ((spec_tp - last_close) / last_close) * 100
            
            # Estimated sessions for speculation: distance to TP divided by expected daily move (0.8 * ATR)
            daily_move = max(0.6 * atr, last_close * 0.012)
            spec_sessions = max(2, int(math.ceil((spec_tp - last_close) / daily_move)))
            
            # Speculation Score: High RSI momentum, High Volume, High Volatility, EMA 20 uptrend
            spec_score = (rsi * 0.3) + (mom_1m * 0.4) + (vol_ratio * 15) + (atr_pct * 5)
            
            # LONG TERM INVESTMENT CALCULATION
            # Target = 6-month high or 1.25x current price
            lt_tp = max(high_6m * 1.05, last_close * 1.20)
            lt_sl = min(sma50 * 0.95, last_close * 0.90)
            lt_return_pct = ((lt_tp - last_close) / last_close) * 100
            
            # Long term sessions estimate: daily drift ~ 0.25 * ATR
            lt_daily_drift = max(0.25 * atr, last_close * 0.004)
            lt_sessions = max(15, int(math.ceil((lt_tp - last_close) / lt_daily_drift)))
            
            # Long Term Score: Distance above SMA50, lower volatility, steady positive momentum
            lt_score = ((last_close / sma50) * 40) + (mom_1m * 0.3) - (hist_volatility * 0.2)
            
            results.append({
                "symbol": sym,
                "name": name,
                "price": round(last_close, 2),
                "rsi": round(rsi, 2),
                "atr": round(atr, 2),
                "mom_1m": round(mom_1m, 2),
                "spec_tp": round(spec_tp, 2),
                "spec_sl": round(spec_sl, 2),
                "spec_return_pct": round(spec_return_pct, 2),
                "spec_sessions": spec_sessions,
                "spec_score": round(spec_score, 2),
                "lt_tp": round(lt_tp, 2),
                "lt_sl": round(lt_sl, 2),
                "lt_return_pct": round(lt_return_pct, 2),
                "lt_sessions": lt_sessions,
                "lt_score": round(lt_score, 2),
            })
        except Exception as e:
            print(f"Error processing {sym}: {e}")

    df_res = pd.DataFrame(results)
    
    spec_top5 = df_res.sort_values(by="spec_score", ascending=False).head(5)
    lt_top5 = df_res.sort_values(by="lt_score", ascending=False).head(5)

    print("\n================ TOP 5 SPECULATION STOCKS (مضاربة) ================")
    print(spec_top5[["symbol", "name", "price", "spec_tp", "spec_sl", "spec_return_pct", "spec_sessions"]])

    print("\n================ TOP 5 LONG TERM INVESTMENT STOCKS (استثمار طويل الأجل) ================")
    print(lt_top5[["symbol", "name", "price", "lt_tp", "lt_sl", "lt_return_pct", "lt_sessions"]])

if __name__ == "__main__":
    analyze_stocks()
