# AIS Inventory Management & Valuation System — Team Presentation Guide
# نظام إدارة وتقييم المخزون (AIS) — دليل العرض والتقسيم للفريق

---

## English Overview

### 1. Project Purpose
The **AIS Inventory Management & Valuation System** is a modular Python terminal application built with SQLAlchemy ORM (supporting Neon Serverless PostgreSQL with automatic local SQLite fallback). It implements the complete Accounting Information System (AIS) cycle:

$$\text{Input} \longrightarrow \text{Processing} \longrightarrow \text{Output} \longrightarrow \text{Control}$$

All five functional parts of the project are separated into dedicated Python modules and executed centrally through [main.py](../main.py).

### 2. Team Division (5 Presentation Parts)

| Part | Presenter Role | Core Files | AIS Stage | Documentation |
| :--- | :--- | :--- | :--- | :--- |
| **Part 1** | System Architecture, Database & Executive Dashboard | `main.py`, `db.py`, `cli.py`, `seed_data.py`, `dashboard.py` | Foundation & Output | [part1_dashboard.md](part1_dashboard.md) |
| **Part 2** | Item Master & Catalog Management | `items.py` | Input & Master Data | [part2_items.md](part2_items.md) |
| **Part 3** | Goods In (Purchases) & Goods Out (Sales) | `transactions.py` | Input, Processing & Control | [part3_transactions.md](part3_transactions.md) |
| **Part 4** | Valuation Engine & Financial Reports | `accounting.py`, `valuation.py` | Processing & Output | [part4_valuation.md](part4_valuation.md) |
| **Part 5** | Analysis & Internal Controls | `controls.py` | Control & Auditing | [part5_controls.md](part5_controls.md) |

### 3. System Architecture Flow

```mermaid
flowchart TD
    Main["main.py (Entrypoint & Menu Orchestrator)"] --> P1["Part 1: dashboard.py<br/>Executive KPIs & Overview"]
    Main --> P2["Part 2: items.py<br/>Item Master & Cost Layers"]
    Main --> P3["Part 3: transactions.py<br/>Goods In & Goods Out"]
    Main --> P4["Part 4: valuation.py<br/>FIFO / WAC / LIFO Reports"]
    Main --> P5["Part 5: controls.py<br/>Alerts, ABC, Reconciliation, Audit"]

    P1 --> Core["Shared Core: db.py + accounting.py + cli.py"]
    P2 --> Core
    P3 --> Core
    P4 --> Core
    P5 --> Core
    Core --> DB[("Neon PostgreSQL / Local SQLite")]
```

### 4. Quick Execution
```bash
pip install -r requirements.txt
python seed_data.py
python main.py
```

---

## الملخص باللغة العربية

### 1. فكرة المشروع
**نظام إدارة وتقييم المخزون (AIS Inventory Management & Valuation System)** هو تطبيق طرفي (Terminal Application) مكتوب بالكامل بلغة Python مع مكتبة SQLAlchemy ORM، ويدعم العمل على قاعدة بيانات **Neon Serverless PostgreSQL** مع وجود بديل محلي تلقائي عبر **SQLite**. يطبّق النظام الدورة الكاملة لنظم المعلومات المحاسبية (AIS):

$$\text{المدخلات (Input)} \longrightarrow \text{المعالجة (Processing)} \longrightarrow \text{المخرجات (Output)} \longrightarrow \text{الرقابة (Control)}$$

تم تقسيم المشروع إلى **5 أجزاء مستقلة** لتوزيع العرض التقديمي بوضوح وتوازن على أعضاء الفريق، بحيث يتم تشغيل جميع الأجزاء من نقطة دخول واحدة وهي الملف الرئيسي `main.py`.

### 2. تقسيم المشروع على الفريق (5 أجزاء للعرض)

| الجزء | دور العضو في العرض | الملفات المسؤولة | المرحلة في دورة AIS | ملف الشرح |
| :--- | :--- | :--- | :--- | :--- |
| **الجزء الأول** | معمارية النظام، قاعدة البيانات، ولوحة المعلومات التنفيذية | `main.py`, `db.py`, `cli.py`, `seed_data.py`, `dashboard.py` | التأسيس والمخرجات | [part1_dashboard.md](part1_dashboard.md) |
| **الجزء الثاني** | إدارة دليل الأصناف (Item Master) وطبقات التكلفة | `items.py` | المدخلات والبيانات الرئيسية | [part2_items.md](part2_items.md) |
| **الجزء الثالث** | حركات المخزون: المشتريات (Goods In) والمبيعات (Goods Out) | `transactions.py` | المدخلات والمعالجة والرقابة | [part3_transactions.md](part3_transactions.md) |
| **الجزء الرابع** | محرك التقييم المحاسبي والتقارير المالية | `accounting.py`, `valuation.py` | المعالجة والمخرجات المالية | [part4_valuation.md](part4_valuation.md) |
| **الجزء الخامس** | التحليل الإداري والرقابة الداخلية وسجل المراجعة | `controls.py` | الرقابة والتدقيق | [part5_controls.md](part5_controls.md) |

### 3. طريقة التشغيل السريع
```bash
pip install -r requirements.txt
python seed_data.py
python main.py
```
