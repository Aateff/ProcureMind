from __future__ import annotations


def _clamp(value: float, low: float = 0.0, high: float = 100.0) -> float:
    return max(low, min(high, value))


def score_supplier(metrics: dict) -> dict:
    """Transparent, deterministic supplier performance score.

    The score is intentionally interpretable rather than ML-based:
      delivery 40%, quality 30%, price discipline 20%, recent delivery trend 10%.
    Concentration and policy breaches are shown separately as risk flags.
    """
    on_time_pct = metrics['on_time_rate'] * 100
    recent_on_time_pct = (metrics.get('recent_on_time_rate') or metrics['on_time_rate']) * 100
    defect_pct = metrics['defect_rate'] * 100
    recent_defect_pct = metrics.get('recent_defect_rate', metrics['defect_rate']) * 100
    price_var_pct = metrics['price_variance_pct']
    trend_pp = metrics['on_time_trend_pp']

    # Blend long-run performance with the latest 90 days so recent deterioration is visible
    # without discarding the supplier's historical record.
    effective_on_time_pct = 0.65 * on_time_pct + 0.35 * recent_on_time_pct
    effective_defect_pct = 0.65 * defect_pct + 0.35 * recent_defect_pct

    delivery = _clamp(effective_on_time_pct)
    quality = _clamp(100 - effective_defect_pct * 12)
    cost = _clamp(100 - max(price_var_pct, 0) * 8 + max(-price_var_pct, 0) * 3)
    trend = _clamp(70 + trend_pp * 2.5)

    overall = round(0.40 * delivery + 0.30 * quality + 0.20 * cost + 0.10 * trend, 1)

    if overall >= 82:
        performance_band = 'Preferred'
    elif overall >= 68:
        performance_band = 'Watch'
    else:
        performance_band = 'At Risk'

    flags: list[str] = []
    if on_time_pct < 90:
        flags.append('On-time delivery is below the 90% policy target.')
    if defect_pct > 3 or recent_defect_pct > 3:
        flags.append('Defect rate exceeds the 3% quality threshold overall or in the latest 90 days.')
    if recent_on_time_pct < 85:
        flags.append('Latest 90-day on-time delivery is below the 85% corrective-action trigger.')
    if metrics['category_spend_share'] > 0.35:
        flags.append('Supplier represents more than 35% of category spend.')
    if trend_pp <= -8:
        flags.append('Recent delivery performance has deteriorated by at least 8 percentage points.')
    if price_var_pct > 5:
        flags.append('Average unit price is more than 5% above contract baseline.')

    return {
        'overall_score': overall,
        'performance_band': performance_band,
        'components': {
            'delivery': round(delivery, 1),
            'quality': round(quality, 1),
            'cost': round(cost, 1),
            'trend': round(trend, 1),
        },
        'risk_flags': flags,
        'method': '40% delivery + 30% quality + 20% price discipline + 10% trend; delivery/quality blend 65% history and 35% latest 90 days',
    }
