from __future__ import annotations

from functools import lru_cache
import sqlite3

import numpy as np
import pandas as pd

from backend.app.config import settings
from backend.app.services.scoring import score_supplier


@lru_cache(maxsize=1)
def load_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    if settings.database_path.exists():
        with sqlite3.connect(settings.database_path) as con:
            suppliers = pd.read_sql_query('SELECT * FROM suppliers', con)
            orders = pd.read_sql_query('SELECT * FROM purchase_orders', con)
        for column in ['order_date', 'expected_delivery_date', 'actual_delivery_date']:
            orders[column] = pd.to_datetime(orders[column])
    else:
        suppliers = pd.read_csv(settings.suppliers_csv)
        orders = pd.read_csv(
            settings.purchase_orders_csv,
            parse_dates=['order_date', 'expected_delivery_date', 'actual_delivery_date'],
        )
    orders['is_on_time'] = orders['late_days'] <= 0
    orders['price_variance_pct'] = (
        (orders['actual_unit_price'] - orders['contract_unit_price'])
        / orders['contract_unit_price'] * 100
    )
    return suppliers, orders


def clear_cache() -> None:
    load_data.cache_clear()


def _period_on_time_rate(df: pd.DataFrame, start: pd.Timestamp, end: pd.Timestamp) -> float | None:
    period = df[(df['order_date'] >= start) & (df['order_date'] < end)]
    if period.empty:
        return None
    return float(period['is_on_time'].mean())


def supplier_metrics(supplier_id: str) -> dict:
    suppliers, orders = load_data()
    supplier_row = suppliers[suppliers['supplier_id'] == supplier_id]
    if supplier_row.empty:
        raise KeyError(f'Unknown supplier: {supplier_id}')
    info = supplier_row.iloc[0].to_dict()
    df = orders[orders['supplier_id'] == supplier_id].copy()
    if df.empty:
        raise KeyError(f'No orders for supplier: {supplier_id}')

    latest = orders['order_date'].max().normalize() + pd.Timedelta(days=1)
    recent_start = latest - pd.Timedelta(days=90)
    prior_start = recent_start - pd.Timedelta(days=90)
    recent_rate = _period_on_time_rate(df, recent_start, latest)
    prior_rate = _period_on_time_rate(df, prior_start, recent_start)
    trend_pp = 0.0 if recent_rate is None or prior_rate is None else (recent_rate - prior_rate) * 100

    category_orders = orders[orders['category'] == info['category']]
    total_category_spend = category_orders['invoice_amount'].sum()
    spend = df['invoice_amount'].sum()
    category_share = float(spend / total_category_spend) if total_category_spend else 0.0

    defect_rate = float(df['defective_units'].sum() / max(df['quantity'].sum(), 1))
    recent_df = df[df['order_date'] >= recent_start]
    prior_df = df[(df['order_date'] >= prior_start) & (df['order_date'] < recent_start)]
    recent_defect_rate = float(recent_df['defective_units'].sum() / max(recent_df['quantity'].sum(), 1)) if not recent_df.empty else defect_rate
    prior_defect_rate = float(prior_df['defective_units'].sum() / max(prior_df['quantity'].sum(), 1)) if not prior_df.empty else defect_rate
    defect_trend_pp = (recent_defect_rate - prior_defect_rate) * 100
    on_time_rate = float(df['is_on_time'].mean())
    late_only = df[df['late_days'] > 0]['late_days']

    metrics = {
        'supplier_id': supplier_id,
        'supplier_name': info['supplier_name'],
        'country': info['country'],
        'category': info['category'],
        'criticality': info['criticality'],
        'orders': int(len(df)),
        'total_spend': round(float(spend), 2),
        'on_time_rate': round(on_time_rate, 4),
        'avg_late_days_when_late': round(float(late_only.mean()) if not late_only.empty else 0.0, 2),
        'avg_late_days_all_orders': round(float(df['late_days'].clip(lower=0).mean()), 2),
        'defect_rate': round(defect_rate, 4),
        'recent_defect_rate': round(recent_defect_rate, 4),
        'prior_defect_rate': round(prior_defect_rate, 4),
        'defect_trend_pp': round(float(defect_trend_pp), 2),
        'price_variance_pct': round(float(df['price_variance_pct'].mean()), 2),
        'category_spend_share': round(category_share, 4),
        'on_time_trend_pp': round(float(trend_pp), 2),
        'recent_on_time_rate': round(float(recent_rate), 4) if recent_rate is not None else None,
        'prior_on_time_rate': round(float(prior_rate), 4) if prior_rate is not None else None,
        'expedited_order_rate': round(float(df['expedited'].mean()), 4),
        'avg_payment_days': round(float(df['payment_days'].mean()), 1),
    }
    metrics['score'] = score_supplier(metrics)
    return metrics


