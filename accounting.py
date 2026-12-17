from db import CostLayer, Transaction


def _calc_layers(layers, qty, consume=False):
    needed = qty
    total = 0.0
    for layer in layers:
        if needed <= 0:
            break
        take = min(layer.remaining_quantity, needed)
        total += take * layer.unit_cost
        needed -= take
        if consume:
            layer.remaining_quantity -= take
    return round(total, 2), needed


def _active_layers(db, item_id, newest_first=False):
    order = (CostLayer.purchase_date.desc(), CostLayer.id.desc()) if newest_first else (CostLayer.purchase_date.asc(), CostLayer.id.asc())
    return (
        db.query(CostLayer)
        .filter(CostLayer.item_id == item_id, CostLayer.remaining_quantity > 0)
        .order_by(*order)
        .all()
    )


def fifo_cogs(db, item_id, qty, consume=False):
    total, _ = _calc_layers(_active_layers(db, item_id, newest_first=False), qty, consume=consume)
    return total


def lifo_cogs(db, item_id, qty):
    total, _ = _calc_layers(_active_layers(db, item_id, newest_first=True), qty, consume=False)
    return total


def item_value(db, item, method="FIFO"):
    method = method.upper()
    if item.current_stock <= 0:
        return 0.0
    if method == "WAC":
        return round(item.current_stock * item.moving_avg_cost, 2)
    layers = _active_layers(db, item.id, newest_first=(method == "FIFO"))
    total, leftover = _calc_layers(layers, item.current_stock, consume=False)
    if leftover > 0 and item.moving_avg_cost > 0:
        total = round(total + leftover * item.moving_avg_cost, 2)
    return total


def new_wac(stock, avg_cost, qty, cost):
    total_qty = stock + qty
    if total_qty <= 0:
        return round(cost, 2)
    total_val = max(0.0, stock) * max(0.0, avg_cost) + qty * cost
    return round(total_val / total_qty, 2)


def abc_analysis(items, db):
    records = []
    for item in items:
        sales = db.query(Transaction).filter(Transaction.item_id == item.id, Transaction.transaction_type == "SALE").all()
        sold = sum(t.quantity for t in sales)
        cost = item.moving_avg_cost if item.moving_avg_cost > 0 else item.selling_price
        usage = round((sold * cost) if sold > 0 else (item.current_stock * cost), 2)
        records.append({"sku": item.sku, "name": item.name, "sold": sold, "usage": usage})
    records.sort(key=lambda r: r["usage"], reverse=True)
    total = sum(r["usage"] for r in records) or 1.0
    cum = 0.0
    for r in records:
        cum += r["usage"]
        r["share"] = round(r["usage"] / total * 100, 2)
        r["cum"] = round(cum / total * 100, 2)
        if r["cum"] <= 75.0:
            r["cls"], r["control"] = "A", "Tight: Weekly count"
        elif r["cum"] <= 90.0:
            r["cls"], r["control"] = "B", "Moderate: Bi-weekly review"
        else:
            r["cls"], r["control"] = "C", "Basic: Periodic bulk review"
    return records


def reconcile_variance(book, physical):
    diff = round(physical - book, 2)
    pct = round(abs(diff) / book * 100, 2) if book > 0 else (100.0 if physical > 0 else 0.0)
    return diff, pct, pct > 2.0
