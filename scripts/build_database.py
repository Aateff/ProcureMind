from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data' / 'generated'
DB = DATA / 'procurement.db'


def main() -> None:
    suppliers = pd.read_csv(DATA / 'suppliers.csv')
    orders = pd.read_csv(DATA / 'purchase_orders.csv')

    if DB.exists():
        DB.unlink()

    with sqlite3.connect(DB) as con:
        con.execute('PRAGMA foreign_keys = ON')
        suppliers.to_sql('suppliers', con, index=False, if_exists='replace')
        orders.to_sql('purchase_orders', con, index=False, if_exists='replace')

        con.execute('CREATE UNIQUE INDEX idx_suppliers_id ON suppliers(supplier_id)')
        con.execute('CREATE UNIQUE INDEX idx_po_id ON purchase_orders(po_id)')
        con.execute('CREATE INDEX idx_po_supplier ON purchase_orders(supplier_id)')
        con.execute('CREATE INDEX idx_po_order_date ON purchase_orders(order_date)')
        con.execute('CREATE INDEX idx_po_category ON purchase_orders(category)')
        con.commit()

    print(f'Built SQLite database: {DB}')


if __name__ == '__main__':
    main()
