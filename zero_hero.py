def screen_zero_hero(option_chain_rows, spot, budget=1000, lot_size=65, min_ltp=5.0, min_oi=50000):
    """
    Filters expiry-day cheap momentum / zero-hero candidates within a fixed budget.
    option_chain_rows: list of dicts with keys:
      strike, opt_type ('CE'/'PE'), ltp, oi, iv, spread
    """
    max_ltp = round(budget / lot_size, 2)
    candidates = []

    for row in option_chain_rows:
        ltp = row.get("ltp", 0)
        oi = row.get("oi", 0)
        spread = row.get("spread", 999)
        dist = abs(spot - row.get("strike", spot))

        if min_ltp <= ltp <= max_ltp and oi >= min_oi and spread <= 0.25:
            candidates.append({
                **row,
                "distance_pts": round(dist, 1),
                "total_cost": round(ltp * lot_size, 2),
            })

    # Closest to spot first
    candidates.sort(key=lambda x: x["distance_pts"])
    return candidates
