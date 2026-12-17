# Part 2: Item Master & Catalog Control
# الجزء الثاني: إدارة دليل الأصناف والرقابة على البيانات الرئيسية

**File Covered / الملف المشمول:** `items.py`

---

## English Documentation

### 1. Role in the AIS Cycle
Part 2 operationalizes the **Input & Master File Maintenance** stage. Accurate master data is essential in any Accounting Information System because every purchase, sale, valuation report, and audit depends on valid SKU definitions.

### 2. Core Functions in `items.py`
| Function | Menu Action | Description |
| :--- | :--- | :--- |
| `list_items(db)` | 1. List All Items | Displays all SKUs sorted alphabetically with live stock, reorder threshold, `OK`/`LOW` status, WAC, selling price, and live FIFO/WAC valuations. |
| `create_item(db)` | 2. Add New Item | Registers a new SKU with optional opening stock and opening unit cost. Automatically creates an initial `CostLayer` and opening `PURCHASE` transaction when opening stock > 0. |
| `update_item(db)` | 3. Update Item | Allows modifying descriptive and policy metadata (name, category, unit of measure, reorder level, selling price) without altering historical stock or costs directly. |
| `view_layers(db)` | 4. View Item Cost Layers | Displays all active unconsumed purchase lots (`remaining_quantity > 0`) ordered chronologically for full FIFO/LIFO audit transparency. |
| `delete_item(db)` | 5. Delete Item | Deletes an unused SKU after confirmation, while strictly blocking deletion if any transaction history exists. |
| `menu_items(db)` | Submenu Controller | Interactive loop connecting all Item Master operations. |

### 3. Internal Controls Enforced
1. **Unique SKU Enforcement:** Performs a case-insensitive check (`Item.sku.ilike(sku)`) before insertion and normalizes SKU codes to uppercase.
2. **Input Boundary Validation:** Reorder level, selling price, initial stock, and initial cost cannot be negative (`min_val=0.0`).
3. **Opening Balance Symmetry:** Creating an item with opening stock automatically synchronizes `Item`, `CostLayer`, `Transaction`, and `AuditLog` in a single database commit.
4. **Referential & Audit Integrity (No Deletion with History):** If a SKU has any linked rows in `Transaction`, deletion is strictly rejected to preserve historical financial records.
5. **Audit Trail Logging:** Every `CREATE_ITEM`, `UPDATE_ITEM`, and `DELETE_ITEM` action is stamped permanently into `AuditLog`.

### 4. Presentation Highlights (Talking Points)
1. Demonstrate **List All Items** and point out the automatic `LOW` stock indicator and live FIFO vs. WAC valuation columns.
2. Add a new test item with opening stock to show automatic creation of its initial cost layer.
3. Open **View Item Cost Layers** on a seeded SKU (e.g., `SKU-KEY-01`) to show separate historical lots at different unit costs.
4. Attempt to delete an item with sales/purchase history to prove the **Data Integrity Control** blocks it live.

---

## الشرح باللغة العربية

### 1. الدور في دورة نظم المعلومات المحاسبية (AIS)
يمثل الجزء الثاني مرحلة **المدخلات وإدارة الملف الرئيسي للأصناف (Master Data Maintenance)**. دقة بيانات الأصناف هي الأساس لأي نظام معلومات محاسبي، لأن كل عمليات الشراء والبيع والتقييم والجرد تعتمد عليها.

### 2. الوظائف الأساسية في ملف `items.py`
| الدالة | الخيار في القائمة | الوظيفة |
| :--- | :--- | :--- |
| `list_items(db)` | 1. List All Items | عرض جميع الأصناف مرتبة أبجدياً مع الرصيد الحالي، حد إعادة الطلب، حالة المخزون (`OK` أو `LOW`)، متوسط التكلفة، سعر البيع، وقيمة المخزون بطريقتي FIFO و WAC. |
| `create_item(db)` | 2. Add New Item | إضافة صنف جديد مع إمكانية إدخال رصيد افتتاحي وتكلفة افتتاحية، حيث يقوم النظام تلقائياً بإنشاء طبقة تكلفة افتتاحية (`CostLayer`) وقيد شراء افتتاحي. |
| `update_item(db)` | 3. Update Item | تعديل البيانات الوصفية والسياسات (الاسم، الفئة، وحدة القياس، حد إعادة الطلب، سعر البيع) دون السماح بالتلاعب المباشر بالرصيد أو التكلفة. |
| `view_layers(db)` | 4. View Item Cost Layers | عرض طبقات التكلفة النشطة (الدفعات التي لم تُبع بالكامل بعد) مرتبة زمنياً لتوضيح شفافية حساب FIFO و LIFO. |
| `delete_item(db)` | 5. Delete Item | حذف صنف غير مستخدم بعد التأكيد، مع المنع التام للحذف إذا كان للصنف أي حركات تاريخية. |
| `menu_items(db)` | القائمة الفرعية | إدارة التنقل التفاعلي بين عمليات دليل الأصناف. |

### 3. ضوابط الرقابة الداخلية المطبّقة
1. **عدم تكرار رمز الصنف (Unique SKU):** فحص الرمز قبل الإضافة مع تجاهل حالة الأحرف وتوحيده بأحرف كبيرة.
2. **التحقق من صحة المدخلات:** منع إدخال قيم سالبة للأسعار أو الكميات أو حد إعادة الطلب.
3. **اتساق الرصيد الافتتاحي:** عند إضافة صنف برصيد افتتاحي، يتم تحديث `Item` و `CostLayer` و `Transaction` و `AuditLog` في معاملة واحدة متماسكة.
4. **حماية سلامة البيانات (Data Integrity):** يُمنع حذف أي صنف يمتلك سجل معاملات سابقة حفاظاً على استمرارية الدفاتر المحاسبية ومسار التدقيق.
5. **التوثيق التلقائي:** كل عملية إنشاء أو تعديل أو حذف تُسجل فوراً في `AuditLog`.

### 4. نقاط العرض التقديمي (للعضو الثاني)
1. استعراض قائمة الأصناف وتوضيح عمود الحالة (`LOW` / `OK`) ومقارنة قيم FIFO و WAC لكل صنف.
2. إضافة صنف جديد برصيد افتتاحي وإثبات إنشاء طبقة التكلفة الخاصة به تلقائياً.
3. عرض طبقات التكلفة لصنف مثل `SKU-KEY-01` لتوضيح اختلاف تكلفة كل دفعة شراء.
4. محاولة حذف صنف له مبيعات سابقة لإثبات عمل **رقابة منع الحذف** أمام لجنة التقييم.
