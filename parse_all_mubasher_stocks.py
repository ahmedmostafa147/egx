from curl_cffi import requests as cffi_requests
from bs4 import BeautifulSoup
import json
import re

def discover_all_egx_stocks():
    urls = [
        "https://www.mubasher.info/markets/EGX",
        "https://www.mubasher.info/markets/EGX/indices/EGX30",
        "https://www.mubasher.info/markets/EGX/indices/EGX70",
        "https://www.mubasher.info/markets/EGX/indices/EGX100"
    ]

    all_stocks = {}

    for u in urls:
        try:
            r = cffi_requests.get(u, impersonate="chrome120", timeout=10)
            soup = BeautifulSoup(r.text, "html.parser")
            for s in soup.find_all("script"):
                if s.string and "code" in s.string and "name" in s.string:
                    # Match dict-like objects: 'code':'COMI',...,'name':'...'
                    pattern = r"'code'\s*:\s*'([A-Z0-9_]{2,10})'\s*,\s*'exchange'[\s\S]*?'name'\s*:\s*'([^']+)'"
                    matches = re.findall(pattern, s.string)
                    for code, name in matches:
                        # decode unicode escape if needed
                        try:
                            name_clean = name.encode('utf-8').decode('unicode-escape')
                        except Exception:
                            name_clean = name
                        all_stocks[code] = name_clean
                        
                    # Also match generic 'code':'XYZ' with 'url':'/markets/EGX/stocks/XYZ'
                    matches_url = re.findall(r"/markets/EGX/stocks/([A-Z0-9_]{2,10})", s.string)
                    for code in matches_url:
                        if code not in all_stocks:
                            all_stocks[code] = code
        except Exception as e:
            print(f"Error reading {u}: {e}")

    return all_stocks

if __name__ == "__main__":
    stocks = discover_all_egx_stocks()
    print(f"Total EGX stocks discovered: {len(stocks)}")
    for code, name in sorted(stocks.items()):
        print(f"  {code}: {name}")
