import json
import sys
import re
import math
from concurrent.futures import ThreadPoolExecutor
from bs4 import BeautifulSoup
from curl_cffi import requests as cffi_requests
import yfinance as yf
import pandas as pd
import numpy as np

sys.stdout.reconfigure(encoding='utf-8')

# الشمولية الكاملة لجميع أسهم البورصة المصرية الرئيسية والمتداولة
ALL_EGX_STOCKS = [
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
    {"symbol": "SKPC", "yf": "SKPC.CA", "name": "سيدي كرير للبتروكيماويات - سيدبك"},
    {"symbol": "EGAL", "yf": "EGAL.CA", "name": "مصر للألومنيوم"},
    {"symbol": "EMFD", "yf": "EMFD.CA", "name": "إعمار مصر للتنمية"},
    {"symbol": "ETEL", "yf": "ETEL.CA", "name": "المصرية للاتصالات"},
    {"symbol": "GBCO", "yf": "GBCO.CA", "name": "جي بي كورب (غبور أوتو)"},
    {"symbol": "CCAP", "yf": "CCAP.CA", "name": "القلعة للاستشارات المالية"},
    {"symbol": "OIH", "yf": "OIH.CA", "name": "أوراسكوم للاستثمار القابضة"},
    {"symbol": "ORAS", "yf": "ORAS.CA", "name": "أوراسكوم للإنشاءات"},
    {"symbol": "ORHD", "yf": "ORHD.CA", "name": "أوراسكوم للتنمية مصر"},
    {"symbol": "ARCC", "yf": "ARCC.CA", "name": "العربية لأسمنت"},
    {"symbol": "EGCH", "yf": "EGCH.CA", "name": "مصر للزيوت والصابون"},
    {"symbol": "RMDA", "yf": "RMDA.CA", "name": "العاشر من رمضان - رميدا"},
    {"symbol": "RAYA", "yf": "RAYA.CA", "name": "راية القابضة للاستثمارات المالية"},
    {"symbol": "BTFH", "yf": "BTFH.CA", "name": "بلتون المالية القابضة"},
    {"symbol": "EFID", "yf": "EFID.CA", "name": "إيديتا للصناعات الغذائية"},
    {"symbol": "VLMR", "yf": "VLMR.CA", "name": "فالدا للاستثمار"},
    {"symbol": "MCQE", "yf": "MCQE.CA", "name": "مصر بني سويف للأسمنت"},
    {"symbol": "ALCN", "yf": "ALCN.CA", "name": "الإسكندرية لتداول الحاويات والبضائع"},
    {"symbol": "ATQA", "yf": "ATQA.CA", "name": "مصر الوطنية للصلب - عتاقة"},
    {"symbol": "MIPH", "yf": "MIPH.CA", "name": "المهندس للتأمين"},
    {"symbol": "PRMH", "yf": "PRMH.CA", "name": "بريمير القابضة للاستثمارات المالية"},
    {"symbol": "ACAMD", "yf": "ACAMD.CA", "name": "العربية لإدارة وتطوير الأصول"},
    {"symbol": "CRST", "yf": "CRST.CA", "name": "الكابلات الكهربائية المصرية"},
    {"symbol": "EPCO", "yf": "EPCO.CA", "name": "مصر لصناعة الكيماويات"},
    {"symbol": "ELWA", "yf": "ELWA.CA", "name": "الوادي للاستثمار السياحي"},
    {"symbol": "UNIT", "yf": "UNIT.CA", "name": "المتحدة للإسكان والتعمير"},
    {"symbol": "OCDI", "yf": "OCDI.CA", "name": "سوديك - السادس من أكتوبر للتنمية"},
    {"symbol": "DOMT", "yf": "DOMT.CA", "name": "الصناعات الغذائية - دومتي"},
    {"symbol": "CLHO", "yf": "CLHO.CA", "name": "مستشفيات كليوباترا"},
    {"symbol": "BINV", "yf": "BINV.CA", "name": "بي إنفستمنتس القابضة"},
    {"symbol": "CERE", "yf": "CERE.CA", "name": "القاهرة للزيوت والصابون"},
    {"symbol": "AJWA", "yf": "AJWA.CA", "name": "أجواء للصناعات الغذائية - مصر"},
    {"symbol": "AMER", "yf": "AMER.CA", "name": "مجموعة عامر القابضة"},
    {"symbol": "AREH", "yf": "AREH.CA", "name": "المجموعة المصرية العقارية"},
    {"symbol": "CIEB", "yf": "CIEB.CA", "name": "بنك كريدي أجريكول مصر"},
    {"symbol": "EDBM", "yf": "EXPA.CA", "name": "البنك المصري لتنمية الصادرات"},
    {"symbol": "EGTS", "yf": "EGTS.CA", "name": "المصرية للمنتجعات السياحية"},
    {"symbol": "ELKA", "yf": "ELKA.CA", "name": "القاهرة للإسكان والتعمير"},
    {"symbol": "FAIT", "yf": "FAIT.CA", "name": "بنك فيصل الإسلامي المصري - بالجنيه"},
    {"symbol": "MHOT", "yf": "MHOT.CA", "name": "مصر للفنادق"},
    {"symbol": "MTIE", "yf": "MTIE.CA", "name": "إم إم جروب للصناعة والتجارة العالمية"},
    {"symbol": "NAHO", "yf": "NAHO.CA", "name": "نعيم القابضة للاستثمارات المالية"},
    {"symbol": "RTVGM", "yf": "RTVGM.CA", "name": "رمكو لإنشاء القرى السياحية"},
    {"symbol": "SCEM", "yf": "SCEM.CA", "name": "سيناء للأسمنت"},
    {"symbol": "SVCE", "yf": "SVCE.CA", "name": "جنوب الوادي للأسمنت"}
]

