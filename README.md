# Dual-Index Options Screener (₹1,000 Budget)

Modular Streamlit dashboard for simultaneous **NIFTY 50** and **BANK NIFTY** screening on a low-capital (`₹1,000`) single-leg option buying budget.

## Repository Structure
- `app.py` — Streamlit UI, dual-scanner alert flow, risk card, and zero-hero preview
- `strategy.py` — 5-point entry evaluation (`evaluate_index`) and risk/charges calculator (`calculate_risk`)
- `zero_hero.py` — Budget and liquidity strike filter (`screen_zero_hero`)
- `nsedata.py` — NSE option chain helper (`fetch_nse_option_chain`) and mock market data (`get_mock_market_data`)
- `upstox.py` — Upstox API client template (`UpstoxClient`)
- `requirements.txt` — Python dependencies

## Run Locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Disclaimer
For educational and simulation use only. Not financial or trading advice. Verify current NSE/exchange rules, lot sizes, and brokerage charges before live trading.
