import pandas as pd
import streamlit as st

from nsedata import fetch_nse_option_chain, get_mock_market_data
from strategy import calculate_risk, evaluate_index
from upstox import UpstoxClient
from zero_hero import screen_zero_hero

st.set_page_config(page_title="Dual-Index Options Screener", layout="wide")

# --- SIDEBAR SETTINGS ---
st.sidebar.header("Scanner Settings")
data_source = st.sidebar.radio(
    "Data Source",
    ["Mock / Paper Simulator", "NSE Option Chain (Experimental)", "Upstox API (Token Required)"],
)
capital_lock = st.sidebar.toggle("Single-Position Capital Lock", value=True)
budget = st.sidebar.number_input("Max Budget per Trade (₹)", min_value=500, max_value=50000, value=1000, step=100)
charges = st.sidebar.number_input("Est. Round-Trip Charges (₹)", min_value=0, max_value=500, value=50, step=5)

upstox_token = ""
if data_source == "Upstox API (Token Required)":
    upstox_token = st.sidebar.text_input("Upstox Access Token", type="password")

with st.sidebar.expander("NIFTY 50 Parameters", expanded=False):
    nifty_lot = st.number_input("NIFTY Lot Size", value=65, step=1)
    nifty_min_ltp = st.number_input("NIFTY Min LTP (₹)", value=8.0, step=0.5)
    nifty_squeeze = st.number_input("NIFTY Min 4-Candle Avg Range", value=12.0, step=1.0)
    nifty_max_dist = st.number_input("NIFTY Max Spot Distance (Non-Expiry)", value=250, step=25)

with st.sidebar.expander("BANK NIFTY Parameters", expanded=False):
    bnf_lot = st.number_input("BANK NIFTY Lot Size", value=30, step=1)
    bnf_min_ltp = st.number_input("BANK NIFTY Min LTP (₹)", value=15.0, step=1.0)
    bnf_squeeze = st.number_input("BANK NIFTY Min 4-Candle Avg Range", value=30.0, step=5.0)
    bnf_max_dist = st.number_input("BANK NIFTY Max Spot Distance (Non-Expiry)", value=600, step=50)

# --- SESSION STATE ---
if "sim_state" not in st.session_state:
    st.session_state.sim_state = "NEUTRAL"
if "locked_index" not in st.session_state:
    st.session_state.locked_index = None

# --- HEADER & TIME WINDOW ---
st.title("Dual-Index Options Screener (₹1,000 Budget)")

col_t1, col_t2, col_t3 = st.columns([1.2, 1.5, 1.3])
with col_t1:
    sim_time_str = st.selectbox(
        "Simulated IST Time",
        ["13:15 (Expiry Prime Window)", "10:15 (Morning Session)", "12:00 (Lunch No-Trade)", "15:10 (Post-3PM Cutoff)"],
        index=0,
    )
with col_t2:
    is_expiry = st.checkbox("Today is Index Expiry Day", value=True)
with col_t3:
    if "13:15" in sim_time_str and is_expiry:
        st.success("PRIME WINDOW (12:30 PM – 2:45 PM IST)")
        time_allowed = True
    elif "10:15" in sim_time_str:
        st.info("STANDARD MORNING SESSION")
        time_allowed = True
    else:
        st.error("NO-TRADE TIME WINDOW")
        time_allowed = False

# --- LIVE / MOCK STATUS ---
if data_source == "NSE Option Chain (Experimental)":
    nse_raw = fetch_nse_option_chain("NIFTY")
    if nse_raw:
        st.caption("NSE Option Chain JSON fetched (mapping live candles/indicators requires candle feed).")
    else:
        st.caption("NSE live endpoint unreachable or blocked; using fallback simulation values.")
elif data_source == "Upstox API (Token Required)":
    client = UpstoxClient(upstox_token)
    if client.is_configured():
        st.caption("Upstox token provided; ready for instrument LTP/candle wiring.")
    else:
        st.caption("Enter Upstox Access Token in sidebar; using fallback simulation values.")

nifty_cfg = {
    "lot": nifty_lot,
    "min_ltp": nifty_min_ltp,
    "max_ltp": round(budget / nifty_lot, 2),
    "squeeze_limit": nifty_squeeze,
    "max_dist": nifty_max_dist,
}
bnf_cfg = {
    "lot": bnf_lot,
    "min_ltp": bnf_min_ltp,
    "max_ltp": round(budget / bnf_lot, 2),
    "squeeze_limit": bnf_squeeze,
    "max_dist": bnf_max_dist,
}

# --- SIMULATOR CONTROLS ---
st.markdown("### Simulation Controls")
b1, b2, b3 = st.columns(3)
if b1.button("Simulate NIFTY CE Breakout", use_container_width=True):
    st.session_state.sim_state = "NIFTY_CE"
    st.session_state.locked_index = None
if b2.button("Simulate BANK NIFTY PE Breakdown", use_container_width=True):
    st.session_state.sim_state = "BNF_PE"
    st.session_state.locked_index = None
if b3.button("Reset Scanner", use_container_width=True):
    st.session_state.sim_state = "NEUTRAL"
    st.session_state.locked_index = None

nifty_data, bnf_data = get_mock_market_data(st.session_state.sim_state, nifty_cfg, bnf_cfg)
nifty_eval = evaluate_index(nifty_data, time_allowed=time_allowed, is_expiry=is_expiry)
bnf_eval = evaluate_index(bnf_data, time_allowed=time_allowed, is_expiry=is_expiry)

# First-trigger selection
triggered_data = None
triggered_eval = None

