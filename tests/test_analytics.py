from backend.app.services.analytics import compare_suppliers, supplier_metrics


def test_atlas_recent_deterioration_is_visible():
    atlas = supplier_metrics('SUP-001')
    assert atlas['recent_on_time_rate'] < 0.85
    assert atlas['recent_defect_rate'] > 0.03
    assert atlas['score']['risk_flags']


def test_meridian_beats_nova_on_transparent_score():
    comparison = compare_suppliers(['SUP-002', 'SUP-003'])
    assert comparison['recommended_supplier_id'] == 'SUP-003'
