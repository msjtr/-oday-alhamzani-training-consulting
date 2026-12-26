# عدي الهمزاني للتدريب والتطوير — الموقع الرسمي (المرحلة الأولى)

موقع ثابت (HTML/CSS/JS بلا مكتبات) بتصميم RTL، يعمل على الويب وعلى الجوال كتطبيق ويب.

## الصفحات
| الصفحة | الملف |
|---|---|
| الرئيسية | `index.html` |
| من نحن | `about.html` |
| الخدمات والبرامج | `services.html` |
| الصور والفيديو | `media.html` |
| مكتبة الملفات | `files.html` |
| تقييم العملاء | `evaluations.html` |
| مركز التواصل | `contact.html` |

## التشغيل محلياً
```bash
python3 -m http.server 8000   # ثم افتح http://localhost:8000
```

## إعادة بناء الصفحات
الصفحات السبع تُولَّد من `scripts/build.py`. عدّل المحتوى هناك ثم شغّل:
```bash
python3 scripts/build.py
```

## الإعدادات
`assets/js/config.js`:
- `FORM_ENDPOINT`: رابط نقطة استقبال النماذج (مثلاً Supabase). إذا بقي فارغاً يفتح الموقع بريد الزائر برسالة جاهزة.

## الملفات الناقصة
ضع ملفات PDF في `assets/files/` بالأسماء التالية حتى تعمل أزرار المعاينة والتحميل:
- `cv-odai-alhamzani.pdf`
- `training-catalog-2026.pdf`
- `thanks-letters.pdf`

وأضف روابط الفيديو في `media.html` داخل `data-src` (الفيديوهات الثلاثة الظاهرة في الصفحة تحتاج روابط).

## قاعدة البيانات
`supabase/schema.sql` يحتوي الجداول الأربعة من القسم 12 مع سياسات RLS. لم يُطبَّق بعد على أي مشروع.
التقرير الكامل للحالة والخطوات المتبقية في `docs/PROJECT-REPORT.md`.

## النشر
الموقع ملفات ثابتة متوافقة مع GitHub Pages (يوجد `.nojekyll`).

## فرع النشر المعتمد (الوحيد)
- **الفرع المعتمد للنشر:** `claude/magical-carson-ia2zrx`. موقع GitHub Pages يُبنى منه، وكل التعديلات تُرفع عليه مباشرة.
- لا تُنشأ فروع عمل أخرى للموقع. أي فرع مكرر يُحذف فوراً.
- بعد أي تعديل في `scripts/build.py` أو `assets/` شغّل `python3 scripts/build.py` قبل الرفع، حتى تكون صفحات HTML محدّثة.
- الرابط المنشور: https://msjtr.github.io/-oday-alhamzani-training-consulting/
