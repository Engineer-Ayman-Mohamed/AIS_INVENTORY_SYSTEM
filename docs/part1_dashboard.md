# Part 1: System Foundation, Database & Executive Dashboard
# الجزء الأول: تأسيس النظام وقاعدة البيانات ولوحة المعلومات التنفيذية

**Files Covered / الملفات المشمولة:** `main.py`, `db.py`, `cli.py`, `seed_data.py`, `dashboard.py`

---

## English Documentation

### 1. Role in the AIS Cycle
Part 1 represents both the **Technical Foundation** (database schema, session lifecycle, terminal orchestration) and the **Executive Output Layer** (KPIs and managerial summary).

### 2. File Responsibilities
- **`main.py`**: Entry point of the application. Initializes database tables (`init_db()`), detects the active database engine (Neon PostgreSQL vs. Local SQLite), opens a transactional session, and presents the main menu connecting all 5 modules.
- **`db.py`**: Manages environment variables (`DATABASE_URL`, `DEFAULT_OPERATOR`), normalizes legacy `postgres://` URLs to `postgresql://`, configures SQLAlchemy connection pooling, and defines the 5 relational ORM tables:
  1. `Item` — Master catalog of SKUs, stock balance, reorder level, selling price, and moving average cost.
  2. `CostLayer` — Distinct acquisition lots tracking original and remaining quantities per unit cost.
  3. `Transaction` — Permanent ledger of `PURCHASE`, `SALE`, and `RECONCILIATION_ADJUSTMENT` records with perpetual COGS (`cogs_fifo`, `cogs_wac`, `cogs_lifo`).
  4. `PhysicalAudit` — Physical count vs. book stock variance records.
  5. `AuditLog` — Immutable chronological log of every user action (recorded via `log_action()`).
- **`cli.py`**: Shared terminal utilities for formatted tables (`show_table`), validated input prompts (`ask_text`, `ask_num`), and SKU selection (`pick_item`).
- **`seed_data.py`**: Populates realistic demonstration data (6 retail SKUs, inflationary purchase lots, sales transactions, and one 2% threshold variance audit) using the production accounting functions.
- **`dashboard.py`**: Executes `show_dashboard(db)` to display live executive KPIs, category valuation breakdown, and the 6 most recent ledger movements.

### 3. Key Executive Metrics Computed
- **Inventory Valuations:** Simultaneous totals under FIFO, WAC, and LIFO.
- **Gross Profit & Margin %:** $\text{Revenue} - \text{COGS (WAC)}$ and $(\text{Gross Profit} / \text{Revenue}) \times 100$.
- **Inventory Turnover:** $\text{COGS (WAC)} / \text{Ending Inventory (WAC)}$.
- **Days Sales in Inventory (DSI):** $365 / \text{Inventory Turnover}$.

### 4. Presentation Highlights (Talking Points)
1. Show how `main.py` unifies the 5 independent modules into one clean terminal workflow.
2. Explain why the database uses 5 normalized tables—especially separating `CostLayer` from `Item` to enable exact FIFO/LIFO accounting.
3. Demonstrate Neon PostgreSQL compatibility with zero-config SQLite fallback.
4. Run **Option 1 (Executive Dashboard)** live to display real-time KPIs, category breakdown, and recent activity.

---

## الشرح باللغة العربية

### 1. الدور في دورة نظم المعلومات المحاسبية (AIS)
يمثل الجزء الأول **البنية التحتية للنظام** (قاعدة البيانات، إدارة الجلسات، القائمة الرئيسية) بالإضافة إلى **طبقة المخرجات التنفيذية** التي تقدم مؤشرات الأداء الرئيسية (KPIs) لدعم قرارات الإدارة.

### 2. مسؤولية كل ملف
- **`main.py`**: نقطة التشغيل الرئيسية للنظام. يقوم بإنشاء جداول قاعدة البيانات تلقائياً عند التشغيل عبر `init_db()`، وتحديد نوع قاعدة البيانات النشطة (Neon PostgreSQL أو SQLite محلي)، وعرض القائمة الرئيسية التي تشغّل الأجزاء الخمسة.
- **`db.py`**: يدير إعدادات البيئة (`DATABASE_URL` و `DEFAULT_OPERATOR`)، ويعالج صيغة رابط PostgreSQL لتوافق SQLAlchemy، ويهيئ تجمع الاتصالات (Connection Pooling)، كما يعرّف **الجداول الخمسة الرئيسية**:
  1. `Item`: دليل الأصناف الرئيسي (الرمز SKU، الاسم، الفئة، الرصيد الحالي، حد إعادة الطلب، سعر البيع، ومتوسط التكلفة المتحرك).
  2. `CostLayer`: طبقات التكلفة لكل دفعة شراء (الكمية الأصلية، الكمية المتبقية، تكلفة الوحدة، المورد، والمرجع).
  3. `Transaction`: سجل الحركات الدائم للمشتريات والمبيعات وتسويات الجرد، ويحفظ تكلفة البضاعة المباعة (COGS) لطرق FIFO و WAC و LIFO.
  4. `PhysicalAudit`: سجل الجرد الفعلي ومقارنته بالرصيد الدفتري ونسبة الانحراف.
  5. `AuditLog`: سجل المراجعة غير القابل للتعديل لتوثيق كل عملية بالتاريخ والمستخدم.
- **`cli.py`**: دوال مساعدة مشتركة لطباعة الجداول المنسقة والتحقق من صحة مدخلات المستخدم في الطرفية (منع الأرقام السالبة أو الفارغة).
- **`seed_data.py`**: سكريبت لتهيئة بيانات تجريبية واقعية (6 أصناف، دفعات شراء بأسعار متزايدة لإظهار الفرق بين FIFO و LIFO، عمليات بيع، وعملية جرد تتجاوز نسبة 2%).
- **`dashboard.py`**: يعرض عبر الدالة `show_dashboard(db)` لوحة المعلومات التنفيذية التي تلخص وضع المخزون والأداء المالي لحظياً.

### 3. المؤشرات المالية والتشغيلية المعروضة
- **إجمالي تقييم المخزون** بالطرق الثلاث (FIFO و WAC و LIFO) جنباً إلى جنب.
- **إجمالي الربح وهامش الربح:** $\text{الإيرادات} - \text{تكلفة البضاعة المباعة}$ ونسبتها إلى الإيرادات.
- **معدل دوران المخزون (Inventory Turnover):** $\text{تكلفة البضاعة المباعة} \div \text{قيمة المخزون النهائي}$.
- **متوسط أيام بقاء المخزون (DSI):** $365 \div \text{معدل الدوران}$.

### 4. نقاط العرض التقديمي (للعضو الأول)
1. توضيح كيف يجمع `main.py` الأجزاء الخمسة في تطبيق طرفي واحد بسيط ومنظم.
2. شرح تصميم قاعدة البيانات وسبب فصل جدول `CostLayer` عن جدول `Item` لدعم المحاسبة الدقيقة على مستوى الدفعات.
3. إبراز مرونة الاتصال بين سحابة Neon PostgreSQL والعمل المحلي عبر SQLite بدون إعدادات معقدة.
4. تشغيل **الخيار 1 (Executive Dashboard)** عملياً واستعراض المؤشرات وتوزيع المخزون حسب الفئة وآخر الحركات.
