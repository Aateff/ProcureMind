from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'data' / 'generated'
OUT.mkdir(parents=True, exist_ok=True)

RNG = np.random.default_rng(42)

SUPPLIERS = [
    {'supplier_id': 'SUP-001', 'supplier_name': 'Atlas Components', 'country': 'Poland', 'category': 'Electronic Components', 'criticality': 'Strategic', 'base_price': 52.0, 'lead_days': 18, 'on_time': 0.91, 'defect': 0.018, 'price_bias': 0.015, 'payment_terms': 45, 'order_weight': 1.55},
    {'supplier_id': 'SUP-002', 'supplier_name': 'Nova Industrial', 'country': 'Czechia', 'category': 'Electronic Components', 'criticality': 'Preferred', 'base_price': 48.0, 'lead_days': 20, 'on_time': 0.85, 'defect': 0.038, 'price_bias': -0.020, 'payment_terms': 45, 'order_weight': 1.05},
    {'supplier_id': 'SUP-003', 'supplier_name': 'Meridian Components', 'country': 'Germany', 'category': 'Electronic Components', 'criticality': 'Strategic', 'base_price': 56.0, 'lead_days': 15, 'on_time': 0.965, 'defect': 0.010, 'price_bias': 0.040, 'payment_terms': 30, 'order_weight': 0.82},
    {'supplier_id': 'SUP-004', 'supplier_name': 'Delta Precision', 'country': 'Slovakia', 'category': 'Electronic Components', 'criticality': 'Preferred', 'base_price': 51.0, 'lead_days': 17, 'on_time': 0.905, 'defect': 0.022, 'price_bias': 0.005, 'payment_terms': 45, 'order_weight': 0.88},
    {'supplier_id': 'SUP-005', 'supplier_name': 'FerroSource', 'country': 'Italy', 'category': 'Raw Materials', 'criticality': 'Strategic', 'base_price': 11.0, 'lead_days': 12, 'on_time': 0.93, 'defect': 0.012, 'price_bias': 0.018, 'payment_terms': 60, 'order_weight': 1.10},
    {'supplier_id': 'SUP-006', 'supplier_name': 'Baltic Metals', 'country': 'Lithuania', 'category': 'Raw Materials', 'criticality': 'Preferred', 'base_price': 10.4, 'lead_days': 16, 'on_time': 0.88, 'defect': 0.020, 'price_bias': -0.012, 'payment_terms': 45, 'order_weight': 0.96},
    {'supplier_id': 'SUP-007', 'supplier_name': 'Ardent Materials', 'country': 'Austria', 'category': 'Raw Materials', 'criticality': 'Preferred', 'base_price': 11.8, 'lead_days': 10, 'on_time': 0.955, 'defect': 0.009, 'price_bias': 0.025, 'payment_terms': 30, 'order_weight': 0.86},
    {'supplier_id': 'SUP-008', 'supplier_name': 'PackRight', 'country': 'Hungary', 'category': 'Packaging', 'criticality': 'Standard', 'base_price': 2.8, 'lead_days': 9, 'on_time': 0.89, 'defect': 0.026, 'price_bias': -0.010, 'payment_terms': 45, 'order_weight': 1.10},
    {'supplier_id': 'SUP-009', 'supplier_name': 'EcoPack Solutions', 'country': 'Slovenia', 'category': 'Packaging', 'criticality': 'Preferred', 'base_price': 3.2, 'lead_days': 8, 'on_time': 0.95, 'defect': 0.014, 'price_bias': 0.020, 'payment_terms': 30, 'order_weight': 0.92},
    {'supplier_id': 'SUP-010', 'supplier_name': 'PrimePack', 'country': 'Croatia', 'category': 'Packaging', 'criticality': 'Standard', 'base_price': 2.9, 'lead_days': 11, 'on_time': 0.92, 'defect': 0.019, 'price_bias': 0.005, 'payment_terms': 45, 'order_weight': 0.90},
    {'supplier_id': 'SUP-011', 'supplier_name': 'SwiftLine Logistics', 'country': 'Bosnia and Herzegovina', 'category': 'Logistics', 'criticality': 'Strategic', 'base_price': 680.0, 'lead_days': 4, 'on_time': 0.94, 'defect': 0.004, 'price_bias': 0.010, 'payment_terms': 30, 'order_weight': 1.10},
    {'supplier_id': 'SUP-012', 'supplier_name': 'NorthBridge Freight', 'country': 'Serbia', 'category': 'Logistics', 'criticality': 'Preferred', 'base_price': 620.0, 'lead_days': 5, 'on_time': 0.87, 'defect': 0.006, 'price_bias': -0.018, 'payment_terms': 30, 'order_weight': 0.95},
]

