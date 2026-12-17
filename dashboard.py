from accounting import item_value
from cli import show_table
from db import Item, Transaction


def show_dashboard(db):
    items = db.query(Item).all()
    sales = db.query(Transaction).filter(Transaction.transaction_type == "SALE").all()
    purchases = db.query(Transaction).filter(Transaction.transaction_type == "PURCHASE").all()

    val_fifo = sum(item_value(db, i, "FIFO") for i in items)
    val_wac = sum(item_value(db, i, "WAC") for i in items)
    val_lifo = sum(item_value(db, i, "LIFO") for i in items)
    revenue = sum(t.total_amount for t in sales)
    cogs = sum(t.cogs_wac for t in sales)
    profit = revenue - cogs
    margin = (profit / revenue * 100) if revenue > 0 else 0.0
    turnover = (cogs / val_wac) if val_wac > 0 else 0.0
    dsi = (365 / turnover) if turnover > 0 else 0.0

    kpis = [
        ["Active SKUs", len(items)],
        ["Total Units", round(sum(i.current_stock for i in items), 2)],
        ["Low Stock Alerts", sum(1 for i in items if i.current_stock <= i.reorder_level)],
        ["Valuation (FIFO / WAC / LIFO)", f"${val_fifo:,.2f} / ${val_wac:,.2f} / ${val_lifo:,.2f}"],
        ["Total Purchases", f"${sum(t.total_amount for t in purchases):,.2f}"],
        ["Revenue / COGS (WAC)", f"${revenue:,.2f} / ${cogs:,.2f}"],
        ["Gross Profit", f"${profit:,.2f} ({margin:.2f}%)"],
        ["Turnover / DSI", f"{turnover:.2f}x / {dsi:.1f} days"],
    ]
    show_table("EXECUTIVE DASHBOARD", ["Metric", "Value"], kpis)

    cats = {}
    for i in items:
        cats[i.category] = cats.get(i.category, 0.0) + i.current_stock * i.moving_avg_cost
    show_table("VALUATION BY CATEGORY (WAC)", ["Category", "Value"], [[k, f"${v:,.2f}"] for k, v in cats.items()])

    recent = db.query(Transaction).order_by(Transaction.timestamp.desc()).limit(6).all()
    rows = [[t.timestamp.strftime("%Y-%m-%d %H:%M"), t.transaction_type, t.item.sku if t.item else "N/A", t.quantity, f"${t.total_amount:,.2f}", t.reference] for t in recent]
    show_table("RECENT TRANSACTIONS", ["Time", "Type", "SKU", "Qty", "Amount", "Ref"], rows)
