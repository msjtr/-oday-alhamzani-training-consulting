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
`assets/js/config.js`: رابط مشروع Supabase والمفتاح العام (publishable). لا يوضع هنا أي مفتاح سري.

## قاعدة البيانات
مشروع `adi-training` (مومباي). `supabase/schema.sql` مطبَّق عليه، ويحوي خمسة جداول مع سياسات RLS:
`services_courses`، `media_files`، `contact_messages`، `course_surveys`، `site_surveys`.
الزائر يرسل فقط ولا يقرأ أي رد. لا يُنشر رأي إلا بموافقة صاحبه وبعد اعتماد المشرف.

## لوحة الإدارة
الدخول من `login.html` ثم `admin.html`. المشرف هو من أُضيف بريده في الجدول `private.admin_emails` وله حساب مؤكَّد في Authentication.

## مواد لا تُنشر قبل تأكيد عدي
- ملصقات فيها حساب بنكي أو سعر أو أرقام غير مؤكدة.
- صورة الدورة النسائية، وبطاقة التعريف (تختلف مؤهلاتها عن صفحة «من نحن»).
- مقطع شرح التسجيل (يظهر فيه اسم سيدة ودورة منتهية).

## النشر
الموقع ملفات ثابتة متوافقة مع GitHub Pages (يوجد `.nojekyll`).

## فرع النشر المعتمد (الوحيد)
- **الفرع المعتمد للنشر:** `claude/magical-carson-ia2zrx`. موقع GitHub Pages يُبنى منه، وكل التعديلات تُرفع عليه مباشرة.
- لا تُنشأ فروع عمل أخرى للموقع. أي فرع مكرر يُحذف فوراً.
- بعد أي تعديل في `scripts/build.py` أو `assets/` شغّل `python3 scripts/build.py` قبل الرفع، حتى تكون صفحات HTML محدّثة.
- الرابط المنشور: https://msjtr.github.io/-oday-alhamzani-training-consulting/
