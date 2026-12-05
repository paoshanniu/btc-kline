# -*- coding: utf-8 -*-
"""Fetch BTCUSDT 4h klines from Binance public data API and aggregate to CST daily candles."""
import json, ssl, time, urllib.request
from datetime import datetime, timezone, timedelta

CST = timezone(timedelta(hours=8))
CTX = ssl._create_unverified_context()
BASE = "https://data-api.binance.vision/api/v3/klines"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20, context=CTX) as r:
        return json.loads(r.read().decode())


def main():
    rows = get(f"{BASE}?symbol=BTCUSDT&interval=4h&limit=220")
    days = {}
    order = []
    for k in rows:
        ts = int(k[0]) // 1000
        o, h, l, c = map(float, k[1:5])
        vol = float(k[5])
        quote = float(k[7])
        dt = datetime.fromtimestamp(ts, CST)
        key = dt.strftime("%Y-%m-%d")
        if key not in days:
            days[key] = {"t": key, "o": o, "h": h, "l": l, "c": c, "v": vol, "q": quote}
            order.append(key)
        else:
            d = days[key]
            d["h"] = max(d["h"], h)
            d["l"] = min(d["l"], l)
            d["c"] = c
            d["v"] += vol
            d["q"] += quote

    series = [days[k] for k in order]

    # keep last 14 complete/partial days for the chart window
    chart = series[-14:]

    # moving averages over the full series, then slice
    closes = [d["c"] for d in series]
    def ma(n, i):
        if i < n - 1:
            return None
        return sum(closes[i - n + 1:i + 1]) / n

    for i, d in enumerate(series):
        d["ma5"] = ma(5, i)
        d["ma10"] = ma(10, i)

    idx = {d["t"]: i for i, d in enumerate(series)}
    out = []
    for d in chart:
        i = idx[d["t"]]
        out.append({
            "t": d["t"], "o": round(d["o"], 2), "h": round(d["h"], 2),
            "l": round(d["l"], 2), "c": round(d["c"], 2),
            "v": round(d["v"], 1), "q": round(d["q"], 0),
            "ma5": round(d["ma5"], 2) if d["ma5"] else None,
            "ma10": round(d["ma10"], 2) if d["ma10"] else None,
        })

    last = out[-1]
    prev24 = None
    for d in reversed(series[:-1]):
        if datetime.strptime(d["t"], "%Y-%m-%d").replace(tzinfo=CST) <= datetime.now(CST) - timedelta(hours=24):
            prev24 = d["c"]
            break

    hi = max(d["h"] for d in out)
    lo = min(d["l"] for d in out)
    first_open = out[0]["o"]
    payload = {
        "symbol": "BTC/USDT",
        "updated": datetime.now(CST).strftime("%Y-%m-%d %H:%M"),
        "days": out,
        "stats": {
            "price": last["c"],
            "chg24": round((last["c"] / prev24 - 1) * 100, 2) if prev24 else None,
            "periodPct": round((last["c"] / first_open - 1) * 100, 2),
            "high": hi,
            "low": lo,
            "amp": round((hi / lo - 1) * 100, 2),
            "fromAth": round((last["c"] / 126080 - 1) * 100, 2),
            "vol14": round(sum(d["q"] for d in out) / 1e9, 1),
        },
    }
    with open("data.js", "w", encoding="utf-8") as f:
        f.write("window.__BTC__ = " + json.dumps(payload, ensure_ascii=False) + ";")
    print(json.dumps(payload["stats"], ensure_ascii=False))
    print("days:", len(out), out[0]["t"], "->", out[-1]["t"])


if __name__ == "__main__":
    main()