def supplier_trend(supplier_id: str) -> list[dict]:
    _, orders = load_data()
    df = orders[orders['supplier_id'] == supplier_id].copy()
    if df.empty:
        return []
    df['month'] = df['order_date'].dt.to_period('M').dt.to_timestamp()
    monthly = (
        df.groupby('month')
        .agg(
            spend=('invoice_amount', 'sum'),
            on_time_rate=('is_on_time', 'mean'),
            defective_units=('defective_units', 'sum'),
            quantity=('quantity', 'sum'),
            orders=('po_id', 'count'),
        )
        .reset_index()
    )
    monthly['defect_rate'] = monthly['defective_units'] / monthly['quantity'].clip(lower=1)
    monthly['month'] = monthly['month'].dt.strftime('%Y-%m')
    return monthly[['month', 'spend', 'on_time_rate', 'defect_rate', 'orders']].round(4).to_dict('records')


def list_suppliers() -> list[dict]:
    suppliers, _ = load_data()
    result = []
    for row in suppliers.to_dict('records'):
        metrics = supplier_metrics(row['supplier_id'])
        result.append({
            **row,
            'overall_score': metrics['score']['overall_score'],
            'performance_band': metrics['score']['performance_band'],
            'on_time_rate': metrics['on_time_rate'],
            'defect_rate': metrics['defect_rate'],
            'total_spend': metrics['total_spend'],
        })
    return sorted(result, key=lambda x: x['overall_score'], reverse=True)


def overview() -> dict:
    suppliers, orders = load_data()
    latest = orders['order_date'].max()
    previous_90 = orders[orders['order_date'] >= latest - pd.Timedelta(days=90)]
    spend = float(orders['invoice_amount'].sum())
    category_spend = orders.groupby('category')['invoice_amount'].sum().sort_values(ascending=False)

    all_metrics = [supplier_metrics(sid) for sid in suppliers['supplier_id']]
    high_risk = [m for m in all_metrics if m['score']['performance_band'] == 'At Risk']

    return {
        'total_spend': round(spend, 2),
        'orders': int(len(orders)),
        'suppliers': int(len(suppliers)),
        'overall_on_time_rate': round(float(orders['is_on_time'].mean()), 4),
        'overall_defect_rate': round(float(orders['defective_units'].sum() / orders['quantity'].sum()), 4),
        'recent_90d_spend': round(float(previous_90['invoice_amount'].sum()), 2),
        'at_risk_suppliers': len(high_risk),
        'at_risk_names': [m['supplier_name'] for m in high_risk],
        'category_spend': {k: round(float(v), 2) for k, v in category_spend.items()},
    }


def compare_suppliers(supplier_ids: list[str]) -> dict:
    items = [supplier_metrics(sid) for sid in supplier_ids]
    # A clear, deterministic recommendation. The LLM can explain it later but does not decide the winner.
    ranked = sorted(items, key=lambda x: x['score']['overall_score'], reverse=True)
    return {
        'suppliers': items,
        'recommended_supplier_id': ranked[0]['supplier_id'],
        'recommended_supplier_name': ranked[0]['supplier_name'],
        'reason': (
            f"Highest transparent performance score ({ranked[0]['score']['overall_score']}/100) "
            'across delivery, quality, price discipline and recent trend.'
        ),
    }


def structured_context(supplier_ids: list[str]) -> dict:
    if supplier_ids:
        return {
            'selected_suppliers': [supplier_metrics(sid) for sid in supplier_ids],
            'comparison': compare_suppliers(supplier_ids) if len(supplier_ids) > 1 else None,
        }
    return {'portfolio_overview': overview()}
