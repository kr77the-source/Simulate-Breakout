import requests


def fetch_nse_option_chain(symbol="NIFTY", timeout=8):
    """
    Fetches NSE option chain JSON with browser headers.
    Note: NSE may block automated requests or require session cookies;
    always handle None/exceptions and fall back to mock/broker data.
    """
    url = f"https://www.nseindia.com/api/option-chain-indices?symbol={symbol}"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "en-US,en;q=0.9",
        "Referer": "https://www.nseindia.com/option-chain",
    }
    try:
        session = requests.Session()
        session.get("https://www.nseindia.com", headers=headers, timeout=timeout)
        resp = session.get(url, headers=headers, timeout=timeout)
        if resp.status_code == 200:
            return resp.json()
    except Exception:
        pass
    return None


def get_mock_market_data(state, nifty_cfg, bnf_cfg):
    nifty = {
        "name": "NIFTY 50",
        "spot": 25710.0,
        "vwap": 25665.0,
        "ema20": 25672.0,
        "swing_high": 25695.0,
        "swing_low": 25620.0,
        "close": 25680.0,
        "rsi": 52.0,
        "vol_ratio": 1.1,
        "put_oi_chg": 120000,
        "call_oi_chg": 115000,
        "vwap_crosses": 1,
        "avg_range": 16.5,
        "strike": 25800,
        "opt_type": "CE",
        "ltp": 14.20,
        "oi": 450000,
        "spread": 0.10,
        **nifty_cfg,
    }
    bnf = {
        "name": "BANK NIFTY",
        "spot": 54120.0,
        "vwap": 54180.0,
        "ema20": 54165.0,
        "swing_high": 54250.0,
        "swing_low": 54050.0,
        "close": 54110.0,
        "rsi": 47.5,
        "vol_ratio": 1.2,
        "put_oi_chg": 80000,
        "call_oi_chg": 95000,
        "vwap_crosses": 2,
        "avg_range": 38.0,
        "strike": 53800,
        "opt_type": "PE",
        "ltp": 29.50,
        "oi": 210000,
        "spread": 0.25,
        **bnf_cfg,
    }

    if state == "NIFTY_CE":
        nifty["close"] = 25712.0
        nifty["rsi"] = 62.4
        nifty["vol_ratio"] = 1.85
        nifty["put_oi_chg"] = 340000
        nifty["call_oi_chg"] = 90000
    elif state == "BNF_PE":
        bnf["spot"] = 53990.0
        bnf["close"] = 53985.0
        bnf["rsi"] = 36.8
        bnf["vol_ratio"] = 1.92
        bnf["call_oi_chg"] = 290000
        bnf["put_oi_chg"] = 65000
        bnf["strike"] = 53800
        bnf["opt_type"] = "PE"
        bnf["ltp"] = 31.00

    return nifty, bnf
