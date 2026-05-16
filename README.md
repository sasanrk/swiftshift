# انتقال هوشمند پروژه - Smart Project Transfer

ابزار هوشمند انتقال پروژه‌ها با رابط گرافیکی مدرن برای کپی کردن پروژه‌های برنامه‌نویسی با حذف خودکار فایل‌های غیرضروری.

## ویژگی‌ها

- ✅ رابط گرافیکی مدرن و کاربرپسند
- ✅ حذف خودکار فایل‌های بیلد و وابستگی‌ها
- ✅ پشتیبانی از .gitignore
- ✅ کپی موازی برای سرعت بالا
- ✅ مدیریت لیست exclude سفارشی
- ✅ نمایش درخت فایل‌ها
- ✅ لاگ کامل عملیات

## نصب

### روش اول: استفاده از pip

```bash
pip install -r requirements.txt
```

### روش دوم: نصب از سورس

```bash
git clone <repository-url>
cd smart_project_transfer
pip install -e .
```

## اجرا

### روش اول: اجرای مستقیم

```bash
python smart_project_transfer_qt.py
```

### روش دوم: استفاده از فایل اجرایی

```bash
run.bat
```

## نحوه استفاده

1. **انتخاب مسیر مبدا**: مسیر پوشه‌ای که پروژه‌هایتان در آن قرار دارد
2. **انتخاب مسیر مقصد**: مسیری که می‌خواهید پروژه‌ها کپی شوند
3. **مدیریت Excludes**: فایل‌ها و پوشه‌هایی که نمی‌خواهید کپی شوند
4. **شروع انتقال**: کلیک روی دکمه "Start Transfer"

## فایل‌های حذف شده به صورت پیش‌فرض

- `.git/` - فایل‌های Git
- `node_modules/` - وابستگی‌های Node.js
- `__pycache__/` - فایل‌های کش Python
- `build/`, `dist/` - فایل‌های بیلد
- `.idea/`, `.vscode/` - فایل‌های IDE
- `target/` - فایل‌های بیلد Java/Rust
- `bin/`, `obj/` - فایل‌های بیلد C#/.NET
- و موارد دیگر...

## پیکربندی

تنظیمات در فایل `~/.smart_project_transfer/config.json` ذخیره می‌شود:

```json
{
  "custom_excludes": ["my_custom_folder", "temp_files"],
  "default_src": "D:\\Dev",
  "default_dst": "G:\\Dev",
  "parallel_copy_enabled": true,
  "max_parallel_workers": 8
}
```

## سیستم مورد نیاز

- Windows 10/11
- Python 3.8+
- PyQt5
- حداقل 4GB RAM

## مجوز

MIT License

## توسعه‌دهنده

برای گزارش باگ یا درخواست ویژگی جدید، لطفاً یک Issue ایجاد کنید.
