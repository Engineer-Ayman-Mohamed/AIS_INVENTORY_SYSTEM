from accounting import abc_analysis, reconcile_variance
from cli import ask_num, ask_text, pick_item, show_table
from db import AuditLog, Item, OPERATOR, PhysicalAudit, Transaction, log_action


def show_reorder_alerts(db):
    items = db.query(Item).filter(Item.current_stock <= Item.reorder_level).order_by(Item.current_stock.asc()).all()
    rows = [[i.sku, i.name, i.current_stock, i.reorder_level, round(i.reorder_level - i.current_stock, 2)] for i in items]
    show_table("REORDER ALERTS", ["SKU", "Name", "Stock", "Reorder", "Deficit"], rows)


def show_abc_analysis(db):
    records = abc_analysis(db.query(Item).all(), db)
    rows = [[r["cls"], r["sku"], r["name"], r["sold"], f"${r['usage']:,.2f}", f"{r['share']}%", f"{r['cum']}%", r["control"]] for r in records]
    show_table("ABC CLASSIFICATION", ["Class", "SKU", "Name", "Sold", "Usage", "Share", "Cum", "Control"], rows)


def run_reconciliation(db):
    item = pick_item(db)
    if not item:
        return
    physical = ask_num("Physical Count")
    adjust = input("Adjust book stock to match physical count? (y/N): ").strip().lower() in ("y", "yes")
    notes = ask_text("Notes", "", required=False)

    book = item.current_stock
    diff, pct, exceeds = reconcile_variance(book, physical)
    notes = notes or ("Exceeds 2% threshold" if exceeds else "Within 2% tolerance")

    audit = PhysicalAudit(
        item_id=item.id, book_stock=book, physical_count=physical,
        variance=diff, variance_pct=pct, exceeds_threshold=exceeds,
        adjusted=adjust, operator=OPERATOR, notes=notes,
    )
    db.add(audit)
    db.flush()

    if adjust and diff != 0:
        item.current_stock = physical
        db.add(Transaction(
            transaction_type="RECONCILIATION_ADJUSTMENT", item_id=item.id,
            quantity=abs(diff), unit_price=item.moving_avg_cost,
            total_amount=round(abs(diff) * item.moving_avg_cost, 2),
            reference=f"AUDIT-REC-{audit.id}", party="Physical Audit Adjustment", operator=OPERATOR,
        ))

    log_action(db, "RECONCILE", "PhysicalAudit", audit.id, f"'{item.sku}': Book={book}, Phys={physical}, Var={diff:+.1f} ({pct}%), >2%: {exceeds}, Adj: {adjust}")
    db.commit()
    status = "ALERT: EXCEEDS 2%" if exceeds else "OK (Within 2%)"
    print(f"Book={book} | Physical={physical} | Var={diff:+.2f} ({pct}%) | {status}")


def list_reconciliations(db):
    audits = db.query(PhysicalAudit).order_by(PhysicalAudit.timestamp.desc()).limit(50).all()
    rows = [[a.id, a.timestamp.strftime("%Y-%m-%d %H:%M"), a.item.sku if a.item else "N/A", a.book_stock, a.physical_count, f"{a.variance:+.2f}", f"{a.variance_pct}%", "EXCEEDS 2%" if a.exceeds_threshold else "OK", "Yes" if a.adjusted else "No"] for a in audits]
    show_table("RECONCILIATION HISTORY", ["ID", "Time", "SKU", "Book", "Phys", "Var", "Var %", "Status", "Adj"], rows)


def show_audit_trail(db):
    logs = db.query(AuditLog).order_by(AuditLog.timestamp.desc()).limit(50).all()
    rows = [[l.id, l.timestamp.strftime("%Y-%m-%d %H:%M"), l.action, l.entity_name, l.operator, l.details] for l in logs]
    show_table("AUDIT TRAIL", ["ID", "Time", "Action", "Entity", "Operator", "Details"], rows)


def menu_controls(db):
    actions = {"1": show_reorder_alerts, "2": show_abc_analysis, "3": run_reconciliation, "4": list_reconciliations, "5": show_audit_trail}
    while True:
        print("\n--- Analysis & Controls ---\n1. Reorder Alerts  2. ABC Analysis  3. Reconcile  4. Audit History  5. Audit Trail  0. Back")
        c = input("Option: ").strip()
        if c == "0":
            return
        if c in actions:
            actions[c](db)
        else:
            print("Invalid option.")
