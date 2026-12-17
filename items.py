from accounting import item_value
from cli import ask_num, ask_text, pick_item, show_table
from db import CostLayer, Item, OPERATOR, Transaction, log_action


def list_items(db):
    items = db.query(Item).order_by(Item.sku.asc()).all()
    rows = [
        [
            i.id, i.sku, i.name, i.category, i.current_stock, i.reorder_level,
            "LOW" if i.current_stock <= i.reorder_level else "OK",
            f"${i.moving_avg_cost:.2f}", f"${i.selling_price:.2f}",
            f"${item_value(db, i, 'FIFO'):,.2f}", f"${item_value(db, i, 'WAC'):,.2f}",
        ]
        for i in items
    ]
    show_table("ITEM MASTER", ["ID", "SKU", "Name", "Cat", "Stock", "Min", "Status", "WAC", "Price", "FIFO", "WAC Val"], rows)


def create_item(db):
    sku = ask_text("SKU").upper()
    if db.query(Item).filter(Item.sku.ilike(sku)).first():
        print(f"SKU '{sku}' already exists.")
        return
    name = ask_text("Name")
    cat = ask_text("Category", "General")
    unit = ask_text("Unit", "Unit")
    reorder = ask_num("Reorder Level", 10.0)
    price = ask_num("Selling Price", 0.0)
    stock = ask_num("Initial Stock", 0.0)
    cost = ask_num("Initial Cost", 0.0) if stock > 0 else 0.0

    item = Item(
        sku=sku, name=name, category=cat, unit_of_measure=unit,
        reorder_level=reorder, selling_price=price,
        current_stock=stock, moving_avg_cost=cost if stock > 0 else 0.0,
    )
    db.add(item)
    db.flush()
    if stock > 0 and cost > 0:
        db.add(CostLayer(item_id=item.id, original_quantity=stock, remaining_quantity=stock, unit_cost=cost, supplier="Opening Balance", reference="INIT-STOCK"))
        db.add(Transaction(transaction_type="PURCHASE", item_id=item.id, quantity=stock, unit_price=cost, total_amount=round(stock * cost, 2), reference="OPENING-BALANCE", party="Opening Balance", operator=OPERATOR))
    log_action(db, "CREATE_ITEM", "Item", item.id, f"Created '{sku}' - {name}. Stock: {stock}")
    db.commit()
    print(f"Created '{sku}'.")


def update_item(db):
    item = pick_item(db)
    if not item:
        return
    item.name = ask_text("Name", item.name)
    item.category = ask_text("Category", item.category)
    item.unit_of_measure = ask_text("Unit", item.unit_of_measure)
    item.reorder_level = ask_num("Reorder Level", item.reorder_level)
    item.selling_price = ask_num("Selling Price", item.selling_price)
    log_action(db, "UPDATE_ITEM", "Item", item.id, f"Updated '{item.sku}'")
    db.commit()
    print(f"Updated '{item.sku}'.")


def view_layers(db):
    item = pick_item(db)
    if not item:
        return
    layers = db.query(CostLayer).filter(CostLayer.item_id == item.id, CostLayer.remaining_quantity > 0).order_by(CostLayer.purchase_date.asc()).all()
    rows = [[l.id, l.purchase_date.strftime("%Y-%m-%d"), l.original_quantity, l.remaining_quantity, f"${l.unit_cost:.2f}", l.supplier, l.reference] for l in layers]
    show_table(f"COST LAYERS - {item.sku}", ["ID", "Date", "Orig", "Rem", "Cost", "Supplier", "Ref"], rows)


def delete_item(db):
    item = pick_item(db)
    if not item:
        return
    if db.query(Transaction).filter(Transaction.item_id == item.id).first():
        print(f"Blocked: '{item.sku}' has transaction history.")
        return
    if input(f"Delete '{item.sku}'? (y/N): ").strip().lower() not in ("y", "yes"):
        return
    sku, item_id = item.sku, item.id
    db.delete(item)
    log_action(db, "DELETE_ITEM", "Item", item_id, f"Deleted '{sku}'")
    db.commit()
    print(f"Deleted '{sku}'.")


def menu_items(db):
    actions = {"1": list_items, "2": create_item, "3": update_item, "4": view_layers, "5": delete_item}
    while True:
        print("\n--- Item Master ---\n1. List  2. Add  3. Update  4. Cost Layers  5. Delete  0. Back")
        c = input("Option: ").strip()
        if c == "0":
            return
        if c in actions:
            actions[c](db)
        else:
            print("Invalid option.")