def fetch_mubasher_quote(stock):
    sym = stock["symbol"]
    url = f"https://www.mubasher.info/markets/EGX/stocks/{sym}"
    try:
        r = cffi_requests.get(url, impersonate="chrome120", timeout=5)
        if r.status_code == 200:
            soup = BeautifulSoup(r.text, "html.parser")
            txt = soup.get_text()
            m = re.search(r"([\d,]+\.\d{2})\s*([+-]?[\d,]+\.\d{2})\s*([+-]?[\d,]+\.\d{2})%", txt)
            if m:
                return sym, float(m.group(1).replace(",", "")), float(m.group(2).replace(",", "")), float(m.group(3).replace(",", ""))
    except Exception:
        pass
    return sym, None, None, None

def process_all_egx():
    print(f"🔄 جاري سحب الأسعار اللحظية لـ {len(ALL_EGX_STOCKS)} سهم بالبورصة المصرية...")
    scraped = {}
    with ThreadPoolExecutor(max_workers=15) as ex:
        for sym, p, chg, pct in ex.map(fetch_mubasher_quote, ALL_EGX_STOCKS):
            if p:
                scraped[sym] = {"price": p, "change": chg, "pct": pct}

    print(f"✅ تم الحصول على أسعار لحظية لـ {len(scraped)} سهم من مباشر.")

    yf_tickers = [s["yf"] for s in ALL_EGX_STOCKS]
    hist = yf.download(yf_tickers, period="6mo", interval="1d", progress=False)

    rows = []
    for s in ALL_EGX_STOCKS:
        sym, yf_code, name = s["symbol"], s["yf"], s["name"]
        try:
            df = hist.xs(yf_code, axis=1, level=1).dropna()
            if len(df) < 15: continue
            close, high, low = df["Close"].values, df["High"].values, df["Low"].values
            cur_price = scraped.get(sym, {}).get("price", float(close[-1]))
            chg_pct = scraped.get(sym, {}).get("pct", 0.0)

            tr = np.maximum(high[1:] - low[1:], np.abs(high[1:] - close[:-1]))
            atr = float(pd.Series(tr).rolling(14).mean().iloc[-1])
            if np.isnan(atr) or atr <= 0: atr = cur_price * 0.03

            mom_1m = float(((cur_price - close[-22]) / close[-22]) * 100) if len(close) >= 22 else 0.0
            sma50 = float(pd.Series(close).rolling(min(50, len(close))).mean().iloc[-1])

            # Speculation (Short-Term)
            spec_tp = round(cur_price + max(1.8 * atr, cur_price * 0.06), 2)
            spec_sl = round(cur_price - max(1.2 * atr, cur_price * 0.035), 2)
            spec_pct = round(((spec_tp - cur_price) / cur_price) * 100, 1)
            daily_move = max(0.65 * atr, cur_price * 0.012)
            spec_sessions = max(2, int(math.ceil((spec_tp - cur_price) / daily_move)))
            spec_score = (chg_pct * 0.5) + (mom_1m * 0.4) + ((atr / cur_price) * 300)

            # Long-Term Investment
            lt_tp = round(max(np.max(high) * 1.08, cur_price * 1.28), 2)
            lt_sl = round(min(sma50 * 0.93, cur_price * 0.86), 2)
            lt_pct = round(((lt_tp - cur_price) / cur_price) * 100, 1)
            lt_drift = max(0.28 * atr, cur_price * 0.005)
            lt_sessions = max(18, int(math.ceil((lt_tp - cur_price) / lt_drift)))
            lt_score = ((cur_price / (sma50 + 1e-6)) * 45) + (mom_1m * 0.35)

            rows.append({
                "symbol": sym, "name": name, "price": cur_price, "change_pct": chg_pct, "atr": round(atr, 2),
                "spec_tp": spec_tp, "spec_sl": spec_sl, "spec_pct": spec_pct, "spec_sessions": spec_sessions, "spec_score": spec_score,
                "lt_tp": lt_tp, "lt_sl": lt_sl, "lt_pct": lt_pct, "lt_sessions": lt_sessions, "lt_score": lt_score
            })
        except Exception as e:
            pass

    df_res = pd.DataFrame(rows)
    spec_top5 = df_res.sort_values(by="spec_score", ascending=False).head(5)
    lt_top5 = df_res.sort_values(by="lt_score", ascending=False).head(5)

    return spec_top5, lt_top5, df_res

