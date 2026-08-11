from curl_cffi import requests as cffi_requests
from bs4 import BeautifulSoup
import re
import json

def get_all_egx_stocks():
    symbols = set()
    
    # Method 1: Scrape Mubasher markets page
    url = "https://www.mubasher.info/markets/EGX/stocks"
    try:
        r = cffi_requests.get(url, impersonate="chrome120", timeout=10)
        soup = BeautifulSoup(r.text, "html.parser")
        
        # Search links
        for a in soup.find_all("a", href=True):
            m = re.search(r"/markets/EGX/stocks/([A-Z0-9_]{2,8})$", a['href'])
            if m:
                symbols.add(m.group(1))
        
        # Search JSON scripts
        for s in soup.find_all("script"):
            if s.string:
                matches = re.findall(r'"code":"([A-Z0-9_]{2,8})"', s.string)
                symbols.update(matches)
                matches_url = re.findall(r'/stocks/([A-Z0-9_]{2,8})', s.string)
                symbols.update(matches_url)
    except Exception as e:
        print("Mubasher error:", e)
        
    print(f"Mubasher found: {len(symbols)} symbols")

    # Method 2: Scrape Mubasher API or pagination
    # Mubasher has pagination or list APIs
    for page in range(1, 10):
        p_url = f"https://www.mubasher.info/markets/EGX/stocks?page={page}"
        try:
            r = cffi_requests.get(p_url, impersonate="chrome120", timeout=5)
            soup = BeautifulSoup(r.text, "html.parser")
            p_syms = set()
            for a in soup.find_all("a", href=True):
                m = re.search(r"/markets/EGX/stocks/([A-Z0-9_]{2,8})$", a['href'])
                if m:
                    p_syms.add(m.group(1))
            if not p_syms:
                break
            symbols.update(p_syms)
            print(f"Page {page} added {len(p_syms)} symbols. Total: {len(symbols)}")
        except Exception:
            break
            
    return list(symbols)

if __name__ == "__main__":
    stocks = get_all_egx_stocks()
    print(f"Total EGX Stocks Discovered: {len(stocks)}")
    print(sorted(stocks)[:30])
