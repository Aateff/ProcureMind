from backend.app.services.scoring import score_supplier


def test_good_supplier_scores_above_bad_supplier():
    good = {
        'on_time_rate': 0.97,
        'recent_on_time_rate': 0.98,
        'defect_rate': 0.01,
        'recent_defect_rate': 0.01,
        'price_variance_pct': 1.0,
        'on_time_trend_pp': 1.0,
        'category_spend_share': 0.20,
    }
    bad = {
        'on_time_rate': 0.76,
        'recent_on_time_rate': 0.66,
        'defect_rate': 0.05,
        'recent_defect_rate': 0.06,
        'price_variance_pct': 7.0,
        'on_time_trend_pp': -12.0,
        'category_spend_share': 0.45,
    }
    assert score_supplier(good)['overall_score'] > score_supplier(bad)['overall_score']
    assert score_supplier(bad)['risk_flags']
