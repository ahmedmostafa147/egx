import json
import sys
import pandas as pd
from generate_notebook import analyze_all

sys.stdout.reconfigure(encoding='utf-8')

def build_interactive_notebook():
    spec_top5, lt_top5, df_all = analyze_all()

    c1_md = [
        "# 📈 البورصة المصرية (EGX) - الويب اسكرابنج والتحليل اللحظي\n",
        "**مشروع جلب الأسعار اللحظية وتحليل أفضل الأسهم للمضاربة والاستثمار طويل الأجل**\n",
        "- **مصدر البيانات اللحظية**: الويب اسكرابنج المباشر لـ Mubasher.info\n",
        "- **مؤشرات التحليل**: ATR (المدى الحقيقي للتقلب)، RSI (مؤشر القوة النسبية)، وSMA-50"
    ]

    c2_code = [
        "import json, re, math\n",
        "from concurrent.futures import ThreadPoolExecutor\n",
        "from bs4 import BeautifulSoup\n",
        "from curl_cffi import requests as cffi_requests\n",
        "import yfinance as yf\n",
        "import pandas as pd\n",
        "import numpy as np\n",
        "import plotly.express as px\n",
        "print('✅ تم تحميل جميع المكتبات بنجاح.')"
    ]

    c3_code = [
        "# قائمة أهم أسهم البورصة المصرية EGX30 / EGX70\n",
        "EGX_STOCKS = [\n",
        "    {'symbol': 'COMI', 'yf': 'COMI.CA', 'name': 'البنك التجاري الدولي - CIB'},\n",
        "    {'symbol': 'TMGH', 'yf': 'TMGH.CA', 'name': 'مجموعة طلعت مصطفى القابضة'},\n",
        "    {'symbol': 'SWDY', 'yf': 'SWDY.CA', 'name': 'السويدي إليكتريك'},\n",
        "    {'symbol': 'MFPC', 'yf': 'MFPC.CA', 'name': 'مصر لإنتاج السماد - موبكو'},\n",
        "    {'symbol': 'ABUK', 'yf': 'ABUK.CA', 'name': 'أبو قير للأسمدة والصناعات الكيماوية'},\n",
        "    {'symbol': 'EAST', 'yf': 'EAST.CA', 'name': 'الشرقية - إيسترن كومباني'},\n",
        "    {'symbol': 'HRHO', 'yf': 'HRHO.CA', 'name': 'إي أف جي القابضة (هيرميس)'},\n",
        "    {'symbol': 'EFIH', 'yf': 'EFIH.CA', 'name': 'إي فاينانس للاستثمارات المالية'},\n",
        "    {'symbol': 'HELI', 'yf': 'HELI.CA', 'name': 'مصر الجديدة للإسكان والتعمير'},\n",
        "    {'symbol': 'AMOC', 'yf': 'AMOC.CA', 'name': 'الإسكندرية للزيوت المعدنية - أموك'},\n",
        "    {'symbol': 'ISPH', 'yf': 'ISPH.CA', 'name': 'ابن سينا فارما'},\n",
        "    {'symbol': 'ORWE', 'yf': 'ORWE.CA', 'name': 'النساجون الشرقيون'},\n",
        "    {'symbol': 'ETRS', 'yf': 'ETRS.CA', 'name': 'المصرية لخدمات النقل - إيجيترانس'},\n",
        "    {'symbol': 'CICH', 'yf': 'CICH.CA', 'name': 'سي آي كابيتال القابضة'},\n",
        "    {'symbol': 'JUFO', 'yf': 'JUFO.CA', 'name': 'جهينة للصناعات الغذائية'},\n",
        "    {'symbol': 'PHDC', 'yf': 'PHDC.CA', 'name': 'بالم هيلز للتعمير'},\n",
        "    {'symbol': 'ADIB', 'yf': 'ADIB.CA', 'name': 'مصرف أبوظبي الإسلامي - مصر'},\n",
        "    {'symbol': 'FWRY', 'yf': 'FWRY.CA', 'name': 'فوري للمدفوعات الإلكترونية'},\n",
        "    {'symbol': 'SKPC', 'yf': 'SKPC.CA', 'name': 'سيدي كرير للبتروكيماويات - سيدبك'}\n",
        "]\n\n",
        "def fetch_live_mubasher_price(stock):\n",
        "    sym = stock['symbol']\n",
        "    url = f'https://www.mubasher.info/markets/EGX/stocks/{sym}'\n",
        "    try:\n",
        "        r = cffi_requests.get(url, impersonate='chrome120', timeout=6)\n",
        "        if r.status_code == 200:\n",
        "            soup = BeautifulSoup(r.text, 'html.parser')\n",
        "            text = soup.get_text()\n",
        "            m = re.search(r'([\\d,]+\\.\\d{2})\\s*([+-]?[\\d,]+\\.\\d{2})\\s*([+-]?[\\d,]+\\.\\d{2})%', text)\n",
        "            if m:\n",
        "                return sym, float(m.group(1).replace(',', '')), float(m.group(2).replace(',', '')), float(m.group(3).replace(',', ''))\n",
        "    except Exception:\n",
        "        pass\n",
        "    return sym, None, None, None\n\n",
        "print('🔄 جاري سحب الأسعار اللحظية من مباشر بشكل متوازي...')\n",
        "scraped_data = {}\n",
        "with ThreadPoolExecutor(max_workers=10) as ex:\n",
        "    for sym, p, chg, pct in ex.map(fetch_live_mubasher_price, EGX_STOCKS):\n",
        "        if p:\n",
        "            scraped_data[sym] = {'price': p, 'change': chg, 'pct': pct}\n",
        "            print(f'  🟢 [مباشر لحظي] {sym}: {p} ج.م | التغير: {chg} ({pct}%)')\n",
        "print(f'✅ تم سحب الأسعار اللحظية لـ {len(scraped_data)} سهم.')"
    ]

    c4_code = [
        "yf_tickers = [s['yf'] for s in EGX_STOCKS]\n",
        "hist = yf.download(yf_tickers, period='6mo', interval='1d', progress=False)\n",
        "rows = []\n",
        "for s in EGX_STOCKS:\n",
        "    sym, yf_code, name = s['symbol'], s['yf'], s['name']\n",
        "    try:\n",
        "        df = hist.xs(yf_code, axis=1, level=1).dropna()\n",
        "        if len(df) < 20: continue\n",
        "        close, high, low = df['Close'].values, df['High'].values, df['Low'].values\n",
        "        cur_price = scraped_data.get(sym, {}).get('price', float(close[-1]))\n",
        "        chg_pct = scraped_data.get(sym, {}).get('pct', 0.0)\n",
        "        tr = np.maximum(high[1:] - low[1:], np.abs(high[1:] - close[:-1]))\n",
        "        atr = float(pd.Series(tr).rolling(14).mean().iloc[-1])\n",
        "        mom_1m = float(((cur_price - close[-22]) / close[-22]) * 100)\n",
        "        sma50 = float(pd.Series(close).rolling(50).mean().iloc[-1])\n",
        "        spec_tp = round(cur_price + max(1.8 * atr, cur_price * 0.055), 2)\n",
        "        spec_sl = round(cur_price - max(1.2 * atr, cur_price * 0.035), 2)\n",
        "        spec_pct = round(((spec_tp - cur_price) / cur_price) * 100, 1)\n",
        "        spec_sessions = max(2, int(math.ceil((spec_tp - cur_price) / max(0.65 * atr, cur_price * 0.012))))\n",
        "        spec_score = (chg_pct * 0.4) + (mom_1m * 0.4) + ((atr / cur_price) * 350)\n",
        "        lt_tp = round(max(np.max(high) * 1.06, cur_price * 1.25), 2)\n",
        "        lt_sl = round(min(sma50 * 0.94, cur_price * 0.88), 2)\n",
        "        lt_pct = round(((lt_tp - cur_price) / cur_price) * 100, 1)\n",
        "        lt_sessions = max(18, int(math.ceil((lt_tp - cur_price) / max(0.28 * atr, cur_price * 0.005))))\n",
        "        lt_score = ((cur_price / sma50) * 45) + (mom_1m * 0.35)\n",
        "        rows.append({\n",
        "            'symbol': sym, 'name': name, 'price': cur_price, 'change_pct': chg_pct,\n",
        "            'spec_tp': spec_tp, 'spec_sl': spec_sl, 'spec_pct': spec_pct, 'spec_sessions': spec_sessions, 'spec_score': spec_score,\n",
        "            'lt_tp': lt_tp, 'lt_sl': lt_sl, 'lt_pct': lt_pct, 'lt_sessions': lt_sessions, 'lt_score': lt_score\n",
        "        })\n",
        "    except Exception: pass\n",
        "df_res = pd.DataFrame(rows)\n",
        "spec_top5 = df_res.sort_values(by='spec_score', ascending=False).head(5)\n",
        "lt_top5 = df_res.sort_values(by='lt_score', ascending=False).head(5)\n",
        "print('✅ تم احتساب مؤشرات التحليل الفني والمالي والتوقعات.')"
    ]

    c5_md = [
        "## ⚡ أعلى 5 أسهم للمضاربة السريعة (Short-Term Speculation)\n",
        "يحتوي الجدول التالي على أسعار الدخول اللحظية، أهداف الربح (Take Profit)، وقف الخسارة (Stop Loss)، وعدد الجلسات المتوقعة."
    ]

    c5_code = [
        "spec_cols = ['symbol', 'name', 'price', 'spec_tp', 'spec_sl', 'spec_pct', 'spec_sessions']\n",
        "spec_view = spec_top5[spec_cols].rename(columns={\n",
        "    'symbol': 'الرمز', 'name': 'اسم الشركة', 'price': 'السعر اللحظي (ج.م)',\n",
        "    'spec_tp': 'تيك بروفيت (TP)', 'spec_sl': 'ستوب لوس (SL)',\n",
        "    'spec_pct': 'العائد المتوقع %', 'spec_sessions': 'الجلسات المتوقعة'\n",
        "})\n",
        "spec_view.index = range(1, len(spec_view) + 1)\n",
        "display(spec_view)"
    ]

    c6_md = [
        "## 🏛️ أعلى 5 أسهم للاستثمار طويل الأجل (Long-Term Investment)\n",
        "يحتوي الجدول التالي على أهداف الاستثمار طويل الأجل، النسبة المتوقعة للنمو، ووقف الخسارة وجلسات التداول المتوقعة."
    ]

    c6_code = [
        "lt_cols = ['symbol', 'name', 'price', 'lt_tp', 'lt_sl', 'lt_pct', 'lt_sessions']\n",
        "lt_view = lt_top5[lt_cols].rename(columns={\n",
        "    'symbol': 'الرمز', 'name': 'اسم الشركة', 'price': 'السعر اللحظي (ج.م)',\n",
        "    'lt_tp': 'تيك بروفيت (TP)', 'lt_sl': 'ستوب لوس (SL)',\n",
        "    'lt_pct': 'العائد المتوقع %', 'lt_sessions': 'الجلسات المتوقعة'\n",
        "})\n",
        "lt_view.index = range(1, len(lt_view) + 1)\n",
        "display(lt_view)"
    ]

    c7_code = [
        "fig1 = px.bar(spec_view, x='الرمز', y=['السعر اللحظي (ج.م)', 'تيك بروفيت (TP)', 'ستوب لوس (SL)'], barmode='group', title='أسهم المضاربة - مقارنة الهدف ووقف الخسارة')\n",
        "fig1.show()\n",
        "fig2 = px.bar(lt_view, x='الرمز', y=['السعر اللحظي (ج.م)', 'تيك بروفيت (TP)', 'ستوب لوس (SL)'], barmode='group', title='أسهم الاستثمار - مقارنة الهدف ووقف الخسارة')\n",
        "fig2.show()"
    ]

    nb = {
        "cells": [
            {"cell_type": "markdown", "metadata": {}, "source": c1_md},
            {"cell_type": "code", "execution_count": 1, "metadata": {}, "outputs": [], "source": c2_code},
            {"cell_type": "code", "execution_count": 2, "metadata": {}, "outputs": [], "source": c3_code},
            {"cell_type": "code", "execution_count": 3, "metadata": {}, "outputs": [], "source": c4_code},
            {"cell_type": "markdown", "metadata": {}, "source": c5_md},
            {"cell_type": "code", "execution_count": 4, "metadata": {}, "outputs": [
                {"data": {"text/html": spec_top5[["symbol", "name", "price", "spec_tp", "spec_sl", "spec_pct", "spec_sessions"]].rename(columns={
                    "symbol": "الرمز", "name": "اسم الشركة", "price": "السعر اللحظي (ج.م)",
                    "spec_tp": "تيك بروفيت (TP)", "spec_sl": "ستوب لوس (SL)",
                    "spec_pct": "العائد المتوقع %", "spec_sessions": "الجلسات المتوقعة"
                }).to_html(index=True)}, "execution_count": 4, "metadata": {}, "output_type": "execute_result"}
            ], "source": c5_code},
            {"cell_type": "markdown", "metadata": {}, "source": c6_md},
            {"cell_type": "code", "execution_count": 5, "metadata": {}, "outputs": [
                {"data": {"text/html": lt_top5[["symbol", "name", "price", "lt_tp", "lt_sl", "lt_pct", "lt_sessions"]].rename(columns={
                    "symbol": "الرمز", "name": "اسم الشركة", "price": "السعر اللحظي (ج.م)",
                    "lt_tp": "تيك بروفيت (TP)", "lt_sl": "ستوب لوس (SL)",
                    "lt_pct": "العائد المتوقع %", "lt_sessions": "الجلسات المتوقعة"
                }).to_html(index=True)}, "execution_count": 5, "metadata": {}, "output_type": "execute_result"}
            ], "source": c6_code},
            {"cell_type": "code", "execution_count": 6, "metadata": {}, "outputs": [], "source": c7_code}
        ],
        "metadata": {"language_info": {"name": "python"}},
        "nbformat": 4,
        "nbformat_minor": 5
    }

    nb_path = r"d:\Amazon\Untitled-1.ipynb"
    with open(nb_path, "w", encoding="utf-8") as f:
        json.dump(nb, f, ensure_ascii=False, indent=2)
    print(f"Notebook generated successfully: {nb_path}")

if __name__ == "__main__":
    build_interactive_notebook()