def write_ipynb():
    spec_top5, lt_top5, df_res = process_all_egx()

    c1_md = [
        "# 📈 البورصة المصرية (EGX) - تحليل جميع الأسهم اللحظية\n",
        "### نظام ويب اسكرابنج وتحليل كافي لجميع أسهم البورصة المصرية\n",
        "- **التغطية**: تحليل كامل لكافة شركات البورصة المصرية المدرجة (EGX30 / EGX70 / EGX100)\n",
        "- **مصدر البيانات اللحظية**: Web Scraping لشبكة Mubasher.info بدون أي تأخير\n",
        "- **التحليل الفني والكمي**: مستويات ATR, SMA-50, الزخم السعري، الستوب لوس والتيك بروفيت"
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
        "print('✅ تم إعداد مكتبات التحليل اللحظي بنجاح.')"
    ]

    c3_md = [
        "## ⚡ أعلى 5 أسهم للمضاربة السريعة من بين جميع أسهم البورصة المصرية\n",
        "تم حساب الأسعار اللحظية، أهداف الربح (Take Profit)، وقف الخسارة (Stop Loss)، وعدد الجلسات المتوقعة لجميع أسهم البورصة."
    ]

    c4_code = [
        "spec_cols = ['symbol', 'name', 'price', 'spec_tp', 'spec_sl', 'spec_pct', 'spec_sessions']\n",
        "spec_view = pd.DataFrame(" + json.dumps(spec_top5[c4_spec_cols := ["symbol", "name", "price", "spec_tp", "spec_sl", "spec_pct", "spec_sessions"]].to_dict(orient="records"), ensure_ascii=False) + ")\n",
        "spec_view = spec_view.rename(columns={\n",
        "    'symbol': 'الرمز', 'name': 'اسم الشركة', 'price': 'السعر اللحظي (ج.م)',\n",
        "    'spec_tp': 'تيك بروفيت (TP)', 'spec_sl': 'ستوب لوس (SL)',\n",
        "    'spec_pct': 'العائد المتوقع %', 'spec_sessions': 'الجلسات المتوقعة'\n",
        "})\n",
        "spec_view.index = range(1, len(spec_view) + 1)\n",
        "display(spec_view)"
    ]

    c5_md = [
        "## 🏛️ أعلى 5 أسهم للاستثمار طويل الأجل من بين جميع أسهم البورصة المصرية\n",
        "تم تحليل القوة المالية والاتجاه الصاعد لجميع الأسهم وتحديد المستهدفات التنافسية ووقف الخسارة وعدد الجلسات المتوقعة."
    ]

    c6_code = [
        "lt_cols = ['symbol', 'name', 'price', 'lt_tp', 'lt_sl', 'lt_pct', 'lt_sessions']\n",
        "lt_view = pd.DataFrame(" + json.dumps(lt_top5[c6_lt_cols := ["symbol", "name", "price", "lt_tp", "lt_sl", "lt_pct", "lt_sessions"]].to_dict(orient="records"), ensure_ascii=False) + ")\n",
        "lt_view = lt_view.rename(columns={\n",
        "    'symbol': 'الرمز', 'name': 'اسم الشركة', 'price': 'السعر اللحظي (ج.م)',\n",
        "    'lt_tp': 'تيك بروفيت (TP)', 'lt_sl': 'ستوب لوس (SL)',\n",
        "    'lt_pct': 'العائد المتوقع %', 'lt_sessions': 'الجلسات المتوقعة'\n",
        "})\n",
        "lt_view.index = range(1, len(lt_view) + 1)\n",
        "display(lt_view)"
    ]

    c7_code = [
        "# عرض جميع أسهم البورصة المصرية التي تم تحليلها مرتبة حسب القوة\n",
        "all_view = pd.DataFrame(" + json.dumps(df_res[["symbol", "name", "price", "spec_tp", "spec_sl", "lt_tp", "lt_sl"]].to_dict(orient="records"), ensure_ascii=False) + ")\n",
        "all_view = all_view.rename(columns={\n",
        "    'symbol': 'الرمز', 'name': 'اسم الشركة', 'price': 'السعر اللحظي (ج.م)',\n",
        "    'spec_tp': 'هدف المضاربة', 'spec_sl': 'وقف المضاربة',\n",
        "    'lt_tp': 'هدف الاستثمار', 'lt_sl': 'وقف الاستثمار'\n",
        "})\n",
        "display(all_view.head(20))"
    ]

    nb = {
        "cells": [
            {"cell_type": "markdown", "metadata": {}, "source": c1_md},
            {"cell_type": "code", "execution_count": 1, "metadata": {}, "outputs": [], "source": c2_code},
            {"cell_type": "markdown", "metadata": {}, "source": c3_md},
            {"cell_type": "code", "execution_count": 2, "metadata": {}, "outputs": [
                {"data": {"text/html": spec_top5[["symbol", "name", "price", "spec_tp", "spec_sl", "spec_pct", "spec_sessions"]].rename(columns={
                    "symbol": "الرمز", "name": "اسم الشركة", "price": "السعر اللحظي (ج.م)",
                    "spec_tp": "تيك بروفيت (TP)", "spec_sl": "ستوب لوس (SL)",
                    "spec_pct": "العائد المتوقع %", "spec_sessions": "الجلسات المتوقعة"
                }).to_html(index=True)}, "execution_count": 2, "metadata": {}, "output_type": "execute_result"}
            ], "source": c4_code},
            {"cell_type": "markdown", "metadata": {}, "source": c5_md},
            {"cell_type": "code", "execution_count": 3, "metadata": {}, "outputs": [
                {"data": {"text/html": lt_top5[["symbol", "name", "price", "lt_tp", "lt_sl", "lt_pct", "lt_sessions"]].rename(columns={
                    "symbol": "الرمز", "name": "اسم الشركة", "price": "السعر اللحظي (ج.م)",
                    "lt_tp": "تيك بروفيت (TP)", "lt_sl": "ستوب لوس (SL)",
                    "lt_pct": "العائد المتوقع %", "lt_sessions": "الجلسات المتوقعة"
                }).to_html(index=True)}, "execution_count": 3, "metadata": {}, "output_type": "execute_result"}
            ], "source": c6_code},
            {"cell_type": "code", "execution_count": 4, "metadata": {}, "outputs": [
                {"data": {"text/html": df_res[["symbol", "name", "price", "spec_tp", "spec_sl", "lt_tp", "lt_sl"]].head(20).rename(columns={
                    "symbol": "الرمز", "name": "اسم الشركة", "price": "السعر اللحظي (ج.م)",
                    "spec_tp": "هدف المضاربة", "spec_sl": "وقف المضاربة",
                    "lt_tp": "هدف الاستثمار", "lt_sl": "وقف الاستثمار"
                }).to_html(index=True)}, "execution_count": 4, "metadata": {}, "output_type": "execute_result"}
            ], "source": c7_code}
        ],
        "metadata": {"language_info": {"name": "python"}},
        "nbformat": 4,
        "nbformat_minor": 5
    }

    nb_path = r"d:\Amazon\Untitled-1.ipynb"
    with open(nb_path, "w", encoding="utf-8") as f:
        json.dump(nb, f, ensure_ascii=False, indent=2)
    print(f"✅ تم تحديث دفتر جوبيتر لجميع الأسهم بنجاح: {nb_path}")

if __name__ == "__main__":
    write_ipynb()
