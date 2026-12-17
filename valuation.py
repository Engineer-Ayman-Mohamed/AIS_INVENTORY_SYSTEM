from accounting import item_value
from cli import ask_text, show_table
from db import Item, Transaction


def _cogs_for(sales, method):
    field = {"FIFO": "cogs_fifo", "WAC": "cogs_wac", "LIFO": "cogs_lifo"}[method]
    return sum(getattr(s, field) for s in sales)


def show_valuation_report(db):
    method = ask_text("Method (FIFO/WAC/LIFO)", "FIFO").upper()
    system = ask_text("System (PERPETUAL/PERIODIC)", "PERPETUAL").upper()
    if method not in ("FIFO", "WAC", "LIFO") or system not in ("PERPETUAL", "PERIODIC"):
        print("Invalid method or system.")
        return
    if method == "LIFO":
        print("Notice: IAS 2.1.9 prohibits LIFO in IFRS reporting (Academic comparison only).")

    rows = []
    tot_avail = tot_cogs = tot_end = tot_rev = 0.0
    for item in db.query(Item).order_by(Item.sku.asc()).all():
        purchases = db.query(Transaction).filter(Transaction.item_id == item.id, Transaction.transaction_type == "PURCHASE").all()
        sales = db.query(Transaction).filter(Transaction.item_id == item.id, Transaction.transaction_type == "SALE").all()
        avail = sum(p.total_amount for p in purchases)
        rev = sum(s.total_amount for s in sales)
        end_val = item_value(db, item, method)
        cogs = round(_cogs_for(sales, method) if system == "PERPETUAL" else max(0.0, avail - end_val), 2)
        margin = round(rev - cogs, 2)
        pct = round(margin / rev * 100, 1) if rev > 0 else 0.0
        turn = round(cogs / end_val, 2) if end_val > 0 else 0.0
        rows.append([item.sku, item.current_stock, f"${avail:,.2f}", f"${cogs:,.2f}", f"${end_val:,.2f}", f"${rev:,.2f}", f"${margin:,.2f} ({pct}%)", f"{turn:.2f}x"])
        tot_avail += avail
        tot_cogs += cogs
        tot_end += end_val
        tot_rev += rev

    show_table(f"VALUATION - {method} ({system})", ["SKU", "Stock", "Avail", "COGS", "Ending", "Revenue", "Margin", "Turn"], rows)
    tot_margin = tot_rev - tot_cogs
    tot_pct = (tot_margin / tot_rev * 100) if tot_rev > 0 else 0.0
    tot_turn = (tot_cogs / tot_end) if tot_end > 0 else 0.0
    tot_dsi = (365 / tot_turn) if tot_turn > 0 else 0.0
    print(f"Totals -> Avail: ${tot_avail:,.2f} | COGS: ${tot_cogs:,.2f} | Ending: ${tot_end:,.2f} | Profit: ${tot_margin:,.2f} ({tot_pct:.2f}%) | Turn: {tot_turn:.2f}x | DSI: {tot_dsi:.1f}d")


def show_valuation_comparison(db):
    items = db.query(Item).all()
    sales = db.query(Transaction).filter(Transaction.transaction_type == "SALE").all()
    rev = sum(s.total_amount for s in sales)
    rows = []
    for m in ("FIFO", "WAC", "LIFO"):
        end_val = sum(item_value(db, i, m) for i in items)
        cogs = _cogs_for(sales, m)
        profit = rev - cogs
        pct = (profit / rev * 100) if rev > 0 else 0.0
        turn = (cogs / end_val) if end_val > 0 else 0.0
        rows.append([m, f"${end_val:,.2f}", f"${cogs:,.2f}", f"${rev:,.2f}", f"${profit:,.2f}", f"{pct:.2f}%", f"{turn:.2f}x"])
    show_table("FIFO vs WAC vs LIFO", ["Method", "Ending Inv", "COGS", "Revenue", "Gross Profit", "Margin", "Turnover"], rows)
    print("Notice: IAS 2.1.9 restricts LIFO; FIFO and WAC are IFRS-compliant.")


def menu_valuation(db):
    actions = {"1": show_valuation_report, "2": show_valuation_comparison}
    while True:
        print("\n--- Valuation ---\n1. Valuation Report  2. Compare FIFO/WAC/LIFO  0. Back")
        c = input("Option: ").strip()
        if c == "0":
            return
        if c in actions:
            actions[c](db)
        else:
            print("Invalid option.")
