from controls import menu_controls
from dashboard import show_dashboard
from db import DATABASE_URL, OPERATOR, SessionLocal, init_db
from items import menu_items
from seed_data import seed_database
from transactions import menu_transactions
from valuation import menu_valuation


def main():
    init_db()
    db_type = "Neon PostgreSQL" if "postgresql" in DATABASE_URL else "Local SQLite"
    print(f"\n=== AIS INVENTORY SYSTEM ===\nDatabase: {db_type} | Operator: {OPERATOR}")
    db = SessionLocal()
    actions = {
        "1": lambda: show_dashboard(db),
        "2": lambda: menu_items(db),
        "3": lambda: menu_transactions(db),
        "4": lambda: menu_valuation(db),
        "5": lambda: menu_controls(db),
        "6": seed_database,
    }
    try:
        while True:
            print("\n=== MAIN MENU ===\n1. Dashboard  2. Items  3. Transactions  4. Valuation  5. Controls  6. Seed Data  0. Exit")
            c = input("Option: ").strip()
            if c == "0":
                print("Goodbye.")
                break
            if c in actions:
                actions[c]()
            else:
                print("Invalid option.")
    except (KeyboardInterrupt, EOFError):
        print("\nExiting.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
