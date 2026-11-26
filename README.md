# Solar Beauty & Hair Clinic — AI Operations & Booking System (v2.0)
### مرکز تخصصی پوست، مو و احیا سولار (تهران) — سامانه هوشمند عملیات، حسابرسی و رزرواسیون (نسخه ۲)

پروژه **کلینیک تخصصی سولار** یک سامانه جامع عملیات کسب‌وکار، حسابرسی مالی ۰مغایرت، ترمز ایمنی انسانی (`Human-in-the-Loop`) و رزرواسیون هوشمند برای مرکز تخصصی پوست، مو و احیا در تهران است. در **نسخه ۲ (`v2.0`)**، کل تجربه وب با سیستم طراحی ادیتوریال اختصاصی سولار (`#0F0E0D`، `#181614`، `#D4AF37` و `#F7F3EB`) و فونت‌های متغیر محلی فارسی (**۱۰۰٪ آفلاین و بدون CDN**) در قالب معماری ۳ لایه بازطراحی و یکپارچه شده است.

---

## دموی زنده روی GitHub Pages (Live Demo — v2.0)

| بخش | لینک مستقیم | توضیح |
| :--- | :--- | :--- |
| **ویترین مشتریان و تخمینگر هوشمند** | [mamad-mr.github.io/solar-clinic-ai](https://mamad-mr.github.io/solar-clinic-ai/) | صفحه اصلی کلینیک، معرفی ۳ لاین خدمات، تخمینگر لحظه‌ای هزینه و بیعانه |
| **نوبت‌دهی زنده و پیگیری کد نوبت** | [outputs/booking.html](https://mamad-mr.github.io/solar-clinic-ai/outputs/booking.html) | تقویم ۷ روز آینده، پیگیری وضعیت رزرو با کد نوبت و راهنمای مراقبت‌ها |
| **پنل مدیریت ۴-تب یکپارچه** | [outputs/portal.html](https://mamad-mr.github.io/solar-clinic-ai/outputs/portal.html) | دروازه ورود دمو با کد **`1405`** — مدیریت ظرفیت، شبیه‌ساز تلگرام، کارتابل و گزارش وقایع |
| **سند ارائه و کیس‌استادی (v2.0)** | [outputs/case-study.html](https://mamad-mr.github.io/solar-clinic-ai/outputs/case-study.html) | خلاصه اجرایی، معماری هوش مصنوعی، دستاوردهای نسخه ۲ و نقشه فاز ۲ (`n8n Ready`) |

> سایر خروجی‌های مدیریتی و مالی نیز از داخل منوی پنل مدیریت در دسترس هستند: [داشبورد مالی و انبار](https://mamad-mr.github.io/solar-clinic-ai/outputs/clinic-report.html) · [تحلیل رقبا](https://mamad-mr.github.io/solar-clinic-ai/outputs/competitors.html) · [پیش‌فاکتور چاپی A4](https://mamad-mr.github.io/solar-clinic-ai/outputs/pish-factor.html)

---

## معماری ۳ لایه نسخه ۲ (3-Layer Architecture)

### لایه ۱ — ویترین عمومی و تجربه مراجعه‌کننده (`outputs/index.html` و `outputs/booking.html`)
- **تایپوگرافی و سیستم طراحی محلی:** استفاده از فونت‌های متغیر محلی `Vazirmatn-Variable.woff2` و `Estedad-Variable.woff2` در `assets/fonts/` همراه با هسته مشترک `outputs/solar-theme.css` و `outputs/solar-motion.js` (هدر شیشه‌ای، نوار پیشرفت اسکرول، انیمیشن پلکانی و منوی موبایل — ۱۰۰٪ آفلاین و بدون CDN).
- **تخمینگر هوشمند و برآورد اولیه:** محاسبه شفاف بازه هزینه، مدت زمان اشغال صندلی و بیعانه (۳۰٪ تا ۵۰٪) دقیقاً منطبق با `data/offers.csv` و اعلام هشدار ترمز ایمنی برای موی دکلره و آسیب‌دیده.
- **نوبت‌دهی زنده و پیگیری کد نوبت:** تقویم ۷ روزه منطبق با `data/availability.json`، جست‌وجو و پیگیری لحظه‌ای وضعیت رزرو با کد نوبت (مانند `SLR-0806-1230`)، و همگام‌سازی دوطرفه با پنل مدیریت از طریق کلید مشترک `solar_demo_booked_slots` در `localStorage`.

### لایه ۲ — شبیه‌ساز آنلاین تلگرام + پل پایتون زنده (`outputs/portal.html` تب ۲ و `scripts/telegram_bridge.py`)
- **شبیه‌ساز تعاملی ربات در دموی استاتیک:** اجرای منطق ربات کلینیک با ۳ سناریوی واقعی آماده (استعلام قیمت کراتین و بیعانه ۴۰٪، رزرو زنده اسلات `SLR-0805-1530` همراه با هشدار داخلی کمبود مواد `INV-001`، و فعال‌سازی ترمز ایمنی موی دکلره با ارسال مستقیم پرونده به کارتابل تأیید کارشناس).
- **پل زنده پایتون (On-Demand):** اسکریپت `scripts/telegram_bridge.py` متصل به ربات رسمی دموی کلینیک (`https://t.me/SolarClinicDemo_bot`) با سه زیرفرمان `fetch`، `context` و `send` متصل به `data/offers.csv`، `data/availability.json` و موجودی انبار اکسل.

### لایه ۳ — پنل مدیریت، کارتابل `approvals/`، گزارش `logs/` و داشبوردها (`outputs/portal.html` و صفحات مدیریتی)
- **پنل مدیریت ۴-تب (`outputs/portal.html`):** مجهز به دروازه ورود دمو (کد ورود: **`1405`**)، پایش زنده ظرفیت هفته و Toggle آزادسازی/رزرو اسلات‌ها، **کارتابل قابل‌ویرایش `approvals/`** برای بازبینی و ویرایش پاسخ‌های حساس پیش از ارسال، **گزارش وقایع زنده (`logs/`)** و پیش‌نمایش دسکتاپ/موبایل سایت مشتریان.
- **داشبورد حسابرسی مالی ۰مغایرت (`outputs/clinic-report.html`):** تفکیک درآمد ناخالص (`۱۱۴٬۸۰۰٬۰۰۰ تومان`) از سود خالص (`۵۰٬۴۷۵٬۰۰۰ تومان`)، محاسبه سود خالص به ازای هر ساعت صندلی، تحلیل زیان عدم حضور (`No-Show`: `۱۷٬۸۰۰٬۰۰۰ تومان`) و پایش ۳ قلم بحرانی انبار (`INV-001`، `INV-003`، `INV-004`).
- **تحلیل رقبا و پیش‌فاکتور چاپی:** رصد مستند ۳ رقیب در تهران (`outputs/competitors.html`) و پیش‌فاکتور رسمی تک‌صفحه‌ای A4 پکیج عروس (`outputs/pish-factor.html`).

---

## ساختار پوشه‌ها (Project Structure)

```text
solar-clinic-ai/
├── index.html                  # ریدایرکت امن ریشه برای GitHub Pages به ./outputs/index.html
├── .nojekyll                   # غیرفعال‌سازی پردازش Jekyll در GitHub Pages
├── .gitignore                  # مسدودسازی انتشار .env، صندوق/لاگ تلگرام و کش پایتون
├── .env.example                # الگوی متغیرهای محیطی (بدون توکن واقعی)
├── README.md                   # مستندات رسمی پروژه (نسخه ۲)
├── GEMINI.md                   # حافظه خودکار پروژه، قوانین دائمی و مسیریابی شرطی
├── my-business.md              # سند جامع هویت کسب‌وکار و اصول صنفی
├── FOLDER_MAP.md               # نقشه پوشه‌ها، قانون ایمنی فایل‌ها و مانیفست دارایی‌ها
├── rules/
│   ├── AUDIT_RULES.md          # ماژول قوانین مالی، داشبورد و پیش‌فاکتور (شرطی)
│   └── COMPETITOR_RULES.md     # ماژول قوانین تحلیل بازار و رقبا (شرطی)
├── data/
│   ├── offers.csv              # مرجع انحصاری تعرفه‌ها، ساعت صندلی و بیعانه ۱۵ خدمت
│   ├── availability.json       # برنامه زمان‌های خالی و رزروشده ۷ روز آینده
│   └── clinic_business_data.xlsx
├── assets/
│   ├── fonts/                  # فونت‌های متغیر محلی (Vazirmatn-Variable.woff2، Estedad-Variable.woff2)
│   ├── logo.png                # لوگوی اصلی برند سولار
│   ├── hero-banner.webp        # تصویر هیرو صفحه اصلی
│   ├── line-hair.webp          # تصویر لاین احیا و صافی مو
│   ├── line-facial.webp        # تصویر لاین فشیال و مراقبت پوست
│   ├── line-bridal.webp        # تصویر لاین مشاوره و پکیج عروس
│   └── clinic-ambiance.webp    # تصویر فضای آرام کلینیک
├── approvals/                  # صندوق ترمز ایمنی انسانی ([در انتظار تأیید کارشناس])
├── logs/
│   └── work-log.md             # تاریخچه و گزارش کار مستند نسخه ۱ و نسخه ۲
├── scripts/
│   └── telegram_bridge.py      # پل On-Demand تلگرام کلینیک
└── outputs/
    ├── solar-theme.css         # سیستم طراحی ادیتوریال و @font-face محلی نسخه ۲
    ├── solar-motion.js         # تعاملات سبک هدر، اسکرول و منوی موبایل
    ├── index.html              # ویترین مشتریان و تخمینگر هوشمند
    ├── booking.html            # نوبت‌دهی زنده، پیگیری کد نوبت و مراقبت‌ها
    ├── portal.html             # پنل مدیریت ۴-تب یکپارچه (کد دمو: 1405)
    ├── clinic-report.html      # داشبورد حسابرسی مالی و انبار
    ├── competitors.html        # تحلیل درونی و رصد رقبا
    ├── pish-factor.html        # پیش‌فاکتور رسمی چاپی A4
    └── case-study.html         # سند ارائه نهایی و کیس‌استادی نسخه ۲
```

---

## راهنمای اجرای محلی پل تلگرام (Local Telegram Bridge)

1. **ایجاد فایل محیطی محلی `.env`** (توکن‌های واقعی فقط در `.env` محلی نگهداری می‌شوند و هرگز در Git کامیت نمی‌شوند):
   ```bash
   cp .env.example .env
   ```
   سپس توکن دریافتی از `@BotFather` را در متغیر `TELEGRAM_BOT_TOKEN` داخل فایل `.env` وارد کنید (و در صورت نیاز، نشانی پروکسی محلی را در `TELEGRAM_PROXY_URL` قرار دهید).

2. **نصب پیش‌نیازهای پایتون:**
   ```bash
   pip install openpyxl requests
   ```

3. **اجرای زیرفرمان‌های عملیاتی:**
   - دریافت پیام‌های جدید مشتریان (ذخیره در `data/telegram_inbox.json` و به‌روزرسانی `data/telegram_offset.txt`):
     ```bash
     python scripts/telegram_bridge.py fetch
     ```
   - دریافت وضعیت زنده تعرفه‌ها، اسلات‌های خالی و هشدار انبار اکسل به‌صورت JSON:
     ```bash
     python scripts/telegram_bridge.py context
     ```
   - ارسال پاسخ به مشتری و (به‌صورت اختیاری) قفل کردن اسلات نوبت در `data/availability.json`:
     ```bash
     python scripts/telegram_bridge.py send --chat-id <CHAT_ID> --text "متن پاسخ فارسی" --booking-slot SLR-0805-1530
     ```

---

## ایمنی توکن‌ها و امنیت انتشار (`.env` و `.gitignore`)

- تمام کلیدها و توکن‌های حساس (از جمله `TELEGRAM_BOT_TOKEN`) منحصراً در فایل محلی `.env` نگهداری می‌شوند و در کدهای فرانت‌اند یا مخزن عمومی قرار نمی‌گیرند.
- فایل `.gitignore` به‌صورت قطعی از انتشار ۴ فایل محرمانه و نشست عملیاتی جلوگیری می‌کند:
  - `.env`
  - `data/telegram_inbox.json`
  - `data/bookings_inbox.json`
  - `data/telegram_offset.txt`
- پیش از هر انتشار در GitHub Desktop، کافی است از طریق `git status` عدم حضور این فایل‌ها در لیست تغییرات را تأیید کنید.
