# AIS Inventory Management and Valuation System

> **Accounting Information Systems (AIS)**  
> **Architecture:** Modular Python Terminal Application, SQLAlchemy ORM, Neon Serverless PostgreSQL (SQLite Fallback)

---

## 1. Executive Summary

The AIS Inventory Management and Valuation System is a simple, modular Python terminal application operationalizing the Accounting Information System (AIS) cycle:

$$\text{Input} \longrightarrow \text{Processing} \longrightarrow \text{Output} \longrightarrow \text{Control}$$

The application is split into **5 separated presentation modules** orchestrated from `main.py`, with bilingual (English and Arabic) technical guides in `docs/`.

---

## 2. Five-Part Team Structure

| Part | Module File(s) | Scope | Bilingual Documentation |
| :--- | :--- | :--- | :--- |
| **Part 1** | `main.py`, `db.py`, `cli.py`, `seed_data.py`, `dashboard.py` | System Architecture, Database & Executive Dashboard | [docs/part1_dashboard.md](docs/part1_dashboard.md) |
| **Part 2** | `items.py` | Item Master Catalog, Cost Layers & Deletion Protection | [docs/part2_items.md](docs/part2_items.md) |
| **Part 3** | `transactions.py` | Goods In (Purchases) & Goods Out (Sales / No Negative Stock) | [docs/part3_transactions.md](docs/part3_transactions.md) |
| **Part 4** | `accounting.py`, `valuation.py` | FIFO / WAC / LIFO Valuation Engine & Financial Reports | [docs/part4_valuation.md](docs/part4_valuation.md) |
| **Part 5** | `controls.py` | Reorder Alerts, ABC Classification, 2% Reconciliation & Audit Trail | [docs/part5_controls.md](docs/part5_controls.md) |

See [docs/INDEX.md](docs/INDEX.md) for the complete English and Arabic presentation guide.

---

## 3. Repository Structure

```text
AIS_INVENTORY_SYSTEM/
|-- main.py                  # Main menu orchestrator running all 5 modules
|-- dashboard.py             # Part 1: Executive Dashboard & KPIs
|-- items.py                 # Part 2: Item Master & Cost Layers
|-- transactions.py          # Part 3: Goods In & Goods Out
|-- valuation.py             # Part 4: Valuation Reports & Comparison
|-- controls.py              # Part 5: Alerts, ABC, Reconciliation & Audit Trail
|-- db.py                    # Neon PostgreSQL / SQLite engine & ORM models
|-- accounting.py            # FIFO, WAC, LIFO, ABC & variance formulas
|-- cli.py                   # Shared terminal input & table formatting helpers
|-- seed_data.py             # Sample dataset seeder
|-- docs/
|   |-- INDEX.md             # Master English & Arabic team guide
|   |-- part1_dashboard.md   # Part 1 explanation (EN & AR)
|   |-- part2_items.md       # Part 2 explanation (EN & AR)
|   |-- part3_transactions.md# Part 3 explanation (EN & AR)
|   |-- part4_valuation.md   # Part 4 explanation (EN & AR)
|   |-- part5_controls.md    # Part 5 explanation (EN & AR)
|   `-- AIS_PROJECT_BRIEF.pdf
|-- .env.example             # Database configuration template
|-- pyproject.toml           # Project dependencies
|-- requirements.txt         # Package requirements
`-- README.md                # Project overview
```

---

## 4. Setup and Execution

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure database (optional):**
   Copy `.env.example` to `.env` and set `DATABASE_URL` for Neon PostgreSQL. If omitted, the application runs automatically on local SQLite (`ais_inventory.db`).

3. **Seed sample data (optional):**
   ```bash
   python seed_data.py
   ```

4. **Run the terminal application:**
   ```bash
   python main.py
   ```
