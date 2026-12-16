# نبض بازار

## استقرار از گیت‌هاب روی Cloudflare
1. همهٔ فایل‌ها (با همین ساختار پوشه‌ها) را در یک مخزن گیت‌هاب آپلود کنید.
2. در داشبورد Cloudflare: Workers & Pages ← Create ← Import a repository
3. تنظیمات:
   - Project name: `market-pulse`
   - Build command: خالی
   - Deploy command: `pip install uv && uv run pywrangler deploy`
4. دکمهٔ Deploy را بزنید.

## نکته
ترجمه با Workers AI انجام می‌شود (سهمیهٔ رایگان روزانه دارد).
اگر نرخ تومان نیامد، در تنظیمات Worker متغیر `USD_TOMAN` را با نرخ دلار (عدد) بسازید.

## اجرای محلی
`uv run pywrangler dev`
