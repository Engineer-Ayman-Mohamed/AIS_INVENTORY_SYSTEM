# Part 5: Analysis & Internal Controls
# الجزء الخامس: التحليل الإداري والرقابة الداخلية وسجل المراجعة

**File Covered / الملف المشمول:** `controls.py`

---

## English Documentation

### 1. Role in the AIS Cycle
Part 5 delivers the **Control & Auditing Pillar** of the Accounting Information System—protecting physical assets, prioritizing management attention, enforcing reconciliation tolerances, and preserving an immutable record of all activity.

### 2. Core Functions in `controls.py`
| Function | Menu Action | Description |
| :--- | :--- | :--- |
| `show_reorder_alerts(db)` | 1. Reorder Alerts | Lists all SKUs where `current_stock <= reorder_level`, sorted by lowest stock first, showing the replenishment deficit. |
| `show_abc_analysis(db)` | 2. ABC Classification | Applies Pareto usage-value classification (`abc_analysis`) to segment SKUs into **Class A** (0–75% cumulative value), **Class B** (75–90%), and **Class C** (90–100%), with tailored control policies. |
| `run_reconciliation(db)` | 3. Record Physical Reconciliation | Compares physical inventory count against book stock, computes variance and variance %, flags discrepancies exceeding **2.0%**, optionally adjusts book stock with a `RECONCILIATION_ADJUSTMENT` transaction, and stamps `AuditLog`. |
| `list_reconciliations(db)` | 4. Reconciliation History | Displays up to 50 past physical count audits with book stock, physical count, variance %, threshold alert status, adjustment flag, and auditor notes. |
| `show_audit_trail(db)` | 5. Audit Trail | Displays up to 50 chronological entries from the append-only `AuditLog` table stamped with action type, entity, operator, timestamp, and details. |
| `menu_controls(db)` | Submenu Controller | Interactive menu for all analysis and internal control tools. |

### 3. Internal Control Formulas & Rules
- **Reorder Trigger:** $\text{Current Stock} \le \text{Reorder Level} \implies \text{Alert Triggered}$.
- **ABC Classification (Pareto Principle):**
  - **Class A (Top 75% value):** Tight Control — Weekly physical count.
  - **Class B (Next 15% value):** Moderate Control — Bi-weekly review.
  - **Class C (Bottom 10% value):** Basic Control — Periodic bulk review.
- **2.0% Physical Reconciliation Tolerance Rule:**
  $$\text{Variance} = \text{Physical Count} - \text{Book Stock}, \qquad \text{Variance \%} = \frac{|\text{Variance}|}{\text{Book Stock}} \times 100$$
  If $\text{Variance \%} > 2.0\%$, the record is permanently flagged with `ALERT: EXCEEDS 2% THRESHOLD`.
- **Separation of Detection & Adjustment:** Recording a physical count does not modify book inventory unless explicitly authorized (`adjust = True`), which then posts a formal `RECONCILIATION_ADJUSTMENT` transaction.

### 4. Presentation Highlights (Talking Points)
1. Open **Reorder Alerts** to show how `SKU-HUB-03` is automatically flagged below its reorder threshold.
2. Open **ABC Classification** to explain how management focuses strict weekly counting on high-value Class A items rather than low-value Class C accessories.
3. Run **Record Physical Reconciliation** live with a count differing by more than 2% to demonstrate the automatic threshold alert and optional book-stock adjustment.
4. Open **Audit Trail** last to prove that every single action performed by the entire team during the presentation was permanently logged with timestamps and operator identity.

---

## الشرح باللغة العربية

### 1. الدور في دورة نظم المعلومات المحاسبية (AIS)
يمثل الجزء الخامس **ركيزة الرقابة الداخلية والتدقيق والتحليل الإداري**، حيث يحمي الأصول المادية من العجز والاختلاس، ويوجّه جهود الإدارة نحو الأصناف الأعلى قيمة، ويحفظ سجلاً غير قابل للتعديل لكافة العمليات.

