from ai_validator import estimar_preco_justo_ia
from scrapers import get_ml_market_price
import math

def get_smart_market_price(product_name):
    """
    Calculates a robust market price consensus using AI Range + Market Data.
    Returns: (price, source_name, stats_dict)
    """
    # 1. Get Real Market Data (Mercado Livre)
    stats = get_ml_market_price(product_name)
    market_median = stats['price_median']
    market_min = stats['price_min']
    market_max = stats['price_max']
    count = stats['count']
    
    # 2. Get AI Estimation (Theoretical Range)
    ai_data = estimar_preco_justo_ia(product_name)
    # ai_data = {'min': 100, 'max': 150, 'avg': 125} or None
    
    result_price = 0
    source_info = "Unknown"

    # Helper to pack return
    def result(p, s):
        return int(p), s, stats

    # --- Scenario A: No Data at all ---
    if market_median == 0 and not ai_data:
        return result(0, "No Data")

    # --- Scenario B: Only Market Data ---
    if not ai_data:
        # Trust Market if count is decent
        if count >= 3:
            return result(market_median, f"Market Stats Only (N={count})")
        return result(market_median, "Market Stats (Weak)")

    # --- Scenario C: Only AI Data ---
    if market_median == 0:
        return result(ai_data['avg'], "AI Est. Only (No Market Data)")

    # --- Scenario D: HYBRID CONSENSUS ---
    ai_min = ai_data['min']
    ai_max = ai_data['max']
    ai_avg = ai_data['avg']

    # D1. Market Validation Check
    # Is the Market Median within the AI's "Sane Range"?
    if ai_min <= market_median <= ai_max:
        # Perfect Match. The market supports the AI theory.
        # We average them for precision.
        consensus = (market_median + ai_avg) / 2
        return result(consensus, "Star Consensus (Market=AI)")

    # D2. Deviation Analysis
    
    # Case: Market is WAY Cheaper than AI Min (Possible Accessory/Trash)
    if market_median < (ai_min * 0.5):
        # E.g. AI says iPhoneX is 1000-1500. Market says 200.
        # This is likely a case/screen protector.
        # IGNORE Market. Trust AI Min (Conservative).
        return result(ai_min, "AI Anchor (Market too low/dirty)")

    # Case: Market is WAY More Expensive than AI Max (Possible Sealed/New/Lot)
    if market_median > (ai_max * 1.5):
        # E.g. AI says 1000. Market says 3000.
        # Maybe looking at New items instead of Used.
        return result(ai_max, "AI Anchor (Market too high/new)")
        
    # Case: Moderate Deviation
    # If stats count is high, Market Reality > AI Theory.
    if count > 10:
        # High confidence in market stats despite AI disagreement.
        # We blend them but lean towards Market (70/30)
        blended = (market_median * 0.7) + (ai_avg * 0.3)
        return result(blended, "Market Lean (High Vol Data)")
        
    # If stats count is low, AI Theory > Random Market Noise.
    # Blend towards AI (70/30)
    blended = (ai_avg * 0.7) + (market_median * 0.3)
    return result(blended, "AI Lean (Low Vol Data)")