if capital_lock and st.session_state.locked_index:
    if st.session_state.locked_index == "NIFTY 50" and nifty_eval["triggered"]:
        triggered_data, triggered_eval = nifty_data, nifty_eval
    elif st.session_state.locked_index == "BANK NIFTY" and bnf_eval["triggered"]:
        triggered_data, triggered_eval = bnf_data, bnf_eval
else:
    if nifty_eval["triggered"]:
        triggered_data, triggered_eval = nifty_data, nifty_eval
        if capital_lock:
            st.session_state.locked_index = "NIFTY 50"
    elif bnf_eval["triggered"]:
        triggered_data, triggered_eval = bnf_data, bnf_eval
        if capital_lock:
            st.session_state.locked_index = "BANK NIFTY"

# --- ALERT & RISK CARD ---
if triggered_data:
    risk = calculate_risk(triggered_data["ltp"], triggered_data["lot"], charges=charges)
    st.success(
        f"FIRST TRIGGERED TRADE ALERT: BUY {triggered_data['name']} {triggered_data['strike']} {triggered_eval['direction']} "
        f"@ ₹{triggered_data['ltp']} | Capital: ₹{risk['cost']} | SL: ₹{risk['sl']} | T1: ₹{risk['t1']} | T2: ₹{risk['t2']}"
    )
    with st.container(border=True):
        st.subheader("Trade Execution & Risk Card")
        m1, m2, m3, m4, m5 = st.columns(5)
        m1.metric("Contract", f"{triggered_data['strike']} {triggered_eval['direction']}", f"{triggered_eval['dist']:.0f} pts from Spot")
        m2.metric("Entry LTP", f"₹{triggered_data['ltp']}", f"Cost: ₹{risk['cost']}")
        m3.metric("Stop-Loss (-30%)", f"₹{risk['sl']}", f"Net Loss: ₹{risk['net_sl']}", delta_color="inverse")
        m4.metric("Target 1 (+60%)", f"₹{risk['t1']}", f"Net Profit: +₹{risk['net_t1']}")
        m5.metric("Target 2 (+100%)", f"₹{risk['t2']}", f"Net Profit: +₹{risk['net_t2']}")
else:
    st.info("Scanning NIFTY 50 and BANK NIFTY simultaneously... Waiting for all 5 conditions to align.")

# --- DUAL-COLUMN CONDITION MATRIX ---
st.markdown("### Live Dual-Index Condition Matrix")
col_n, col_b = st.columns(2)


def render_card(col, data, ev):
    with col:
        with st.container(border=True):
            paused = capital_lock and st.session_state.locked_index and st.session_state.locked_index != data["name"]
            header_tag = "PAUSED (Capital Locked)" if paused else ("TRIGGERED" if ev["triggered"] else f"{ev['score']}/5 Ready")
            st.subheader(f"{data['name']} — {header_tag}")
            st.caption(
                f"Spot: {data['spot']} | VWAP: {data['vwap']} | 20 EMA: {data['ema20']} | "
                f"Budget Range: ₹{data['min_ltp']}–₹{data['max_ltp']}"
            )
            rows = [
                ("1. Trend (VWAP + 20 EMA)", "Aligned" if ev["c1_trend"] else "Not Aligned"),
                ("2. 5-Min Breakout Close", "Confirmed" if ev["c2_breakout"] else "Pending"),
                (f"3. RSI (14) Zone [{data['rsi']}]", "In Zone" if ev["c3_rsi"] else "Out of Zone"),
                (f"4. Volume ({data['vol_ratio']}x) & ATM OI", "Confirmed" if ev["c4_vol_oi"] else "Weak"),
                (f"5. Strike ({data['strike']} {data['opt_type']} @ ₹{data['ltp']})", "In Budget" if ev["c5_strike"] else "Outside Range"),
            ]
            st.table(pd.DataFrame(rows, columns=["Condition", "Status"]))

            if not ev["guards_ok"]:
                reasons = []
                if not time_allowed:
                    reasons.append("No-Trade Time Window")
                if ev["choppy"]:
                    reasons.append("Choppy VWAP Crosses")
                if ev["dead_vol"]:
                    reasons.append("Low Volatility Squeeze")
                if ev["far_strike"]:
                    reasons.append(f"Strike > {data['max_dist']} pts away (Non-Expiry)")
                st.warning("Guard Block: " + ", ".join(reasons))


render_card(col_n, nifty_data, nifty_eval)
render_card(col_b, bnf_data, bnf_eval)

# --- ZERO-HERO CANDIDATES PREVIEW ---
with st.expander("Zero-Hero / Expiry Budget Strike Preview", expanded=False):
    sample_chain = [
        {"strike": 25750, "opt_type": "CE", "ltp": 14.80, "oi": 620000, "iv": 13.5, "spread": 0.10},
        {"strike": 25800, "opt_type": "CE", "ltp": 14.20, "oi": 450000, "iv": 13.8, "spread": 0.10},
        {"strike": 25650, "opt_type": "PE", "ltp": 11.50, "oi": 510000, "iv": 14.1, "spread": 0.15},
        {"strike": 25900, "opt_type": "CE", "ltp": 3.20, "oi": 380000, "iv": 14.5, "spread": 0.10},
    ]
    zh_list = screen_zero_hero(sample_chain, nifty_data["spot"], budget=budget, lot_size=nifty_lot)
    if zh_list:
        st.dataframe(pd.DataFrame(zh_list), use_container_width=True)
    else:
        st.write("No strikes matched current budget/liquidity filter.")
