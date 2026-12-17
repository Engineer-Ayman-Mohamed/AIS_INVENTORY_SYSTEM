# Part 3: Goods In (Purchases) & Goods Out (Sales)
# الجزء الثالث: حركات المخزون — المشتريات (Goods In) والمبيعات (Goods Out)

**File Covered / الملف المشمول:** `transactions.py`

---

## English Documentation

### 1. Role in the AIS Cycle
Part 3 executes the **Operational Transaction Processing** of the system—capturing incoming inventory (Expenditure Cycle) and outgoing sales (Revenue Cycle) while updating inventory balances and perpetual cost records in real time.

### 2. Core Functions in `transactions.py`
| Function | Menu Action | Description |
| :--- | :--- | :--- |
| `record_goods_in(db)` | 1. Record Purchase (Goods In) | Records a stock purchase: validates strictly positive quantity and cost, recalculates dynamic WAC, increments `current_stock`, creates a new `CostLayer`, posts a `PURCHASE` transaction, and stamps `AuditLog`. |
| `list_purchases(db)` | 2. List Purchases | Lists up to 50 recent purchase transactions in reverse-chronological order with supplier and PO references. |
| `record_goods_out(db)` | 3. Record Sale (Goods Out) | Records a stock sale: enforces **No Negative Inventory**, calculates perpetual COGS for LIFO, FIFO (consuming oldest layers), and WAC, decrements `current_stock`, posts a `SALE` transaction, and stamps `AuditLog`. |
| `list_sales(db)` | 4. List Sales | Lists up to 50 recent sales transactions showing revenue alongside pre-calculated FIFO, WAC, and LIFO COGS. |
| `menu_transactions(db)` | Submenu Controller | Interactive menu for both Goods In and Goods Out operations. |

### 3. Processing Workflows
```mermaid
flowchart LR
    GI["Goods In (Purchase)"] --> WAC["Recalculate Moving Avg Cost"]
    WAC --> Layer["Insert New CostLayer"]
    Layer --> StockUp["Increase current_stock"]
    StockUp --> Log1["Save PURCHASE + AuditLog"]

    GO["Goods Out (Sale)"] --> Check{"qty <= current_stock?"}
    Check -->|No| Block["Block Sale (No Negative Inventory)"]
    Check -->|Yes| COGS["Compute LIFO, FIFO (consume layers), WAC COGS"]
    COGS --> StockDown["Decrease current_stock"]
    StockDown --> Log2["Save SALE + AuditLog"]
```

### 4. Internal Controls Enforced
1. **Strictly Positive Quantities & Costs:** Rejects zero or negative purchase quantities, purchase costs, and sales quantities (`strictly_positive=True`).
2. **No Negative Inventory Control:** Sales exceeding available on-hand stock are immediately blocked before any database changes occur.
3. **Chronological Cost Layer Preservation:** Every purchase adds an isolated lot so inflationary or deflationary price changes are accurately preserved.
4. **Simultaneous Perpetual COGS Capture:** Computes simulated LIFO before FIFO consumes layers, then stores `cogs_fifo`, `cogs_wac`, and `cogs_lifo` permanently on the sale record.
5. **Immutable Journaling & Audit Trail:** Every movement creates both a `Transaction` record and an `AuditLog` entry with operator identity.

### 5. Presentation Highlights (Talking Points)
1. Record a **Goods In** purchase at a higher unit cost and highlight how `New WAC` automatically recalculates and a new cost layer is added.
2. Attempt a **Goods Out** sale for a quantity greater than stock on hand (e.g., `999`) to demonstrate the **No Negative Inventory** control blocking it.
3. Record a valid sale and show how Revenue, FIFO COGS, WAC COGS, and LIFO COGS are computed immediately and saved in **List Sales**.

---

## الشرح باللغة العربية

### 1. الدور في دورة نظم المعلومات المحاسبية (AIS)
ينفّذ الجزء الثالث **معالجة العمليات التشغيلية للمخزون**، حيث يدير دورة المشتريات (الوارد للمخزن - Goods In) ودورة المبيعات (المنصرف من المخزن - Goods Out) مع تحديث الأرصدة وحساب التكاليف بنظام الجرد المستمر لحظياً.

### 2. الوظائف الأساسية في ملف `transactions.py`
| الدالة | الخيار في القائمة | الوظيفة |
| :--- | :--- | :--- |
| `record_goods_in(db)` | 1. Record Purchase (Goods In) | تسجيل عملية شراء جديدة: التحقق من أن الكمية والتكلفة أكبر من الصفر، إعادة حساب متوسط التكلفة المتحرك (WAC)، زيادة الرصيد، إنشاء طبقة تكلفة جديدة (`CostLayer`)، وتسجيل الحركة وسجل المراجعة. |
| `list_purchases(db)` | 2. List Purchases | عرض آخر 50 عملية شراء مرتبة من الأحدث للأقدم مع بيانات المورد ورقم أمر الشراء. |
| `record_goods_out(db)` | 3. Record Sale (Goods Out) | تسجيل عملية بيع: تطبيق **رقابة منع المخزون السالب**، حساب تكلفة البضاعة المباعة (COGS) لطرق LIFO و FIFO (مع استهلاك أقدم الطبقات فعلياً) و WAC، خصم الكمية من الرصيد، وتسجيل الحركة وسجل المراجعة. |
| `list_sales(db)` | 4. List Sales | عرض آخر 50 عملية بيع مع الإيراد وتكلفة البضاعة المباعة بالطرق الثلاث (FIFO / WAC / LIFO). |
| `menu_transactions(db)` | القائمة الفرعية | قائمة موحدة لإدارة المشتريات والمبيعات. |

### 3. ضوابط الرقابة الداخلية المطبّقة
1. **إلزامية القيم الموجبة:** رفض أي كمية أو تكلفة شراء تساوي صفر أو أقل.
2. **منع المخزون السالب (No Negative Inventory):** رفض أي عملية بيع تتجاوز الرصيد المتاح فعلياً في المخزن قبل تعديل أي بيانات.
3. **عزل طبقات التكلفة:** كل دفعة شراء تُحفظ كطبقة مستقلة بالسعر الخاص بها لعكس تغيرات الأسعار بدقة.
4. **تسجيل تكلفة المبيعات المستمرة (Perpetual COGS):** يتم احتساب LIFO التقديري قبل استهلاك طبقات FIFO، ثم تخزين قيم `cogs_fifo` و `cogs_wac` و `cogs_lifo` بشكل دائم داخل سجل البيع.
5. **سجل حركات ومراجعة دائم:** كل عملية شراء أو بيع تُوثّق في `Transaction` و `AuditLog` باسم المسؤول والوقت.

### 4. نقاط العرض التقديمي (للعضو الثالث)
1. تنفيذ عملية شراء (**Goods In**) بسعر أعلى من السعر السابق لإظهار تحديث المتوسط المرجح (WAC) لحظياً.
2. محاولة تنفيذ عملية بيع (**Goods Out**) بكمية أكبر من الرصيد المتاح (مثل `999`) لإثبات تفعيل **رقابة منع المخزون السالب**.
3. تنفيذ عملية بيع صحيحة واستعراض الإيراد وتكلفة البضاعة المباعة بالطرق الثلاث في جدول **List Sales**.
