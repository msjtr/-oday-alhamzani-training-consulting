#!/usr/bin/env python3
"""يولّد صفحات الموقع الكاملة (HTML) من قالب واحد مشترك.

الاستخدام:  python3 scripts/build.py
الناتج:      index.html, about.html, services.html, media.html,
             files.html, evaluations.html, contact.html, manifest.webmanifest
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent

NAV = [
    ("index.html", "الرئيسية", "home", "index"),
    ("about.html", "من نحن", "target", "about"),
    ("services.html", "الخدمات والبرامج", "book", "services"),
    ("media.html", "الصور والفيديو", "play", "media"),
    ("files.html", "مكتبة الملفات", "file", "files"),
    ("evaluations.html", "تقييم العملاء", "star", "evaluations"),
    ("contact.html", "مركز التواصل", "chat", "contact"),
]

BOTTOM = [
    ("index.html", "الرئيسية", "home", "index"),
    ("services.html", "البرامج", "book", "services"),
    ("evaluations.html", "التقييم", "star", "evaluations"),
    ("contact.html", "تواصل", "chat", "contact"),
]


def icon(name, cls="icon"):
    return f'<img class="{cls}" src="assets/icons/{name}.png" alt="" width="240" height="240" loading="lazy">'


def head(title, desc):
    return f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title} | عدي الهمزاني للتدريب والتطوير</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#0b2d55">
<meta property="og:title" content="{title} | عدي بن سعيد الهمزاني — مدرب ومستشار">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="assets/logo/logo-480.png">
<meta property="og:locale" content="ar_SA">
<link rel="icon" href="assets/logo/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="assets/logo/apple-touch-icon.png">
<link rel="manifest" href="manifest.webmanifest">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Tajawal:wght@400;500;700;800&display=swap" rel="stylesheet">
<script>document.documentElement.classList.add("js");</script>
<link rel="stylesheet" href="assets/css/style.css">
<link rel="stylesheet" href="assets/css/motion.css">
<link rel="stylesheet" href="assets/css/sections.css">
</head>
"""


CURRENT = ' aria-current="page"'


def shell(active, page_title, body):
    nav_items = "\n".join(
        '        <li style="--i:{}"><a href="{}"{}>{}<span>{}</span></a></li>'.format(
            i, href, CURRENT if key == active else "", icon(ic, "icon-sm"), label)
        for i, (href, label, ic, key) in enumerate(NAV)
    )
    bottom_items = "\n".join(
        '  <a href="{}"{}><img src="assets/icons/{}.png" alt="" width="24" height="24">{}</a>'.format(
            href, CURRENT if key == active else "", ic, label)
        for href, label, ic, key in BOTTOM
    )
    return f"""<body>
<div class="splash" id="splash" aria-hidden="true">
  <div class="splash-panel l"></div>
  <div class="splash-panel r"></div>
  <div class="splash-inner">
    <img class="splash-logo" src="assets/logo/logo.png" alt="" width="953" height="452">
    <span class="splash-line"></span>
    <span class="splash-hi">أهلاً بك</span>
  </div>
</div>
<a class="skip-link" href="#main">تخطي إلى المحتوى</a>

<header class="topbar">
  <a href="index.html" aria-label="الرئيسية"><img src="assets/logo/logo-240.png" alt="عدي الهمزاني للتدريب والتطوير" width="240" height="114"></a>
  <button class="menu-btn" type="button" aria-controls="drawer" aria-expanded="false" aria-label="فتح القائمة"><span class="bars" aria-hidden="true"></span>القائمة</button>
</header>
<div class="scrim" aria-hidden="true"></div>

<aside class="sidebar" id="drawer" aria-label="القائمة الرئيسية">
  <div class="drawer-head"><button class="drawer-close" type="button">إغلاق ✕</button></div>
  <a class="brand" href="index.html"><img src="assets/logo/logo-240.png" alt="عدي الهمزاني للتدريب والتطوير" width="240" height="114"></a>
  <nav aria-label="التنقل الرئيسي">
    <ul class="nav-list">
{nav_items}
    </ul>
  </nav>
</aside>

<main id="main" class="main">
  <div class="container">
{body}
  </div>
  <footer class="site-footer">
    <div class="footer-brand">
      <strong>عدي الهمزاني للتدريب والتطوير</strong>
      <span>© 2026 جميع الحقوق محفوظة</span>
    </div>
    <nav class="footer-social" aria-label="حسابات عدي الهمزاني">
      <a href="https://x.com/adyhmzany" target="_blank" rel="noopener">منصة X</a>
      <a href="https://t.me/Adysaid4" target="_blank" rel="noopener">تيليجرام</a>
      <span>يوتيوب: قناة «عدي سعيد الهمزاني»</span>
    </nav>
    <div class="footer-dev">
      <span>تصميم وتطوير وتشغيل</span>
      <a href="#" data-terra-link>منصة تيرا للخدمات المتكاملة</a>
    </div>
  </footer>
</main>

<nav class="bottomnav" aria-label="التنقل السريع">
{bottom_items}
</nav>

<script src="assets/js/config.js"></script>
<script src="assets/js/main.js"></script>
<script src="assets/js/motion.js"></script>
</body>
</html>
"""


def page(filename, active, title, desc, body):
    html = head(title, desc) + shell(active, title, body)
    (ROOT / filename).write_text(html, encoding="utf-8")


def page_head(eyebrow, h1, lead):
    return f"""    <header class="pg-hero">
      <div class="pg-hero-text">
        <span class="eyebrow">{eyebrow}</span>
        <h1>{h1}</h1>
        <p>{lead}</p>
      </div>
      <span class="pg-hero-mark" aria-hidden="true"><img src="assets/logo/emblem-192.png" alt="" width="192" height="192"></span>
    </header>"""