BUYERS = ['M. Costa', 'L. Novak', 'A. Petrovic', 'S. Klein', 'R. Meyer']
START = pd.Timestamp('2025-01-01')
END = pd.Timestamp('2026-11-30')
TOTAL_ORDERS = 1900


def random_date() -> pd.Timestamp:
    days = (END - START).days
    return START + pd.Timedelta(days=int(RNG.integers(0, days + 1)))


def parameters_for(supplier: dict, order_date: pd.Timestamp) -> tuple[float, float, float]:
    on_time = supplier['on_time']
    defect = supplier['defect']
    price_bias = supplier['price_bias']

    # Atlas is deliberately a realistic deteriorating case: strong historically,
    # then material delivery and quality deterioration from June 2026 onward.
    if supplier['supplier_id'] == 'SUP-001' and order_date >= pd.Timestamp('2026-06-01'):
        on_time = 0.67
        defect = 0.050
        price_bias = 0.035

    # PackRight has a smaller recent disruption, useful for portfolio risk examples.
    if supplier['supplier_id'] == 'SUP-008' and order_date >= pd.Timestamp('2026-09-01'):
        on_time = 0.72
        defect = 0.036

    return on_time, defect, price_bias


def main() -> None:
    suppliers_df = pd.DataFrame(SUPPLIERS)[
        ['supplier_id', 'supplier_name', 'country', 'category', 'criticality', 'payment_terms']
    ]
    suppliers_df.to_csv(OUT / 'suppliers.csv', index=False)

    weights = np.array([s['order_weight'] for s in SUPPLIERS], dtype=float)
    weights = weights / weights.sum()
    chosen = RNG.choice(len(SUPPLIERS), size=TOTAL_ORDERS, p=weights)

    rows = []
    for idx, supplier_idx in enumerate(chosen, start=1):
        supplier = SUPPLIERS[int(supplier_idx)]
        order_date = random_date()
        on_time_prob, defect_prob, price_bias = parameters_for(supplier, order_date)

        if supplier['category'] == 'Logistics':
            quantity = int(RNG.integers(1, 5))
        elif supplier['category'] == 'Packaging':
            quantity = int(RNG.integers(800, 6000))
        elif supplier['category'] == 'Raw Materials':
            quantity = int(RNG.integers(100, 1800))
        else:
            quantity = int(RNG.integers(40, 700))

        lead_days = max(2, int(round(RNG.normal(supplier['lead_days'], 2.2))))
        expected = order_date + pd.Timedelta(days=lead_days)
        is_on_time = bool(RNG.random() < on_time_prob)
        if is_on_time:
            late_days = int(RNG.integers(-2, 1))
        else:
            # Mostly moderate delays with occasional severe delays.
            late_days = int(min(24, 1 + RNG.geometric(0.23)))
        actual = expected + pd.Timedelta(days=late_days)

        contract_price = supplier['base_price'] * float(RNG.normal(1.0, 0.035))
        actual_price = contract_price * float(RNG.normal(1 + price_bias, 0.018))
        defective_units = int(RNG.binomial(quantity, min(defect_prob, 0.30)))
        expedited_prob = 0.06 + (0.12 if late_days > 4 else 0) + (0.07 if supplier['supplier_id'] == 'SUP-001' and order_date >= pd.Timestamp('2026-06-01') else 0)
        expedited = bool(RNG.random() < min(expedited_prob, 0.45))
        payment_days = max(10, int(round(RNG.normal(supplier['payment_terms'], 4))))
        invoice_amount = round(quantity * actual_price, 2)

        rows.append({
            'po_id': f'PO-{idx:05d}',
            'supplier_id': supplier['supplier_id'],
            'supplier_name': supplier['supplier_name'],
            'category': supplier['category'],
            'order_date': order_date.date().isoformat(),
            'expected_delivery_date': expected.date().isoformat(),
            'actual_delivery_date': actual.date().isoformat(),
            'quantity': quantity,
            'contract_unit_price': round(contract_price, 2),
            'actual_unit_price': round(actual_price, 2),
            'defective_units': defective_units,
            'late_days': late_days,
            'invoice_amount': invoice_amount,
            'payment_days': payment_days,
            'expedited': expedited,
            'buyer': str(RNG.choice(BUYERS)),
        })

    orders_df = pd.DataFrame(rows).sort_values(['order_date', 'po_id']).reset_index(drop=True)
    orders_df.to_csv(OUT / 'purchase_orders.csv', index=False)
    print(f'Generated {len(suppliers_df)} suppliers and {len(orders_df)} purchase orders in {OUT}')


if __name__ == '__main__':
    main()
