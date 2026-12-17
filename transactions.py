from accounting import fifo_cogs, lifo_cogs, new_wac
from cli import ask_num, ask_text, pick_item, show_table
from db import CostLayer, OPERATOR, Transaction, log_action


def record_goods_in(db):
    item = pick_item(db)
    if not item:
        return
    qty = ask_num("Quantity", positive=True)
    cost = ask_num("Unit Cost", positive=True)
    supplier = ask_text("Supplier", "Standard Supplier")
    ref = ask_text("Reference", "PO-Auto")

    item.moving_avg_cost = new_wac(item.current_stock, item.moving_avg_cost, qty, cost)
    item.current_stock += qty
    total = round(qty * cost, 2)

    db.add(CostLayer(item_id=item.id, original_quantity=qty, remaining_quantity=qty, unit_cost=cost, supplier=supplier, reference=ref))
    tx = Transaction(transaction_type="PURCHASE", item_id=item.id, quantity=qty, unit_price=cost, total_amount=total, reference=ref, party=supplier, operator=OPERATOR)
    db.add(tx)
    db.flush()
    log_action(db, "GOODS_IN", "Transaction", tx.id, f"Bought {qty} '{item.sku}' @ ${cost:.2f}. New WAC: ${item.moving_avg_cost:.2f}")
    db.commit()
    print(f"Saved. Total: ${total:,.2f} | Stock: {item.current_stock} | WAC: ${item.moving_avg_cost:.2f}")


def list_purchases(db):
    txs = db.query(Transaction).filter(Transaction.transaction_type == "PURCHASE").order_by(Transaction.timestamp.desc()).limit(50).all()
    rows = [[t.id, t.timestamp.strftime("%Y-%m-%d %H:%M"), t.item.sku if t.item else "N/A", t.quantity, f"${t.unit_price:.2f}", f"${t.total_amount:,.2f}", t.party, t.reference] for t in txs]
    show_table("PURCHASES", ["ID", "Time", "SKU", "Qty", "Cost", "Total", "Supplier", "Ref"], rows)


def record_goods_out(db):
    item = pick_item(db)
    if not item:
        return
    qty = ask_num("Quantity to Sell", positive=True)
    if qty > item.current_stock:
        print(f"Blocked (No Negative Inventory): Requested {qty}, available {item.current_stock}.")
        return
    price = ask_num("Selling Price", item.selling_price)
    customer = ask_text("Customer", "Walk-in Customer")
    ref = ask_text("Reference", "INV-Auto")

    c_lifo = lifo_cogs(db, item.id, qty)
    c_fifo = fifo_cogs(db, item.id, qty, consume=True)
    c_wac = round(qty * item.moving_avg_cost, 2)
    total = round(qty * price, 2)

    item.current_stock -= qty
    tx = Transaction(
        transaction_type="SALE", item_id=item.id, quantity=qty, unit_price=price, total_amount=total,
        cogs_fifo=c_fifo, cogs_wac=c_wac, cogs_lifo=c_lifo, reference=ref, party=customer, operator=OPERATOR,
    )
    db.add(tx)
    db.flush()
    log_action(db, "GOODS_OUT", "Transaction", tx.id, f"Sold {qty} '{item.sku}' for ${total:.2f}. FIFO: ${c_fifo:.2f}, WAC: ${c_wac:.2f}")
    db.commit()
    print(f"Saved. Revenue: ${total:,.2f} | FIFO: ${c_fifo:,.2f} | WAC: ${c_wac:,.2f} | LIFO: ${c_lifo:,.2f}")


def list_sales(db):
    txs = db.query(Transaction).filter(Transaction.transaction_type == "SALE").order_by(Transaction.timestamp.desc()).limit(50).all()
    rows = [[t.id, t.timestamp.strftime("%Y-%m-%d %H:%M"), t.item.sku if t.item else "N/A", t.quantity, f"${t.total_amount:,.2f}", f"${t.cogs_fifo:,.2f}", f"${t.cogs_wac:,.2f}", f"${t.cogs_lifo:,.2f}", t.party] for t in txs]
    show_table("SALES", ["ID", "Time", "SKU", "Qty", "Revenue", "FIFO", "WAC", "LIFO", "Customer"], rows)


def menu_transactions(db):
    actions = {"1": record_goods_in, "2": list_purchases, "3": record_goods_out, "4": list_sales}
    while True:
        print("\n--- Transactions ---\n1. Purchase (Goods In)  2. List Purchases  3. Sale (Goods Out)  4. List Sales  0. Back")
        c = input("Option: ").strip()
        if c == "0":
            return
        if c in actions:
            actions[c](db)
        else:
            print("Invalid option.")
