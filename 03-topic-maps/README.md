# 03-topic-maps

نقشه پیش‌نیازها، اهمیت مباحث و چک‌لیست تسلط.

## قواعد نگهداری
- نام‌گذاری روشن و ثابت باشد.
- تاریخ و منبع اطلاعات مهم ثبت شود.
- اطلاعات خصوصی وارد مخزن عمومی نشود.


## وضعیت فعلی

- عنوان و پایه ۲۰ کتاب از متن جلد شناسایی شده است.
- فهرست اولیهٔ فصل‌ها از صفحات فهرست استخراج و در `official-chapter-index.csv` ثبت شده است؛ زیرفصل‌ها هنوز کامل استخراج و بازبینی تصویری نشده‌اند.
- هیچ رابطه پیش‌نیازی یا وزن کنکوری بدون منبع معتبر ثبت نمی‌شود.

## قالب هر نقشه

هر نقشه باید حداقل شامل این فیلدها باشد:

1. شناسه کتاب و عنوان دقیق
2. فصل
3. درس یا بخش
4. زیربخش / مفهوم
5. صفحه شروع و پایان در PDF
6. پیش‌نیازها، فقط در صورت وجود شواهد
7. منبع و نسخه کتاب
8. وضعیت بازبینی: `machine_extracted`, `verified`, یا `needs_review`

استخراج ماشینی فقط پیشنهاد اولیه تولید می‌کند. قبل از استفاده در برنامه‌ریزی، سرفصل‌ها باید با فهرست خود کتاب تطبیق داده شوند.


## Official textbook chapter index

- `official-chapter-index.csv` contains chapter titles transcribed from the extracted table-of-contents pages of the official PDFs.
- Each row keeps the source PDF, grade, subject, chapter number, source PDF page, and review status. Titles are transcribed from extracted text and still require visual confirmation.
- Only titles visible in the extracted source text are included. Missing chapters are not inferred; extracted titles are marked for visual review.
- This is a chapter-level index, not yet a complete topic/subtopic map. Some TOC pages were truncated by the current extraction limit, and several geometry books need a fuller pass before their chapter lists can be called complete.
- Do not use this index to infer personal mastery, exam priority, or a study schedule. Those belong in the private study repository and require learner-specific evidence.
