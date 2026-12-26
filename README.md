# 🧬 BioSample AI Gateway

[![M8ven Score](https://m8ven.ai/badge/mcp/mokooli/biosample-ai-gateway)](https://m8ven.ai/mcp/mokooli/biosample-ai-gateway?s=readme&mp=tqlz40.eqGuePVffwDSoMSe9VTiCw)

**دروازه هوشمند نمونه‌های زیستی با MCP و LLM**

![Python](https://img.shields.io/badge/Python-3.11-blue?style=for-the-badge&logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green?style=for-the-badge&logo=fastapi)
![React](https://img.shields.io/badge/React-18-61DAFB?style=for-the-badge&logo=react)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-336791?style=for-the-badge&logo=postgresql)
![Redis](https://img.shields.io/badge/Redis-7-DC382D?style=for-the-badge&logo=redis)
![Docker](https://img.shields.io/badge/Docker-Enabled-2496ED?style=for-the-badge&logo=docker)

## 📖 درباره پروژه

**BioSample AI Gateway** یک سیستم فول‌استک است که شکاف بین داده‌های زیستی ساختاریافته و عامل‌های هوش مصنوعی را پر می‌کند. 

این پروژه با استفاده از **پروتکل MCP (Model Context Protocol)** و **مدل‌های زبانی بزرگ (LLM)**، به کاربران اجازه می‌دهد تا با زبان طبیعی نمونه‌های زیستی را ثبت، اعتبارسنجی و به پایگاه داده جهانی **BioSamples (EMBL-EBI)** ارسال کنند.

### ✨ قابلیت‌های کلیدی
- 🗣️ **استخراج با زبان طبیعی**: تبدیل متن آزاد به داده‌های ساختاریافته زیستی (Organism, Tissue, Disease, Location, Date).
- 🛡️ **اعتبارسنجی چک‌لیست زیستی**: اطمینان از کامل بودن داده‌ها با قوانین دامنه‌محور.
- 🔗 **اتصال به BioSamples**: ارسال نمونه‌ها و دریافت شناسه رسمی (Accession).
- ⚡ **پردازش Async**: استفاده از Redis Queue برای جلوگیری از مسدود شدن درخواست‌ها.
- 📊 **ذخیره‌سازی پایدار**: ثبت تمام تاریخچه در PostgreSQL.

---

## 🏗️ معماری سیستم

```text
[ React Frontend ] 
       │ (HTTP REST)
       ▼
[ FastAPI Backend ] ──(MCP Protocol)──▶ [ Ollama (LLM) ]
       │
       ├──(Queue)──▶ [ Redis ] ◀──(Worker)── [ Background Job Processor ]
       │
       ├──▶ [ PostgreSQL (History) ]
       │
       └──▶ [ BioSamples API (EMBL-EBI) ]

## حریم خصوصی و پردازش داده

- ابزار MCP با نام `extract_and_validate` متن ورودی را فقط برای استخراج محلی/پیکربندی‌شده به سرویس Ollama می‌فرستد و خودش رکوردی در BioSamples ایجاد یا ارسال نمی‌کند.
- آدرس پیش‌فرض Ollama برابر `http://localhost:11434` است. اگر `OLLAMA_BASE_URL` به یک میزبان راه دور تغییر داده شود، متن نمونه به همان میزبان ارسال خواهد شد؛ فقط از endpoint مورد اعتماد و مجاز استفاده کنید.
- متن ورودی، خروجی خام مدل و جزئیات استثناها نباید در لاگ‌های برنامه ثبت شوند. خطای استخراج به‌صورت خطای عمومی برگردانده می‌شود تا به‌اشتباه یک نمونه خالی به‌عنوان استخراج موفق تلقی نشود.
- پیش از استفاده از داده‌های واقعی انسانی یا محرمانه، الزامات رضایت، مجوز سازمانی و سیاست حفاظت از داده محل استفاده را رعایت کنید.
