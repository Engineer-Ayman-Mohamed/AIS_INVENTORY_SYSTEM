from datetime import datetime, timedelta, timezone
from accounting import fifo_cogs, lifo_cogs, new_wac, reconcile_variance
from db import CostLayer, Item, OPERATOR, PhysicalAudit, SessionLocal, Transaction, init_db, log_action


def seed_database():
    init_db()
    db = SessionLocal()
    try:
        if db.query(Item).count() > 0:
            print("Database already seeded.")
            return

        now = datetime.now(timezone.utc)
        catalog = [
            ("SKU-KEY-01", "RGB Wireless Mechanical Keyboard", "Electronics", 15.0, 89.99),
            ("SKU-MOU-02", "Precision Ergonomic Optical Mouse", "Electronics", 20.0, 45.00),
            ("SKU-HUB-03", "7-in-1 Multiport USB-C Hub", "Accessories", 25.0, 34.50),
            ("SKU-MON-04", "Ultra-Wide 27-inch 4K IPS Monitor", "Displays", 8.0, 289.00),
            ("SKU-HDS-05", "Noise-Cancelling Wireless Headset", "Audio", 12.0, 79.99),
            ("SKU-PAD-06", "Extended Desk Mat Waterproof", "Accessories", 30.0, 18.00),
        ]
        items = {}
        for sku, name, cat, reorder, price in catalog:
            item = Item(sku=sku, name=name, category=cat, reorder_level=reorder, selling_price=price)
            db.add(item)
            db.flush()
            items[sku] = item
            log_action(db, "CREATE_ITEM", "Item", item.id, f"Created '{sku}' - {name}")
        db.commit()

        purchases = [
            ("SKU-KEY-01", 15, 40.0, 42.00, "TechSupply Co", "PO-2026-01"),
            ("SKU-KEY-01", 5, 30.0, 48.00, "TechSupply Co", "PO-2026-08"),
            ("SKU-MOU-02", 14, 50.0, 20.00, "Peripheral World", "PO-2026-02"),
            ("SKU-MOU-02", 4, 40.0, 24.00, "Peripheral World", "PO-2026-09"),
            ("SKU-HUB-03", 12, 20.0, 15.00, "ConnectFast Ltd", "PO-2026-03"),
            ("SKU-MON-04", 10, 15.0, 180.00, "Visionary Tech", "PO-2026-04"),
            ("SKU-MON-04", 2, 10.0, 195.00, "Visionary Tech", "PO-2026-10"),
            ("SKU-HDS-05", 8, 30.0, 38.00, "Acoustic Labs", "PO-2026-05"),
            ("SKU-PAD-06", 7, 100.0, 7.50, "ErgoGear Inc", "PO-2026-06"),
        ]
        for sku, days, qty, cost, supplier, ref in purchases:
            item = items[sku]
            dt = now - timedelta(days=days)
            item.moving_avg_cost = new_wac(item.current_stock, item.moving_avg_cost, qty, cost)
            item.current_stock += qty
            db.add(CostLayer(item_id=item.id, purchase_date=dt, original_quantity=qty, remaining_quantity=qty, unit_cost=cost, supplier=supplier, reference=ref))
            tx = Transaction(transaction_type="PURCHASE", item_id=item.id, quantity=qty, unit_price=cost, total_amount=round(qty * cost, 2), reference=ref, party=supplier, operator=OPERATOR, timestamp=dt)
            db.add(tx)
            db.flush()
            log_action(db, "GOODS_IN", "Transaction", tx.id, f"Bought {qty} '{sku}' @ ${cost:.2f} ({ref})", dt)
        db.commit()

        sales = [
            ("SKU-KEY-01", 3, 25.0, 89.99, "Global Tech Retail", "INV-2026-01"),
            ("SKU-KEY-01", 1, 25.0, 89.99, "Prime Solutions", "INV-2026-05"),
            ("SKU-MOU-02", 2, 45.0, 45.00, "City Electronics", "INV-2026-02"),
            ("SKU-HUB-03", 3, 8.0, 34.50, "EduStore Campus", "INV-2026-03"),
            ("SKU-MON-04", 1, 12.0, 289.00, "Alpha Tech Studio", "INV-2026-04"),
            ("SKU-PAD-06", 2, 40.0, 18.00, "Retail Network", "INV-2026-06"),
        ]
        for sku, days, qty, price, cust, ref in sales:
            item = items[sku]
            dt = now - timedelta(days=days)
            c_lifo = lifo_cogs(db, item.id, qty)
            c_fifo = fifo_cogs(db, item.id, qty, consume=True)
            c_wac = round(qty * item.moving_avg_cost, 2)
            item.current_stock -= qty
            rev = round(qty * price, 2)
            tx = Transaction(transaction_type="SALE", item_id=item.id, quantity=qty, unit_price=price, total_amount=rev, cogs_fifo=c_fifo, cogs_wac=c_wac, cogs_lifo=c_lifo, reference=ref, party=cust, operator=OPERATOR, timestamp=dt)
            db.add(tx)
            db.flush()
            log_action(db, "GOODS_OUT", "Transaction", tx.id, f"Sold {qty} '{sku}' for ${rev:.2f}. FIFO: ${c_fifo:.2f}", dt)
        db.commit()

        headset = items["SKU-HDS-05"]
        diff, pct, exceeds = reconcile_variance(headset.current_stock, 29.0)
        dt = now - timedelta(hours=6)
        audit = PhysicalAudit(item_id=headset.id, book_stock=headset.current_stock, physical_count=29.0, variance=diff, variance_pct=pct, exceeds_threshold=exceeds, adjusted=False, operator=OPERATOR, notes="1 unit missing in bin B-4.", timestamp=dt)
        db.add(audit)
        db.flush()
        log_action(db, "RECONCILE", "PhysicalAudit", audit.id, f"'{headset.sku}': Book={headset.current_stock}, Phys=29.0, Var={diff:+.1f} ({pct}%), >2%: {exceeds}", dt)
        db.commit()
        print("Sample data seeded.")
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