def stars_field(label, name, hint_id):
    return f"""        <div class="field">
          <span class="label" id="{hint_id}">{label}</span>
          <div class="stars" role="radiogroup" aria-labelledby="{hint_id}" data-required>
            <button class="star-btn" type="button" data-value="1" aria-label="1 من 5" aria-pressed="false">★</button>
            <button class="star-btn" type="button" data-value="2" aria-label="2 من 5" aria-pressed="false">★</button>
            <button class="star-btn" type="button" data-value="3" aria-label="3 من 5" aria-pressed="false">★</button>
            <button class="star-btn" type="button" data-value="4" aria-label="4 من 5" aria-pressed="false">★</button>
            <button class="star-btn" type="button" data-value="5" aria-label="5 من 5" aria-pressed="false">★</button>
            <input type="hidden" name="{name}" value="">
          </div>
          <span class="star-label">اختر التقييم</span>
          <p class="field-error" hidden>يرجى اختيار التقييم.</p>
        </div>"""


# ---------------------------------------------------------------- Home
HOME = f"""    <section class="hero hero-home" aria-labelledby="hero-title">
      <div class="hero-text">
        <span class="eyebrow">مدرب معتمد ومستشار</span>
        <h1 id="hero-title">عدي بن سعيد <span class="hv-accent">الهمزاني</span></h1>
        <p class="hv-lead">خبير في المجال الإداري والقانوني والاجتماعي، يقدّم البرامج التدريبية المتخصصة والحقائب المصممة حسب احتياج كل جهة.</p>
        <div class="cta-row">
          <a class="btn btn-gold" href="about.html">تعرّف على مسيرته</a>
          <a class="btn btn-outline-light" href="services.html">استعرض البرامج</a>
        </div>
        <ul class="hv-tags" aria-label="مجالات التخصص">
          <li>الإدارة</li><li>القانون</li><li>التنمية الاجتماعية</li><li>التطوع المؤسسي</li>
        </ul>
      </div>
      <div class="hero-portrait">
        <span class="float-icon fi-1"><img src="assets/icons/book.png" alt=""></span>
        <span class="float-icon fi-2"><img src="assets/icons/trophy.png" alt=""></span>
        <span class="float-icon fi-3"><img src="assets/icons/star.png" alt=""></span>
        <span class="float-icon fi-4"><img src="assets/icons/calendar.png" alt=""></span>
        <div class="portrait-ring"><img src="assets/img/trainer-portrait.png" alt="عدي بن سعيد الهمزاني" width="720" height="720"></div>
      </div>
    </section>

    <section class="kpi-band" aria-label="أرقام من المسيرة">
      <div class="kpi"><strong data-count="84" data-prefix="+">+84</strong><span>برنامج تدريبي مختص</span></div>
      <div class="kpi"><strong data-count="35">35</strong><span>جهة في التميز التطوعي</span></div>
      <div class="kpi"><strong data-count="10987.5" data-decimals="1">10987.5</strong><span>ساعة تطوعية</span></div>
      <div class="kpi"><strong data-count="2023" data-plain="1">2023</strong><span>جائزة التميز البيني</span></div>
    </section>

    <div class="hv-head">
      <div>
        <span class="hv-kicker">المستجدات</span>
        <h2 class="section-title">آخر الإنجازات والفعاليات</h2>
      </div>
      <a class="hv-more" href="about.html#achievements">كل الإنجازات ←</a>
    </div>
    <section class="news" aria-label="آخر المستجدات">
      <a class="news-card news-feature" href="about.html#achievements">
        <span class="news-tag">تكريم</span>
        <h3>جائزة الأمير عبدالعزيز بن سعد للتميز البيني</h3>
        <p>الفوز بالجائزة عام 2023، إضافة إلى جائزة التميز التطوعي 2022 لدى 35 جهة.</p>
        <span class="news-go">اقرأ التفاصيل ←</span>
      </a>
      <a class="news-card" href="media.html">
        <span class="news-tag">فعالية</span>
        <h3>ورشة تأهيل الكوادر — بريدة</h3>
        <p>ورشة تدريبية بمشاركة متدربين من عدة جهات.</p>
        <span class="news-go">شاهد الصور ←</span>
      </a>
      <a class="news-card" href="media.html">
        <span class="news-tag">فعالية</span>
        <h3>مؤتمر القيادة — الرياض</h3>
        <p>كلمة المدرب في منصة مؤتمر القيادة.</p>
        <span class="news-go">شاهد الصور ←</span>
      </a>
    </section>

    <div class="hv-head">
      <div>
        <span class="hv-kicker">من الميدان</span>
        <h2 class="section-title">صور وفيديو من الفعاليات</h2>
      </div>
      <a class="hv-more" href="media.html">المعرض الكامل ←</a>
    </div>
    <section class="mosaic" aria-label="معرض مختصر">
      <a class="mo mo-video" href="media.html">
        <img src="assets/img/stage-speaker.jpg" alt="المدرب عدي الهمزاني يقدم كلمة على المسرح" width="1000" height="667" loading="lazy">
        <span class="mo-play" aria-hidden="true"></span>
        <span class="mo-cap">كلمة المدرب في ملتقى التطوير المهني</span>
      </a>
      <a class="mo" href="media.html">
        <img src="assets/img/meeting-room.jpg" alt="ورشة تأهيل الكوادر في بريدة" width="1376" height="768" loading="lazy">
        <span class="mo-cap">ورشة تأهيل الكوادر — بريدة</span>
      </a>
    </section>

    <div class="hv-head">
      <div>
        <span class="hv-kicker">البرامج</span>
        <h2 class="section-title">ماذا نقدّم؟</h2>
      </div>
      <a class="hv-more" href="services.html">كل البرامج ←</a>
    </div>
    <section class="svc-grid" aria-label="الخدمات">
      <a class="svc" href="services.html#plant">
        {icon("book", "svc-ico")}
        <h3>تنمية الغطاء النباتي والاستدامة</h3>
        <small>15 ساعة • حضوري / ميداني</small>
      </a>
      <a class="svc" href="services.html#leadership">
        {icon("trophy", "svc-ico")}
        <h3>القيادة التنفيذية وبناء الفرق</h3>
        <small>10 ساعات • قيادات وإدارات</small>
      </a>
      <a class="svc" href="services.html#kits">
        {icon("file", "svc-ico")}
        <h3>إعداد وتصميم الحقائب التدريبية</h3>
        <small>خدمة مخصصة للجهات والشركات</small>
      </a>
    </section>

    <div class="hv-head">
      <div>
        <span class="hv-kicker">آراء المتدربين</span>
        <h2 class="section-title">ماذا قالوا عن البرامج؟</h2>
      </div>
      <a class="hv-more" href="evaluations.html">شارك تقييمك ←</a>
    </div>
    <section class="quotes" aria-label="آراء المتدربين">
      <figure class="qt"><blockquote>دورة تطبيقية ثرية، وأسلوب عدي في التبسيط وإشراك المتدربين ممتاز.</blockquote></figure>
      <figure class="qt"><blockquote>استفدنا كثيراً من المحاور العملية ودراسة الحالات الواقعية.</blockquote></figure>
    </section>

    <h2 class="section-title">منهجيتي في العمل</h2>
    <ol class="hv-steps" aria-label="مراحل العمل">
      <li class="hv-step"><span class="hv-step-n">١</span><div><h3>تشخيص الاحتياج</h3><p>نبدأ بفهم الواقع ومعرفة الفجوة قبل تصميم أي برنامج.</p></div></li>
      <li class="hv-step"><span class="hv-step-n">٢</span><div><h3>تصميم الحقيبة</h3><p>حقيبة تدريبية مصممة حسب احتياج كل جهة وفئة مستهدفة.</p></div></li>
      <li class="hv-step"><span class="hv-step-n">٣</span><div><h3>التنفيذ التفاعلي</h3><p>تعلّم بالتطبيق والحوار والتجارب العملية، بعيداً عن المحاضرات الجامدة.</p></div></li>
      <li class="hv-step"><span class="hv-step-n">٤</span><div><h3>قياس الأثر</h3><p>نقيس ما تغيّر بعد التدريب، ونتابع النتائج مع الجهة المستفيدة.</p></div></li>
    </ol>

    <section class="hv-quote" aria-label="تواصل">
      <div>
        <p class="hv-quote-text">«الأثر الحقيقي هو المقياس الوحيد لنجاح أي تدريب.»</p>
        <span class="hv-quote-by">عدي الهمزاني</span>
      </div>
      <a class="btn btn-navy" href="contact.html">تواصل معنا</a>
    </section>
"""
page("index.html", "index", "الرئيسية", "عدي بن سعيد الهمزاني — مدرب ومستشار للتدريب والتطوير. برامج تدريبية متخصصة وحقائب احترافية للقيادات والفرق.", HOME)


