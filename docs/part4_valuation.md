# Part 4: Valuation Engine & Financial Reports
# الجزء الرابع: محرك التقييم المحاسبي والتقارير المالية

**Files Covered / الملفات المشمولة:** `accounting.py`, `valuation.py`

---

## English Documentation

### 1. Role in the AIS Cycle
Part 4 forms the **Accounting Processing & Financial Reporting Core** of the AIS. It implements the mathematical cost-flow formulas and generates multi-method valuation statements for financial reporting and academic comparison.

### 2. Core Algorithms in `accounting.py`
- **`fifo_cogs(db, item_id, qty, consume=False)`**: Consumes active `CostLayer` rows ordered oldest-first (`purchase_date ASC, id ASC`). Decrements `remaining_quantity` when `consume=True`.
- **`lifo_cogs(db, item_id, qty)`**: Simulates Last-In, First-Out COGS by reading active layers newest-first (`purchase_date DESC, id DESC`).
- **`new_wac(stock, avg_cost, qty, cost)`**: Recalculates moving average unit cost on every purchase:
  $$\bar{C}_{\text{new}} = \frac{(Q_{\text{current}} \times \bar{C}_{\text{current}}) + (Q_{\text{new}} \times C_{\text{new}})}{Q_{\text{current}} + Q_{\text{new}}}$$
- **`item_value(db, item, method)`**: Computes ending inventory value under `FIFO` (newest remaining layers), `WAC` ($\text{stock} \times \text{moving\_avg\_cost}$), or `LIFO` (oldest remaining layers).
- **`abc_analysis(items, db)`** and **`reconcile_variance(book, physical)`**: Shared analytical formulas consumed by Part 5.

### 3. Reporting Features in `valuation.py`
| Function | Menu Action | Description |
| :--- | :--- | :--- |
| `show_valuation_report(db)` | 1. Generate Valuation Report | Prompts for cost-flow method (`FIFO`, `WAC`, `LIFO`) and accounting system (`PERPETUAL`, `PERIODIC`), then outputs per-SKU and aggregate Goods Available, COGS, Ending Inventory, Revenue, Gross Margin, Turnover, and DSI. |
| `show_valuation_comparison(db)` | 2. Side-by-Side Method Comparison | Compares FIFO, WAC, and LIFO side-by-side on Ending Inventory, COGS, Revenue, Gross Profit, Margin %, and Inventory Turnover. |
| `menu_valuation(db)` | Submenu Controller | Interactive menu for financial valuation reporting. |

### 4. Perpetual vs. Periodic Logic & IAS 2.1.9 Compliance
- **Perpetual System:** Sums transaction-level COGS (`cogs_fifo`, `cogs_wac`, or `cogs_lifo`) computed continuously at each sale.
- **Periodic System:** Derives COGS at period end using the accounting identity:
  $$\text{COGS} = \text{Goods Available for Sale} - \text{Ending Inventory}$$
- **IAS 2.1.9 Disclosure:** Whenever `LIFO` is selected or compared, the report displays an explicit notice stating that International Accounting Standard IAS 2.1.9 prohibits LIFO for general-purpose IFRS reporting, and it is included strictly for academic comparison.

### 5. Presentation Highlights (Talking Points)
1. Explain the mathematical difference between FIFO, WAC, and LIFO during rising purchase prices (inflation).
2. Run **Option 1** with `FIFO` + `PERPETUAL`, then toggle to `LIFO` to show the automatic **IAS 2.1.9 compliance warning**.
3. Run **Option 2 (Side-by-Side Method Comparison)** to prove how FIFO yields higher Ending Inventory & Gross Profit during inflation, while LIFO yields higher COGS and lower Gross Profit, with WAC positioned smoothly between them.

---

## الشرح باللغة العربية

### 1. الدور في دورة نظم المعلومات المحاسبية (AIS)
يمثل الجزء الرابع **القلب المحاسبي ومحرك التقارير المالية** في النظام، حيث يضم المعادلات الرياضية لطرق تقييم المخزون ويصدر التقارير المالية المقارنة.

