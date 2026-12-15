# BackEdit

برنامه از ریشهٔ پروژه اجرا می‌شود. نسخهٔ پایتون محیط تست 3.9.13 است.

```powershell
python -m pip install -r requirements.txt
python app.py
```

برای اجرای توسعه از دستور زیر استفاده کنید.

```powershell
python -m uvicorn app.main:app --reload --port 7000
```

مستندات در [Swagger](http://localhost:7000/docs) و [OpenAPI](http://localhost:7000/openapi.json) در دسترس‌اند.

## تنظیمات

مقادیر پیش‌فرض در `app/core/config.py` قرار دارند. برای تغییر آن‌ها یک فایل محلی `.env` مطابق `.env.example` بسازید. متغیرهای محیطی اولویت دارند. اجرای مستقیم با پایتون از میزبان و پورت تنظیمات استفاده می‌کند. در اجرای Uvicorn از خط فرمان، میزبان و پورت را به خود Uvicorn بدهید.

پیش‌فرض اجرا روی همهٔ رابط‌های شبکه و CORS برای همهٔ مبدأها مطابق برنامهٔ قبلی است. پیش از استقرار، مقادیر را با محیط مقصد تطبیق دهید. فایل دادهٔ جاده‌ها باید در `GeoData/countryRoadData.alireza` موجود باشد. فقط از فایل pickle مورد اعتماد استفاده کنید.

## ساختار

- `app/main.py` برنامه، چرخهٔ اجرا، CORS و ثبت روترها را مدیریت می‌کند.
- `app/api/routers` شامل ۱۶ گروه مطابق ستون target_router است. CSV مرجع تست است و تغییر آن به تنهایی مسیر جدید ایجاد نمی‌کند.
- `app/core` مسئول تنظیمات، احراز هویت، لاگ و خطاهای عمومی است. برای مسیرهای محافظت‌شده هدر Authorization را به شکل `Bearer <token>` بفرستید. کنترل‌های اختصاصی تیم و کاربر در سرویس‌ها باقی مانده‌اند.
- `app/schemas` مدل‌های Pydantic را نگه می‌دارد. مدل‌های منعطف فیلدهای اختصاصی اسکریپت‌ها را عبور می‌دهند.
- `app/db` و `app/repositories` اتصال و پرس‌وجوهای async لایهٔ برنامه را مدیریت می‌کنند.
- `app/services` contains both the async services and their domain-specific processing modules.
- `app/utils/workers.py` provides @offload for blocking operations. Await decorated functions directly. Native async database calls use the shared client. Some domain modules still use synchronous database connections in worker threads.

## وضعیت مسیرها

از ۱۱۹ ردیف CSV، تعداد ۷۶ ردیف به تابع فعال متصل‌اند. ۴۳ ردیف بدون پیاده‌سازی با کد 501 مشخص شده‌اند. هشت آدرس قبلی به عنوان نام جایگزین و دو مسیر خارج از CSV هم حفظ شده‌اند. فهرست کامل در [گزارش مسیرها](route_status.csv) آمده است.

## تست

```powershell
python -m pip install -r requirements-dev.txt
python -m unittest discover -v
```

تست‌ها از شبیه‌سازی برای دیتابیس و پردازش‌های خارجی استفاده می‌کنند. برای بررسی اتصال واقعی به MongoDB، LDAP و داده‌های سازمانی به محیط یکپارچهٔ سرویس نیاز است.