# ---------------------------------------------------------------- About
ABOUT = f"""{page_head("من نحن", "عدي بن سعيد الهمزاني", "مدرب معتمد ومستشار، خبير في المجال الإداري والقانوني والاجتماعي.")}

    <section class="card about-intro">
      <p class="lead-big">خلف كل برنامج تدريبي فكرة بسيطة: الإنسان حين يُمكَّن بالمعرفة والمهارة يصنع الأثر. يقدّم عدي بن سعيد الهمزاني تجربة تدريبية تجمع بين الخبرة الأكاديمية والميدانية، وشغف حقيقي بتطوير القيادات والكوادر، عبر برامج مصممة بعناية لتكون قابلة للتطبيق من اليوم الأول.</p>
    </section>

    <section class="grid grid-2" style="margin-top:16px">
      <article class="card card-accent-gold">
        <div class="card-head">{icon("target")}<h3>الرؤية</h3></div>
        <p>أن نكون الخيار التدريبي والاستشاري الأول في بناء القدرات وصناعة الأثر المؤسسي المستدام.</p>
      </article>
      <article class="card card-accent-navy">
        <div class="card-head">{icon("book")}<h3>الرسالة</h3></div>
        <p>تمكين الأفراد والمنظمات عبر حقائب تدريبية احترافية، وأساليب تفاعلية حديثة، وشراكة فاعلة مع الجهات لتحقيق نتائج ملموسة.</p>
      </article>
    </section>

    <h2 class="section-title" id="goals">أهدافه</h2>
    <section class="goals">
      <article class="goal">{icon("target")}<span class="goal-n">٠١</span><h3>تمكين القيادات</h3><p>تزويد القيادات والكوادر بمهارات إدارية وقيادية تُطبَّق في العمل اليومي.</p></article>
      <article class="goal">{icon("home")}<span class="goal-n">٠٢</span><h3>ثقافة التطوع</h3><p>نشر ثقافة التطوع والمسؤولية المجتمعية داخل المؤسسات والمجتمع.</p></article>
      <article class="goal">{icon("star")}<span class="goal-n">٠٣</span><h3>أثر قابل للقياس</h3><p>تقديم استشارات تنموية تقيس الأثر وتبني نتائج مستدامة.</p></article>
      <article class="goal">{icon("book")}<span class="goal-n">٠٤</span><h3>محتوى يواكب الواقع</h3><p>تطوير حقائب تدريبية عربية تواكب احتياج سوق العمل المحلي.</p></article>
    </section>

    <h2 class="section-title" id="method">منهجيتي في التدريب</h2>
    <section class="method">
      <article class="method-step"><span class="method-n">١</span><h3>تشخيص الاحتياج</h3><p>نبدأ بفهم الواقع ومعرفة الفجوة قبل تصميم أي برنامج.</p></article>
      <article class="method-step"><span class="method-n">٢</span><h3>تصميم الحقيبة</h3><p>حقيبة تدريبية مصممة حسب احتياج كل جهة وفئة مستهدفة.</p></article>
      <article class="method-step"><span class="method-n">٣</span><h3>التنفيذ التفاعلي</h3><p>تعلّم بالتطبيق والحوار والتجارب العملية، بعيداً عن المحاضرات الجامدة.</p></article>
      <article class="method-step"><span class="method-n">٤</span><h3>قياس الأثر</h3><p>نقيس ما تغيّر بعد التدريب، ونتابع النتائج مع الجهة المستفيدة.</p></article>
    </section>
    <blockquote class="pull-quote"><p>الأثر الحقيقي هو المقياس الوحيد لنجاح أي تدريب.</p></blockquote>

    <h2 class="section-title" id="duties">الأدوار والمهام</h2>
    <section class="duties">
      <article class="duty"><span class="duty-n">1</span><div><h3>إدارة الأعمال الإدارية والأكاديمية</h3><p>إدارة كلية الشريعة والقانون بجامعة حائل.</p></div></article>
      <article class="duty"><span class="duty-n">2</span><div><h3>التدريب والتطوير المؤسسي</h3><p>المشاركة كمدرب في البورد الدولي لعمادة الجودة والتطوير بجامعة حائل.</p></div></article>
      <article class="duty"><span class="duty-n">3</span><div><h3>التطوير الإداري</h3><p>رئاسة وحدة التطوير الإداري، وتطوير الإجراءات والأدوات الإدارية.</p></div></article>
      <article class="duty"><span class="duty-n">4</span><div><h3>الاستشارة الاجتماعية</h3><p>تيسير جلسات الاستشارة الاجتماعية وتوجيه المستفيدين.</p></div></article>
      <article class="duty"><span class="duty-n">5</span><div><h3>التنمية وتقييم الأثر</h3><p>خبرة في تصميم برامج التنمية وتقييم أثرها على المستفيدين.</p></div></article>
      <article class="duty"><span class="duty-n">6</span><div><h3>التطوع المؤسسي</h3><p>تأسيس وحدات التطوع في المنظمات، بالتعاون مع جامعة الملك فهد للبترول والمعادن.</p></div></article>
    </section>
    <section class="skills-panel" aria-labelledby="skills-h">
      <h3 class="sub-title" id="skills-h">المهارات</h3>
      <ul class="skill-grid">
        <li class="skill">إدارة الوقت</li><li class="skill">العمل مع الفريق</li><li class="skill">مهارات التواصل</li><li class="skill">حل المشكلات</li><li class="skill">استخدام الحاسب الآلي</li><li class="skill">برامج الأوفيس</li><li class="skill">إعداد التقارير</li>
      </ul>
    </section>

    <h2 class="section-title" id="timeline">خط سير المسيرة</h2>

    <h3 class="sub-title">المؤهلات الأكاديمية</h3>
    <ol class="timeline">
      <li class="tl-item"><span class="tl-year">1417هـ</span><div><h4>بكالوريوس دعوة وإعلام (تربوي)</h4><p>جامعة الإمام محمد بن سعود الإسلامية</p></div></li>
      <li class="tl-item"><span class="tl-year">1432هـ</span><div><h4>ماجستير إدارة أعمال</h4><p>جامعة الملك عبدالعزيز</p></div></li>
      <li class="tl-item"><span class="tl-year">1440هـ</span><div><h4>دبلوم عالٍ في المحاماة</h4><p>جامعة حائل، ممتاز مع مرتبة الشرف الثانية</p></div></li>
      <li class="tl-item"><span class="tl-year">1445هـ</span><div><h4>ماجستير قانون</h4><p>جامعة حائل، كلية الشريعة والقانون، ممتاز مع مرتبة الشرف الأولى</p></div></li>
      <li class="tl-item"><span class="tl-year">1445–1446هـ</span><div><h4>خريج الزمالة السعودية للاستشارات الاجتماعية</h4><p>جامعة الملك سعود</p></div></li>
      <li class="tl-item"><span class="tl-year">1446هـ</span><div><h4>دكتوراه إدارة أعمال (باحث)</h4><p>القاهرة</p></div></li>
    </ol>

    <h3 class="sub-title">الخبرات المهنية</h3>
    <ol class="timeline">
      <li class="tl-item"><span class="tl-year">خبرة</span><div><h4>مدير إدارة كلية الشريعة والقانون</h4><p>جامعة حائل</p></div></li>
      <li class="tl-item"><span class="tl-year">خبرة</span><div><h4>المدرب المشارك في البورد الدولي لعمادة الجودة والتطوير</h4><p>جامعة حائل</p></div></li>
      <li class="tl-item"><span class="tl-year">خبرة</span><div><h4>رئيس وحدة التطوير الإداري</h4><p>الهيئة</p></div></li>
      <li class="tl-item"><span class="tl-year">خبرة</span><div><h4>ميسّر الاستشارة الاجتماعية</h4><p>المركز الوطني غير الربحي</p></div></li>
      <li class="tl-item"><span class="tl-year">خبرة</span><div><h4>خبير التنمية وتقييم الأثر</h4><p>المركز الوطني، من الجامعة الكندية</p></div></li>
      <li class="tl-item"><span class="tl-year">خبرة</span><div><h4>مستشار إدامة لتأسيس وحدات التطوع في المنظمات</h4><p>جامعة الملك فهد للبترول والمعادن</p></div></li>
      <li class="tl-item"><span class="tl-year">خبرة</span><div><h4>مستشار تدريبي لدى المراكز التدريبية</h4><p>حائل</p></div></li>
      <li class="tl-item"><span class="tl-year">6 سنوات</span><div><h4>عضو مجلس بلدي حائل</h4><p>الفائز الأول بالانتخابات</p></div></li>
      <li class="tl-item"><span class="tl-year">25 سنة</span><div><h4>إمام وخطيب جامع السيف بصباية</h4><p>سابقاً</p></div></li>
      <li class="tl-item"><span class="tl-year">4 سنوات</span><div><h4>التدريس</h4><p>مجال التدريس</p></div></li>
    </ol>

    <h3 class="sub-title">الاعتمادات التدريبية</h3>
    <div class="grid grid-2 cred-grid">
      <div class="cred"><span class="cred-dot"></span><div><h4>مدرب معتمد لتنمية السياحة</h4><p>الهيئة العليا للسياحة، المشروع الوطني</p></div></div>
      <div class="cred"><span class="cred-dot"></span><div><h4>مدرب مدربين معتمد</h4><p>مركز صناعة السياحة</p></div></div>
      <div class="cred"><span class="cred-dot"></span><div><h4>مدرب مدربين معتمد</h4><p>المؤسسة العامة للتعليم الفني والتدريب المهني</p></div></div>
      <div class="cred"><span class="cred-dot"></span><div><h4>مدرب معتمد للمسؤولية المجتمعية للمؤسسات</h4><p>الرخصة الدولية للمسؤولية الاجتماعية</p></div></div>
      <div class="cred"><span class="cred-dot"></span><div><h4>أخصائي موارد بشرية</h4><p>معهد الإدارة العامة بالرياض، ممتاز</p></div></div>
    </div>

    <h2 class="section-title" id="achievements">الإنجازات</h2>
    <h2 class="section-title" id="events">مشاركات ومناسبات</h2>
    <ol class="timeline">
      <li class="tl-item"><span class="tl-year">نوفمبر 2026</span><div><h4>لقاء «ما لا تقوله الكتب» ضمن برنامج كنز الحكمة</h4><p>جمعية اعتبار · <a href="https://x.com/adyhmzany/status/2121186065109135727" target="_blank" rel="noopener">رابط المنشور</a></p></div></li>
      <li class="tl-item"><span class="tl-year">أكتوبر 2026</span><div><h4>تكريم 60 مدرباً أتموا دورة تدريب المدربين TOT بقيادة عدي</h4><p>جمعية حائل للتنمية البشرية · <a href="https://x.com/humanhail1/status/2105939030609166756" target="_blank" rel="noopener">رابط المنشور</a></p></div></li>
      <li class="tl-item"><span class="tl-year">أبريل 2026</span><div><h4>ورشة الصحة والسلامة المهنية</h4><p>جمعية نشاط · <a href="https://x.com/nashatt23/status/2049068578511405215" target="_blank" rel="noopener">رابط المنشور</a></p></div></li>
      <li class="tl-item"><span class="tl-year">ديسمبر 2025</span><div><h4>دورة الاستثمار الاجتماعي</h4><p>مع فرع وزارة الموارد البشرية وغرفة حائل · <a href="https://x.com/adyhmzany/status/1999235317304283319" target="_blank" rel="noopener">رابط المنشور</a></p></div></li>
      <li class="tl-item"><span class="tl-year">سبتمبر 2025</span><div><h4>ورشة «التطوع الوطني وصناعة المبادرات»</h4><p>هيئة المكتبات · بيت الثقافة بحائل · <a href="https://sldp.moc.gov.sa/ar-SA/EventListing/EventDetail?id=238446&amp;libraryId=%7BF89CD406-D755-42BF-A62E-9687E0C7041A%7D" target="_blank" rel="noopener">تفاصيل الفعالية</a></p></div></li>
      <li class="tl-item"><span class="tl-year">مايو 2024</span><div><h4>ماجستير القانون بامتياز مع مرتبة الشرف الأولى</h4><p>جامعة حائل · <a href="https://x.com/adyhmzany/status/1793571120987459786" target="_blank" rel="noopener">رابط المنشور</a></p></div></li>
    </ol>

    <section class="achv-band">
      <div class="achv-grid">
        <article class="achv-item"><span class="achv-num" data-count="84" data-prefix="+">+84</span><h3>برنامج تدريبي</h3><p>برامج تدريبية متخصصة في مجالات متعددة.</p></article>
        <article class="achv-item"><span class="achv-num" data-count="2022" data-plain="1">2022</span><h3>جائزة التميز التطوعي</h3><p>لدى 35 جهة، بإجمالي 10,987.5 ساعة تطوعية.</p></article>
        <article class="achv-item"><span class="achv-num" data-count="2023" data-plain="1">2023</span><h3>جائزة الأمير عبدالعزيز بن سعد للتميز البيني</h3><p>الفوز بالجائزة.</p></article>
        <article class="achv-item"><span class="achv-num">✦</span><h3>وسام الزمالة السعودية للاستشارات الاجتماعية</h3><p>إتمام الزمالة من جامعة الملك سعود.</p></article>
      </div>
    </section>
"""
page("about.html", "about", "من نحن", "بيت خبرة تدريبي واستشاري يقوده المدرب عدي بن سعيد الهمزاني، متخصص في البرامج التدريبية النوعية وتصميم الحقائب الاحترافية.", ABOUT)


