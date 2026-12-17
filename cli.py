from db import Item


def show_table(title, headers, rows):
    print(f"\n=== {title} ===")
    if not rows:
        print("No records found.")
        return
    grid = [[str(c) for c in row] for row in rows]
    widths = [max(len(h), *(len(r[i]) for r in grid)) for i, h in enumerate(headers)]
    fmt = " | ".join(f"{{:<{w}}}" for w in widths)
    print(fmt.format(*headers))
    print("-+-".join("-" * w for w in widths))
    for r in grid:
        print(fmt.format(*r))


def ask_text(label, default=None, required=True):
    hint = f" [{default}]" if default is not None else ""
    while True:
        val = input(f"{label}{hint}: ").strip()
        if not val and default is not None:
            return default
        if val or not required:
            return val
        print("Required.")


def ask_num(label, default=None, positive=False):
    hint = f" [{default}]" if default is not None else ""
    while True:
        raw = input(f"{label}{hint}: ").strip()
        try:
            val = float(default) if (not raw and default is not None) else float(raw)
        except ValueError:
            print("Enter a valid number.")
            continue
        if positive and val <= 0:
            print("Must be greater than 0.")
            continue
        if not positive and val < 0:
            print("Cannot be negative.")
            continue
        return val


def pick_item(db):
    items = db.query(Item).order_by(Item.id.asc()).all()
    if not items:
        print("No items found.")
        return None
    rows = [[i.id, i.sku, i.name, i.current_stock, f"${i.moving_avg_cost:.2f}", f"${i.selling_price:.2f}"] for i in items]
    show_table("SELECT ITEM", ["ID", "SKU", "Name", "Stock", "WAC", "Price"], rows)
    key = input("Item ID or SKU (blank to cancel): ").strip()
    if not key:
        return None
    item = db.query(Item).filter(Item.id == int(key)).first() if key.isdigit() else db.query(Item).filter(Item.sku.ilike(key)).first()
    if not item:
        print("Item not found.")
    return item