### 2. الخوارزميات الأساسية في ملف `accounting.py`
- **`fifo_cogs`**: تطبق طريقة الوارد أولاً صادر أولاً (FIFO) باستهلاك أقدم طبقات التكلفة أولاً وتحديث `remaining_quantity` عند تنفيذ البيع الفعلي.
- **`lifo_cogs`**: تحسب تكلفة البضاعة المباعة بطريقة الوارد أخيراً صادر أولاً (LIFO) عبر احتساب أحدث الطبقات أولاً لأغراض المقارنة الأكاديمية.
- **`new_wac`**: تعيد احتساب المتوسط المرجح المتحرك (WAC) تلقائياً عند كل عملية شراء:
  $$\text{المتوسط الجديد} = \frac{(\text{الرصيد الحالي} \times \text{المتوسط الحالي}) + (\text{الكمية المشتراة} \times \text{تكلفة الوحدة})}{\text{الرصيد الحالي} + \text{الكمية المشتراة}}$$
- **`item_value`**: تحسب قيمة المخزون النهائي (Ending Inventory) لكل صنف وفق الطريقة المختارة (`FIFO` أو `WAC` أو `LIFO`).
- **`abc_analysis`** و **`reconcile_variance`**: دوال التحليل الإحصائي وتقييم فروقات الجرد المستخدمة في الجزء الخامس.

### 3. وظائف التقارير في ملف `valuation.py`
| الدالة | الخيار في القائمة | الوظيفة |
| :--- | :--- | :--- |
| `show_valuation_report(db)` | 1. Generate Valuation Report | إصدار تقرير تقييم مالي كامل مع إمكانية التبديل بين طرق التكلفة (`FIFO / WAC / LIFO`) وأنظمة الجرد (`PERPETUAL / PERIODIC`)، شاملاً البضاعة المتاحة للبيع، تكلفة المبيعات، المخزون النهائي، الإيرادات، هامش الربح، الدوران، وأيام المخزون. |
| `show_valuation_comparison(db)` | 2. Side-by-Side Method Comparison | مقارنة مباشرة جنباً إلى جنب بين FIFO و WAC و LIFO لإظهار أثر كل طريقة على الأرباح وقيمة المخزون ومعدل الدوران. |
| `menu_valuation(db)` | القائمة الفرعية | قائمة التنقل الخاصة بالتقارير المالية. |

### 4. الفرق بين الجرد المستمر والدوري ومعيار IAS 2.1.9
- **نظام الجرد المستمر (Perpetual):** يجمع تكلفة البضاعة المباعة المسجلة لحظياً عند كل عملية بيع.
- **نظام الجرد الدوري (Periodic):** يحسب تكلفة البضاعة المباعة في نهاية الفترة بالمعادلة المحاسبية الأساسية:
  $$\text{تكلفة البضاعة المباعة (COGS)} = \text{تكلفة البضاعة المتاحة للبيع} - \text{قيمة المخزون النهائي}$$
- **التنبيه التنظيمي (IAS 2.1.9):** عند اختيار طريقة LIFO يظهر تنبيه صريح يوضح أن معيار المحاسبة الدولي **IAS 2.1.9** يمنع استخدام LIFO في التقارير المالية العامة، وأن وجودها في النظام هو للشرح والمقارنة الأكاديمية فقط.

### 5. نقاط العرض التقديمي (للعضو الرابع)
1. شرح أثر ارتفاع الأسعار (التضخم) على كل من المخزون النهائي وتكلفة البضاعة المباعة وصافي الربح.
2. تشغيل التقرير بطريقة `FIFO` ثم `LIFO` لإظهار التغيير الفوري في الأرقام وظهور تحذير معيار **IAS 2.1.9**.
3. تشغيل **المقارنة الجانبية (Side-by-Side Comparison)** لإبراز تفوق FIFO في قيمة المخزون والأرباح مقارنة بـ LIFO وتوسط طريقة WAC بينهما.