# ---------------------------------------------------------------- Services
SERVICES_TABS = [("all", "جميع الخدمات"), ("training", "البرامج التدريبية"), ("kits", "تصميم الحقائب"), ("consulting", "الاستشارات المؤسسية")]
tabs_html = "\n".join(
    f'        <button class="tab" type="button" role="tab" data-filter="{k}" aria-selected="{"true" if k == "all" else "false"}">{v}</button>'
    for k, v in SERVICES_TABS
)

SERVICE_ITEMS = [
    ("plant", "training", "book", "تنمية الغطاء النباتي والاستدامة", "15 ساعة • حضوري / ميداني"),
    ("leadership", "training", "trophy", "القيادة التنفيذية وبناء الفرق", "10 ساعات • قيادات وإدارات"),
    ("kits", "kits", "file", "إعداد وتصميم الحقائب التدريبية", "خدمة مخصصة للجهات والشركات"),
]
items_html = "\n".join(
    f"""          <button class="list-item" type="button" data-service-item="{sid}" data-cat="{cat}" aria-pressed="false">
            {icon(ic, "icon-sm")}
            <span class="li-body"><span class="li-title">{title}</span><small>{meta}</small></span>
          </button>"""
    for sid, cat, ic, title, meta in SERVICE_ITEMS
)

