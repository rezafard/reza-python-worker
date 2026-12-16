# نبض بازار

## استقرار از گیت‌هاب روی Cloudflare
1. همهٔ فایل‌ها (با همین ساختار پوشه‌ها) را در یک مخزن گیت‌هاب آپلود کنید.
2. در داشبورد Cloudflare: Workers & Pages ← Create ← Import a repository
3. تنظیمات:
   - Project name: `market-pulse`
   - Build command: خالی
   - Deploy command: `pip install uv && uv run pywrangler deploy`
4. دکمهٔ Deploy را بزنید.

## اجرای محلی
`uv run pywrangler dev`
