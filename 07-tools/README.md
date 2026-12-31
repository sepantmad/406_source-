# Smart Study Engine

موتور عمومی و قابل‌استفادهٔ آفلاین برای محاسبات مطالعه. این بسته هیچ پروفایل، نمره یا دادهٔ شخصی را ذخیره یا ارسال نمی‌کند.

## نیازمندی
- Python 3.10 یا جدیدتر
- برای اجرای مستقیم و تست‌ها، فقط کتابخانهٔ استاندارد Python لازم است.
- نصب اجباری، حساب کاربری، API key یا سرویس پولی وجود ندارد.

## اجرای آفلاین
از پوشهٔ `07-tools` اجرا کنید:

```bash
python -m unittest discover -s tests -v
```

نمونهٔ اولویت‌بندی:

```bash
echo '{"exam_weight":5,"prerequisite_value":4,"weakness":5,"score_gain":4,"time_efficiency":3}' | python -m smart_study.cli priority
```

نمونهٔ برنامه‌ریزی:

```bash
echo '{"total_minutes":90,"topics":[{"id":"algebra","exam_weight":5,"prerequisite_value":5,"weakness":4,"score_gain":5,"time_efficiency":3},{"id":"geometry","exam_weight":3,"prerequisite_value":2,"weakness":3,"score_gain":3,"time_efficiency":4}]}' | python -m smart_study.cli plan
```

دستورهای CLI: `priority`, `review`, `assessment`, `plan`, `analytics`, `prerequisites`. دستور `prerequisites` یک گراف ورودی را اعتبارسنجی و ترتیب پیش‌نیازها را محاسبه می‌کند؛ خودش هیچ رابطهٔ درسی را حدس نمی‌زند.

## حریم خصوصی
- ورودی از stdin و خروجی به stdout است.
- هیچ فایل شخصی ساخته نمی‌شود و هیچ درخواست شبکه‌ای انجام نمی‌شود.
- نتایج شخصی را فقط در محیط خصوصی خود نگه دارید.
- از قراردادن ورودی‌های واقعی، نمرات یا برنامهٔ شخصی در مخزن عمومی خودداری کنید.

## اجزای موتور
- امتیازدهی اولویت مباحث با پنج سیگنال.
- فاصله‌گذاری مرور.
- تقسیم بودجهٔ زمانی مطالعه.
- سنجش آزمون و آمار پاسخ‌ها.
- تحلیل زمان و دسته‌بندی خطاها.

امتیاز اولویت یک heuristic قابل تنظیم است و به‌تنهایی پیش‌بینی‌کنندهٔ نتیجهٔ کنکور نیست.