SERVICE_DETAILS = {
    "plant": ("تنمية الغطاء النباتي: برنامج تطبيقي", "15 ساعة • حضوري / ميداني • برنامج تدريبي",
              "يؤهل الكوادر لإدارة مشاريع التشجير والمحافظة على البيئة وفق المعايير الوطنية.",
              ["أساسيات الغطاء النباتي والتنوع البيئي", "إدارة الموارد المائية والتربة المستدامة", "تطبيقات ميدانية ودراسة حالات واقعية"]),
    "leadership": ("القيادة التنفيذية وبناء الفرق", "10 ساعات • قيادات وإدارات • برنامج تدريبي",
                   "تأهيل القيادات لإدارة الفرق واتخاذ القرار وتحقيق مستهدفات العمل.",
                   ["إدارة الفرق وتحفيز الأداء", "اتخاذ القرار وحل المشكلات", "ترجمة الأهداف إلى مستهدفات قابلة للقياس"]),
    "kits": ("إعداد وتصميم الحقائب التدريبية", "خدمة مخصصة للجهات والشركات",
             "إعداد حقائب تدريبية متكاملة ومخصصة حسب احتياج كل جهة.",
             ["تحليل الاحتياج التدريبي وأهداف الجهة", "تصميم المحاور والمواد والتقييم", "تسليم الحقيبة مع دليل المدرب والمتدرب"]),
}