### 2. الوظائف الأساسية في ملف `controls.py`
| الدالة | الخيار في القائمة | الوظيفة |
| :--- | :--- | :--- |
| `show_reorder_alerts(db)` | 1. Reorder Alerts | عرض جميع الأصناف التي وصل رصيدها إلى حد إعادة الطلب أو أقل (`current_stock <= reorder_level`) مع حساب مقدار العجز المطلوب طلبه. |
| `show_abc_analysis(db)` | 2. ABC Classification | تطبيق تصنيف **ABC (قاعدة باريتو)** لتقسيم الأصناف حسب قيمة الاستخدام إلى الفئة **A** (أعلى 75% من القيمة)، الفئة **B** (من 75% إلى 90%)، والفئة **C** (المتبقي 10%) مع توصية رقابية لكل فئة. |
| `run_reconciliation(db)` | 3. Record Physical Reconciliation | مقارنة الجرد الفعلي بالرصيد الدفتري، حساب الفرق ونسبته المئوية، رفع تنبيه تلقائي إذا تجاوز الفرق **2.0%**، مع خيار تسوية الرصيد الدفتري عبر قيد `RECONCILIATION_ADJUSTMENT`. |
| `list_reconciliations(db)` | 4. Reconciliation History | استعراض سجل عمليات الجرد والمطابقة السابقة شاملة الرصيد الدفتري والفعلي ونسبة الفرق وحالة التجاوز وملاحظات المراجع. |
| `show_audit_trail(db)` | 5. Audit Trail | عرض سجل المراجعة غير القابل للتعديل (`AuditLog`) مرتباً زمنياً وموثقاً بنوع العملية والكيان واسم المسؤول والتفاصيل والوقت. |
| `menu_controls(db)` | القائمة الفرعية | القائمة التفاعلية لأدوات التحليل والرقابة الداخلية. |

### 3. القواعد والمعادلات الرقابية
- **تنبيه إعادة الطلب:** تفعيل التنبيه تلقائياً عند $\text{الرصيد الحالي} \le \text{حد إعادة الطلب}$.
- **سياسات تصنيف ABC:**
  - **الفئة A (أعلى 75% من القيمة):** رقابة مشددة وجرد فعلي أسبوعي.
  - **الفئة B (15% التالية):** رقابة متوسطة ومراجعة كل أسبوعين.
  - **الفئة C (أقل 10%):** رقابة أساسية ومراجعة دورية للكميات الكبيرة.
- **قاعدة سماح الجرد (2.0%):**
  $$\text{الفرق} = \text{الجرد الفعلي} - \text{الرصيد الدفتري}, \qquad \text{نسبة الفرق \%} = \frac{|\text{الفرق}|}{\text{الرصيد الدفتري}} \times 100$$
  إذا تجاوزت النسبة **2.0%** يتم تمييز العملية تلقائياً بتنبيه تحقيق (`ALERT: EXCEEDS 2% THRESHOLD`).
- **الفصل بين الاكتشاف والتسوية:** تسجيل الجرد لا يعدّل الرصيد الدفتري تلقائياً إلا بعد موافقة صريحة من المستخدم، وعند الموافقة يُسجّل قيد تسوية رسمي (`RECONCILIATION_ADJUSTMENT`).

### 4. نقاط العرض التقديمي (للعضو الخامس)
1. استعراض **Reorder Alerts** لإظهار تنبيه نقص المخزون لصنف `SKU-HUB-03`.
2. عرض **ABC Classification** وشرح كيف يوفر وقت وتكلفة الرقابة بتركيز الجرد الأسبوعي على الفئة A.
3. تنفيذ عملية جرد فعلي (**Record Physical Reconciliation**) بفارق يتجاوز 2% لإظهار التنبيه التلقائي وتسوية الرصيد الدفتري.
4. ختم العرض بفتح **Audit Trail** لإثبات أن كل العمليات التي نفذها أعضاء الفريق خلال العرض موثقة بالكامل وبشكل دائم.
