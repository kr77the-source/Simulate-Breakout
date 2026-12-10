def evaluate_index(data, time_allowed=True, is_expiry=True):
    choppy = data["vwap_crosses"] > 3
    dead_vol = data["avg_range"] < data["squeeze_limit"]
    dist = abs(data["spot"] - data["strike"])
    far_strike = (not is_expiry) and (dist > data["max_dist"])

    bullish_trend = data["spot"] > data["vwap"] and data["spot"] > data["ema20"]
    bearish_trend = data["spot"] < data["vwap"] and data["spot"] < data["ema20"]

    if bullish_trend:
        direction = "CE"
        c1_trend = True
        c2_breakout = data["close"] > data["swing_high"]
        c3_rsi = 55 <= data["rsi"] <= 72
        c4_vol_oi = (data["vol_ratio"] > 1.5) and (data["put_oi_chg"] > data["call_oi_chg"])
    elif bearish_trend:
        direction = "PE"
        c1_trend = True
        c2_breakout = data["close"] < data["swing_low"]
        c3_rsi = 28 <= data["rsi"] <= 45
        c4_vol_oi = (data["vol_ratio"] > 1.5) and (data["call_oi_chg"] > data["put_oi_chg"])
    else:
        direction = "NONE"
        c1_trend = False
        c2_breakout = False
        c3_rsi = False
        c4_vol_oi = False

    c5_strike = (
        data["opt_type"] == direction
        and data["min_ltp"] <= data["ltp"] <= data["max_ltp"]
        and data["oi"] >= 50000
    )

    guards_ok = time_allowed and (not choppy) and (not dead_vol) and (not far_strike)
    all_passed = guards_ok and c1_trend and c2_breakout and c3_rsi and c4_vol_oi and c5_strike

    return {
        "direction": direction,
        "c1_trend": c1_trend,
        "c2_breakout": c2_breakout,
        "c3_rsi": c3_rsi,
        "c4_vol_oi": c4_vol_oi,
        "c5_strike": c5_strike,
        "guards_ok": guards_ok,
        "choppy": choppy,
        "dead_vol": dead_vol,
        "far_strike": far_strike,
        "dist": dist,
        "score": sum([c1_trend, c2_breakout, c3_rsi, c4_vol_oi, c5_strike]),
        "triggered": all_passed,
    }


def calculate_risk(ltp, lot_size, charges=50):
    cost = round(ltp * lot_size, 2)
    sl = round(ltp * 0.70, 2)
    t1 = round(ltp * 1.60, 2)
    t2 = round(ltp * 2.00, 2)
    net_sl = round((sl - ltp) * lot_size - charges, 2)
    net_t1 = round((t1 - ltp) * lot_size - charges, 2)
    net_t2 = round((t2 - ltp) * lot_size - charges, 2)
    return {
        "cost": cost,
        "sl": sl,
        "t1": t1,
        "t2": t2,
        "net_sl": net_sl,
        "net_t1": net_t1,
        "net_t2": net_t2,
    }