def service_detail(sid):
    title, meta, desc, bullets = SERVICE_DETAILS[sid]
    lis = "".join(f"<li>{b}</li>" for b in bullets)
    cta = (f'<a class="btn btn-gold" href="contact.html?service={sid}">اطلب تنفيذ البرنامج</a>'
           if sid != "kits" else
           f'<a class="btn btn-gold" href="contact.html?service={sid}">طلب الخدمة</a>')
    return f"""        <article class="card service-detail" data-service-detail="{sid}" id="{sid}" hidden>
          <h2>{title}</h2>
          <p class="meta">{meta}</p>
          <p>{desc}</p>
          <ul class="bullets">{lis}</ul>
          <div class="card-foot">
            {cta}
            <a class="btn btn-navy" href="files.html">تحميل البروشور</a>
          </div>
        </article>"""


SERVICES = f"""{page_head("الخدمات والبرامج", "الخدمات والبرامج", "برامج تدريبية متخصصة وحقائب احترافية، تُنفَّذ حضورياً وميدانياً وفق احتياج كل جهة.")}

    <div class="tabs" role="tablist" aria-label="تصفية الخدمات" data-scope="services">
{tabs_html}
    </div>

    <section class="split">
      <div>
{items_html}
        <p class="empty" data-empty="services" hidden>لا توجد خدمات في هذا التصنيف حالياً. تواصل معنا لمعرفة الخدمات المتاحة.</p>
      </div>
      <div class="sticky-panel">
{service_detail("plant")}
{service_detail("leadership")}
{service_detail("kits")}
      </div>
    </section>
"""
page("services.html", "services", "الخدمات والبرامج", "برامج تنمية الغطاء النباتي والقيادة التنفيذية، وإعداد وتصميم الحقائب التدريبية للجهات والشركات.", SERVICES)


# ---------------------------------------------------------------- Media
GALLERY = [
    ("assets/img/meeting-room.jpg", "ورشة تأهيل الكوادر — بريدة", "ورشة تدريبية لتأهيل الكوادر بمشاركة متدربين من الجهات"),
    ("assets/img/stage-speaker.jpg", "مؤتمر القيادة — الرياض", "المدرب يقدم كلمة على منصة مؤتمر القيادة"),
]
gallery_html = "\n".join(
    f"""      <figure>
        <button class="thumb" type="button" data-lightbox="{src}" data-caption="{cap}" data-alt="{alt}" aria-label="تكبير: {cap}">
          <img src="{src}" alt="{alt}" width="1376" height="768" loading="lazy">
        </button>
        <figcaption>{cap}</figcaption>
      </figure>"""
    for src, cap, alt in GALLERY
)

MEDIA = f"""{page_head("الوسائط", "الصور والفيديو", "مقتطفات من كلمات المدرب وورش العمل والفعاليات الميدانية.")}

    <h2 class="section-title">الفيديو</h2>
    <section class="split">
      <div class="card" style="padding:12px">
        <div class="video-stage" data-src="" data-poster="assets/img/stage-speaker.jpg">
          <img class="poster" src="assets/img/stage-speaker.jpg" alt="المدرب عدي الهمزاني يقدم كلمة على المسرح" width="1000" height="667">
          <button class="play-overlay" type="button" aria-label="تشغيل الفيديو: كلمة المدرب في ملتقى التطوير المهني">
            <span class="play-btn" aria-hidden="true"></span>
          </button>
        </div>
        <h3 style="margin:12px 4px 2px;font-size:18px">كلمة المدرب في ملتقى التطوير المهني</h3>
        <p class="video-note" aria-live="polite"></p>
      </div>
      <div class="pl-list">
        <div class="card pl-item" style="margin-bottom:12px"><h3 style="font-size:17px">كلمة ملتقى التطوير المهني — الرياض <small class="muted">(04:20)</small></h3></div>
        <div class="card pl-item" style="margin-bottom:12px"><h3 style="font-size:17px">مقتطفات ورشة القيادة التنفيذية — القصيم <small class="muted">(02:45)</small></h3></div>
        <div class="card pl-item"><h3 style="font-size:17px">لقاء تعريفي عن الحقائب التخصصية <small class="muted">(06:10)</small></h3></div>
      </div>
    </section>

    <h2 class="section-title">فيديوهات على يوتيوب</h2>
    <section class="yt-list">
      <a class="card yt-item" href="https://youtu.be/EGMaTxNJb2Q" target="_blank" rel="noopener"><strong>جانب من مداخلة الأستاذ عدي الهمزاني للحديث عن جهود المتطوعين بمنطقة حائل</strong><span>مشاهدة على يوتيوب ←</span></a>
      <a class="card yt-item" href="https://youtu.be/A-2FyJjQt3Y" target="_blank" rel="noopener"><strong>مشاركة أبناء الوطن لإنجاح الحملة الوطنية للحرب على المخدرات</strong><small>3:08</small><span>مشاهدة على يوتيوب ←</span></a>
    </section>

    <h2 class="section-title">معرض الصور والفعاليات الميدانية</h2>
    <section class="gallery">
{gallery_html}
      <figure>
        <div class="soon">{icon("camera", "icon-sm")}<span>المزيد من الصور قريباً</span></div>
        <figcaption>برنامج الغطاء النباتي الميداني</figcaption>
      </figure>
    </section>
"""
page("media.html", "media", "الصور والفيديو", "فيديوهات ومعرض صور لورش العمل والفعاليات والمؤتمرات التي شارك فيها المدرب عدي الهمزاني.", MEDIA)


# ---------------------------------------------------------------- Files
FILE_ITEMS = [
    ("cv", "file", "الملف التعريفي والسيرة الذاتية للمدرب المستشار (CV)", "نبذة مهنية شاملة والاعتمادات • 12 صفحة • 2.4 ميجابايت", "assets/files/cv-odai-alhamzani.pdf"),
    ("guides", "book", "دليل الحقائب التدريبية والخدمات الاستشارية 2026", "يشمل 14 حقيبة تدريبية بمحاورها • 3.1 ميجابايت", "assets/files/training-catalog-2026.pdf"),
    ("thanks", "trophy", "ملف الإنجازات وخطابات الشكر الرسمية", "توثيق الشهادات التقديرية من الجهات • 4.0 ميجابايت", "assets/files/thanks-letters.pdf"),
]
files_tabs = [("all", "جميع الملفات"), ("cv", "السيرة والاعتمادات"), ("guides", "أدلة الحقائب"), ("thanks", "خطابات الشكر")]
files_tabs_html = "\n".join(
    f'      <button class="tab" type="button" role="tab" data-filter="{k}" aria-selected="{"true" if k == "all" else "false"}">{v}</button>'
    for k, v in files_tabs
)
files_html = "\n".join(
    f"""    <article class="file-row" data-file-item data-cat="{cat}">
      {icon(ic)}
      <div>
        <h3>{title}</h3>
        <p class="meta">{meta}</p>
      </div>
      <div class="file-actions">
        <a class="btn btn-navy btn-sm" href="{src}" target="_blank" rel="noopener">معاينة</a>
        <a class="btn btn-gold btn-sm" href="{src}" download>تحميل PDF</a>
      </div>
    </article>"""
    for cat, ic, title, meta, src in FILE_ITEMS
)

FILES = f"""{page_head("مكتبة الملفات", "مكتبة الملفات", "السيرة الذاتية وأدلة الحقائب وخطابات الشكر، للمعاينة أو التحميل بصيغة PDF.")}

    <div class="tabs" role="tablist" aria-label="تصفية الملفات" data-scope="files">
{files_tabs_html}
    </div>

{files_html}
    <p class="empty" data-empty="files" hidden>لا توجد ملفات في هذا التصنيف حالياً.</p>
"""
page("files.html", "files", "مكتبة الملفات", "تحميل السيرة الذاتية وأدلة الحقائب التدريبية وخطابات الشكر بصيغة PDF.", FILES)


# ---------------------------------------------------------------- Evaluations
EVAL = f"""{page_head("تقييم العملاء", "تقييم العملاء للمدرب والدورات", "رأيك يصنع الفرق — شاركنا تقييمك لنواصل تطوير برامجنا وخدماتنا.")}

    <section class="split">
      <form class="card form" data-form="evaluation" novalidate>
        <h2 style="font-size:22px">قيّم المدرب والدورة التي حضرتها</h2>
        <div class="field">
          <label for="client_name">الاسم الكامل (اختياري) والجهة</label>
          <input id="client_name" name="client_name" type="text" maxlength="120" autocomplete="name" placeholder="مثال: أحمد السالم — جهة العمل">
        </div>
        <div class="field">
          <label for="course">الدورة التي حضرتها</label>
          <select id="course" name="course" required>
            <option value="" disabled selected>اختر الدورة</option>
            <option value="plant">تنمية الغطاء النباتي</option>
            <option value="leadership">القيادة التنفيذية وبناء الفرق</option>
            <option value="kits">إعداد وتصميم الحقائب</option>
            <option value="other">دورة أخرى</option>
          </select>
        </div>
{stars_field("1. أسلوب المدرب وإلمامه العلمي", "instructor_rating", "r1")}
{stars_field("2. محتوى الدورة وفائدتها العملية", "content_rating", "r2")}
        <div class="field">
          <label for="comment">رأيك وتجربتك مع المدرب والدورة <span class="hint">(اختياري)</span></label>
          <textarea id="comment" name="comment" maxlength="1000" placeholder="اكتب رأيك وتجربتك مع المدرب والدورة..."></textarea>
        </div>
        <p class="hint" style="margin:0">يُراجع المدرب التقييم قبل نشره للعامة.</p>
        <div class="form-msg" hidden></div>
        <div><button class="btn btn-gold" type="submit" data-label="إرسال التقييم">إرسال التقييم</button></div>
      </form>

      <div>
        <div class="card" style="margin-bottom:16px;display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap">
          <div>
            <p class="muted" style="margin:0">متوسط الرضا العام</p>
            <div class="rating-big" dir="ltr" data-count="4.9" data-decimals="1" data-suffix=" / 5" aria-label="4.9 من 5">4.9 / 5</div>
            <div class="stars-ro" aria-hidden="true">★★★★★</div>
          </div>
          <p class="muted" style="margin:0">بناءً على 640 تقييماً موثقاً.</p>
        </div>
        <figure class="card review-quote" style="margin:0 0 16px">
          <blockquote style="margin:0">"دورة تطبيقية ثرية، وأسلوب عدي في التبسيط وإشراك المتدربين ممتاز."</blockquote>
          <footer>أحمد السالم (الغطاء النباتي)</footer>
        </figure>
        <figure class="card review-quote" style="margin:0">
          <blockquote style="margin:0">"استفدنا كثيراً من المحاور العملية ودراسة الحالات الواقعية."</blockquote>
          <footer>سارة القحطاني (القيادة التنفيذية)</footer>
        </figure>
      </div>
    </section>
"""
page("evaluations.html", "evaluations", "تقييم العملاء", "شارك تقييمك للمدرب عدي الهمزاني ولبرامجه التدريبية، وتابع آراء العملاء الموثقة.", EVAL)


# ---------------------------------------------------------------- Contact
# أيقونات SVG واضحة لقنوات التواصل (مستقلة عن صور الأيقونات)
SVG_CHAT = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linejoin="round" aria-hidden="true"><path d="M4 5.5h16a1 1 0 0 1 1 1v9a1 1 0 0 1-1 1H9.5L5 20.5V16.5H4a1 1 0 0 1-1-1v-9a1 1 0 0 1 1-1z"/></svg>'
SVG_PHONE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linejoin="round" aria-hidden="true"><path d="M5 4h3.2l1.6 4.2-2 1.4a11 11 0 0 0 6.6 6.6l1.4-2L20 15.8V19a1.5 1.5 0 0 1-1.5 1.5A15.5 15.5 0 0 1 3.5 5.5 1.5 1.5 0 0 1 5 4z"/></svg>'
SVG_MAIL = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2.5"/><path d="M3.8 6.8l8.2 6 8.2-6"/></svg>'


CONTACT = f"""    <section class="ct-hero" aria-labelledby="ct-title">
      <div class="ct-hero-text">
        <span class="eyebrow">مركز التواصل</span>
        <h1 id="ct-title">نسعد <span class="ct-accent">بتواصلك</span></h1>
        <p>اختر الأسهل لك: رسالة فورية على واتساب، أو اتصال مباشر، أو نموذج طلب تفصيلي يصل إلى فريق المدرب.</p>
      </div>
      <a class="ct-hero-wa" href="https://wa.me/966503174572" target="_blank" rel="noopener">
        <span class="ct-hero-wa-ico" aria-hidden="true">{SVG_CHAT}</span>
        <span class="ct-hero-wa-body"><strong>راسلنا على واتساب</strong><small>رد فوري على استفساراتك</small></span>
        <span class="ct-hero-wa-go" aria-hidden="true">←</span>
      </a>
    </section>

    <section class="ct-channels" aria-label="قنوات التواصل">
      <a class="ct-ch" href="https://wa.me/966503174572" target="_blank" rel="noopener">
        <span class="ct-ch-ico ico-wa" aria-hidden="true">{SVG_CHAT}</span>
        <span class="ct-ch-body"><small>واتساب</small><strong>رسالة فورية</strong><span dir="ltr">0503174572</span></span>
        <span class="ct-ch-go" aria-hidden="true">←</span>
      </a>
      <a class="ct-ch" href="tel:+966503174572">
        <span class="ct-ch-ico ico-call" aria-hidden="true">{SVG_PHONE}</span>
        <span class="ct-ch-body"><small>اتصال مباشر</small><strong>اتصل الآن</strong><span dir="ltr">0503174572</span></span>
        <span class="ct-ch-go" aria-hidden="true">←</span>
      </a>
      <a class="ct-ch" href="mailto:Adysaid@gmail.com">
        <span class="ct-ch-ico ico-mail" aria-hidden="true">{SVG_MAIL}</span>
        <span class="ct-ch-body"><small>البريد الرسمي</small><strong>أرسل بريداً</strong><span dir="ltr">Adysaid@gmail.com</span></span>
        <span class="ct-ch-go" aria-hidden="true">←</span>
      </a>
    </section>

    <section class="ct-grid">
      <form class="ct-form" data-form="contact" novalidate>
        <header class="ct-form-head">
          <h2>أرسل طلبك</h2>
          <p>املأ النموذج وسيتواصل معك فريق المدرب في أقرب وقت.</p>
        </header>
        <div class="ct-row">
          <div class="field">
            <label for="name">الاسم الكامل أو اسم الجهة</label>
            <input id="name" name="name" type="text" required maxlength="120" autocomplete="name" placeholder="مثال: عبدالله الشمري — شركة ...">
          </div>
          <div class="field">
            <label for="phone">الجوال أو البريد الإلكتروني</label>
            <input id="phone" name="phone" type="text" required maxlength="120" autocomplete="tel" dir="ltr" placeholder="05XXXXXXXX">
          </div>
        </div>
        <div class="field">
          <label for="service">الخدمة أو البرنامج المطلوب</label>
          <select id="service" name="service">
            <option value="">اختر الخدمة (اختياري)</option>
            <option value="plant">تنمية الغطاء النباتي</option>
            <option value="leadership">القيادة التنفيذية وبناء الفرق</option>
            <option value="kits">إعداد وتصميم الحقائب التدريبية</option>
            <option value="other">استشارة أو استفسار آخر</option>
          </select>
        </div>
        <div class="field">
          <label for="message">تفاصيل الطلب</label>
          <textarea id="message" name="message" required maxlength="2000" placeholder="اكتب باختصار ما تحتاجه، وعدد المتدربين إن أمكن..."></textarea>
        </div>
        <div class="form-msg" hidden></div>
        <div class="ct-actions">
          <button class="btn btn-navy ct-submit" type="submit" data-label="إرسال الطلب">إرسال الطلب</button>
        </div>
      </form>

      <aside class="ct-side">
        <div class="ct-follow">
          <span class="ct-kicker">تابعنا</span>
          <a href="https://x.com/adyhmzany" target="_blank" rel="noopener"><strong>منصة X</strong><span dir="ltr">@adyhmzany</span></a>
          <a href="https://t.me/Adysaid4" target="_blank" rel="noopener"><strong>تيليجرام</strong><span dir="ltr">@Adysaid4</span></a>
          <span class="ct-follow-note">قناة يوتيوب: «عدي سعيد الهمزاني»</span>
        </div>
        <div class="ct-hours">
          <span class="ct-kicker">ساعات العمل</span>
          <strong class="ct-days">الأحد إلى الخميس</strong>
          <span class="ct-time">9 ص – 8 م</span>
        </div>
        <div class="ct-next">
          <h3>ماذا يحدث بعد الإرسال؟</h3>
          <ol>
            <li><span>1</span><div><b>تصلنا رسالتك فوراً</b><small>تُحفظ الطلبات وتُرسل إلى فريق المدرب.</small></div></li>
            <li><span>2</span><div><b>يراجع المدرب طلبك</b><small>لفهم احتياجك بدقة قبل الرد.</small></div></li>
            <li><span>3</span><div><b>يتواصل معك الفريق</b><small>في أقرب وقت عبر الجوال أو البريد.</small></div></li>
          </ol>
        </div>
      </aside>
    </section>
"""
page("contact.html", "contact", "مركز التواصل", "تواصل مع المدرب عدي الهمزاني عبر واتساب أو الهاتف أو البريد، أو أرسل طلب خدمة أو استشارة.", CONTACT)


# ---------------------------------------------------------------- PWA manifest
manifest = {
    "name": "عدي الهمزاني للتدريب والتطوير",
    "short_name": "عدي الهمزاني",
    "description": "برامج تدريبية متخصصة وحقائب احترافية للقيادات والفرق",
    "lang": "ar",
    "dir": "rtl",
    "start_url": "./index.html",
    "scope": "./",
    "display": "standalone",
    "background_color": "#ffffff",
    "theme_color": "#0b2d55",
    "icons": [
        {"src": "assets/logo/emblem-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
        {"src": "assets/logo/emblem-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
    ],
}
(ROOT / "manifest.webmanifest").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

print("built: index, about, services, media, files, evaluations, contact, manifest")
